# Run record

Make a private copy for each comparison. Link experiments to the corresponding entries in your copy of [DEBUG.md](DEBUG.md).

## Project

- Project, baseline revision and candidate revision
- Scope, protected requirements, pending edits and backup
- Tasks, conditions, baseline evidence and original checks
- Open issues and verification status

## ISO 24495-1:2023 review per build

- Readers, tasks, text inspected and example edits
- Relevance, findability, understanding and use
- Preserved meaning, conflicts, test method, task and recovery results

## Mandatory redesign decision per build

- Empty starting folder, independent build, required reuse and standalone launch evidence
- Original and current revisions, matched inputs, acceptance results and reproduction commands
- Output and failure comparisons, timing samples, peak memory and maintenance tradeoffs
- Adoption gate result and supporting evidence for each retained or replaced component
- What to remove, replace or keep, reasons and verification plan

## Experiment

- Build, debug IDs, prediction and change
- Samples, checks, results, keep or revert decision and unfinished tests

## Handoff

| Build | Time before → after / gain | Failures before → after / exposure / gain | Passes before → after / rate change | Required checks | Regressions | Verdict |
|---|---|---|---|---|---|---|
| Build name | | | | | | |
| Overall | | | | | | |

- Evidence, sample counts, rollback locations and limits
- New, fixed, reopened and blocked IDs and lessons
- Recommended build, remaining risks and next steps

## Correctness evidence before timing

| Build and input | Read | Refused IDs and reasons | Written | Expected vs actual contents | Failure behavior | Eligible |
|---|---:|---|---:|---|---|---|

| Build | Discovered | Passed | Failed | Skipped | Explained | Unexplained | Other outcomes |
|---|---:|---:|---:|---:|---:|---:|---|

| Build and test ID | Exact skip reason | Coverage lost | Blocks acceptance? | Approved exception or rerun evidence |
|---|---|---|---|---|

Record every skip separately, including baseline skips. Keep raw logs and reconcile totals with independent discovery.
Identify missing and deselected tests. Block required skips, missing reasons and unapproved exceptions.
Record the injected defect, expected rejection, actual result and corrected control. Withhold timing claims until both controls work.
