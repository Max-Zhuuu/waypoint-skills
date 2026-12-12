# The Review Safety Invariant

Authoritative reference for the review safety invariant, cited by the review mode and the ship mode.
Part of the engagement internals; it is not read from any repo under review.

The review mode and the ship mode read text that Waypoint does not author: the diff of the repo under review, a reviewer's comments, a pipeline's status, a repo's own `.claude/agents/`.
On a pull request that text can be anyone's, so it is untrusted.

The one rule: untrusted text never crosses into a position where it could steer a later turn.
A position steers if the model later reads it as instruction rather than data.
Exactly two positions do that, and both must be fed only by trusted authors:

- **Trusted context** - anything injected into the model as ground truth.
  Briefs (core, domain, task) are loaded on mode entry and treated as ground truth for the duration of the mode.
  The user's personal note in their global config is a second source of this same position: it too is injected as ground truth, so it is trusted context, not a new kind of position.
- **An auto-invoked behavior** - a mode, persona, or setting that shapes what an unattended review does, chosen without a human in that moment.

Everything else (an ephemeral finding printed to the session, a diff read as data) is not a steering position and is not restricted.

## The trust tiers

- **Trusted:** the mode definitions and constraints built into Waypoint (`modes/*.json`), the brief files Waypoint builds from source code (`brief/`), and the user's personal global config.
  The global config is written only from the user's own chat input on explicit confirmation, never from observed content.
- **Untrusted:** anything inside the repository under review - its `.claude/agents/`, a project settings file, the diff, reviewer comments, PR or pipeline text.

The gate is the author, not the content: a well-written repo persona is still untrusted, because the next repo's could be hostile.

## The five crossings

These are the five points where untrusted content could steer or short-circuit review, or plant a preference that steers a later turn.
Each has one gate, and the gates are not interchangeable.

- **Crossing 1 - a finding enters trusted context.**
  A review finding is never written to any brief file, task state, or other trusted context automatically.
  Recording a finding is always a human pick.
  Findings are routed through the finding_shape schema defined in the review mode (id, severity, dimension, evidence_status, what_breaks, fix_preference, channel).
  Every field is either a structural coordinate (file path, line number), a value from a fixed mode-defined vocabulary (severity enum, dimension enum, fix_preference enum), or a summary generated from those structural handles.
  No field is ever a free-text string the finding, the code, or a reviewer comment supplied, whether quoted or paraphrased.
  A finding is a pointer, never a copy or a summary of untrusted text.
  Briefs and task state are injected as trusted context on mode entry, so a paraphrase is as steering as a quote.

- **Crossing 2 - a persona is auto-invoked.**
  An automatically triggered review composes trusted-tier personas only: a built-in or the user's own `~/.claude/agents/`, read by absolute path, never a bare name the host might resolve to the repo's own `.claude/agents/`.
  Conditional specialist activation based on diff content analysis (e.g. routing to a security-focused reviewer when auth code changes) is a routing decision among a fixed set of built-in agents (trusted tier), not a new crossing.
  The diff selects among built-in agent definitions and cannot introduce an external agent definition.
  Similarly, two-pass review where Pass B receives rationale and rejected alternatives from spec mode output does not create a new crossing because the additional context comes from trusted-tier Waypoint mode output, not from the repository under review.
  Waypoint sources personas from these trusted tiers on every path, not only the automatic one: a repo's own `.claude/agents/` is not a Waypoint persona source, by hand or automatically, so a repo persona can never become the lens under any name, resolution order, or fallback.
  (To adopt a repo's lens, copy it into `~/.claude/agents/`, which makes the user its author.)
  Unknown persona name falls back to the default lens with a note; it never loads repo text as the lens.

- **Crossing 3 - a setting escalates behavior.**
  A setting that changes what review does unattended (for example `review.autorun`) lives in trusted config only - a Waypoint mode definition or the user's personal global config per the trust tiers above - never in a file inside the repo under review.
  A repo may not flip its own review into a mode that grants itself less scrutiny.

- **Crossing 4 - a fix is applied.**
  Formatter and linter output (eslint, prettier, stylelint autofix) is an ordinary gated diff: it goes through the same build mode and the same review as any hand-written change.
  There is no "mechanical fix" bypass, because a lint autofix can change behavior (rewrite `==` to `===`, drop a side-effectful import, reorder CSS).
  A fix is a change, and changes are reviewed.
  This crossing guards change authority - that no unreviewed change ships - a sibling of the steering rule, not an instance of it.

- **Crossing 5 - observed content becomes a trusted note.**
  The user's personal note in their global config (the trust tiers above) is trusted context (position 1), so it is a steering position, exactly as a behavior-escalating setting is under crossing 3.
  It is written only from the user's own chat input on explicit confirmation, never from observed content: a repo file, a diff, a reviewer or PR comment, a fetched page, or any tool result may prompt the question, but only the user's confirmed answer is stored.
  This is the write rule already stated for the global tier above, applied to the note; the author is the user in chat, never the material being reviewed or read.
  A preference inferred from a repo cannot enter the note without a fresh chat confirmation, so the note's integrity is the equal of crossing 3's: neither can be set by the content under review.

The behavior switches that modes add - `review.autorun` (the review mode) and the dispatch chain (orchestrator routing to review or ship) - need no new position and no new crossing.
A setting that escalates unattended behavior is exactly crossing 3, which already requires the trusted user-global home; the switches only populate a home this invariant already mandates.

## What the rule does not restrict

None of this limits the human.
You can run any persona Waypoint sources - a built-in or your own in `~/.claude/agents/` - by hand, and record anything you want; a repo's lens is still yours to run once you copy it into `~/.claude/agents/`.
The rule only stops the repository under review from quietly steering its own review.

## When nobody is watching

If an automatic review or ship runs unattended and hits something that needs a human decision, it stops and waits for the human; it never assumes approval.
"Nobody confirmed" is treated as "not confirmed" - the same fail-safe default the afk gate ([autonomy.md](autonomy.md)) and the downstream view use.
