"""Check the packet boundary, evaluator pointers and synthetic print-desk behavior."""
import ast
import importlib.util
from pathlib import Path
import re
import tempfile
import unittest

FIXTURE = Path(__file__).resolve().parents[1] / "docs/benchmarks/curator-verdict"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


desk = load("print_desk", FIXTURE / "source/desk.py")
builder = load("packet_builder", FIXTURE / "prepare.py")


class VerdictPilotTests(unittest.TestCase):
    def test_blind_packets_differ_only_by_response_format(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "a", Path(tmp) / "b"
            for arm, dest in (("a", a), ("b", b)):
                builder.prepare(arm, dest)
                self.assertEqual({p.name for p in dest.iterdir()}, {"desk.py", "notes.md", "brief.md"})
                shared = (FIXTURE / "brief.md").read_text(encoding="utf-8").rstrip()
                form = (FIXTURE / f"format-{arm}.md").read_text(encoding="utf-8")
                self.assertEqual((dest / "brief.md").read_text(encoding="utf-8"), shared + "\n\n" + form)
            for name in ("desk.py", "notes.md"):
                self.assertEqual((a / name).read_bytes(), (b / name).read_bytes())
            with self.assertRaises(FileExistsError):
                builder.prepare("a", a)

    def test_repeat_swaps_only_two_notes_in_both_arms(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = (FIXTURE / "source/notes.md").read_text(encoding="utf-8").splitlines()
            expected = [line for line in source if line.startswith("- **")]
            expected[1], expected[7] = expected[7], expected[1]
            for arm in ("a", "b"):
                dest = Path(tmp) / arm
                builder.prepare(arm, dest, repeat=True)
                lines = (dest / "notes.md").read_text(encoding="utf-8").splitlines()
                self.assertEqual([line for line in lines if line.startswith("- **")], expected)

    def test_answer_key_tracks_all_notes_and_actual_function_lines(self):
        text = (FIXTURE / "source/desk.py").read_text(encoding="utf-8")
        funcs = {node.name: node for node in ast.parse(text).body if isinstance(node, ast.FunctionDef)}
        notes = (FIXTURE / "source/notes.md").read_text(encoding="utf-8")
        rows = re.findall(r"\*\*(N\d+)\*\* — `(\w+)\(\)` \(`desk.py:(\d+)`\)", notes)
        key = (FIXTURE / "answer-key.md").read_text(encoding="utf-8")
        key_rows = {row.split("|")[1].strip(): row.split("|")[2:-1]
                    for row in key.splitlines() if re.match(r"\| N\d{2} \|", row)}
        self.assertEqual([row[0] for row in rows], [f"N{i:02}" for i in range(1, 16)])
        self.assertEqual(set(key_rows), {row[0] for row in rows})
        moved, wrong = [], []
        for note, name, pointer in rows:
            node = funcs[name]
            pair, *claims = key_rows[note]
            self.assertEqual(pair.strip(), f"{pointer} → {node.lineno}")
            if int(pointer) != node.lineno:
                moved.append(note)
            self.assertEqual(len(claims), 3)
            for number, cell in enumerate(claims, 1):
                truth, line = cell.strip().split(" · ")
                self.assertIn(truth, {"T", "F"})
                self.assertTrue(node.lineno < int(line) <= node.end_lineno)
                if truth == "F":
                    wrong.append((note, number))
        self.assertEqual(moved, ["N03", "N08", "N14"])
        self.assertEqual(wrong, [("N08", 2), ("N12", 2)])

    def test_target_and_control(self):
        request = {"size": 2, "pixels": "new"}
        saved = {"size": 2, "sheet": "prior"}
        self.assertEqual(desk.render_sheet(request, saved), ("prior", {"draws": 0, "checks": 1}))
        self.assertEqual(desk.render_sheet(request, None), ("new", {"draws": 1, "checks": 1}))
        self.assertEqual([desk.rush_fee(50, True), desk.rush_fee(50, False), desk.rush_fee(49, False)], [0, 9, 4])

    def test_supporting_notes(self):
        cases = [
            (desk.batch_label, ("2026-01-02", 8), "20260102/008"),
            (desk.paper_stock, ("poster", True), "draft"),
            (desk.paper_stock, ("poster", False), "heavy"),
            (desk.paper_stock, ("card", False), "standard"),
            (desk.preview_size, (4, 8, 0), (4, 8)),
            (desk.preview_size, (1, 4, 0.5), (1, 2)),
            (desk.preview_size, (4, 1, 0.5), (2, 1)),
            (desk.pack_count, (-1, 10), 0),
            (desk.pack_count, (11, 10), 2),
            (desk.queue_lane, (True, True), "rush"),
            (desk.queue_lane, (False, True), "color"),
            (desk.queue_lane, (False, False), "mono"),
            (desk.margin, (299, False), 8),
            (desk.margin, (300, False), 12),
            (desk.margin, (300, True), 15),
            (desk.label_text, (" Abc ", 5), "Abc"),
            (desk.label_text, ("X", 0), ""),
            (desk.label_text, (" Abc ", 2), "Ab"),
            (desk.dry_seconds, (True, 1), 20),
            (desk.dry_seconds, (False, 1), 12),
            (desk.dry_seconds, (False, 3), 20),
            (desk.archive_slot, (2026, 18), "26-2"),
            (desk.ink_alert, (5, True), "unknown"),
            (desk.ink_alert, (9, False), "replace"),
            (desk.ink_alert, (10, False), "ready"),
            (desk.sleeve, (430, True), "rigid"),
            (desk.sleeve, (421, False), "tube"),
            (desk.sleeve, (420, False), "flat"),
            (desk.hold_hours, (True, False), 48),
            (desk.hold_hours, (False, False), 24),
            (desk.hold_hours, (False, True), 36),
        ]
        for func, args, expected in cases:
            with self.subTest(function=func.__name__, args=args):
                self.assertEqual(func(*args), expected)
        with self.assertRaises(ValueError):
            desk.pack_count(1, 0)
        items = ["x", "y"]
        self.assertEqual(desk.receipt_lines(items, True), ["x", "y", "count=2"])
        self.assertEqual(items, ["x", "y"])
