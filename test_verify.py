"""Exercise deliberate faults before trusting performance results."""
import unittest
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from copy import deepcopy
from verify import verify, unique


def process(orders, limit=None):
    rows, refused = [], {}
    read = 0
    for start in range(0, len(orders), 100):
        for key, price in orders[start:start + 100]:
            read += 1
            if price is None:
                refused[str(key)] = "missing price"
            else:
                rows.append([key, price])
        if limit == read:
            break
    return dict(tests={"orders": "pass"}, output=rows,
                records=dict(read=read, refused=refused, written=len(rows)))


class Gate(unittest.TestCase):
    def test_signed_zero_counts(self):
        with tempfile.TemporaryDirectory() as folder:
            paths = [Path(folder) / name for name in ("expected.json", "actual.json")]
            for token, code in [("-0", 0), ("0", 0), ("false", 1), ("0.0", 1)]:
                with self.subTest(token=token):
                    for path, count in zip(paths, ("-0", token)):
                        path.write_text('{"tests":{"empty":"pass"},"output":[],'
                                        '"records":{"read":' + count + ',"refused":{},'
                                        '"written":' + count + '}}', encoding="utf-8")
                    result = subprocess.run(
                        [sys.executable, "-B", Path(__file__).with_name("verify.py"), *paths],
                        capture_output=True)
                    self.assertEqual(result.returncode, code, result.stderr)

    def test_numeric_cli(self):
        with tempfile.TemporaryDirectory() as folder:
            paths = [Path(folder) / name for name in ("expected.json", "actual.json")]
            nested = "[" * 700 + "0.1" + "]" * 700
            for left, right, code in [
                (nested, nested, 0),
                ("0.1", "0.10000000000000001", 1),
                ("-0", "0", 1),
                ("-0.0", "0.0", 1),
                ("-0", "-0.0", 1),
                ("true", "1", 1),
                ("1", "1.0", 1),
                ("1e-400", "0.0", 1),
                ("0.10000000000000001", "0.10000000000000001", 0),
                ("1.00", "10e-1", 0),
                ("-0", "-0", 0),
                ("NaN", "NaN", 1),
            ]:
                with self.subTest(left=left, right=right):
                    for path, token in zip(paths, (left, right)):
                        path.write_text('{"tests":{"edge":"pass"},"output":[{"n":'
                                        + token + '}]}', encoding="utf-8")
                    result = subprocess.run(
                        [sys.executable, "-B", Path(__file__).with_name("verify.py"), *paths],
                        capture_output=True)
                    self.assertEqual(result.returncode, code, result.stderr)
                    if code:
                        self.assertIn(b"BLOCKED", result.stderr)

    def setUp(self):
        self.orders = [(i, None if i == 57 else i * 10) for i in range(1, 102)]
        self.expected = dict(tests={"orders": "pass"},
                             output=[[i, 10*i] for i in range(1, 102) if i != 57],
                             records=dict(read=101, refused={"57": "missing price"}, written=100))
        self.actual = process(self.orders)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as folder:
            first, second = [Path(folder) / name for name in ("contract.json", "observed.json")]
            first.write_text(json.dumps(self.expected))
            for actual, code in [(self.actual, 0), (process(self.orders, limit=100), 1)]:
                second.write_text(json.dumps(actual))
                result = subprocess.run([sys.executable, "-B", Path(__file__).with_name("verify.py"),
                                         first, second], capture_output=True)
                self.assertEqual(result.returncode, code, result.stderr)
                if code:
                    self.assertIn(b"BLOCKED", result.stderr)
                else:
                    self.assertEqual(json.loads(result.stdout)["passed"], 1)

    def test_empty_page(self):
        expected = dict(tests={"orders": "pass"}, output=[],
                        records=dict(read=0, refused={}, written=0))
        self.assertEqual(verify(expected, process([]))["passed"], 1)

    def test_boundaries(self):
        for n in (99, 100, 101):
            expected = deepcopy(self.expected)
            expected["output"] = expected["output"][:n-1]
            expected["records"].update(read=n, written=n-1)
            self.assertEqual(verify(expected, process(self.orders[:n]))["passed"], 1)

    def test_false_speedup(self):
        with self.assertRaises(ValueError):
            verify(self.expected, process(self.orders, limit=100))

    def test_equal_counts_wrong_content(self):
        self.actual["output"][-1] = self.actual["output"][0]
        with self.assertRaises(ValueError):
            verify(self.expected, self.actual)

    def test_wrong_refusal(self):
        self.actual["records"]["refused"] = {"58": "missing price"}
        with self.assertRaises(ValueError):
            verify(self.expected, self.actual)

    def test_invalid_counts(self):
        self.actual["records"]["read"] = 100
        with self.assertRaises(ValueError):
            verify(self.actual, self.actual)

    def test_skips(self):
        exception = dict(reason="Camera absent", impact="No camera coverage", approval="QA-7")
        self.expected["tests"]["camera"] = exception
        for bad in ("fail", {}, dict(exception, reason=" "), dict(exception, approval="")):
            self.actual["tests"]["camera"] = bad
            with self.assertRaises(ValueError):
                verify(self.expected, self.actual)
        self.actual["tests"]["camera"] = exception
        self.assertEqual(verify(self.expected, self.actual)["skipped"], 1)

    def test_lost_test(self):
        self.expected["tests"]["recovery"] = "pass"
        with self.assertRaises(ValueError):
            verify(self.expected, self.actual)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            unique([("a", "pass"), ("a", "fail")])

    def test_non_record_output(self):
        run = dict(tests={"edge": "pass"}, output=["", "é", r"C:\new", "invalid input"])
        changed = deepcopy(run)
        changed["output"][2] = "C:\new"
        with self.assertRaises(ValueError):
            verify(run, changed)


if __name__ == "__main__":
    unittest.main()
