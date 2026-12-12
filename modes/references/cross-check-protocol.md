# Cross-Check Protocol

Two-layer evidence collection for parallel scouting.
Loaded on demand by modes that reference this document.

## Observation Pass

Each scout runs an isolated observation pass.
The observation produces structured claims, not prose summaries.

Every claim must include:
- `claim_id`: stable identifier scoped to the scout session.
- `evidence_tag`: what kind of evidence supports it (source_code, config, schema, git_history, test, absence).
- `source_pointer`: file path, line range, or commit hash.
- `scope`: what part of the codebase the claim covers.
- `observation`: what was found.
- `inference`: what the scout concludes from the observation.
- `confidence`: high, medium, or low.

Raw command output lives outside the prose claim and is addressed by stable artifact IDs in brief-meta.json.

## Evidence Index

After the observation pass, the orchestrator publishes a compact evidence index to brief-meta.json under a `scout_evidence_index` key.
The index lists all claim IDs with their scopes and evidence tags.

## Cross-Check Pass

A cross-check pass fires only when the evidence index shows:
- **Scope overlap**: two scouts made claims about the same codebase region (file, module, or API surface).
- **Conflicting claims**: two scouts reached incompatible conclusions about the same entity.

The cross-check pass is limited to named evidence IDs from the index.
Scouts do not conversationally brainstorm together.
Each scout receives only the conflicting claim IDs and must either reconcile or escalate the conflict.

## Negative Evidence

When a scout reports absence ("no validation exists", "no test covers this path"), it must record:
- `search_locations`: files and directories searched.
- `queries_run`: grep patterns, symbol lookups, or tool calls used.
- `symbols_checked`: specific function names, class names, or identifiers examined.
- `absence_claim`: what was not found.
- `invalidation_criteria`: what would falsify the absence claim (e.g., "finding a schema validator in any middleware file").

An absence claim without search locations is not evidence; it is a gap the downstream orchestrator will silently treat as certainty.
