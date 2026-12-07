# Spec: verifiable-workflows - method recommendations and evidence-graded parallel validation

Status: draft for review.
Companion to the workflow-state spec (the chain), the artifacts-manifest spec, and the settings spec.
Sequenced after the chain (whose within-node forks this spec fills) and alongside the engagement protocol (whose concern flow the ledger aggregates).
Written in plain English on purpose.

## The idea in one paragraph

Waypoint already decides what to do next: the chain routes `spec -> breakdown -> tdd -> review -> ship` and stops at every gate.
It does not decide two things the user has to decide by hand every time.
First, at a fork between a lighter and a heavier method (build directly or slice it, one pass or a parallel fan-out, ship or review first), Waypoint lists options but never recommends.
Second, when work does fan out across many near-identical components (endpoints, screens, entities), there is no success metric, no output document that reconciles what was specified against what was actually built, and no evidence discipline that stops the reviewer from squashing forty components into "done."
This spec adds both, and grounds them in established practice rather than invention: a method-selection rubric built on decision theory, and a verifiable-workflow methodology built on the test-oracle literature, reliability engineering, and manufacturing quality control.
The unifying rule is that correctness is never assumed: a component is unverified until it produces evidence from a named oracle, and a recommendation is never a vibe: it cites a quantifiable signal.

## Why this is not invented here

The design leans on named, verified sources so it is defensible and adaptable rather than a house style.
The full citation list is in the appendix; the load-bearing ones:

- The evidence hierarchy is the test-oracle taxonomy (Barr, Harman, McMinn, Shahbaz, Yoo, "The Oracle Problem in Software Testing: A Survey," IEEE TSE 2015; Weyuker, "On Testing Non-Testable Programs," 1982).
- Validation-without-a-reference-answer is metamorphic testing (Chen et al., 1998; ACM CSUR 2018) and property-based testing (Claessen and Hughes, QuickCheck, ICFP 2000).
- Validation-against-a-source-of-truth is differential testing (McKeeman 1998; Regehr et al., Csmith, PLDI 2011), the Parallel Run pattern (Fowler), golden-master/characterization testing (Feathers, WEWLC 2004), and GitHub's Scientist.
- The sub-100% target is an SLO with an error budget (Google SRE, 2016); the granular metric is precision/recall/F1 (standard IR/IE evaluation); the batch-health guard is statistical process control (Shewhart; Deming).
- The at-scale operating model is Google's Large-Scale Changes / Rosie (Software Engineering at Google, 2020, ch. 22).
- The stop-the-line posture is the Toyota Production System (Ohno's jidoka/andon; Shingo's poka-yoke), with the correlated-failure caveat that validator agreement is evidence not proof (Knight and Leveson, 1986).
- The method-selection axes are Cynefin (Snowden and Boone, HBR 2007), reversible-vs-irreversible decisions (Bezos, one-way/two-way doors), and the Last Responsible Moment / real options (Poppendieck 2003; Matts and Maassen).

## Part A - the method-selection rubric

### What it changes

Today a fork reads as a menu: "/breakdown to decompose, or /tdd to build directly?"
After this spec a fork reads as a recommendation with a reason: "Recommend X, because {quantified output reason} and {documentation reason}. Y is fine if {condition}."
The reason must cite a quantifiable signal Waypoint already has, never a feeling: file count, component count, acceptance-criteria count, or whether the change touches a DEPLOY.md load-bearing surface.

### The three axes

Rigor is recommended along three orthogonal axes, each grounded above.

- **Problem shape (Cynefin) decides what kind of work comes first.**
  A clear task with a known pattern: just build.
  A complicated task that needs expertise: spec or analyze first.
  A complex or novel task where you cannot specify what you do not yet understand: prototype and run a throwaway experiment before committing.
- **Reversibility (one-way vs two-way doors) decides how much upfront caution.**
  A reversible change justifies moving light and fast.
  An irreversible change (a schema or data migration, a public API, a security boundary) justifies heavyweight spec and review.
  This axis already exists in Waypoint as the `afk`/`hitl` autonomy tag and the DEPLOY.md load-bearing list; the rubric renders that existing signal, it does not recompute it.
- **Option timing (the Last Responsible Moment) decides when to spend the rigor.**
  Keep options open while uncertainty is high and the decision is cheap to defer.
  Commit, and add rigor, as the moment approaches where further delay would foreclose an option you need.

### The output-quality and documentation test

On top of the three axes, a fork's recommendation answers the user's two original questions explicitly.

- **Output-quality delta:** will the heavier path produce a measurably better, more detailed artifact here?
  Tie the answer to a signal: more than roughly five files or more than one domain favors `/breakdown`; forward-looking testable behavior favors `/tdd` over a direct build; many near-identical components favors the Part B workflow.
- **Documentation delta:** will the heavier path leave more comprehensive and accurate documentation?
  A test suite documents behavior; a reconciliation ledger documents what actually shipped; a direct build leaves neither.

The anti-pattern all three axes warn against is uniform rigor: applying the heavy process everywhere is Cynefin's category error, Bezos's scaled-org failure, and premature commitment at once.
So the rubric's default is the lightest method that still preserves the needed option, and the burden of proof is on escalating rigor, not on skipping it.

## Part B - verifiable parallelized workflows

### When it applies

The workflow shape is triggered, not assumed.
It fires when the work is a fan-out over many components validated against something: a breakdown that yields N roughly homogeneous components measured against a source of truth, any migrate horizontal-buildout, or any explicit parallel build.
Below that shape, the ordinary `spec -> tdd -> review` path is correct and this machinery is overhead.

### Elicitation is a harness generator, not a questionnaire

The point of the `/spec` questions is that their answers deterministically select the validation harness for this project.
Answer the context-agnostic questions and a project-specific harness falls out; that is how customized solutions arise without bespoke work.

| The answer to ... | selects ... |
|---|---|
| unit of parallelization (endpoint / screen / entity / module) | the ledger's row identity and the fan-out lanes |
| source of truth each unit is checked against | the oracle class (see the flow below) |
| "is there an exact expected output?" | specified oracle vs metamorphic/property oracle |
| "does a reference implementation or legacy system exist?" | differential / parallel-run against it |
| per-unit acceptance criteria | the denominator of criterion completeness |
| target pass-rate and why not 100% | the SLO and the error budget |

The questions, grouped: the parallelization (unit, count, homogeneity, what is shared vs isolated, source of truth); the metric (target pass-rate and its justification, what makes one unit fully accurate, the zero-error definition); the validation (how the validator gets expected-vs-actual independently of the implementer, what evidence class is required to pass a unit, where discrepancies go with what deadline, the roadblock-escalation path); and the documentation (where the ledger lives, who updates it per unit).

### The generalized validation flow

One reusable loop, task-agnostic; only the oracle changes.

> build component -> the validator independently obtains expected, never from the implementer's self-report -> select the oracle by task shape -> grade the evidence by rank -> write the ledger row -> gate the batch on the metric.

The oracle-selection branch is the adaptable part:

- A trusted source of truth exists (legacy system, reference library, a second independent build): differential / parallel run on identical inputs, mismatch is loud (Scientist's `raise_on_mismatches`), silence is never proof.
- A reference output can be pinned: golden-master / approval, any unreviewed diff is a hard fail, and a changed master needs a recorded human approve.
- No exact answer but relations hold: metamorphic relations (round-trip, permutation-invariance, monotonicity, cross-surface consistency); a violation proves a defect with no reference answer.
- Invariants or round-trips exist: property-based tests with shrinking to a minimal reproducing case.
- A spec with acceptance criteria: the specified oracle (the criteria as assertions).
- Always, as a floor: the implicit oracle (it builds, it typechecks, it does not crash).

### The evidence hierarchy

Every "correct" verdict names which oracle produced it, ordered by how independently the expected answer was obtained from the implementer.

| Rank | Mechanism | Oracle class | How expected is obtained |
|---|---|---|---|
| 1 | Differential / Parallel Run vs a trusted reference | derived, independent | a second source of truth computes it on the same input |
| 2 | Golden-master / approval vs pinned output | derived | prior/reference snapshot, diffed |
| 3 | Metamorphic relations | derived | relation between related inputs' outputs |
| 4 | Property-based with shrinking | specified/derived | author-declared invariants under randomized attack |
| 5 | Specified oracle (assertions, acceptance criteria) | specified | human-written expected values |
| 6 | Implicit oracle (builds, typechecks, no crash) | implicit | universal must-not properties |
| 7 | Human or LLM "looks correct" | human | reviewer judgment |

The operational rule: a component is unverified until it has evidence at rank 1-5 with a named oracle.
Rank 6 is necessary hygiene and rank 7 is necessary judgment, but neither is ever sufficient to mark a component correct.
Absence of evidence is a fail, not a pass; "no oracle possible" (Weyuker's non-testable case) escalates for design attention and never licenses a pass.

### The two-level success metric

Success is defined on two levels plus a process-health guard, so "passed" stays honest and separable from "partially done."

- **Component pass-rate** = components passing their own independent gate / components required.
  Completion is the aggregate of individually-passed shards (the Rosie model), never one monolithic "done."
  The target is an SLO strictly below 100% with a declared error budget: for example at least 95% must fully pass, and the remaining budget is a tracked set of known-incomplete components, each logged with a reason.
  A sub-100% target is therefore an auditable decision, not sloppiness.
- **Criterion completeness (granular)** = a component's met acceptance criteria over its total (k/n), rolled up across the batch.
  Reported as precision (of components produced, the fraction correct) and recall (of components required, the fraction produced correctly) and their F1, so silently dropping the hard components cannot inflate the headline score.
  A component is Passed only when k equals n, tests are green, and no discrepancy is open; otherwise it is Partial (with its k/n) or Missing/Failed.
- **Process-health guard (statistical process control).**
  Track the per-shard failure rate against a baseline control limit; a shard breaching well above baseline is a special-cause signal, so halt and diagnose the shared root cause before producing the rest of the batch rather than grinding through a bad run.
  Track an escape rate (defects found after a component's gate versus before) to measure how good the gate itself is.

### The reconciliation ledger

The ledger is the missing output document, and it is a committed artifact at `docs/workflows/{name}/ledger.md`.
It has one row per component: component id, spec ref, lane or agent, status (built / partial / failed / not-started), criteria (k/n with the unmet ones named), evidence class and named oracle, discrepancy pointers into CONCERNS.md, and roadblocks encountered.
Its header carries the target pass-rate, the current pass-rate, and the current criterion completeness, all computed from the rows.
The metric is defined once, in the ledger, and every other surface cites it and never recomputes it, exactly as the autonomy axis is authored once and rendered everywhere else.
This is what structurally prevents the squash: the reviewer cannot collapse the batch into a single verdict, because each row demands its own evidence and named oracle before it counts.

### Controlled adversarial validation

The validator receives expected and actual per component but not the implementer's claim of success; "tests pass" is re-run fresh at validation time; verdicts are per component, never aggregate.
The posture is stop-the-line: a detected defect halts that lane and is surfaced, it is never logged-and-passed downstream (jidoka), and checks that make a defect class structurally impossible (types, schemas, pre-commit gates) are preferred over catching it late (poka-yoke).
When multiple validators are used, the Knight-Leveson guardrail holds: independently-built checkers share correlated blind spots on ambiguous inputs, so validator agreement is evidence and never proof.
Diversify what the validators attack (different oracle classes, adversarial inputs, spec-ambiguity probes) rather than running the same check many times, and treat an unresolved spec ambiguity as its own failure mode that consensus cannot paper over.

### Dynamic control flow and additional validator agent types

A note on provenance first, because it is the method proving itself.
The article that prompted this section (an n1n.ai post on "dynamic workflows" in Opus 4.8) was researched and rejected as a credible source: it is secondary marketing resting on a Dev.to post that self-identifies as speculation, its illustrative YAML and its "refactor 50 modules in two minutes" figure are invented, and no Anthropic primary source corroborates a named feature.
That is a rank-7 source failing verification, so this spec builds on none of its product claims and only on the corroborated patterns beneath them.

The load-bearing commitment, from Knight and Leveson (1986) and the self-correction literature (Huang et al., ICLR 2024): validation strength comes from independence and external oracles, not from more agents or more introspection.
Two consequences run through everything below.
Intrinsic self-correction degrades accuracy: a critic with no external signal lowers quality rather than raising it, so a reflection loop is admissible only when it is keyed to a real failing signal (a failed test, a metamorphic violation, a differential divergence).
And a validator built from the same model, prompt, and spec-reading as the generator shares its blind spots, so it will agree with a wrong answer; independence has to be engineered, not assumed.
The frame is Anthropic's own workflow-versus-agent distinction ("Building Effective Agents," 2024): a workflow runs predefined paths, an agent directs its own, and complexity is added only when a simpler path falls short.

The validator roles, each with its contract and the failure mode it defends:

| Role | Contract (in -> out) | Defends against |
|---|---|---|
| Oracle-selector | component spec + interface -> a ranked oracle plan, or a "no strong oracle" flag | weak-oracle laziness; defaulting to rank-7 judgment when a stronger oracle exists |
| Metamorphic-relation generator | spec + I/O types (never the implementation) -> executable relations (transform + assertion) | the oracle problem; correlated blind spots, since relations come from the spec not the code |
| Differential / parallel-run executor | component + an independently produced twin + input corpus -> divergence set with minimal repro | self-reported correctness, provided the twin is genuinely diverse |
| Adversarial spec-ambiguity prober | spec + component -> inputs that split interpretations, at the ambiguous regions | Knight-Leveson coincident faults, which cluster on the hard, ambiguous parts of a spec |
| Jury of diverse critics | output + rubric -> per-juror score, aggregated verdict, recorded dissent | LLM-as-judge self-preference, position, and verbosity bias, mitigated only by disjoint model families |
| Reconciliation-ledger auditor | all validator outputs -> graded ledger, unresolved-conflict list, batch-gate recommendation | the squash; task-graph drift; a node marked done on weak evidence |
| Externally-grounded reflection agent | component + concrete failure evidence -> revised component keyed to that signal | intrinsic-self-correction degradation, by forbidding introspection-only revision |

The jury is a last resort, used only where no mechanical oracle exists, and its verdict is recorded as weak (rank-5-or-below) evidence, never as proof; a panel of one model family is not a jury.

The dynamic control-flow patterns, and where each attaches:

- **Oracle-first gating** at the build-to-validate boundary: no component is validated until the oracle-selector has produced a plan, and a component whose only check is a jury is flagged low-evidence from birth.
- **Bounded evaluator-optimizer loops** at each validation node: generate, check, repair, with a hard iteration cap, and the evaluator is always a mechanical oracle or a diverse jury, never the generator judging itself.
- **As-needed decomposition** at orchestration (ADaPT, Prasad et al., 2024): fan out a subtask only when a worker demonstrably fails it, never eagerly into hundreds of agents; fan-out is a response to shown complexity, not a default.
- **Budget-driven validator depth** at the policy layer: spend more validation on nodes the ambiguity-prober flagged, nodes with only weak oracles, and high-blast-radius nodes; cheap components get cheap checks.
- **Stop-the-line on coincident failure** at the ledger auditor: when diverse twins diverge on a spec-ambiguous input or a jury splits sharply, halt and escalate rather than auto-repairing, because coincidence is the Knight-Leveson danger signal.

The correctness risks specific to dynamic fan-out, and their mitigations:

| Risk | Why it bites | Mitigation |
|---|---|---|
| Unbounded fan-out | more agents is more cost and un-auditable state, not more correctness | as-needed decomposition; hard concurrency and depth caps; budget-driven sizing |
| Task-graph drift | a runtime planner can assert its own subtasks done with no external check | every node carries an externally checkable success predicate; a parent is done only when its children's oracles pass; the auditor refuses planner-asserted completion |
| Correlated validator failure | a same-family validator shares the generator's blind spots and agrees with a wrong answer | prefer mechanical oracles; derive relations from the spec not the code; make juries genuinely disjoint; run the ambiguity-prober |
| Self-judgment theater | introspective revision without ground truth degrades accuracy | ban introspection-only validation; key every reflection loop to an external failing signal |
| Unearned green batches | fan-in makes "all workers finished" look like "all work is correct" | the batch gate is a threshold on graded evidence, not a completion count, and any open coincident-failure flag blocks it |

## Invariants

- **Default-fail.** A component is unverified until it produces rank-1-5 evidence from a named oracle. Silence is not a pass.
- **No squash.** Completion is the aggregate of individually-passed components in the ledger, never a single reviewer verdict over the batch.
- **Single-writer metric.** The metric is computed once from the ledger and cited everywhere else; no surface recomputes it.
- **Independence of expected.** The validator obtains expected-vs-actual without trusting the implementer's claim; self-reported "it works" carries zero weight.
- **Agreement is not proof.** Validator consensus is evidence only; ambiguity is resolved, not voted on.
- **Recommendation carries a reason.** A method fork always cites a quantifiable signal and the two deltas; it is never a bare menu.

## Non-goals

- It does not change the chain graph or its guards; method forks and the ledger are within-node concerns, and the spine still routes and gates exactly as the workflow-state spec defines.
- It does not add a new top-level skill; Part B is a `/spec` branch plus shared methodology, reused by breakdown, migrate, and buildout.
- It does not make `/spec` or `/breakdown` write the ledger; they write spec sections only, so their `Writes:` stays `none`, and the ledger is created and updated by the execution phase that actually builds components.
- It does not add hook or CI enforcement of the metric yet; the gate is prose-and-structural for now, and CI enforcement is a named follow-up.
- It does not force the heavy path; the rubric recommends and the human disposes, exactly as the chain suggests and never executes a gate.

## Implementation Slices

Decomposed for build.
Methodology-first ordering: the shared process docs are authored before any skill cites them, so no skill links a doc that does not yet exist.

### Slice V0 - the method-selection methodology
**Depends on:** none
**Autonomy:** hitl
**Files:** a new `process/method-selection.md`; a one-line cross-reference from `process/requirements.md` Phase 3
**Done when:** the doc defines the three axes (Cynefin, reversibility, option timing), the output-quality and documentation deltas, the quantifiable-signal table, and the phrasing contract; it is registered in the CONTRIBUTING process-doc table.
**Notes:** compact by design, roughly 35 lines, so the fork-presenting skills can cite it cheaply.

### Slice V1 - the verifiable-workflow methodology
**Depends on:** none
**Autonomy:** hitl
**Files:** a new `process/verifiable-workflows.md`; registered in the CONTRIBUTING process-doc table
**Done when:** the doc defines when the shape applies, the elicitation-to-harness mapping, the generalized validation flow, the evidence hierarchy, the two-level metric with its SLO/error-budget and precision/recall/F1 and SPC guard, the controlled adversarial-validation posture, and the Knight-Leveson guardrail.

### Slice V2 - the ledger template
**Depends on:** V1
**Autonomy:** hitl
**Files:** a new `templates/workflow-ledger.md`
**Done when:** the template has the header block (target, current pass-rate, current criterion completeness) and the one-row-per-component columns (id, spec ref, lane, status, k/n criteria, evidence class and oracle, discrepancy pointers, roadblocks), with the committed home `docs/workflows/{name}/ledger.md` stated.

### Slice V3 - the method-selection citations at the forks
**Depends on:** V0
**Autonomy:** hitl
**Files:** the Exit sections of `task/spec/SKILL.md` and `task/breakdown/SKILL.md`, `task/create/reference/bridge-behavior.md`, and the parallelization decision in `project/buildout/phases/03-mvp-build.md` and `project/migrate/phases/04-horizontal-buildout.md`
**Done when:** each fork emits a recommendation with a quantified reason per the phrasing contract instead of a bare menu, citing `process/method-selection.md` by declaration-plus-on-demand; no skill body exceeds its line budget and no `Writes:` line changes.

### Slice V4 - the `/spec` workflow-shaped branch
**Depends on:** V1
**Autonomy:** hitl
**Files:** `task/spec/SKILL.md` (a Phase-1 detection branch) and `process/requirements.md` (the tool-agnostic branch it renders)
**Done when:** when the feature is workflow-shaped, `/spec` runs the verifiable-workflow elicitation and writes three new spec sections (Parallelization Plan, Success Metric, Validation Protocol) citing the methodology; `Writes:` stays `none` because only spec-file sections are written.

### Slice V5 - breakdown tags lanes and criteria counts
**Depends on:** V4
**Autonomy:** hitl
**Files:** `task/breakdown/SKILL.md` (Step 2 and Step 5)
**Done when:** when the spec has a Parallelization Plan, each slice is tagged with its lane and its acceptance-criteria count (the denominator of criterion completeness), citing the methodology; `Writes:` unchanged.

### Slice V6 - the execution phase owns the ledger and the gate reads the metric
**Depends on:** V2, V5
**Autonomy:** hitl
**Files:** `project/migrate/phases/04-horizontal-buildout.md`, `project/migrate/reference/port-checklist.md`, and (lighter touch) `project/buildout/phases/03-mvp-build.md`
**Done when:** the execution phase creates the ledger at phase start (one row per in-scope component), the parity/quality review is evidence-graded and writes each component's row with its named oracle and rank, and the phase gate reads the ledger metric (pass-rate meets the SLO, zero rank-6-or-7-only passes counted as done) instead of only "inventory current."

### Slice V7 - author the agent-types and dynamic-control-flow section
**Depends on:** V1
**Autonomy:** hitl
**Files:** `process/verifiable-workflows.md` (the agent-types and dynamic-control-flow section)
**Done when:** the validator roles, control-flow patterns, and risk mitigations from this spec's "Dynamic control flow and additional validator agent types" section are written into the methodology, each role carrying its contract and the failure mode it defends; the section builds only on the corroborated sources and explicitly excludes the rejected n1n.ai product claims; the load-bearing commitment (validation strength comes from independence and external oracles, not more agents or introspection) is stated up front.

## Decisions resolved (for the record)

- Part B lives as a `/spec` branch plus a shared `process/verifiable-workflows.md`, reused by breakdown, migrate, and buildout; no new top-level skill.
- The reconciliation ledger is a committed per-workflow doc; discrepancies still flow to CONCERNS.md as structural pointers.
- The success metric is two-level (component pass-rate as an SLO with an error budget, plus per-component criterion completeness as precision/recall/F1), with an SPC batch-health guard.
- The evidence model is the seven-rank oracle-typed hierarchy; verified means rank 1-5 with a named oracle, and rank 6-7 are never sufficient.
- Part A's rubric is a single compact `process/method-selection.md` cited only by the fork-presenting skills, chosen to minimize both drift and per-invocation token cost.
- `/spec` and `/breakdown` write spec sections only; the ledger is written by the execution phase, so the `Writes:`/manifest convention is unchanged.

## Open for your review

- The workflow-shaped trigger threshold (what N, and how homogeneous) is left to V1 to state concretely; the shape is defined, the exact cutoff is a judgment call.
- The dynamic-workflows research has landed and the section is now concrete; the prompting n1n.ai article was assessed and rejected as non-credible, so the roster is grounded in the corroborated literature. The seven-role roster is complete but open to trimming if any role earns its keep only in theory.

## Appendix - verified references

- Barr, Harman, McMinn, Shahbaz, Yoo, "The Oracle Problem in Software Testing: A Survey," IEEE TSE 41(5), 2015.
- Weyuker, "On Testing Non-Testable Programs," The Computer Journal 25(4), 1982.
- Chen, Cheung, Yiu, "Metamorphic Testing," HKUST-CS98-01, 1998; Chen et al., "Metamorphic Testing: A Review of Challenges and Opportunities," ACM CSUR 51(1), 2018.
- Claessen and Hughes, "QuickCheck," ICFP 2000.
- McKeeman, "Differential Testing for Software," Digital Technical Journal 10(1), 1998; Yang, Chen, Eide, Regehr, "Finding and Understanding Bugs in C Compilers," PLDI 2011.
- Feathers, "Working Effectively with Legacy Code," 2004; GitHub Scientist; Fowler, "Patterns of Legacy Displacement."
- Beyer, Jones, Petoff, Murphy (eds.), "Site Reliability Engineering," 2016 (SLI/SLO/error budgets).
- Forsgren, Humble, Kim, "Accelerate," 2018 (change failure rate).
- Shewhart (control charts, 1924); Deming, "Out of the Crisis," 1986 (common vs special cause).
- Winters, Manshreck, Wright, "Software Engineering at Google," 2020, ch. 22 (Large-Scale Changes / Rosie).
- Ohno (jidoka/andon, TPS); Shingo, "Zero Quality Control," 1986 (poka-yoke).
- Knight and Leveson, "An Experimental Evaluation of the Assumption of Independence in Multiversion Programming," IEEE TSE SE-12(1), 1986.
- Snowden and Boone, "A Leader's Framework for Decision Making," HBR, 2007 (Cynefin).
- Bezos, Amazon 2015 Letter to Shareholders (one-way/two-way doors).
- Poppendieck, "Lean Software Development," 2003 (Last Responsible Moment); Matts and Maassen (real options).

Dynamic-workflow and validator-agent sources:

- Anthropic, "Building Effective Agents," 2024 (workflow vs agent; orchestrator-workers; evaluator-optimizer).
- Verga et al., "Replacing Judges with Juries: Evaluating LLM Generations with a Panel of Diverse Models," arXiv:2404.18796, 2024 (PoLL).
- Huang et al., "Large Language Models Cannot Self-Correct Reasoning Yet," ICLR 2024, arXiv:2310.01798.
- Shinn et al., "Reflexion," NeurIPS 2023; Madaan et al., "Self-Refine," NeurIPS 2023 (reflection works only with an external signal).
- Wu et al., "Self-Preference Bias in LLM-as-a-Judge," arXiv:2410.21819, 2024; Ye et al., "Justice or Prejudice?", arXiv:2410.02736, 2024 (judge biases).
- Prasad et al., "ADaPT: As-Needed Decomposition and Planning with Language Models," NAACL Findings 2024, arXiv:2311.05772.
- Rejected as non-credible: "Understanding Anthropic Dynamic Workflows," n1n.ai, 2026, and its speculative Dev.to upstream; no Anthropic primary source corroborates the product claims.

## Change Log

| Date | Change |
|------|--------|
| 2026-07-28 | Created. Parts A and B, evidence hierarchy, two-level metric, ledger, slices V0-V7. |
| 2026-07-28 | Revised the dynamic-control-flow and validator-agent section from corroborated research; rejected the n1n.ai source as non-credible and grounded the seven-role roster, control-flow patterns, and risk mitigations in the verified literature. |
