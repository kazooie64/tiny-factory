"""Check that the repository installs as a Claude Code plugin from its own marketplace."""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parent.parent
MANIFESTS = ROOT / ".claude-plugin"
LINK = re.compile(r"\]\((\.{1,2}/[^)#\s]+)")


def load(name):
    return json.loads((MANIFESTS / name).read_text(encoding="utf-8"))


class ClaudePluginTests(unittest.TestCase):
    def test_marketplace_lists_the_repository_root_as_the_plugin(self):
        market = load("marketplace.json")
        self.assertEqual(market["name"], "tiny-factory")
        self.assertTrue(market["owner"]["name"])
        self.assertEqual([(p["name"], p["source"]) for p in market["plugins"]], [("tiny-factory", "./")])

    def test_no_pinned_version_so_each_merge_is_an_update(self):
        self.assertNotIn("version", load("plugin.json"))
        self.assertNotIn("version", load("marketplace.json")["plugins"][0])

    def test_plugin_uses_the_project_skill_without_a_copy(self):
        plugin = load("plugin.json")
        self.assertEqual(plugin["name"], "tiny-factory")
        skills = ROOT / plugin["skills"]
        self.assertEqual(skills, ROOT / ".claude" / "skills")
        self.assertTrue((skills / "tiny-factory" / "SKILL.md").is_file())
        self.assertFalse((ROOT / "skills").exists())

    def test_every_project_agent_is_listed(self):
        listed = sorted(load("plugin.json")["agents"])
        on_disk = sorted(f"./.claude/agents/{p.name}" for p in (ROOT / ".claude" / "agents").glob("*.md"))
        self.assertEqual(listed, on_disk)
        for path in listed:
            text = (ROOT / path).read_text(encoding="utf-8")
            self.assertRegex(text, r"\A---\nname: [\w-]+\n")

    def test_relative_links_resolve_inside_the_installed_copy(self):
        files = [ROOT / ".claude" / "skills" / "tiny-factory" / "SKILL.md"]
        files += sorted((ROOT / ".claude" / "agents").glob("*.md"))
        for file in files:
            for target in LINK.findall(file.read_text(encoding="utf-8")):
                resolved = (file.parent / target).resolve()
                with self.subTest(file=file.name, link=target):
                    self.assertTrue(resolved.is_relative_to(ROOT))
                    self.assertTrue(resolved.exists())


if __name__ == "__main__":
    unittest.main()
