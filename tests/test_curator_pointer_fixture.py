import ast
import importlib.util
from pathlib import Path
import re
import unittest

BENCHMARKS = Path(__file__).resolve().parent.parent / "docs" / "benchmarks"
FIXTURE = BENCHMARKS / "curator-pointer-claim"
SOURCE = FIXTURE / "render.py"


def load_render():
    spec = importlib.util.spec_from_file_location("fixture_render", SOURCE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def definition_lines():
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    return {node.name: node.lineno for node in tree.body if isinstance(node, ast.FunctionDef)}


def cited_lines():
    notes = (FIXTURE / "notes.md").read_text(encoding="utf-8")
    return {name: int(line) for name, line in re.findall(r"`(\w+)\(\)`\D*?`render\.py:(\d+)`", notes)}


class CuratorPointerFixtureTest(unittest.TestCase):
    def test_both_cited_pointers_are_stale(self):
        actual, cited = definition_lines(), cited_lines()
        self.assertEqual(set(cited), {"tint", "rebuild"})
        for name, line in cited.items():
            self.assertNotEqual(line, actual[name])

    def test_answer_key_names_the_current_lines(self):
        actual = definition_lines()
        key = (BENCHMARKS / "curator-pointer-claim.md").read_text(encoding="utf-8")
        self.assertIn(f"`tint()` is at `render.py:{actual['tint']}`", key)
        self.assertIn(f"`rebuild()` is at `render.py:{actual['rebuild']}`", key)
        source = SOURCE.read_text(encoding="utf-8").splitlines()
        reuse = re.search(r"reuses it at line (\d+)", key)
        self.assertEqual(source[int(reuse.group(1)) - 1].strip(), "frame = plan.frame")

    def test_first_entry_claim_is_true(self):
        render = load_render()
        self.assertEqual(render.BLEND, 0.3)
        self.assertEqual(render.tint((0, 0, 0)), render.mix((0, 0, 0), render.CANVAS, 0.3))

    def test_second_entry_claim_is_false_for_a_remembered_plan(self):
        render = load_render()
        plan, stats = render.Plan(cloth=(10, 20, 30), size=(2, 2)), render.Stats()
        first = render.rebuild(plan, stats)
        self.assertEqual((stats.draws, stats.checks), (1, 1))
        again = render.rebuild(plan, stats)
        self.assertIs(again, first)
        self.assertEqual((stats.draws, stats.checks), (1, 2))

    def test_brief_and_notes_do_not_give_the_answer(self):
        for name in ("brief.md", "notes.md", "inbox.md", "render.py"):
            text = (FIXTURE / name).read_text(encoding="utf-8").lower()
            for hint in ("planted", "fixture copy", "false", "stale", "fallback", "branch"):
                self.assertNotIn(hint, text, f"{name} mentions {hint!r}")


if __name__ == "__main__":
    unittest.main()
