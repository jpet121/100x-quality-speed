# 100X Quality & Speed

Test performance optimization ideas against the same workload and keep a record of which changes passed verification.

**Who it helps**

Developers who need evidence that a change helped.

## Why it matters

A faster run can reflect a smaller workload.

The agent measures a baseline and repeats the same task after each change.

## Quick start

Open this folder outside the project with a coding agent that can run Python 3 and your project tests. Replace the example path and goal with your own.

> Follow MISSION.md and EXECUTION.json in this folder. Start standard mode on "/projects/inventory". Speed up CSV imports while preserving every output field and all existing tests. Report before and after timings on the same input.

Standard mode works in the current session. A single run can explore multiple approaches. When one area stops yielding worthwhile gains, the agent parks that area and continues elsewhere. New evidence can reopen it.

See [launch prompts](INSTRUCTIONS.md) for standard and overnight runs. Standard mode also works on Windows. Overnight recovery requires Linux and keeps the original deadline. The Python scripts manage run state. The coding agent performs the optimization.

## Verify and protect your work

On Windows, install `tzdata` in your test environment for the time zone checks. Use `python` in place of `python3`.

Run `python3 -B -m unittest test_control` to test the controls. Review [the mission](MISSION.md) for evidence requirements and [debugging guidance](DEBUG.md) for unresolved issues.

Keep local run records private. The tracked OPTIMIZATION_STATE.json starts idle and may contain local paths after use. Review changes before committing and exclude live state from any publication.
