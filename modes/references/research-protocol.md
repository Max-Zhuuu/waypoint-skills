# Research Protocol

Research cache population, pruning, and source management.
Loaded on demand by modes that reference this document.

## Pull-Based Population

Research cache (research.md) is pull-based: scout populates it only when prototype or extract mode explicitly requests patterns, never eagerly on session start.

## Size Management

On every research cache refresh, check the file size first.
If it exceeds 2.5k tokens, prune before appending new content.

## Pruning Priority

Prune in this order:

1. Remove entries whose linked Linear issues have status Done or Cancelled.
2. Merge duplicate patterns that describe the same interaction class.
3. Prefer entries annotated with `## Referenced: N` where N > 0 (entries actually used by shipped components).

## Approved Sources

Research sources are:
- Mobbin MCP (search_screens)
- shadcn/ui component patterns
- Google Material Design 3
- Apple HIG
- Twenty CRM (open-source B2B reference)
- Linear (B2B SaaS reference)
- Existing codebase patterns

Search on demand, never bulk-prefetch.

## Retention Rule

Store only research patterns that were actually used in a shipped component.
Speculative patterns that were explored but rejected should be removed in the next prune cycle.
