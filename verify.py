"""Compare a build's observations with an independently reviewed JSON contract."""
import argparse
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for name, value in pairs:
        require(name not in result, f"Duplicate key {name}")
        result[name] = value
    return result


NEGATIVE_ZERO = object()


def integer(token):
    # Keep -0 distinct from both integer 0 and decimal -0.0.
    return NEGATIVE_ZERO if token == "-0" else int(token)


def decimal(token):
    try:
        return Decimal(token)
    except InvalidOperation as error:
        raise ValueError("Unsupported decimal exponent") from error


def invalid_constant(token):
    raise ValueError(f"Invalid JSON number: {token}")


def decode(data):
    return json.loads(data, object_pairs_hook=unique, parse_int=integer,
                      parse_float=decimal, parse_constant=invalid_constant)


def load(path):
    run = decode(path.read_bytes())
    # Record counts are quantities. Only output values preserve signed zero.
    records = run.get("records") if isinstance(run, dict) else None
    if isinstance(records, dict):
        for key in ("read", "written"):
            if records.get(key) is NEGATIVE_ZERO:
                records[key] = 0
    return run


def same_object(left, right):
    return left.keys()==right.keys() and all(same_output(left[k],right[k]) for k in left)


def same_output(left, right):
    if type(left) is not type(right):
        return False
    if isinstance(left, list):
        return len(left)==len(right) and all(map(same_output,left,right))
    if isinstance(left, dict):
        return same_object(left,right)
    if isinstance(left, Decimal):
        return left.is_signed() == right.is_signed() and left == right
    if isinstance(left, float):
        return json.dumps(left, allow_nan=False) == json.dumps(right, allow_nan=False)
    return left == right


def documented(value):
    return isinstance(value, str) and value.strip().casefold() not in {
        "", "unknown", "none", "no reason", "unconditional skip", "n/a", "tbd", "..."
    }


def validate(run):
    require(isinstance(run, dict) and set(run) in ({"tests", "output"},
            {"tests", "output", "records"}), "Expected tests, output and optional records")
    require(isinstance(run["output"], list) and (run["output"] or "records" in run), "Missing observed output")
    tests = run["tests"]
    require(isinstance(tests, dict) and tests, "Missing tests")
    require(all(name.strip() for name in tests), "Empty test name")
    if "records" in run:
        reconcile(run["records"], len(run["output"]))


def valid_refusals(refused):
    return isinstance(refused,dict) and all(
        key.strip() and isinstance(reason,str) and reason.strip()
        for key,reason in refused.items())


def reconcile(records, size):
    require(isinstance(records, dict) and set(records) == {"read", "refused", "written"},
            "Missing record counts")
    read, refused, written = (records[k] for k in ("read", "refused", "written"))
    require(type(read) is int and type(written) is int and written >= 0, "Invalid counts")
    require(valid_refusals(refused), "Missing refusal ID or reason")
    require(read == written + len(refused) and written == size,
            "Record counts disagree with output")


def verify(expected, actual):
    for run in (expected, actual):
        validate(run)
    tests = actual["tests"]
    skips = []
    for name, result in tests.items():
        if result == "pass":
            continue
        require(isinstance(result, dict) and set(result) == {"reason", "impact", "approval"},
                f"{name} failed or lacks a documented exception")
        require(all(map(documented, result.values())),
                f"{name} has an incomplete skip")
        skips.append({"test": name, **result, "blocks": False})
    require(len(skips) < len(tests), "No passing tests")
    require(expected["tests"] == tests, "tests differs from contract")
    require(expected.get("records") == actual.get("records"), "records differs from contract")
    # Preserve JSON distinctions such as true versus 1, and signed zero.
    require(same_output(expected["output"], actual["output"]), "output differs from contract")
    return {"total": len(tests), "passed": len(tests) - len(skips), "failed": 0,
            "skipped": len(skips), "exceptions": skips, "unexplained": 0}


def check_events(path, tests):
    seen = set()
    with path.open(encoding="utf-8-sig") as stream:
        for number, line in enumerate(stream, 1):
            event = decode(line)
            require(isinstance(event, list) and len(event) == 2
                    and isinstance(event[0], str), f"Invalid event on line {number}")
            name, status = event
            require(name not in seen, f"Duplicate event for {name}")
            require(name in tests and status == tests[name], f"Unexpected result for {name}")
            seen.add(name)
    require(seen == tests.keys(), "Missing test events")


def compare(contract, observed, artifact=None, events=None):
    paths = [p for p in (contract, observed, artifact, events) if p is not None]
    for i, path in enumerate(paths):
        require(path.is_file(), f"Expected a regular file: {path}")
        require(not any(path.samefile(other) for other in paths[:i]),
                "Use distinct files for independent evidence")
    expected = load(contract)
    summary = verify(expected, load(observed))
    if artifact is not None:
        require(same_output(expected["output"], decode(artifact.read_bytes())),
                "Artifact differs from contract")
    if events is not None:
        check_events(events, expected["tests"])
    summary["artifact_checked"] = artifact is not None
    summary["events_checked"] = events is not None
    return summary


def main():
    import sys
    if sys.argv[1:2] == ['--benchmark']:
        import measurement
        import subprocess
        try:
            require(len(sys.argv) == 3, 'Supply a benchmark plan')
            plan = json.loads(Path(sys.argv[2]).read_bytes(), object_pairs_hook=unique)
            result = measurement.benchmark(plan, sys.modules[__name__])
            print(json.dumps(result, indent=2))
            return 0 if result['verified'] else 1
        except (ValueError, OSError, KeyError, TypeError, subprocess.SubprocessError) as exc:
            sys.exit(f'BLOCKED: {exc}')

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("contract", type=Path)
    parser.add_argument("observed", type=Path)
    parser.add_argument("--artifact", type=Path, help="Actual JSON output array")
    parser.add_argument("--events", type=Path, help="Runner JSON lines [test ID, result]")
    args = parser.parse_args()
    try:
        print(json.dumps(compare(**vars(args)), indent=2))
    except (OSError, ValueError, RecursionError) as error:
        parser.exit(1, f"BLOCKED: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
