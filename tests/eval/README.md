# Waypoint Review Evaluation Corpus

Continuous evaluation infrastructure for comparing reviewer configurations.
This does NOT run in CI - it is a local tool for measuring reviewer effectiveness.

## Corpus Categories

### HIST - Historical Defects
Manually verified bug-introducing diffs reconstructed from issue/fix history.
Do not trust raw SZZ output without manual confirmation.
Each case has a diff (.patch), ground truth (defects.json), and repository snapshot (commit hash).

### MUT - Semantic Mutants
Realistic mutations selected from critical modules.
Prefer semantic mutations (logic changes, boundary shifts, missing checks) over purely syntactic ones (operator swaps).

### CONTRACT - API/Schema Breaks
Intentional API, schema, or migration compatibility violations.
Tests whether the reviewer catches contract-breaking changes.

### CLEAN - Clean Controls
Known-good or reverted false-alarm diffs.
Measures reviewer noise (false positive rate).

## Case Format

Each case is a JSON file:

```json
{
  "case_id": "HIST-001",
  "category": "HIST",
  "diff_path": "HIST/001.patch",
  "repository_snapshot": "abc1234",
  "ground_truth": {
    "defects": [
      {
        "location": "src/worker.ts:181",
        "description": "Duplicate write on retry after ack timeout",
        "severity": "critical",
        "category": "concurrency"
      }
    ]
  }
}
```

## Required Metrics

- high_severity_recall: fraction of critical/major ground-truth defects found
- finding_precision: fraction of reported findings that match ground truth
- f1: harmonic mean of precision and recall
- evidence_rate: fraction of findings with E3+ evidence
- token_cost: total tokens consumed per case

## Baselines

Compare at least:
- B0: author/self-review, one call
- B1: fresh independent reviewer, same total token/tool budget
- W1: proposed Waypoint falsifier + verifier

Run each configuration at least 3 times on the evaluation set for stochastic behavior.
Record uncertainty and sample sizes.

## Bootstrap

Start with 5 cases per category (20 total).
Grow to 30 total (10 HIST, 10 MUT, 5 CONTRACT, 5 CLEAN) as the corpus matures.
