"""Check that a plausible report cannot hide conflicting primary evidence."""
import json
import tempfile
import unittest
from pathlib import Path

from verify import compare


class Evidence(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.paths = [Path(folder.name, name) for name in ("contract", "report", "rows", "events")]
        contract, report, self.rows, self.events = self.paths
        data = {"tests": {"first": "pass", "second": "pass"}, "output": [1, 2]}
        for path in (contract, report):
            path.write_text(json.dumps(data), encoding="utf-8")
        self.rows.write_text("[1,2]", encoding="utf-8")
        self.events.write_text('["second","pass"]\n["first","pass"]\n', encoding="utf-8")

    def test_scope(self):
        for count in (2, 3, 4):
            result = compare(*self.paths[:count])
            self.assertEqual(result["artifact_checked"], count >= 3)
            self.assertEqual(result["events_checked"], count == 4)

    def test_corrupt_rows(self):
        for data in ("[1]", "[1,1]", "[true,2]", "[1,2.0]", "[1,"):
            with self.subTest(data=data), self.assertRaises(ValueError):
                self.rows.write_text(data, encoding="utf-8")
                compare(*self.paths)

    def test_incomplete_run(self):
        for status in ("", '["second","fail"]', '["first","pass"]', '["second",'):
            with self.subTest(status=status), self.assertRaises(ValueError):
                self.events.write_text('["first","pass"]\n' + status, encoding="utf-8")
                compare(*self.paths)

    def test_alias(self):
        with self.assertRaisesRegex(ValueError, "distinct"):
            compare(*self.paths[:3], self.rows)
