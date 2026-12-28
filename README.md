# 100X

Compare a working project and an independent rebuild on the same tasks. Keep the best verified result.

These are targets for each build. Measure each one against the original baseline.

| Speed | Failures at equal exposure | Required checks | Regressions |
|---|---|---|---|
| 100× faster | 100× fewer (99% reduction) | 100% pass | 0 |

## Start here

Define the required behavior and user tasks. Work directly or give this prompt to a coding assistant.

> Apply 100X to [project]. Preserve [requirements and protected files]. Test [representative tasks]. Compare the independent rebuild with the original and explain which version to keep.

## 1. Establish the baseline

Keep the original intact and verify that you can restore it. Account for pending edits and avoid concurrent changes to the same files.

Use [RUN.md](RUN.md) to record the revision, test conditions, workloads, expected outputs, timings and failures. Mark missing evidence unverified. Use [DEBUG.md](DEBUG.md) to track problems and check whether past findings still apply.

Keep working records outside the project. The two templates contain no project data.

## 2. Use ISO 24495-1:2023 first

Apply *Plain language — Part 1: Governing principles and guidelines* to every build. Identify readers and tasks. Review instructions, prompts, screens, errors and help. In an isolated copy, cut unnecessary text now.

| Reader need | Edit | Check |
|---|---|---|
| Relevance | Remove filler, duplication and obsolete steps. | Account for each requirement, warning and exception. |
| Findability | Put the first action up front. Group steps by task. | Locate prerequisites, next steps and recovery advice. |
| Understanding | Name the actor and action. Explain unfamiliar terms. | Ask readers to explain consequences in their own words. |
| Use | Place warnings before risks. Show expected results. | Try a typical task and recover from an error. |

Preserve exact commands, data fields, accessibility, required notices and useful safety reminders. Restore lost meaning and retest. Distinguish a walkthrough from a reader test. Record gaps or the absence of reader-facing text. This review alone proves neither certification nor a performance gain.

## 3. Mandatory for every build

**Knowing what you know now?  Build What Should Have Been Built in the First Place**

Learn the requirements, constraints, failure history and intended outcomes. Then start a separate, complete standalone build in an empty folder.
Use your own judgment. Choose the simplest design that serves the users. You control the structure, tools and implementation.

Use the existing build for requirements and comparison only. Never seed the new folder with its implementation.
Preserve required notices, data, fixtures and tests separately. Record any required reuse.
A proposal, partial rewrite, wrapper or replacement of selected components cannot satisfy this step.

### Adoption gate

Before timing, run [correctness checks](CHECKS.md). Record every skip in [RUN.md](RUN.md). Reject incomplete work.

Run the independent build on its own before comparing it with the original and current builds.
Use the same inputs. Compare task completion, outputs, failures, speed, memory and maintenance. Run the unchanged acceptance checks.
Record the starting folder, evidence and decision privately. Keep the best verified build.
If required behavior or verification is missing, keep the candidate separate and report the gap.

## 4. Improve and test

1. Consult the debug history. Choose the largest measured delay or risk. Predict a result and state what would disprove it.
2. Test one change at a time. If progress stalls, compare a different design. Check normal, boundary, malformed, interrupted and recovery cases. Verify outputs, accuracy, error handling, security, accessibility and portability on intended platforms.
3. Repeat all original checks without weakening them. Recheck the language and design decisions. Hold changes with unresolved conflicts, regressions or incomplete required checks. Revert only your own failed edits.
4. Record the result and any remaining uncertainty. If a change fails, keep the last verified version and use the evidence to choose the next experiment.

## 5. Measure and decide

Keep the original baseline and its task mix. Match test conditions. Report each build separately.

- **Speed.** Alternate original and candidate trials. Record samples and median elapsed time per task. Divide the sum of original medians by the sum of candidate medians for the same mix. Reject missing or nonpositive timings. A single shortcut cannot establish a whole-build gain.
- **Quality.** Use identical cases. Reject unequal exposure, empty samples and missing counts. Count each failed case once. When both counts are positive, divide original failures by current failures. Report passes, totals and pass-rate change in percentage points. Closed issues do not measure failures.
- **Zero counts.** Never divide by zero. With no current failures, report zero observed failures. Mark the factor unverified. Expand both test sets equally. A clean baseline gives no measurable reduction. New failures are regressions even if totals improve.
- **Overall.** Sum matched times and pool comparable case counts before dividing. Never average ratios. Identify any missing build or incompatible data and withhold the affected overall claim.

Mark each target met, missed or unverified. Keep verified partial gains without declaring success. Every build must meet all four targets for overall success.

## 6. Report the result

Show which build you recommend, what changed and how to reproduce the comparison. Include any failed or unverified checks, tradeoffs and recovery steps. Keep private inputs, logs and working records out of the release.
