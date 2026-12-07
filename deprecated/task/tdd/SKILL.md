---
name: tdd
description: "Build features or fix bugs with red-green-refactor. Test-first, behavior-driven, no shortcuts."
status: stable
---

Read [skill.json](./skill.json). Initialize checklists. Execute steps sequentially.
Process methodology: [process/tdd.md](../../process/tdd.md).
Red-green-refactor only. No skipping tests.

## Engagement
See [engagement protocol](../../internals/engagement/README.md). Commit-producing skill.

## Local verification gate

Never commit or push code that has not passed typecheck, lint, and tests locally.
CI failures from code you could have caught locally are a process failure.

Before every commit (mid-cycle or boundary), run this loop:

1. **Typecheck.** Run the project's typecheck command (`pnpm tsc`, `npm run typecheck`, or equivalent).
2. **Lint.** Run the project's lint command if one exists (`biome check`, `eslint`, or equivalent).
3. **Tests.** Run the test suite for every app your changes touch. Include structural/convention tests when the project has them.
4. **Fix and re-run.** If any check fails, fix the failure and re-run from step 1. Do not skip a failing check or defer it to CI.
5. **All green.** Only proceed to commit once typecheck, lint, and tests all pass.

If a failure is caused by another session's uncommitted work (new files you did not create, ratchet ceiling changes from a parallel branch), do not fix it.
Pause and ask the user to retry after the other session commits.

## Exit
- /review for critic pass.
- /wrapup to resolve concerns.
