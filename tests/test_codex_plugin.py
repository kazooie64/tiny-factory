import json
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]


class CodexPluginTests(unittest.TestCase):
    def test_marketplace_installs_the_existing_skill_and_helpers(self):
        marketplace = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text())
        self.assertEqual(marketplace["name"], "tiny-factory")
        entry, = marketplace["plugins"]
        self.assertEqual(entry["source"]["source"], "local")
        package = (ROOT / entry["source"]["path"]).resolve()
        self.assertEqual(package, ROOT)
        manifest = json.loads((package / ".codex-plugin/plugin.json").read_text())
        self.assertEqual(manifest["name"], entry["name"])
        self.assertEqual(manifest["name"], "tiny-factory")
        skills = (package / manifest["skills"]).resolve()
        self.assertEqual(skills, ROOT / ".agents/skills")
        skill = skills / "tiny-factory"
        for helper in ("scripts/estimate.py", "scripts/runtime_forecast.py"):
            self.assertTrue((skill / helper).is_file(), helper)
        self.assertTrue((package / "scripts/log_factory_run.py").is_file())

    def test_skill_guides_resolve_inside_the_package(self):
        skill = ROOT / ".agents/skills/tiny-factory"
        guides = [skill / "SKILL.md", skill / "instructions.md", *sorted((skill / "references").glob("*.md"))]
        for guide in guides:
            for target in re.findall(r"\[[^\]]*\]\(([^)]+)\)", guide.read_text(encoding="utf-8")):
                path = target.split("#", 1)[0]
                if not path or "://" in path:
                    continue
                with self.subTest(guide=guide.name, target=target):
                    resolved = (guide.parent / path).resolve()
                    self.assertTrue(resolved.is_relative_to(ROOT))
                    self.assertTrue(resolved.is_file())
