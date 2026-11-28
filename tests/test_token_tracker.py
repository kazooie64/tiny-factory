import csv
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import token_tracker as tracker


def issue_for(number=12, **changes):
    form = {
        "Runtime": "claude-code",
        "Model ID": "claude-sonnet-5-5",
        "Reasoning effort": "unknown",
        "Measurement scope": "reported-turn",
        "Factory role": "worker",
        "Planned reading tokens": "60000",
        "Total input tokens": "95000",
        "Total output tokens": "1200",
        "Cache read tokens": "10000",
        "Cache write tokens": "0",
        "Reasoning tokens": "_No response_",
        "Public data confirmation": f"- [x] {tracker.CONFIRMATION}",
    }
    form.update(changes)
    return {
        "number": number, "state": "open", "labels": [{"name": "token-usage"}],
        "created_at": "2026-11-28T12:00:00Z",
        "body": "\r\n\r\n".join(f"### {label}\r\n\r\n{value}" for label, value in form.items()),
    }


class TokenTrackerTests(unittest.TestCase):
    def test_stage_and_export_in_issue_order(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            submissions = root / "submissions"
            with patch.object(tracker, "SUBMISSIONS", submissions):
                for number in (12, 9):
                    report = tracker.stage_report(issue_for(number), number)
                    tracker.write_csv(submissions / f"{number}.csv", [report])
                output = root / "combined.csv"
                tracker.write_csv(output, list(tracker.accepted_reports()))
                with output.open(newline="", encoding="utf-8") as handle:
                    rows = list(csv.DictReader(handle))
                self.assertEqual([row["issue_number"] for row in rows], ["9", "12"])
                self.assertEqual(rows[0]["input_tokens"], "95000")
                self.assertEqual(rows[0]["cache_write_tokens"], "0")
                self.assertEqual(rows[0]["reasoning_tokens"], "")
                with self.assertRaises(FileExistsError):
                    tracker.write_csv(submissions / "12.csv", [report])

    def test_rejects_invalid_or_unconsented_form(self):
        cases = [
            ({"Model ID": "=HYPERLINK(123)"}, "Model ID"),
            ({"Model ID": "gpt-6.2-sol\n### Total input tokens\n1"}, "exactly one"),
            ({"Total input tokens": "1,000"}, "whole number"),
            ({"Total input tokens": "9000"}, "cannot exceed total input"),
            ({"Reasoning tokens": "1201"}, "cannot exceed total output"),
            ({"Model ID": "sk-example"}, "Model ID"),
            ({"Public data confirmation": f"- [ ] {tracker.CONFIRMATION}"}, "must be checked"),
        ]
        for changes, message in cases:
            with self.subTest(changes=changes), self.assertRaisesRegex(ValueError, message):
                tracker.stage_report(issue_for(**changes), 12)

    def test_requires_a_labeled_open_issue(self):
        for edit in ({"number": 11}, {"labels": []}, {"state": "closed"}, {"pull_request": {}}):
            with self.subTest(edit=edit), self.assertRaisesRegex(ValueError, "open issue"):
                tracker.stage_report(issue_for() | edit, 12)


if __name__ == "__main__":
    unittest.main()
