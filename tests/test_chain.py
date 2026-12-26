#!/usr/bin/env python3
"""Verify mode dependency graph from modes/*.json is consistent (v4)."""
import json
import sys
from pathlib import Path

def main():
    repo = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    errors = 0

    modes_dir = repo / "modes"
    modes = {}
    for mode_json in sorted(modes_dir.rglob("*.json")):
        if "schema" in mode_json.name:
            continue
        if mode_json.parent.name in ("overrides", "references"):
            continue
        with open(mode_json, encoding="utf-8") as f:
            data = json.load(f)
        if "mode" not in data:
            continue
        modes[data["mode"]] = data

    print(f"Found {len(modes)} modes")

    # Check: every requires/soft_requires target names a real mode
    all_edges = []
    for name, data in modes.items():
        for target in data.get("requires", []):
            all_edges.append((name, target, "hard"))
            if target not in modes:
                print(f"FAIL: {name} requires '{target}' which is not a known mode")
                errors += 1
        for target in data.get("soft_requires", []):
            all_edges.append((name, target, "soft"))
            if target not in modes:
                print(f"FAIL: {name} soft_requires '{target}' which is not a known mode")
                errors += 1

    # Check: core path connected (grill -> spec -> build -> review -> ship)
    core = [("spec", "grill"), ("build", "spec"), ("ship", "build")]
    edge_set = {(src, tgt) for src, tgt, _ in all_edges}
    for src, tgt in core:
        if (src, tgt) not in edge_set:
            print(f"FAIL: core chain broken: {src} does not require {tgt}")
            errors += 1

    # Check: no cycles in hard edges
    adj = {}
    for s, t, typ in all_edges:
        if typ == "hard":
            adj.setdefault(s, []).append(t)

    visited = set()
    in_stack = set()
    def has_cycle(node):
        if node in in_stack:
            return True
        if node in visited:
            return False
        visited.add(node)
        in_stack.add(node)
        for nxt in adj.get(node, []):
            if has_cycle(nxt):
                return True
        in_stack.discard(node)
        return False

    for node in adj:
        if has_cycle(node):
            print(f"FAIL: cycle detected in hard edges involving {node}")
            errors += 1
            break

    hard_edges = [(s, t) for s, t, typ in all_edges if typ == "hard"]
    soft_edges = [(s, t) for s, t, typ in all_edges if typ == "soft"]
    print(f"\nHard edges: {len(hard_edges)}, Soft edges: {len(soft_edges)}")

    # Check: override applies_to references real modes
    overrides_dir = repo / "modes" / "overrides"
    overrides = {}
    if overrides_dir.exists():
        for ov_json in sorted(overrides_dir.glob("*.json")):
            if "schema" in ov_json.name:
                continue
            with open(ov_json, encoding="utf-8") as f:
                data = json.load(f)
            overrides[data["override"]] = data
            for target in data.get("applies_to", []):
                if target not in modes:
                    print(f"FAIL: override '{data['override']}' applies_to '{target}' which is not a known mode")
                    errors += 1
        print(f"Found {len(overrides)} overrides")

    # Check: mode tenacity_override references a real override
    for name, data in modes.items():
        ref = data.get("tenacity_override")
        if ref and ref not in overrides:
            print(f"FAIL: mode '{name}' references tenacity_override '{ref}' which is not a known override")
            errors += 1

    # Check: suggests_next targets are real modes
    for name, data in modes.items():
        for target in data.get("suggests_next", []):
            if target not in modes:
                print(f"FAIL: {name} suggests_next contains '{target}' which is not a known mode")
                errors += 1

    if errors > 0:
        print(f"\nFAILED: {errors} error(s)")
        sys.exit(1)
    else:
        total = len(modes) + len(overrides)
        print(f"\nPASSED: mode dependency graph consistent ({len(modes)} modes, {len(overrides)} overrides, {len(all_edges)} edges)")

if __name__ == "__main__":
    main()
