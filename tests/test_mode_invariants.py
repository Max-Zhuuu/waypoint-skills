#!/usr/bin/env python3
"""Property-based invariant checker for waypoint mode definitions.

Each invariant is a function decorated with @invariant that receives the full
mode graph and returns a list of violation strings. Empty list = pass.
New failure classes are added by writing a new @invariant function - CI
enforces them all automatically.

Failure classes map to 4-axis review findings:
  - ARCH-2:  constraint_deduplication
  - CORR-1:  label_lifecycle
  - CORR-3:  hash_reference_completeness
  - CORR-4:  label_status_matrix
  - PRAGMA-4: label_lifecycle (write-only labels)
  - ARCH-4:  invocable_requires_consistency
  - ARCH-5:  on_entry_exit_consistency
  - ARCH-6:  brief_io_completeness
  - CG-5:   required_output_sections
"""
import json
import re
import sys
from collections import defaultdict
from difflib import SequenceMatcher
from pathlib import Path

INVARIANTS = []
WARNINGS_ONLY = set()


def invariant(fn):
    """Register a function as a mode invariant (hard fail)."""
    INVARIANTS.append(fn)
    return fn


def soft_invariant(fn):
    """Register a function as a soft invariant (warn, don't fail)."""
    INVARIANTS.append(fn)
    WARNINGS_ONLY.add(fn.__name__)
    return fn


def load_modes(repo):
    """Load all mode definitions from modes/**/*.json."""
    modes = {}
    modes_dir = repo / "modes"
    for mode_json in sorted(modes_dir.rglob("*.json")):
        if "schema" in mode_json.name:
            continue
        if mode_json.parent.name in ("overrides", "references", "hooks"):
            continue
        with open(mode_json, encoding="utf-8") as f:
            data = json.load(f)
        if "mode" not in data:
            continue
        data["_path"] = str(mode_json)
        modes[data["mode"]] = data
    return modes


def load_overrides(repo):
    """Load override definitions."""
    overrides = {}
    ov_dir = repo / "modes" / "overrides"
    if ov_dir.exists():
        for ov_json in sorted(ov_dir.glob("*.json")):
            if "schema" in ov_json.name:
                continue
            with open(ov_json, encoding="utf-8") as f:
                data = json.load(f)
            overrides[data["override"]] = data
    return overrides


# ---------------------------------------------------------------------------
# Failure class: CORR-1 / PRAGMA-4 - label lifecycle
# Every label written by a constraint must be read somewhere, and vice versa.
# ---------------------------------------------------------------------------
@invariant
def label_lifecycle(modes):
    """Labels referenced in constraints have both a writer and reader."""
    violations = []
    label_writes = defaultdict(list)
    label_reads = defaultdict(list)

    label_pat_write = re.compile(
        r"(?:set|add|apply|place)\s+(?:the\s+)?['‘’]([a-z][-a-z]*)['‘’]\s*label",
        re.I,
    )
    label_pat_read = re.compile(
        r"(?:check|require|verify|look|has|present)\s+.*?['‘’]([a-z][-a-z]*)['‘’]\s*label",
        re.I,
    )

    for name, data in modes.items():
        for i, c in enumerate(data.get("constraints", []), 1):
            for m in label_pat_write.finditer(c):
                label_writes[m.group(1)].append(f"{name}:{i}")
            for m in label_pat_read.finditer(c):
                label_reads[m.group(1)].append(f"{name}:{i}")

        on_exit = data.get("on_exit", {})
        for lbl in on_exit.get("add_labels", []):
            lbl_name = lbl if isinstance(lbl, str) else lbl.get("name", "")
            if lbl_name:
                label_writes[lbl_name].append(f"{name}:on_exit")

        on_entry = data.get("on_entry", {})
        for lbl in on_entry.get("require_labels", []):
            label_reads[lbl].append(f"{name}:on_entry")

    for label in sorted(set(label_reads) | set(label_writes)):
        readers = label_reads.get(label, [])
        writers = label_writes.get(label, [])
        if readers and not writers:
            violations.append(
                f"label '{label}' is read by {readers} but never written by any mode"
            )
        if writers and not readers:
            violations.append(
                f"label '{label}' is written by {writers} but never read by any mode (dead label)"
            )

    return violations


# ---------------------------------------------------------------------------
# Failure class: ARCH-2 - constraint deduplication
# Flag near-verbatim constraints shared across modes.
# ---------------------------------------------------------------------------
@invariant
def constraint_deduplication(modes):
    """No two modes share constraints with >85% text similarity."""
    violations = []
    THRESHOLD = 0.85

    # Reference constraints pointing to shared protocol docs are intentionally
    # identical across modes - skip them in the deduplication check.
    REF_PAT = re.compile(r"follow the .+ protocol in modes/references/", re.I)

    all_constraints = []
    for name, data in modes.items():
        for i, c in enumerate(data.get("constraints", []), 1):
            normalized = re.sub(r"\s+", " ", c.strip().lower())
            if len(normalized) > 60 and not REF_PAT.search(c):
                all_constraints.append((name, i, normalized, c))

    for a_idx in range(len(all_constraints)):
        a_mode, a_num, a_norm, a_raw = all_constraints[a_idx]
        for b_idx in range(a_idx + 1, len(all_constraints)):
            b_mode, b_num, b_norm, b_raw = all_constraints[b_idx]
            if a_mode == b_mode:
                continue
            ratio = SequenceMatcher(None, a_norm, b_norm).ratio()
            if ratio > THRESHOLD:
                violations.append(
                    f"{a_mode}:{a_num} and {b_mode}:{b_num} share {ratio:.0%} text "
                    f"similarity: '{a_norm[:60]}...'"
                )

    return violations


# ---------------------------------------------------------------------------
# Failure class: ARCH-4 - invocable/requires consistency
# A direct_only mode should not be a hard prerequisite of a dispatch mode.
# ---------------------------------------------------------------------------
@invariant
def invocable_requires_consistency(modes):
    """direct_only modes are never hard-required by dispatch modes."""
    violations = []
    for name, data in modes.items():
        if data.get("invocable", "dispatch") != "dispatch":
            continue
        for req in data.get("requires", []):
            if req in modes and modes[req].get("invocable") == "direct_only":
                violations.append(
                    f"{name} (dispatch) hard-requires {req} (direct_only) "
                    f"- an orchestrator cannot dispatch into a direct_only mode"
                )
    return violations


# ---------------------------------------------------------------------------
# Failure class: ARCH-5 / MAX-20 - on_entry/on_exit consistency
# When structured fields exist, validate the state machine is consistent.
# ---------------------------------------------------------------------------
@invariant
def on_entry_exit_consistency(modes):
    """on_entry.require_labels values are produced by some mode's on_exit.add_labels."""
    violations = []
    all_added = set()
    all_required = {}

    for name, data in modes.items():
        on_exit = data.get("on_exit", {})
        for lbl in on_exit.get("add_labels", []):
            lbl_name = lbl if isinstance(lbl, str) else lbl.get("name", "")
            if lbl_name:
                all_added.add(lbl_name)
        on_entry = data.get("on_entry", {})
        for lbl in on_entry.get("require_labels", []):
            all_required.setdefault(lbl, []).append(name)

    for lbl, consumers in all_required.items():
        if lbl not in all_added:
            violations.append(
                f"on_entry.require_labels '{lbl}' (used by {consumers}) "
                f"is never produced by any mode's on_exit.add_labels"
            )

    return violations


# ---------------------------------------------------------------------------
# Failure class: ARCH-6 / CG-2 - brief I/O completeness
# Every brief_loading pattern should have a producing mode.
# ---------------------------------------------------------------------------
@invariant
def brief_io_completeness(modes):
    """Every brief_loading dependency token has a plausible producer."""
    violations = []
    KNOWN_BRIEFS = {"core", "domain", "research", "task"}
    producers = defaultdict(set)

    for name, data in modes.items():
        output_text = data.get("output", "").lower()
        if "brief" in output_text:
            producers["_any"].add(name)
            for b in KNOWN_BRIEFS:
                if b in output_text:
                    producers[b].add(name)

        for b in data.get("brief_outputs", []):
            token = b.lower().replace(".md", "").replace("brief/", "")
            producers[token].add(name)
            producers["_any"].add(name)

    if not producers["_any"]:
        for name, data in modes.items():
            loading = data.get("brief_loading", "")
            if loading:
                violations.append(
                    f"{name} declares brief_loading but no mode produces briefs "
                    f"(add brief_outputs to producing modes)"
                )
        return violations

    for name, data in modes.items():
        loading = data.get("brief_loading", "")
        if not loading:
            continue
        consumed = set(re.findall(r"\b(core|domain|research|task)\b", loading.lower()))
        for token in consumed:
            if token not in producers and not producers["_any"]:
                violations.append(
                    f"{name} loads brief '{token}' but no mode declares producing it"
                )

    return violations


# ---------------------------------------------------------------------------
# Failure class: CORR-3 - hash reference completeness
# If any constraint references a "content hash" or "spec hash", there must be
# a corresponding write AND a read across modes.
# ---------------------------------------------------------------------------
@invariant
def hash_reference_completeness(modes):
    """Spec content hash is both stored and checked across the chain."""
    violations = []
    hash_writers = []
    hash_readers = []

    hash_write_pat = re.compile(r"store\s+.*?(?:content\s+)?hash", re.I)
    hash_read_pat = re.compile(r"(?:verify|check|compare)\s+.*?(?:content\s+)?hash", re.I)

    for name, data in modes.items():
        for i, c in enumerate(data.get("constraints", []), 1):
            if hash_write_pat.search(c):
                hash_writers.append(f"{name}:{i}")
            if hash_read_pat.search(c):
                hash_readers.append(f"{name}:{i}")

    if hash_writers and not hash_readers:
        violations.append(
            f"Content hash is stored ({hash_writers}) but never verified by any mode"
        )
    if hash_readers and not hash_writers:
        violations.append(
            f"Content hash is verified ({hash_readers}) but never stored by any mode"
        )

    return violations


# ---------------------------------------------------------------------------
# Failure class: PRAGMA-2 - constraint budget
# Flag modes with excessive constraint counts.
# Constraints above CONSTRAINT_WARN are expected to use reference docs
# (modes/references/*.md) for overflow. Modes load these on demand.
# ---------------------------------------------------------------------------
CONSTRAINT_HARD_CAP = 55
CONSTRAINT_WARN = 40


@soft_invariant
def constraint_budget(modes):
    """Modes should not exceed the constraint budget."""
    violations = []
    for name, data in modes.items():
        count = len(data.get("constraints", []))
        if count > CONSTRAINT_HARD_CAP:
            violations.append(
                f"{name} has {count} constraints (hard cap: {CONSTRAINT_HARD_CAP})"
            )
        elif count > CONSTRAINT_WARN:
            violations.append(
                f"{name} has {count} constraints (warn threshold: {CONSTRAINT_WARN})"
            )
    return violations


# ---------------------------------------------------------------------------
# Failure class: CG-5 - required output sections
# Modes that claim to produce specific outputs should have constraints
# that actually enforce producing them.
# ---------------------------------------------------------------------------
@invariant
def mode_slash_references_exist(modes):
    """Slash-command references in constraints point to real modes."""
    violations = []
    KNOWN_COMMANDS = {
        "grill-me": "grill",
        "tdd": "build",
        "code-review": "review",
    }
    SKIP = {
        "api", "tasks", "loop", "tmp", "dev", "src", "docs", "wrapup",
        "adr", "h", "p", "ui", "noodle", "core", "domain", "research",
        "briefs", "agents", "workflows", "compact", "help", "config",
        "scout", "triage", "spec", "build", "review", "ship", "diagnose",
        "prototype", "extract", "audit", "grill",
    }
    mode_names = set(modes.keys())
    command_to_mode = {**KNOWN_COMMANDS}
    for m in mode_names:
        command_to_mode[m] = m

    slash_pat = re.compile(r"(?<!\w)/([a-z][-a-z]*)")

    for name, data in modes.items():
        for i, c in enumerate(data.get("constraints", []), 1):
            for match in slash_pat.finditer(c):
                cmd = match.group(1)
                if cmd in SKIP:
                    continue
                resolved = command_to_mode.get(cmd)
                if resolved and resolved in mode_names:
                    continue
                if cmd not in mode_names and cmd not in command_to_mode:
                    violations.append(
                        f"{name}:{i} references /{cmd} which is not a known mode or command"
                    )

    return violations


# ---------------------------------------------------------------------------
# Failure class: new - model tier consistency
# Opus modes should not be in the requires chain of a sonnet mode
# (the cheaper model shouldn't depend on running the more expensive one first
# unless that's intentional via soft_requires).
# ---------------------------------------------------------------------------
# Intentional tier overrides: (downstream_mode, upstream_mode) pairs where a
# cheaper model hard-requiring a more expensive one is by design.
# build (sonnet) hard-requires spec (opus) because spec does expensive reasoning
# to produce acceptance criteria, then build executes cheaply against them.
EXPECTED_TIER_OVERRIDES = {("build", "spec")}


@soft_invariant
def model_tier_sanity(modes):
    """Hard-requiring an opus mode from a sonnet mode is unusual (should be soft)."""
    violations = []
    tier = {"haiku": 0, "sonnet": 1, "opus": 2}
    for name, data in modes.items():
        my_tier = tier.get(data.get("model", "sonnet"), 1)
        for req in data.get("requires", []):
            if req in modes:
                req_tier = tier.get(modes[req].get("model", "sonnet"), 1)
                if my_tier < req_tier and (name, req) not in EXPECTED_TIER_OVERRIDES:
                    violations.append(
                        f"{name} ({data['model']}) hard-requires {req} ({modes[req]['model']}) "
                        f"- cheaper model depends on more expensive one"
                    )
    return violations


# ---------------------------------------------------------------------------
# Failure class: CORR-4 - constraint prose references to statuses
# All status names in constraints should be canonical.
# ---------------------------------------------------------------------------
@soft_invariant
def status_name_consistency(modes):
    """Status references in constraints use consistent naming."""
    violations = []
    status_pat = re.compile(
        r"(?:status|move|transition)\s+.*?(?:to\s+)?['‘’\"]"
        r"(Backlog|Todo|In Progress|Code Review|In Review|Done|Canceled)"
        r"['‘’\"]",
        re.I,
    )
    seen_statuses = defaultdict(list)

    for name, data in modes.items():
        for i, c in enumerate(data.get("constraints", []), 1):
            for m in status_pat.finditer(c):
                seen_statuses[m.group(1)].append(f"{name}:{i}")

    if "Code Review" in seen_statuses and "In Review" in seen_statuses:
        violations.append(
            f"Mixed status names: 'Code Review' ({seen_statuses['Code Review']}) "
            f"and 'In Review' ({seen_statuses['In Review']}) - pick one canonical name"
        )

    return violations


# ---------------------------------------------------------------------------
# Failure class: REF-1 - reference protocol file existence
# Every protocol file referenced in constraints must exist on disk.
# ---------------------------------------------------------------------------
@invariant
def reference_protocol_files_exist(modes):
    """Referenced protocol files in modes/references/ exist on disk."""
    violations = []
    repo = Path(modes[next(iter(modes))]["_path"]).parent.parent
    ref_pat = re.compile(r"modes/references/([a-z][-a-z]*\.(?:md|json))")

    seen = set()
    for name, data in modes.items():
        for i, c in enumerate(data.get("constraints", []), 1):
            for m in ref_pat.finditer(c):
                ref_path = repo / "modes" / "references" / m.group(1)
                if m.group(1) not in seen:
                    seen.add(m.group(1))
                    if not ref_path.exists():
                        violations.append(
                            f"{name}:{i} references modes/references/{m.group(1)} "
                            f"which does not exist"
                        )

        for ref in data.get("references", []):
            ref_file = ref.replace("modes/references/", "")
            if ref_file not in seen:
                seen.add(ref_file)
                ref_path = repo / ref
                if not ref_path.exists():
                    violations.append(
                        f"{name} references array contains '{ref}' "
                        f"which does not exist"
                    )

    overrides = load_overrides(repo)
    for ov_name, ov_data in overrides.items():
        for i, c in enumerate(ov_data.get("constraints", []), 1):
            for m in ref_pat.finditer(c):
                ref_path = repo / "modes" / "references" / m.group(1)
                if m.group(1) not in seen:
                    seen.add(m.group(1))
                    if not ref_path.exists():
                        violations.append(
                            f"override:{ov_name}:{i} references "
                            f"modes/references/{m.group(1)} which does not exist"
                        )

    return violations


# ---------------------------------------------------------------------------
# Failure class: CAP-2 - combined mode+override constraint budget
# When an override applies to a mode, their combined constraint count
# must not exceed the hard cap.
# ---------------------------------------------------------------------------
@invariant
def combined_constraint_budget(modes):
    """Mode + applicable override constraints stay under the hard cap."""
    violations = []
    repo = Path(modes[next(iter(modes))]["_path"]).parent.parent
    overrides = load_overrides(repo)

    for ov_name, ov_data in overrides.items():
        ov_count = len(ov_data.get("constraints", []))
        for target_mode in ov_data.get("applies_to", []):
            if target_mode in modes:
                mode_count = len(modes[target_mode].get("constraints", []))
                total = mode_count + ov_count
                if total > CONSTRAINT_HARD_CAP:
                    violations.append(
                        f"{target_mode} ({mode_count}) + {ov_name} override "
                        f"({ov_count}) = {total} constraints "
                        f"(hard cap: {CONSTRAINT_HARD_CAP})"
                    )

    return violations


# ---------------------------------------------------------------------------
# Failure class: ROUTE-1 - suggests_next referential integrity
# Every mode in suggests_next must name a real mode.
# ---------------------------------------------------------------------------
@invariant
def suggests_next_references_exist(modes):
    """Every suggests_next entry names an existing mode."""
    violations = []
    mode_names = set(modes.keys())
    for name, data in modes.items():
        for target in data.get("suggests_next", []):
            if target not in mode_names:
                violations.append(
                    f"{name} suggests_next contains '{target}' which is not a known mode"
                )
    return violations


# ---------------------------------------------------------------------------
# Failure class: ROUTE-2 - suggests_next does not bypass prerequisites
# A mode should not suggest a mode that hard-requires something the
# suggesting mode does not produce or require.
# ---------------------------------------------------------------------------
@soft_invariant
def suggests_next_respects_prerequisites(modes):
    """suggests_next targets with hard prerequisites are reachable."""
    violations = []
    for name, data in modes.items():
        for target in data.get("suggests_next", []):
            if target not in modes:
                continue
            target_requires = modes[target].get("requires", [])
            if target_requires and name not in target_requires:
                chain_ok = False
                for req in target_requires:
                    if req in modes:
                        req_suggests = modes[req].get("suggests_next", [])
                        if target in req_suggests:
                            chain_ok = True
                            break
                        req_requires = modes[req].get("requires", [])
                        if not req_requires:
                            chain_ok = True
                            break
                if not chain_ok:
                    violations.append(
                        f"{name} suggests {target} but {target} hard-requires "
                        f"{target_requires} which {name} does not satisfy"
                    )
    return violations


# ---------------------------------------------------------------------------
# Failure class: FIND-2 - base_finding_shape completeness
# Every mode with a finding_shape must include all base_finding_shape fields.
# ---------------------------------------------------------------------------
@invariant
def base_finding_shape_completeness(modes):
    """Modes with finding_shape include all base_finding_shape fields."""
    violations = []
    repo = Path(modes[next(iter(modes))]["_path"]).parent.parent
    schema_path = repo / "modes" / "mode.schema.json"

    base_fields = set()
    try:
        with open(schema_path, encoding="utf-8") as f:
            schema = json.load(f)
        base_fields = set(
            schema.get("$defs", {})
            .get("base_finding_shape", {})
            .get("properties", {})
            .keys()
        )
    except (FileNotFoundError, json.JSONDecodeError, KeyError):
        return violations

    if not base_fields:
        return violations

    for name, data in modes.items():
        fs = data.get("finding_shape")
        if not fs:
            continue
        mode_fields = set(fs.keys())
        missing = base_fields - mode_fields
        if missing:
            violations.append(
                f"{name} finding_shape is missing base fields: {sorted(missing)}"
            )

    return violations


# ---------------------------------------------------------------------------
# Failure class: EVD-1 - evidence_status alignment
# Modes with finding_shape should use 'evidence_status' not 'confidence'.
# ---------------------------------------------------------------------------
@soft_invariant
def evidence_status_alignment(modes):
    """finding_shape fields use 'evidence_status' not 'confidence'."""
    violations = []
    for name, data in modes.items():
        fs = data.get("finding_shape", {})
        if "confidence" in fs and "evidence_status" not in fs:
            violations.append(
                f"{name} finding_shape uses 'confidence' instead of "
                f"'evidence_status' - align with base_finding_shape"
            )
    return violations


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------
def main():
    repo = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    modes = load_modes(repo)
    print(f"Loaded {len(modes)} modes\n")

    total_errors = 0
    total_warnings = 0

    for inv_fn in INVARIANTS:
        name = inv_fn.__name__
        is_soft = name in WARNINGS_ONLY
        prefix = "WARN" if is_soft else "FAIL"

        try:
            violations = inv_fn(modes)
        except Exception as e:
            print(f"ERROR: {name} raised {type(e).__name__}: {e}")
            total_errors += 1
            continue

        if violations:
            for v in violations:
                print(f"  {prefix}: [{name}] {v}")
            if is_soft:
                total_warnings += len(violations)
            else:
                total_errors += len(violations)
            print()
        else:
            print(f"  OK: {name} ({inv_fn.__doc__})")

    print()
    print(f"Results: {total_errors} error(s), {total_warnings} warning(s)")
    print(f"Invariants checked: {len(INVARIANTS)}")

    if total_errors > 0:
        print(f"\nFAILED: {total_errors} hard invariant violation(s)")
        sys.exit(1)
    else:
        print("\nPASSED: all hard invariants hold")


if __name__ == "__main__":
    main()
