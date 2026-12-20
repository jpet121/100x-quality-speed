"""Explicit run setup and standard handoff. Does not launch any worker."""
import argparse
import os
import time
import uuid
import re

import overnight as o
from policy import targets, identity, check_scope, decision, TERMINAL, remember_areas


def previous(paths):
    matches = []
    for p in (o.ROOT / ".runs").glob("*/final-state.json"):
        name = p.parent.name
        if not re.fullmatch("[0-9a-f]{32}", name) or p.resolve() != p:
            continue
        try:
            prior = o.read(p).get("last_run") or {}
            if prior.get("targets") == paths and prior.get("id") == name:
                matches.append((p.stat().st_mtime_ns, name))
        except (OSError, ValueError, AttributeError):
            continue
    return max(matches, default=(0, None))[1]


def _run_spec(args):
    paths = targets(args.target, o.ROOT)
    key = uuid.uuid4().hex
    run = dict(id=key, mode=args.mode, phase="running", targets=paths, identity=identity(paths),
               objective=args.objective, mandatory_100x=args.mandatory_100x)
    if args.mode == "overnight":
        o.require_linux()
        if not args.requested_at or not args.timezone:
            raise ValueError("Supply original offset-aware request time and IANA timezone")
        run.update(phase="prepared", requested_at=args.requested_at, timezone=args.timezone)
        run["deadline_epoch"] = o.deadline(run)
        o.validate(run, key, time.time())
    elif args.requested_at or args.timezone:
        raise ValueError("Standard mode has no deadline")
    return run


def prepare(args):
    run = _run_spec(args)
    key, paths = run["id"], run["targets"]
    jobs = o.ROOT / ".runs"
    jobs.mkdir(exist_ok=True)
    if jobs.resolve() != jobs:
        raise ValueError("Use a local run directory")
    o.OWNER.parent.mkdir()
    try:
        o.OWNER.write_text(key)
        old = o.read(o.STATE)
        if old.get("active_run") is not None:
            raise ValueError("Reconcile active run first")
        job = jobs / key
        job.mkdir()
        o.save(job / "previous-state.json", old)
        o.save(job / "scope.json", run)
        (job / "DEBUG.md").write_bytes((o.ROOT / "DEBUG.md").read_bytes())
        state = dict(version=4, status="running", iteration=0, active_run=run, last_run=old.get("last_run"),
                     prior_run=previous(paths), builds={p:dict(status="pending") for p in paths}, blockers=[],
                     debug=dict(open_ids=[], last_event=None), measurements=[], experiments=[],
                     next_action="Reconcile only matching history and open issues. Verify live inputs before edits.")
        o.save(job / "last-valid.json", state)
        o.save(o.STATE, state)
    except Exception:
        if o.OWNER.read_text() == key:
            o.OWNER.unlink()
            o.OWNER.parent.rmdir()
        raise
    print(key)


def _owned_run(key, checkpoint):
    state = o.read(o.STATE)
    run = state.get("active_run") or {}
    if ((not checkpoint and run.get("mode") != "standard") or run.get("id") != key or not re.fullmatch("[0-9a-f]{32}", key)
            or o.OWNER.read_text().strip() != key):
        raise ValueError("Expected the current matching run")
    job = o.ROOT / ".runs" / key
    o._check_prepared(job, run, "Prepared scope changed")
    return state, run, job


def finish(key, checkpoint=False):
    state, run, job = _owned_run(key, checkpoint)
    if not checkpoint and (job / "STOP").exists():
        result = "cancelled"
    else:
        check_scope(run, o.ROOT)
        if checkpoint:
            o.save(job / "areas.json", remember_areas(job, state)[0])
            o.save(job / "last-valid.json", state)
            return
        result = decision(o.read(job / "reply.json"), state, job)
        if result not in TERMINAL:
            raise ValueError("Continue. Terminal evidence is incomplete or inconsistent")
    o.close_run(state, job, result)
    print(result)


if __name__ == "__main__":
    os.umask(0o077)
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="command", required=True)
    start = commands.add_parser("prepare")
    start.add_argument("mode", choices=["standard", "overnight"])
    start.add_argument("--target", action="append", required=True)
    start.add_argument("--objective", default="Improve speed and quality while preserving behavior.")
    start.add_argument("--mandatory-100x", action="store_true")
    start.add_argument("--requested-at")
    start.add_argument("--timezone")
    for command in ("checkpoint", "finish"):
        commands.add_parser(command).add_argument("id")
    args = cli.parse_args()
    if args.command == "prepare":
        prepare(args)
    else:
        finish(args.id, args.command == "checkpoint")
