"""Compare a build's observations with an independently reviewed JSON contract."""
import argparse
import json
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


def load(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


canonical = json.JSONEncoder(sort_keys=True, allow_nan=False).encode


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


def reconcile(records, size):
    require(isinstance(records, dict) and set(records) == {"read", "refused", "written"},
            "Missing record counts")
    read, refused, written = (records[k] for k in ("read", "refused", "written"))
    require(type(read) is int and type(written) is int and written >= 0, "Invalid counts")
    require(isinstance(refused, dict) and all(k.strip() and isinstance(v, str) and v.strip()
            for k, v in refused.items()), "Missing refusal ID or reason")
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
    require(canonical(expected["output"]) == canonical(actual["output"]), "output differs from contract")
    return {"total": len(tests), "passed": len(tests) - len(skips), "failed": 0,
            "skipped": len(skips), "exceptions": skips, "unexplained": 0}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("contract", type=Path)
    parser.add_argument("observed", type=Path)
    args = parser.parse_args()
    try:
        require(not args.contract.samefile(args.observed), "Use independent evidence")
        print(json.dumps(verify(load(args.contract), load(args.observed)), indent=2))
    except (OSError, ValueError) as error:
        parser.exit(1, f"BLOCKED: {error}\n")
