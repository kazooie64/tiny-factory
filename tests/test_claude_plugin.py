"""Check that the repository installs as a Claude Code plugin from its own marketplace."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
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
        skill = ROOT / ".claude" / "skills" / "tiny-factory"
        files = [skill / "SKILL.md", skill / "instructions.md"]
        files += sorted((ROOT / ".claude" / "agents").glob("*.md"))
        for file in files:
            for target in LINK.findall(file.read_text(encoding="utf-8")):
                resolved = (file.parent / target).resolve()
                with self.subTest(file=file.name, link=target):
                    self.assertTrue(resolved.is_relative_to(ROOT))
                    self.assertTrue(resolved.exists())

    def test_skill_front_matter_is_user_invoked(self):
        text = (ROOT / ".claude" / "skills" / "tiny-factory" / "SKILL.md").read_text(encoding="utf-8")
        front = text.split("---")[1]
        self.assertIn("name: tiny-factory\n", front)
        self.assertIn("disable-model-invocation: true\n", front)
        self.assertRegex(front, r"\ndescription: \S")

    def test_curator_agent_stays_read_only(self):
        text = (ROOT / ".claude" / "agents" / "factory-curator.md").read_text(encoding="utf-8")
        tools = re.search(r"^tools: (.+)$", text, re.M)
        self.assertIsNotNone(tools)
        self.assertEqual({t.strip() for t in tools.group(1).split(",")}, {"Read", "Grep", "Glob"})

    def test_readme_install_commands_match_the_manifests(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        market, plugin = load("marketplace.json")["name"], load("plugin.json")["name"]
        self.assertIn("claude plugin marketplace add kazooie64/tiny-factory", readme)
        self.assertIn(f"claude plugin install {plugin}@{market}", readme)
        self.assertIn(f"/{plugin}:tiny-factory", readme)

    def test_claude_md_imports_agents_md(self):
        first = (ROOT / "CLAUDE.md").read_text(encoding="utf-8").splitlines()[0]
        self.assertEqual(first, "@AGENTS.md")

    def test_instruction_and_knowledge_links_resolve(self):
        files = [ROOT / name for name in ("AGENTS.md", "CLAUDE.md", "README.md", "CONTRIBUTING.md")]
        files += sorted((ROOT / "knowledge").rglob("*.md"))
        link = re.compile(r"\]\(([^)#\s:]+)[)#]")
        for file in files:
            for target in link.findall(file.read_text(encoding="utf-8")):
                with self.subTest(file=file.name, link=target):
                    self.assertTrue((file.parent / target).exists())

    def test_knowledge_entries_cite_existing_sources(self):
        for entry in sorted((ROOT / "knowledge").rglob("*.md")):
            if entry.parent == ROOT / "knowledge":
                continue
            front = entry.read_text(encoding="utf-8").split("---")[1]
            with self.subTest(entry=entry.name):
                for key in ("area:", "verified_at:", "sources:", "origin:"):
                    self.assertIn(key, front)
                sources = re.search(r"^sources: \[(.*)\]$", front, re.M).group(1)
                for source in filter(None, (s.strip() for s in sources.split(","))):
                    self.assertTrue((ROOT / source).exists(), source)


class ClaudeInstallSelectorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        skill = ROOT / ".claude/skills/tiny-factory/SKILL.md"
        cls.selector = re.search(r"```python\n(.*?)\n```", skill.read_text(encoding="utf-8"), re.S).group(1)

    def run_selector(self, records):
        return subprocess.run(
            [sys.executable, "-c", self.selector], input=json.dumps(records),
            encoding="utf-8", capture_output=True, check=False,
        )

    def record(self, scope, folder, *, enabled=True, project_enabled=False):
        install = Path(tempfile.gettempdir()).resolve() / folder
        marketplace = "synced" if scope == "synced" else "tiny-factory"
        return {
            "id": f"tiny-factory@{marketplace}", "scope": scope,
            "enabled": enabled, "projectEnabled": project_enabled, "installPath": str(install),
        }

    def assert_selected(self, records, chosen):
        result = self.run_selector(records)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), chosen["installPath"])

    def test_synced_install_resolves_each_desktop_generation(self):
        for generation in ("tiny-factory~g1", "tiny-factory~g2", "同期/tiny-factory~g3"):
            with self.subTest(generation=generation):
                synced = self.record("synced", generation)
                del synced["projectEnabled"]
                self.assert_selected([synced], synced)

    def test_project_and_local_then_user_then_synced(self):
        synced = self.record("synced", "desktop")
        user = self.record("user", "user")
        disabled = self.record("project", "disabled", enabled=False, project_enabled=True)
        inactive = self.record("local", "inactive")
        self.assert_selected([synced, inactive, disabled], synced)
        self.assert_selected([synced, inactive, user], user)
        for scope in ("project", "local"):
            with self.subTest(scope=scope):
                active = self.record(scope, "active", project_enabled=True)
                self.assert_selected([synced, user, active], active)

    def test_ambiguous_scope_stops_without_falling_back(self):
        synced = self.record("synced", "desktop")
        project = self.record("project", "project", project_enabled=True)
        local = self.record("local", "local", project_enabled=True)
        result = self.run_selector([synced, project, local])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Multiple active", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_disabled_or_unrelated_desktop_plugin_does_not_match(self):
        disabled = self.record("synced", "disabled", enabled=False)
        unrelated = self.record("synced", "unrelated")
        unrelated["id"] = "another-plugin@synced"
        result = self.run_selector([disabled, unrelated])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("No enabled Tiny Factory install", result.stderr)


if __name__ == "__main__":
    unittest.main()
