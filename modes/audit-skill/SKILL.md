# /audit - Context Rot Elimination

Deep pass of existing code against documentation. Detects stale briefs, phantom references, doc-code contradictions, and orphaned context.

## Usage

```
/audit                        # module breadth (default)
/audit --breadth workspace    # full workspace sweep
/audit --breadth directory src/shared/ui
/audit --breadth file brief/core.md
```

## What it does

1. **Reads brief-meta.json** for the context graph (graph_edges)
2. **Deterministic checks** (fast, high-confidence):
   - Dead links and broken `[[wikilinks]]`
   - Stale commit hashes (source changed since brief was built)
   - Missing files referenced in docs
   - Changed function signatures referenced in specs
3. **Semantic checks** (Opus, hypothesis until confirmed):
   - Doc claims vs code behavior
   - Brief-to-brief contradictions
   - Pattern drift (brief describes a pattern the codebase moved away from)
4. **Produces findings** ordered by impact (core.md drift > task brief drift)

## Finding types

| Type | Meaning | Default action |
|------|---------|----------------|
| stale | Doc behind code | fix (triage refresh or manual) |
| phantom | Doc describes deleted code | delete |
| contradiction | Doc and code disagree | flag for review |
| gap | Code with no doc where expected | flag |
| dead_ref | Broken link/path/wikilink | fix path or delete |
| orphan | Doc unreachable from any index | delete or link |

## Hard rules

- Never auto-fixes. Produces findings; user decides.
- Deterministic findings are "verified"; semantic findings are "hypothesis"
- Spawns parallel sub-agents at workspace breadth (one per module)
- If brief-meta.json has no graph_edges, recommends running `/triage` first

## Exit

Summary table: files checked, findings by type/confidence, top 5 highest-impact, recommended next actions.
