"""Exercise the native forecast through the skill's public CLI with synthetic logs."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".agents/skills/tiny-factory/scripts/estimate.py"
SAMPLE = ROOT / "tests/fixtures/native-forecast"


def estimate(*args, lead="6.2-astra:high"):
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--lead", lead,
         "--members", *(["6.1-terra:medium"] * 3), *args],
        capture_output=True, text=True, check=False,
    )


def history(sample=SAMPLE):
    return ["--runtime-history", str(sample / "history.csv"), "--sessions-dir", str(sample / "sessions")]


class NativeForecastTests(unittest.TestCase):
    def test_astra_6_3_uses_short_and_long_context_rates(self):
        for reading, expected_cost in ((60, 2.64), (90, 6.78)):
            with self.subTest(reading=reading):
                result = estimate("--reading", str(reading), lead="6.3-astra:high")
                self.assertEqual(result.returncode, 0, result.stderr)
                data = json.loads(result.stdout)
                self.assertEqual(data["solo"]["usd"], expected_cost)
                self.assertEqual(data["factory_lead"]["usd"], 0.732)

    def test_worksheet_and_multi_request_forecast(self):
        basic = estimate()
        self.assertEqual(basic.returncode, 0, basic.stderr)
        result = estimate(*history())
        self.assertEqual(result.returncode, 0, result.stderr)
        with_history = json.loads(result.stdout)
        runtime = with_history.pop("runtime_forecast")
        with_history.pop("worksheet_basis")
        self.assertEqual(with_history, json.loads(basic.stdout))
        self.assertEqual(runtime["history_orders"], 1)
        self.assertEqual([runtime[k] for k in ("low_tokens", "central_tokens", "high_tokens")], [660] * 3)
        scenario, = runtime["scenarios"]
        self.assertEqual(scenario["included_cached_input_tokens"], 200)
        self.assertEqual([r["steps"] for r in scenario["roles"]], [2, 1, 1, 1])
        self.assertIsNone(runtime["usd"])

    def test_override_resumed_seats(self):
        result = estimate(*history(), "--steps", "1", "0", "0", "1",
                          "--mean-input-tokens", "200", "auto", "auto", "auto")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["runtime_forecast"]["central_tokens"], 325)

    def test_private_index_required(self):
        result = estimate("--runtime-history", str(ROOT / "tracker/factory-runs.csv"))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("lead_thread", result.stderr)

    def test_child_with_no_parent_metadata_is_excluded(self):
        with tempfile.TemporaryDirectory() as tmp:
            sample = Path(tmp) / "sample"
            shutil.copytree(SAMPLE, sample)
            child, = (sample / "sessions").rglob("*000000000002.jsonl")
            lines = child.read_text(encoding="utf-8").splitlines(keepends=True)
            child.write_text("".join(lines[1:]), encoding="utf-8")
            result = estimate(*history(sample))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("no completed, measured orders", result.stderr)

    def test_child_with_null_thread_spawn_is_excluded(self):
        with tempfile.TemporaryDirectory() as tmp:
            sample = Path(tmp) / "sample"
            shutil.copytree(SAMPLE, sample)
            child, = (sample / "sessions").rglob("*000000000002.jsonl")
            meta, *rest = child.read_text(encoding="utf-8").splitlines(keepends=True)
            event = json.loads(meta)
            event["payload"]["source"]["subagent"]["thread_spawn"] = None
            child.write_text(json.dumps(event) + "\n" + "".join(rest), encoding="utf-8")
            result = estimate(*history(sample))
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("Traceback", result.stderr)
        self.assertIn("no completed, measured orders", result.stderr)
