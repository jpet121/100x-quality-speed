# Check correctness before timing

Freeze the expected results independently before running any build. Never generate expectations from the candidate.
Use identical inputs for every build. Compare actual files, error behavior, ordering and refusal reasons.
Try empty, malformed and Unicode inputs, literal backslashes, interrupted work and boundaries around a page.
For 100-row pages test 99, 100 and 101 records. Reject order 57 for missing price and put the largest last.
Expect 101 read, one refused and 100 written. Confirm 101 appears exactly once.

Run a known good control. Then cut processing off after page one and confirm rejection.
Also substitute a duplicate for the last record without changing counts. Reject unexplained skips and missing tests.
If a defective build passes or a valid one fails, fix the checker before comparing speed.

## Optional local checker

Use Python 3.10+ and the standard library. From this folder run `python -B -m unittest -v test_verify`.
Repeat the controls on your project. The suite tests only the checker.

Save a private contract like this for each workload. Independently capture a second file from each build.

```json
{
  "tests": {
    "orders": "pass",
    "camera": {"reason":"No device","impact":"Capture untested","approval":"QA-7"}
  },
  "records": {"read":2,"refused":{"57":"missing price"},"written":1},
  "output": [[101,1010]]
}
```

List each test once. Required tests must pass. Document optional skips with a reason, impact and prior approval.
Placeholders such as `TBD` and `unknown` block acceptance.
Record approval scope per platform.
Supply the ordered output rows from the actual artifact. For non-record tasks omit `records` and list observed results.
Represent empty non-record results explicitly, for example `[""]`. Use file hashes for large non-record artifacts.
Record timings separately. Run `python verify.py contract.json observed.json` for every build, including the original.
Exit zero confirms matching evidence only. Any other exit blocks the timing claim.
Review raw evidence and complete [RUN.md](RUN.md). The checker cannot authenticate the contract or infer missing requirements.
