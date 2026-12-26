# Review depth protocol

Determines whether a PR gets a deep adversarial review or a standard skim.
The self-review skill reads this protocol at Phase 2 to decide review depth.

## Scope classification

Read the diff and classify each changed file into one of two buckets:

**Trust-sensitive** (triggers deep review if ANY file matches):
- Auth: token minting, session handling, SSO exchange, 2FA gates, password checks
- SQL: raw queries, migrations, row-level security, tenant isolation
- Secrets: key reads, vault access, credential storage, .env changes
- Boot guards: startup validation, deployed-mode checks, feature flags at startup
- Races: concurrent writes, row locks, transaction isolation, queue consumers
- Outbound network: API calls to external services, webhook dispatch, email sending
- Billing: Stripe integration, entitlement checks, purchase flows

**Standard** (skim review):
- Frontend: components, styles, layouts, animations
- Docs: CLAUDE.md, README, ADRs, comments
- Config: CI, linting, tooling, build scripts
- Tests only: test files with no production code changes
- Generated: types, contracts, lock files

## Deep review rules

When the diff touches trust-sensitive code:

1. **Fork a fresh opus reviewer agent** with:
   - The raw diff (not your analysis)
   - The affected source files in full
   - The CLAUDE.md files for the directories touched
   - The Linear issue context
   - NO conclusions from the author's review

2. **Cap at 10 findings.** The reviewer picks the 10 most impactful.
   Each finding must have:
   - A concrete failure scenario with inputs and expected-vs-actual
   - A reproduction path (which route, which input, which state)
   - A severity (high, medium, low)

3. **Named mutants.** For each high or medium finding that gets fixed:
   - Write 1-3 targeted mutations of the changed source lines
   - Each mutant has a name describing what it inverts
     ("M1: xms_edov read as truthy", "M2: the compare made case-sensitive")
   - Run the test suite against each mutant
   - Every mutant must be killed; a survivor means the test is incomplete
   - List every mutant and what killed it in the PR body's Mutation testing section

4. **Positive control per fix commit.**
   For each fix commit individually (not just the final HEAD):
   - `git show <merge-base>:<file>` to get the pre-fix source
   - Run the new tests against the pre-fix source
   - They must fail, proving they catch the original bug
   - Restore and confirm they pass

## Skim review rules

When the diff touches only standard code:

1. Run `/code-review high` with the context brief
2. Tidy-read the diff yourself afterward
3. No mutant requirement (but still recommended for behavioral fixes)
4. Positive control still runs if new tests exist
5. No finding cap (but findings are typically fewer)

## Mixed diffs

If a diff touches both trust-sensitive and standard code, the entire diff gets the deep review.
The reviewer sees the full diff, not just the trust-sensitive files, since standard code
changes can interact with trust boundaries.

## PR body format for mutants

Under "## Mutation testing" in the PR body:

```markdown
## Mutation testing

N mutants, N killed, 0 survived.

| ID | Mutation | Killed by |
|----|----------|-----------|
| M1 | xms_edov read as truthy instead of strict boolean | microsoft-email-sync.int.test.ts "a token whose xms_edov is 1..." |
| M2 | the compare made case-sensitive (remove citext normalization) | microsoft-email-sync.int.test.ts "the address the user holds, in another case..." |
| M3 | preferred_username used instead of email claim | sso-exchange.test.ts "a token with preferred_username but no email..." |

Skipped: [reason, if any mutants were not applicable]
```

Each mutant's "Killed by" names the specific test (by its full describe path) that fails.
A mutant killed by "the suite" is too vague - name the test.
