# Private run log

Use this template in each run directory. Key findings by run ID and canonical target path.
Review relevant history before edits and after interruptions. Include matching archived entries. History grants no launch authority.

## Audit

- Confirm mode, owner, worker, cutoff and saved state agree. Never allow concurrent writers.
- Check permissions, user work, contract, original assertions and Git state where applicable.
- Match claims to revision, baseline, scope and workload. Resolve discrepancies before promotion.
- Reproduce failures in isolation. Change one cause at a time. Check the failure, neighbors and full applicable suite.
- Append dated events. Reuse IDs for recurrences. Mirror open, reopened and blocked IDs in OPTIMIZATION_STATE.json.

## Entry template

- ID, date, run, mode, target and area
- Status — open, blocked, fixed, reopened or lesson
- Expected and actual behavior, including conflicts
- Reproduction steps and evidence path
- Confirmed cause or labeled hypothesis
- Attempted change and rollback
- Verification and regression checks
- Prevention, retry conditions and next action
