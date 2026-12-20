# 100X Quality & Speed

Test performance optimization ideas against the same workload and keep a record of which changes passed verification.

**Who it helps**

Developers who need evidence that a change helped.

## Why it matters

A faster run can reflect a smaller workload.

The agent measures a baseline and repeats the same task after each change.

## Quick start

Use a separate workflow folder, Python 3 and a coding agent with access to the project tests.

1. Choose one measurable goal.
2. Adapt the example request below to your project path and goal.

**Expected result**

You can compare each verified result with the starting measurement.

## Limits

The name expresses ambition. Actual gains depend on the workload.

## Help

Read [the mission](MISSION.md) for the operating rules.

## Try it

Keep this folder outside the project. Open it with a coding agent that can run Python 3 and your project's tests. Replace the example path and goal in this request.

> Follow MISSION.md and EXECUTION.json in this folder. Start standard mode on "/projects/inventory". Speed up CSV imports while preserving every output field and all existing tests. Report before and after timings on the same input.

Standard mode works in the current session. A single run can explore multiple approaches. When one area stops yielding worthwhile gains, the agent parks that area and continues elsewhere. New evidence can reopen it.

See [launch prompts](INSTRUCTIONS.md) for standard and overnight runs. Standard mode also works on Windows. Overnight recovery requires Linux and keeps the original deadline. The Python scripts manage run state. The coding agent performs the optimization.

## Verify and protect your work

On Windows, install `tzdata` in your test environment for the time zone checks. Use `python` in place of `python3`.

Run `python3 -B -m unittest test_control` to test the controls. Review [the mission](MISSION.md) for evidence requirements and [debugging guidance](DEBUG.md) for unresolved issues.

Keep local run records private. The tracked OPTIMIZATION_STATE.json starts idle and may contain local paths after use. Review changes before committing and exclude live state from any publication.
