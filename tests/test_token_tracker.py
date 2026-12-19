import csv
import io
import os
from pathlib import Path
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from scripts import log_factory_run, token_tracker as tracker


def issue_for(number=12, legacy=False, **changes):
    form = {
        "Runtime": "claude-code",
        "Model ID": "claude-sonnet-5-5",
        "Model family": "claude",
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
    if legacy:
        del form["Model family"]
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
                    fields = tracker.FIELDS
                    if number == 9:
                        del report["model_family"]
                        report["schema_version"] = 1
                        fields = tracker.V1_FIELDS
                    tracker.write_csv(submissions / f"{number}.csv", [report], fields)
                output = root / "combined.csv"
                tracker.write_csv(output, list(tracker.accepted_reports()))
                with output.open(newline="", encoding="utf-8") as handle:
                    rows = list(csv.DictReader(handle))
                self.assertEqual([row["issue_number"] for row in rows], ["9", "12"])
                self.assertEqual(rows[0]["input_tokens"], "95000")
                self.assertEqual(rows[0]["cache_write_tokens"], "0")
                self.assertEqual(rows[0]["reasoning_tokens"], "")
                self.assertEqual([row["model_family"] for row in rows], ["claude", "claude"])
                self.assertEqual([row["schema_version"] for row in rows], ["2", "2"])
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
            ({"Model family": "gpt"}, "conflicts with the model ID"),
            ({"Public data confirmation": f"- [ ] {tracker.CONFIRMATION}"}, "must be checked"),
        ]
        for changes, message in cases:
            with self.subTest(changes=changes), self.assertRaisesRegex(ValueError, message):
                tracker.stage_report(issue_for(**changes), 12)

    def test_requires_a_labeled_open_issue(self):
        for edit in ({"number": 11}, {"labels": []}, {"state": "closed"}, {"pull_request": {}}):
            with self.subTest(edit=edit), self.assertRaisesRegex(ValueError, "open issue"):
                tracker.stage_report(issue_for() | edit, 12)

    def test_legacy_form_and_runtime_independent_family(self):
        report = tracker.stage_report(issue_for(legacy=True, Runtime="codex"), 12)
        self.assertEqual(report["model_family"], "claude")
        self.assertEqual(report["runtime"], "codex")
        other = issue_for(legacy=True, **{"Model ID": "custom-alias"})
        self.assertEqual(tracker.stage_report(other, 12)["model_family"], "unknown")

    def test_sanitized_factory_run_snapshot(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "private.csv"
            private_fields = tracker.RUN_FIELDS + ["work_order", "notes", "lead_thread"]
            common = {
                "lead_model_family": "GPT", "lead_model": "gpt-6.2-astra", "lead_effort": "max",
                "member_count": "3", "estimated_factory_tokens": "200", "observed_tokens": "150",
                "work_order": "private order", "notes": "private notes", "lead_thread": "private ID",
            }
            tracker.write_csv(source, [
                common | {"measurement_status": "complete", "actual_tokens": "150"},
                common | {"measurement_status": "partial", "actual_tokens": "150"},
            ], private_fields)
            complete, partial = list(tracker.factory_run_rows(source))
            self.assertEqual(set(complete), set(tracker.RUN_FIELDS))
            self.assertEqual(complete["lead_model_family"], "gpt")
            self.assertEqual(complete["lead_model"], "gpt-6.2-astra")
            self.assertEqual(complete["lead_effort"], "max")
            self.assertEqual(complete["actual_tokens"], 150)
            self.assertIsNone(partial["actual_tokens"])
            self.assertEqual(partial["observed_tokens"], 150)

    def test_snapshot_export_rejects_an_inconsistent_run(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "private.csv"
            tracker.write_csv(source, [{
                "lead_model_family": "gpt", "lead_model": "gpt-6.2-astra", "lead_effort": "high",
                "measurement_status": "complete", "member_count": "3",
                "actual_tokens": "500", "observed_tokens": "100",
            }], tracker.RUN_FIELDS)
            with self.assertRaisesRegex(ValueError, "line 2.*matching actual and observed"):
                list(tracker.factory_run_rows(source))

    def test_finish_reports_a_stale_lock_and_replaces_a_leftover_temp_file(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, clear=True):
            root = Path(directory)
            start_args = SimpleNamespace(
                runtime="claude-code", model="claude-opus-5-5", family="claude", effort="high",
                members=3, reading="60000", estimate="265500",
            )
            with patch.object(log_factory_run, "LOCAL_RUNS", root), patch("sys.stdout", new_callable=io.StringIO):
                log_factory_run.start(start_args)
                record = next(root.glob("*.csv"))
                finish_args = SimpleNamespace(
                    record=record, measurement="partial", observed="350000", cached_input="", retries="0",
                )
                record.with_suffix(".lock").touch()
                with self.assertRaisesRegex(ValueError, "stale lock"):
                    log_factory_run.finish(finish_args)
                record.with_suffix(".lock").unlink()
                record.with_suffix(".tmp").write_text("partial write", encoding="utf-8")
                log_factory_run.finish(finish_args)
                self.assertEqual(log_factory_run.load_record(record)["observed_tokens"], "350000")
                self.assertFalse(record.with_suffix(".tmp").exists())
                self.assertFalse(record.with_suffix(".lock").exists())

    def test_local_run_shares_only_after_opt_in_and_accepts_one_report(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, clear=True):
            root = Path(directory)
            start_args = SimpleNamespace(
                runtime="codex", model="gpt-6.2-astra", family="gpt", effort="high",
                members=3, reading="60000", estimate="261000",
            )
            url = "https://github.com/kazooie64/tiny-factory/issues/15"
            with (
                patch.object(log_factory_run, "LOCAL_RUNS", root),
                patch.object(log_factory_run.shutil, "which", return_value="gh"),
                patch.object(log_factory_run.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, url)) as post,
                patch("sys.stdout", new_callable=io.StringIO),
            ):
                log_factory_run.start(start_args)
                record = next(root.glob("*.csv"))
                finish_args = SimpleNamespace(
                    record=record, measurement="partial", observed="350000", cached_input="260000", retries="1",
                )
                log_factory_run.finish(finish_args)
                post.assert_not_called()
                self.assertEqual(log_factory_run.load_record(record)["actual_tokens"], "")
                log_factory_run.start(start_args)
                shared = next(path for path in root.glob("*.csv") if path != record)
                with patch.dict(os.environ, {"TINY_FACTORY_SHARE_USAGE": "1"}):
                    log_factory_run.finish(SimpleNamespace(**(vars(finish_args) | {"record": shared})))
                log_factory_run.submit(shared)
                post.assert_called_once()
                body = post.call_args.kwargs["input"]
                self.assertNotIn(str(root), body)
                self.assertNotIn(shared.stem, body)
                issue = {
                    "number": 15, "state": "open", "title": tracker.FACTORY_ISSUE_TITLE, "body": body,
                    "user": {"login": "private-user"},
                }
                staged = tracker.stage_factory_issue(issue, 15)
                self.assertEqual(set(staged), set(tracker.FACTORY_REPORT_FIELDS))
                self.assertEqual(staged["observed_tokens"], 350000)
                self.assertIsNone(staged["actual_tokens"])
                with self.assertRaisesRegex(ValueError, "public data confirmation"):
                    tracker.stage_factory_issue(issue | {"body": body + " extra"}, 15)

                with (
                    patch.object(tracker, "SUBMISSIONS", root / "requests"),
                    patch.object(tracker, "FACTORY_REPORTS", root / "factories"),
                ):
                    tracker.write_csv(tracker.SUBMISSIONS / "12.csv", [tracker.stage_report(issue_for(), 12)])
                    tracker.write_csv(tracker.FACTORY_REPORTS / "15.csv", [staged], tracker.FACTORY_REPORT_FIELDS)
                    master = list(tracker.master_rows())
                self.assertEqual(len(master), 2 + len(list(tracker.factory_run_rows(tracker.FACTORY_SNAPSHOT))))
                self.assertEqual([row["source"] for row in master[-2:]], ["request-report", "factory-report"])
                self.assertEqual([row["measurement_scope"] for row in master[-2:]], ["reported-turn", "factory-run"])


if __name__ == "__main__":
    unittest.main()
