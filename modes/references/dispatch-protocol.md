# Dispatch Protocol

Agent chunking and work distribution for multi-file tasks.
Loaded on demand by modes that reference this document.

## Slice Decomposition (spec perspective)

Never decompose by file - decompose by task type or concern.
A slice titled "replace Button in AdminPage.vue" is wrong; a slice titled "replace all inline buttons with shared Button component" that lists the 12 affected files is right.
Per-file slices create per-file agents in build mode, burning 5-10x the tokens for the same work.

When a task involves applying the same transformation across many files (component replacement, API migration, token rename, import update), that entire transformation is one slice regardless of file count.
The slice's acceptance criteria describe the pattern, and the agent notes list every affected file.
Build mode then assigns the slice to a single agent that applies the pattern across all files.

## Homogeneous-Transform Detection

If 60%+ of the files in a task need the same kind of change (same import replaced, same component swapped, same API call updated), merge those files into a single "apply pattern X" slice.
Remaining heterogeneous files get their own slice only if they need genuinely different reasoning.

## Agent Chunking (build perspective)

When a task touches N files, never spawn one agent per file.
Group work into 3-5 agents by task type or concern (e.g. "replace all Button usages" as one agent, "unify all input components" as another, "update all tests" as a third).
The chunking heuristic is: files that require the same transformation pattern belong in the same agent.
A single agent applying one pattern across 15 files is faster, cheaper, and more consistent than 15 agents each touching one file.

## Chunk Boundaries

Chunk boundaries are semantic, not syntactic.
Group by what-changes-together: files that share the same import being replaced, the same component being renamed, the same API signature changing, or the same style token migrating.
If two files need different reasoning to change, they belong in different chunks even if they are in the same directory.

## Agent Count Target

Target 3-5 agents for a typical multi-file task (10-30 files).
Below 3 agents, the task is not parallelizable enough to justify dispatch overhead.
Above 5 agents, the coordination cost and token burn outweigh the parallelism benefit.
When unsure, prefer fewer larger chunks - an agent that processes 8 files sequentially is cheaper than 8 agents with startup and coordination overhead.

## Agent Manifests

Each chunked agent gets a manifest of its assigned files, the transformation pattern to apply, and a verification checklist.
The manifest is not "figure out what to do for each file" - it is "apply this specific pattern to these specific files and verify each one."
Agents without a concrete pattern waste tokens rediscovering intent.
