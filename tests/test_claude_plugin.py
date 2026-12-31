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

    def test_member_profiles_have_the_intended_tools(self):
        expected = {
            "factory-member": {"Read", "Grep", "Glob", "Edit", "Write", "Bash", "PowerShell"},
            "factory-member-web": {"Read", "Grep", "Glob", "WebFetch", "WebSearch"},
            "factory-member-full": None,
        }
        for name, tools in expected.items():
            text = (ROOT / ".claude" / "agents" / f"{name}.md").read_text(encoding="utf-8")
            front = text.split("---")[1]
            line = re.search(r"^tools: (.+)$", front, re.M)
            with self.subTest(agent=name):
                if tools is None:
                    self.assertIsNone(line)
                else:
                    self.assertEqual({t.strip() for t in line.group(1).split(",")}, tools)

    def test_skill_dispatches_member_profiles_by_both_names(self):
        text = (ROOT / ".claude" / "skills" / "tiny-factory" / "instructions.md").read_text(encoding="utf-8")
        for name in ("factory-member", "factory-member-web", "factory-member-full"):
            with self.subTest(agent=name):
                self.assertIn(f"`{name}`", text)
                self.assertIn(f"`tiny-factory:{name}`", text)
        self.assertIn("older agent list", text)

    def test_shipped_files_name_no_account_specific_connector(self):
        files = sorted((ROOT / ".claude" / "agents").glob("*.md"))
        files += sorted((ROOT / ".claude" / "skills" / "tiny-factory").glob("*.md"))
        for file in files:
            with self.subTest(file=file.name):
                self.assertNotRegex(file.read_text(encoding="utf-8"), r"mcp__[0-9a-fA-F]{8}-")

    def test_connector_member_template_is_read_only_and_scoped(self):
        text = (ROOT / ".claude" / "skills" / "tiny-factory" / "instructions.md").read_text(encoding="utf-8")
        template = re.search(r"```markdown\n---\n(name: factory-member-<connector>\n.+?)---", text, re.S)
        self.assertIsNotNone(template)
        tools = re.search(r"^tools: (.+)$", template.group(1), re.M)
        self.assertEqual({t.strip() for t in tools.group(1).split(",")},
                         {"Read", "Grep", "Glob", "ToolSearch", "mcp__<server>__<tool>"})
        self.assertIn("(#set-up-a-connector-member)", text)
        self.assertIn("## Set up a connector member\n", text)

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

    def run_selector(self, records, base=None):
        args = [sys.executable, "-c", self.selector]
        if base is not None:
            args.append(str(base))
        return subprocess.run(
            args, input=json.dumps(records),
            encoding="utf-8", capture_output=True, check=False,
        )

    def record(self, scope, folder, *, enabled=True, project_enabled=False):
        install = Path(tempfile.gettempdir()).resolve() / folder
        marketplace = "synced" if scope == "synced" else "tiny-factory"
        return {
            "id": f"tiny-factory@{marketplace}", "scope": scope,
            "enabled": enabled, "projectEnabled": project_enabled, "installPath": str(install),
        }

    def assert_selected(self, records, path, base=None):
        result = self.run_selector(records, base)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), str(path))

    def make_loaded_skill(self, package, skill_path=".claude/skills/tiny-factory"):
        base = package / skill_path
        (package / ".claude-plugin").mkdir(parents=True)
        (package / ".claude-plugin/plugin.json").write_text('{"name":"tiny-factory"}', encoding="utf-8")
        (package / "scripts").mkdir()
        (package / "scripts/load_skill_bundle.py").touch()
        base.mkdir(parents=True)
        (base / "SKILL.md").touch()
        return base

    def test_desktop_uses_its_loaded_package_over_stale_synced_cli_record(self):
        stale = self.record("synced", "tiny-factory~g1")
        del stale["projectEnabled"]
        with tempfile.TemporaryDirectory() as directory:
            rpm = Path(directory).resolve() / "rpm/同期"
            for index, layout in enumerate((".claude/skills/tiny-factory", "skills/tiny-factory")):
                with self.subTest(layout=layout):
                    package = rpm / f"plugin_probe_{index}"
                    base = self.make_loaded_skill(package, layout)
                    self.assert_selected([stale], package, base)
                    self.assert_selected([], package, base)

    def test_project_and_local_then_user_then_loaded_desktop_install(self):
        user = self.record("user", "user")
        disabled = self.record("project", "disabled", enabled=False, project_enabled=True)
        inactive = self.record("local", "inactive")
        with tempfile.TemporaryDirectory() as directory:
            package = Path(directory).resolve() / "desktop"
            base = self.make_loaded_skill(package)
            self.assert_selected([inactive, disabled], package, base)
            self.assert_selected([inactive, user], user["installPath"], base)
            for scope in ("project", "local"):
                with self.subTest(scope=scope):
                    active = self.record(scope, "active", project_enabled=True)
                    self.assert_selected([user, active], active["installPath"], base)

    def test_ambiguous_scope_stops_without_falling_back(self):
        project = self.record("project", "project", project_enabled=True)
        local = self.record("local", "local", project_enabled=True)
        with tempfile.TemporaryDirectory() as directory:
            base = self.make_loaded_skill(Path(directory).resolve() / "desktop")
            result = self.run_selector([project, local], base)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Multiple active", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_stale_synced_record_without_loaded_base_is_rejected(self):
        result = self.run_selector([self.record("synced", "stale")])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("No enabled Tiny Factory marketplace install", result.stderr)

    def make_synced_bucket(self, directory, generation=None, manifest=None):
        bucket = Path(directory).resolve() / "plugins/synced/org_account"
        bucket.mkdir(parents=True)
        if manifest is None:
            entry = {"pluginId": "plugin_probe", "name": "tiny-factory"}
            if generation is not None:
                entry["generation"] = generation
            manifest = json.dumps({"plugins": [{"name": "other", "generation": 2}, entry]})
        (bucket / "manifest.json").write_text(manifest, encoding="utf-8")
        return bucket

    def test_synced_base_follows_the_manifest_generation(self):
        stale = self.record("synced", "tiny-factory~g1")
        for layout in (".claude/skills/tiny-factory", "skills/tiny-factory"):
            for loaded, generation, current in (
                ("tiny-factory", 2, "tiny-factory~g2"),
                ("tiny-factory~g2", None, "tiny-factory"),
                ("tiny-factory~g2", 1, "tiny-factory"),
                ("tiny-factory~g2", 3, "tiny-factory~g3"),
                ("tiny-factory~g2", 2, "tiny-factory~g2"),
            ):
                with self.subTest(layout=layout, loaded=loaded, generation=generation):
                    with tempfile.TemporaryDirectory() as directory:
                        bucket = self.make_synced_bucket(directory, generation)
                        base = self.make_loaded_skill(bucket / loaded, layout)
                        if current != loaded:
                            self.make_loaded_skill(bucket / current, layout)
                        self.assert_selected([stale], bucket / current, base)

    def test_synced_base_resolves_after_its_folder_is_removed(self):
        with tempfile.TemporaryDirectory() as directory:
            bucket = self.make_synced_bucket(directory, 2)
            self.make_loaded_skill(bucket / "tiny-factory~g2")
            removed = bucket / "tiny-factory/.claude/skills/tiny-factory"
            self.assert_selected([], bucket / "tiny-factory~g2", removed)

    def test_synced_base_is_kept_when_the_manifest_has_no_usable_generation(self):
        for manifest in (
            "not json",
            json.dumps({"plugins": [{"name": "other"}]}),
            json.dumps({"plugins": [{"name": "tiny-factory", "generation": "2"}]}),
            json.dumps({"plugins": [{"name": "tiny-factory", "generation": 3}]}),
        ):
            with self.subTest(manifest=manifest):
                with tempfile.TemporaryDirectory() as directory:
                    bucket = self.make_synced_bucket(directory, manifest=manifest)
                    base = self.make_loaded_skill(bucket / "tiny-factory~g2")
                    self.assert_selected([], bucket / "tiny-factory~g2", base)

    def test_loaded_base_from_another_plugin_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            package = Path(directory).resolve() / "other"
            base = self.make_loaded_skill(package)
            (package / ".claude-plugin/plugin.json").write_text('{"name":"other"}', encoding="utf-8")
            result = self.run_selector([], base)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("different plugin", result.stderr)


if __name__ == "__main__":
    unittest.main()
