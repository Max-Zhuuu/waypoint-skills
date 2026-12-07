# The Autonomy Axis

Authoritative reference for the `autonomy` axis, cited by `ship` mode and the dispatch layer.
It is not read from any repo under review.

Two questions govern whether a change can proceed unattended:

- **Engagement** answers "may I act unattended right now" - a session-level permission the user sets.
- **Autonomy** answers "could this change ship unattended at all" - a per-change capability derived from the gate below.

The two are different modal categories and must never be collapsed into one number; the composition table below composes them.

This file is the single authoritative definition of the axis.
Every consumer - `ship` mode, `spec` mode, dispatch, and Linear issue labels - renders or cites the value defined here; none re-derives it.

## One axis, three renderings

Canonical field: `autonomy`.
Values: `afk` (no human needed) and `hitl` (a human must look).
Computed once, rendered three ways, never re-decided per consumer:

| Consumer | Rendering of `afk` | Rendering of `hitl` |
|---|---|---|
| `spec` mode slice tag | `afk` | `hitl` |
| Linear issue label | `ready-for-agent` | `ready-for-human` |
| PR routing hint (`ship` mode) | auto-eligible | escalate |

## Waypoint proposes, the target disposes

Waypoint never holds merge authority.
`afk` is necessary, not sufficient, for an unattended merge.
It means only "Waypoint proposes the auto lane and opens the PR."
Sufficiency is held by the delivery target's own enforcement - server-side rulesets, blocking CI, an autonomous reviewer - evaluated on the final diff at merge time, not on Waypoint's snapshot.
A concern raised, or a load-bearing file introduced, after the axis is computed is therefore caught by the authority at merge, never missed by a stale local value.

## The afk gate (deterministic, fail-safe)

A change is `afk` if and only if ALL of the following hold:

- **key 1a** (per-change): every shipped slice is tagged `afk` by `spec` mode.
  An untagged slice counts as `hitl`.
- **key 1b** (per-change): `review` mode reported no critical findings for the change.
  The value is consumed from review's output; "critical" is not re-derived from raw findings.
  If `review` has not run for the change, key 1b counts as failed (`hitl`), mirroring the untagged-slice default in key 1a.
- **key 2** (repo-authored): no file in the diff matches a `load-bearing` glob in DEPLOY.md.

Any single failure yields `hitl`.
The `load-bearing` list can only ever force `hitl` earlier; it can never grant `afk`.
It is a fail-safe shift-left hint, not an auto-approve mechanism.

## Glob evaluation rules

- Dialect: gitignore-style globbing (`git check-ignore` semantics), so `**` and directory matches are well-defined.
- Renames and moves: match against the union of pre- and post-change paths, so moving `auth/login.ts` to `services/login.ts` still trips `auth/**`.
- Deletions: a deleted path is still a diff path and is matched, so removing a guard test does not shrink a change out of the gate.
- Match-only: the `load-bearing` list can only add paths to the gate, never remove them.
  Negation patterns (`!`) are therefore ignored, and matching is case-insensitive.
  This preserves the "can only force `hitl`, never grant `afk`" invariant at the dialect level.

## Composition with engagement

Engagement is a session-level permission the user controls.
Three levels:

- **on-demand** - the agent prepares work but waits for explicit go-ahead before acting.
- **connected** - the agent works independently but a human reviews and merges.
- **autonomous** - the agent works and may merge, subject to the target's enforcement.

`autonomy` is a capability (could this ship unattended); engagement is a permission (may I act unattended right now).
They are ANDed through this table, never through a numeric minimum:

| | on-demand | connected | autonomous |
|---|---|---|---|
| **afk** | prepare + present link, wait for go | open PR, label auto-eligible, human merges | open PR, label auto-eligible, target may merge per its enforcement |
| **hitl** | prepare + present link, wait for go | open PR, label ready-for-human, human merges | open PR, label ready-for-human, escalate (never auto-merge) |

Open-vs-hold is set by engagement; the merge lane is set by autonomy.
Unattended merge requires `afk` AND autonomous engagement AND the target's enforcement passing - a conservative triple-AND, expressed as a table so cells like (hitl, autonomous) are explicit rather than hidden inside a false minimum.

## Single-source discipline

The value is authored in exactly one place per input and read everywhere else:

- `spec` mode authors the per-slice tag (the rendering in the three-renderings table above).
- `review` mode authors the critical-findings verdict (key 1b).
- `ship` mode composes the gate (the afk gate above) from those authored inputs plus the DEPLOY.md globs, and renders the routing hint.
  It does not recompute a slice's tag or re-derive "critical."
- Dispatch and Linear issue labels render the same value; they never disagree with it.

No mode may recompute the axis from raw state.
A consumer that has an authoritative rendering cites the authoring mode's output and does not re-run the derivation.
A consumer that lacks one treats the value as `hitl`; it never computes its own.
