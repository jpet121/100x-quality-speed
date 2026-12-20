"""Shared selection and evidence rules. Reading these rules never starts a run."""
from pathlib import Path
import stat
import json

DIMINISHED = "verified_diminishing_returns"
TERMINAL = ("complete", DIMINISHED, "blocked")


def _target(raw, root):
    if not text(raw) or not Path(raw).is_absolute():
        raise ValueError("Use absolute target paths")
    p = Path(raw).resolve(strict=True)
    if not (p.is_dir() or p.is_file()):
        raise ValueError("Expected a project directory or regular file")
    if p.is_relative_to(root) or root.is_relative_to(p):
        raise ValueError("Keep targets and the control folder separate")
    return p


def targets(paths, root):
    if not isinstance(paths, list) or not paths:
        raise ValueError("Specify at least one existing target")
    chosen = []
    for raw in paths:
        p = _target(raw, root)
        if any(p.is_relative_to(q) or q.is_relative_to(p) or p.samefile(q) for q in chosen):
            raise ValueError("Remove duplicate or overlapping targets")
        chosen.append(p)
    return sorted(map(str, chosen))


def identity(paths):
    records = []
    for path in paths:
        info = Path(path).stat()
        # Atomic edits may replace individual files. Pin directories across attempts.
        records.append([info.st_dev, info.st_ino if stat.S_ISDIR(info.st_mode) else None])
    return records


def check_scope(run, root):
    try:
        paths = targets(run.get("targets"), root)
    except OSError as exc:
        raise ValueError("Cannot verify selected scope. Check target access and redirects.") from exc
    if paths != run["targets"] or identity(paths) != run.get("identity"):
        raise ValueError("Selected scope changed. Reconcile before continuing.")
    return paths


def text(value):
    return isinstance(value, str) and bool(value.strip())


def evidence(job, ref):
    if not text(ref):
        return False
    try:
        path = Path(ref)
        if path.is_absolute() or ".." in path.parts:
            return False
        f = job / path
        if f.resolve(strict=True) != f:
            return False
        info = f.stat()
        return stat.S_ISREG(info.st_mode) and info.st_size > 0 and bool(f.read_bytes().strip())
    except (ValueError, OSError, RuntimeError):
        return False


def _record(value):
    return value if isinstance(value, dict) else {}


def _supported(job, row):
    return evidence(job, _record(row).get("evidence"))


def reviewed(row, job):
    review = _record(row.get("review"))
    if review.get("meaningful_work_remaining") is not False:
        return False
    if not all(text(review.get(k)) for k in ("comparison", "best_verified", "remaining", "rationale")):
        return False
    attempts = review.get("approaches")
    if not isinstance(attempts, list) or not 1 <= len(attempts) <= 3:
        return False
    if len(attempts) < 3 and not text(review.get("why_fewer")):
        return False
    return _distinct_attempts(attempts, job)


def _distinct_attempts(attempts, job):
    names = set()
    for item in map(_record, attempts):
        if not text(item.get("approach")) or not text(item.get("result")) or not _supported(job, item):
            return False
        names.add(" ".join(item["approach"].casefold().split()))
    return len(names) == len(attempts)


def verified(row):
    return (row.get("gates_passed") is True and row.get("mandatory_met") is True
            and type(row.get("regressions")) is int and row["regressions"] == 0)


def _area_result(area, job):
    status = area.get("status")
    if status == "blocked":
        if area.get("alternatives_tried") and text(area.get("reason")):
            return "blocked"
    elif verified(area):
        if status == "complete":
            return "complete"
        if status == DIMINISHED and reviewed(area, job):
            return DIMINISHED
    return "continue"


def _area_results(areas, job):
    results = set()
    for name, area in areas.items():
        if not text(name) or not _supported(job, area):
            return set()
        result = _area_result(area, job)
        if result == "continue":
            return set()
        results.add(result)
    return results


def assess_target(row, job, mandatory):
    if row.get("inventory_complete") is not True:
        return "continue"
    results = _area_results(_record(row.get("areas")), job)
    if "blocked" in results:
        return "blocked" if row.get("status") == "blocked" else "continue"
    if not results or row.get("status") != "verified" or not verified(row):
        return "continue"
    return _goal_result(row.get("goals_met"), DIMINISHED in results, mandatory)


def _goal_result(met, parked, mandatory):
    if met is True:
        return "complete"
    if parked and met is False and mandatory is False:
        return DIMINISHED
    return "continue"


def remember_areas(job, state):
    """Never drop an unfinished area between worker attempts."""
    path = job / "areas.json"
    history = json.loads(path.read_text()) if path.exists() else {}
    pending = {}
    for key in state["active_run"]["targets"]:
        target = _record(state.get("builds", {}).get(key))
        areas = _record(target.get("areas"))
        history[key] = sorted(set(history.get(key, [])) | set(areas))
        pending[key] = {name: (areas[name].get("status", "pending")
                              if isinstance(areas.get(name), dict) else "missing")
                        for name in history[key]}
    return history, pending


def _target_results(state, job, run):
    if job.name != run["id"] or not isinstance(state.get("builds"), dict):
        return set()
    _, inventory = remember_areas(job, state)
    results = set()
    for key in run["targets"]:
        row = _record(state["builds"].get(key))
        if "missing" in inventory[key].values() or row.get("run_id") != run["id"] or not _supported(job, row):
            return set()
        result = assess_target(row, job, run["mandatory_100x"])
        if result == "continue":
            return set()
        results.add(result)
    return results


def _outcome(results, state, packet):
    if "blocked" in results:
        return "blocked" if packet.get("blockers") and state.get("blockers") else "continue"
    if _record(state.get("debug")).get("open_ids") != []:
        return "continue"
    if state.get("blockers") != [] or packet.get("blockers") != []:
        return "continue"
    return DIMINISHED if DIMINISHED in results else "complete"


def decision(packet, state, job):
    """The same fail-closed gate for standard handoff and overnight replies."""
    status = packet.get("status")
    run = state["active_run"]
    if not isinstance(run.get("mandatory_100x"), bool) or not run.get("targets"):
        return "continue"
    if status not in TERMINAL or not text(packet.get("summary")):
        return "continue"
    if not evidence(job, "REPORT.md"):
        return "continue"
    results = _target_results(state, job, run)
    if not results:
        return "continue"
    return status if status == _outcome(results, state, packet) else "continue"
