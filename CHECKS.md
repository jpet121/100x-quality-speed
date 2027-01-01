# Check before timing

An independent reviewer freezes expected results and a hidden test set before development. Reveal holdout results only after freezing builds. Replace exposed cases before retesting. Without separation, disclose that testing was open.

A trusted runner outside candidate control records input hashes, revisions, commands, exit codes, test discovery, raw logs and actual artifacts. Verify inputs before each run. Compare ordered contents, failures and refusal reasons against expectations. Never derive expectations from candidate output.

## Challenge the checker

Accept a good control. Reject truncation, equal-count duplication, missing tests, unexplained skips and reports contradicting raw evidence. Fix faulty checks before timing. Exercise empty, malformed, Unicode, literal backslash, interruption and recovery cases.

For 100-row pages try 99, 100 and 101 orders, largest last. Refuse 57 for missing price. For the 101-order case expect 101 read, one refused, 100 written and 101 exactly once.

## Python 3.10+ checker

Run `python -B -m unittest -v`, then repeat controls on your project. Save a private contract and separately captured observation per workload.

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

Required tests must pass. Optional skips need prior platform approval and meaningful details. Avoid placeholders like TBD. For non-record tasks omit `records`. List results, using `[""]` for empty text or hashes for large files. Decimal values compare exactly (1.00 equals 10e-1). Integers, decimals, booleans and signed output zeros remain distinct.

```sh
python verify.py contract.json observed.json --artifact rows.json --events tests.jsonl
```

Use distinct files for every build including baseline. Both flags are optional for comparison alone. Require each applicable source for verified claims.

- Artifact contains the actual JSON output array, here `[[101,1010]]`.
- Events contain one JSON pair per test line, e.g. `["orders","pass"]`. Use the entire exception object for skips.

Nonzero exit blocks timing. Zero confirms agreement only. Review capture provenance, raw evidence and missing requirements separately.

## Single-process measurements

Run `python -B verify.py --benchmark plan.json` outside candidate control with trusted commands.
Supply input and contract paths plus input_sha256 and contract_sha256. Specify scope as single-process.
Set runs (2–100), timeout_s, max_ns, max_bytes and tolerance_pct. Tolerance applies to median elapsed time.
Provide builds.original and at least one alternative. Each needs language, argv, burden and review_passed.
Use burden counts for steps, dependencies and maintainers. Justify each language change with reason.
Under capabilities confirm build, test, analysis, dependencies, security, package, install and maintain.
Under rubric document reliability, recovery, distribution, maintainability, security and coverage.
Commands read identical stdin and emit observed JSON on stdout and test events on stderr.
Use trusted capture. Reject unverified runner provenance. Preserve raw observations separately.
Linux reports per-child wait4 ru_maxrss normalized from KiB. Windows reports peak working set in bytes.
Both measure the launched process only. Descendant and aggregate memory remain unverified.
For each build, include artifact as an exact argv element and build_sha256 as its frozen SHA-256.
Use a distinct artifact per candidate. Retain the report privately because it contains raw observations and events.
