# 100X Quality & Speed

Give a coding agent a project and a measurable goal. It establishes a baseline, tests changes against the same workload and records which improvements survived verification. The name expresses ambition. Actual gains depend on the project.

## Try it

Keep this folder outside the project. Open it with a coding agent that can run Python 3 and your project's tests. Replace the example path and goal in this request.

> Follow MISSION.md and EXECUTION.json in this folder. Start standard mode on "/projects/inventory". Speed up CSV imports while preserving every output field and all existing tests. Report before and after timings on the same input.

Standard mode works in the current session. A single run can explore multiple approaches. When one area stops yielding worthwhile gains, the agent parks that area and continues elsewhere. New evidence can reopen it.

See [launch prompts](INSTRUCTIONS.md) for standard and overnight runs. Overnight recovery requires a compatible host and keeps the original deadline. The Python scripts manage run state. The coding agent performs the optimization.

## Verify and protect your work

Run `python3 -B -m unittest test_control` to test the controls. Review [the mission](MISSION.md) for evidence requirements and [debugging guidance](DEBUG.md) for unresolved issues.

Keep local run records private. The tracked OPTIMIZATION_STATE.json starts idle and may contain local paths after use. Review changes before committing and exclude live state from any publication.
