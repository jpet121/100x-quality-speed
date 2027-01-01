# 100X

Compare performance optimization changes and an independent rebuild against the original using matched benchmarks and regression tests.

## Quick start

Use a text editor for the workflow and Python 3.10 or later for the optional evidence checker.

1. Copy [RUN.md](RUN.md) and [DEBUG.md](DEBUG.md) outside your project. Record the tasks, inputs and acceptance criteria.
2. Run `python -B -m unittest -v` from the 100X directory to test the checker. Follow [CHECKS.md](CHECKS.md) to verify your own outputs before timing.
3. Compare the original, refinement and independent rebuild on the same workloads.

## Test results

The evidence checker passed all 17 tests on both platforms for [v2026.12.31](https://github.com/jpet121/100x-quality-speed/releases/tag/v2026.12.31) (commit `5e5ebf4`).

| Platform | Python | Tests passed |
| --- | --- | --- |
| Windows 11 | 3.14.11 | 17/17 |
| Linux | 3.13.5 | 17/17 |

These tests check how the verifier handles matching, missing and contradictory evidence. Measure performance separately on your own workloads.

## Check the result

Use the completed run record to decide which build to keep. Report regressions and gaps alongside timing results.

## Limitations

The 100× speed and 99% failure reduction targets are goals. The checker verifies supplied evidence and cannot prove its origin.

## Workflow

> Apply 100X to [project]. Preserve [requirements and files]. Compare the original, refinement and independent rebuild on [tasks]. Recommend which to keep.

Targets per build against the original are 100× faster, 99% fewer failures at equal exposure, all required checks passing and zero regressions. Report partial gains honestly.

## 1. Freeze the comparison

Protect pending edits, prevent concurrent changes and verify restoration. Keep private copies of [RUN.md](RUN.md) and [DEBUG.md](DEBUG.md) outside the project. Freeze tasks, inputs, acceptance checks and [independent evidence](CHECKS.md) before execution.

Set a budget and minimum worthwhile improvement. Spend more trials on noisy tasks and more fault tests on costly failures. Never reduce required coverage to fit the budget.

## 2. Review language first

Apply ISO 24495-1:2023 principles to each build in isolation. Identify readers and tasks. Cut irrelevant instructions, prompts, screen text, errors and help. Put actions first and warnings before risks. Preserve meaning, commands, fields, notices and accessibility.

Can readers find prerequisites and recovery steps, explain consequences, complete a task and recover? Restore omissions and retest. Label walkthroughs, reader tests and gaps separately. Review establishes neither certification nor speed.

## 3. Rebuild independently

For every project, start a complete standalone alternative in an empty folder. Use the original only for requirements, history and comparison. Choose the simplest suitable design. Separate required notices, data, fixtures and tests. Record reuse and prove standalone launch. Wrappers, copied implementations and partial rewrites fail this requirement.

## 4. Challenge each build

Consult debug history. Predict how one change addresses the largest measured risk or delay and what would disprove it. Run unchanged original checks and independent controls on intended platforms. Include security, accessibility, portability and recovery. Recheck language and design. Revert only your failed edits.

Try another design when stalled. Stop optional work at budget or after two consecutive experiments below the agreed threshold. Keep incomplete or regressing builds separate. Retain the last verified version.

## 5. Decide

Time only correct, equivalent workloads. Alternate builds under matched conditions. Divide summed original task medians by summed candidate medians. Reject missing or nonpositive samples.

Count each failed case once. Require identical nonempty exposure and complete counts. Divide original failures by candidate failures only when both are positive. Otherwise report counts, mark reduction unverified and expand cases equally. New failures remain regressions.

Pool comparable counts and sum matched times before dividing. Never average ratios. Withhold incomplete or incompatible aggregates. Mark each target met, missed or unverified. Overall success requires all four on every build.

Recommend the best verified tradeoff, including keeping the original. Explain changes, evidence, maintenance cost, limits, reproduction and rollback. Exclude private records from releases.

Use [single-process measurements](CHECKS.md#single-process-measurements) for matched executable workloads.
Keep the original when it meets requirements and no simpler verified alternative exists.
Require evidence for every downstream capability before considering another language. Never select by speed alone.
