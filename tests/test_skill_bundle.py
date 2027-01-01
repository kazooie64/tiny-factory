"""Regression checks for resumed conversations using an installed revision."""

import errno
import io
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from scripts import load_skill_bundle as loader


ROOT = Path(__file__).resolve().parents[1]


class SkillBundleTests(unittest.TestCase):
    def test_personal_copy_warning_does_not_replace_installed_bundle(self):
        cases = [
            ("codex", ".codex", {}, "$tiny-factory:tiny-factory"),
            ("codex", ".agents", {}, "$tiny-factory:tiny-factory"),
            ("codex", "custom", {"CODEX_HOME": "custom"}, "$tiny-factory:tiny-factory"),
            ("claude", ".claude", {}, "/tiny-factory:tiny-factory"),
            ("claude", "custom", {"CLAUDE_CONFIG_DIR": "custom"}, "/tiny-factory:tiny-factory"),
        ]
        for runtime, folder, config, command in cases:
            with self.subTest(runtime=runtime, folder=folder), tempfile.TemporaryDirectory() as tmp:
                home = Path(tmp).resolve()
                package = home / "plugin"
                self.copy_install(package, runtime)
                personal = home / folder / "skills/tiny-factory/SKILL.md"
                personal.parent.mkdir(parents=True)
                personal.write_text("custom")
                env = {k: str(home / v) for k, v in config.items()}
                args = ["loader", "--runtime", runtime, "--package", str(package)]
                with (
                    patch.dict(loader.os.environ, env, clear=True),
                    patch.object(Path, "home", return_value=home),
                    patch("sys.argv", args),
                    patch("sys.stdout", new_callable=io.StringIO) as out,
                ):
                    self.assertEqual(loader.main(), 0)
                    result = json.loads(out.getvalue())
                    self.assertIn(command, result["onboarding_warning"])
                    self.assertNotIn(str(home), result["onboarding_warning"])
                    current = package / loader.SKILLS[runtime] / "instructions.md"
                    self.assertEqual(Path(result["instructions"]).read_bytes(), current.read_bytes())
                    self.assertEqual(personal.read_text(), "custom")
                    personal.rename(home / "archived.md")
                    self.assertIsNone(loader.personal_copy_warning(package, runtime))

    def test_checkout_is_not_its_own_duplicate(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(loader.os.environ, {}, clear=True):
            home = Path(tmp)
            with patch.object(Path, "home", return_value=home):
                for runtime, skill in loader.SKILLS.items():
                    (home / skill).mkdir(parents=True)
                    (home / skill / "SKILL.md").touch()
                    self.assertIsNone(loader.personal_copy_warning(home, runtime))

    def copy_install(self, destination, runtime):
        for path in map(Path, loader.SUPPORT):
            target = destination / path
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / path, target)
        skill = loader.SKILLS[runtime]
        shutil.copytree(ROOT / skill, destination / skill)
        if runtime == "codex":
            sample = Path("tests/fixtures/native-forecast")
            shutil.copytree(ROOT / sample, destination / sample)

    def test_old_snapshot_stays_coherent_and_next_turn_sees_update(self):
        for runtime in loader.SKILLS:
            with self.subTest(runtime=runtime), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                install, cache = root / "install", root / "snapshots"
                self.copy_install(install, runtime)
                first = loader.snapshot(install, runtime, cache)
                self.assertEqual(first, loader.snapshot(install, runtime, cache))
                members = install / "agents/member.md"
                members.write_text("New member brief.\n", encoding="utf-8")
                second = loader.snapshot(install, runtime, cache)
                self.assertNotEqual(first["revision"], second["revision"])
                self.assertIn("One bounded assignment", Path(first["member_brief"]).read_text(encoding="utf-8"))
                self.assertEqual(Path(second["member_brief"]).read_text(encoding="utf-8"), "New member brief.\n")
                self.assertTrue(Path(second["instructions"]).is_file())
                self.assertTrue(Path(second["curator_brief"]).is_file())
                self.assertTrue((Path(second["root"]) / "scripts/log_factory_run.py").is_file())

    def test_directory_swap_retries_without_mixing_revisions(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            install, replacement = root / "install", root / "replacement"
            self.copy_install(install, "codex")
            self.copy_install(replacement, "codex")
            touched = Path(loader.SUPPORT[0])
            (replacement / touched).write_bytes(b"New lead brief")
            (replacement / "agents/member.md").write_bytes(b"New member brief")
            read_bytes = Path.read_bytes
            replaced = False

            def swap_after_read(file):
                nonlocal replaced
                content = read_bytes(file)
                if not replaced and file == install / touched:
                    replaced = True
                    install.rename(root / "previous")
                    replacement.rename(install)
                return content

            with patch.object(Path, "read_bytes", swap_after_read):
                bundle = loader.read_bundle(install, "codex")
            self.assertTrue(replaced)
            self.assertEqual(bundle[touched], b"New lead brief")
            self.assertEqual(bundle[Path("agents/member.md")], b"New member brief")

    def test_incomplete_install_does_not_fall_back_to_old_rules(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(loader.time, "sleep"):
            root = Path(directory)
            install = root / "install"
            self.copy_install(install, "claude")
            (install / "agents/member.md").unlink()
            with self.assertRaisesRegex(ValueError, "complete installed Tiny Factory bundle"):
                loader.snapshot(install, "claude", root / "cache")
            self.assertFalse((root / "cache").exists())

    def test_in_place_rewrite_retries_without_mixing_revisions(self):
        with tempfile.TemporaryDirectory() as directory:
            install = Path(directory) / "desktop"
            self.copy_install(install, "claude")
            lead, member = Path("agents/lead.md"), Path("agents/member.md")
            read_bytes = Path.read_bytes
            rewritten = False

            def rewrite_after_read(file):
                nonlocal rewritten
                content = read_bytes(file)
                if not rewritten and file == install / lead:
                    rewritten = True
                    (install / lead).write_bytes(b"New lead brief")
                    (install / member).write_bytes(b"New member brief")
                return content

            with patch.object(Path, "read_bytes", rewrite_after_read):
                bundle = loader.read_bundle(install, "claude")
            self.assertTrue(rewritten)
            self.assertEqual(bundle[lead], b"New lead brief")
            self.assertEqual(bundle[member], b"New member brief")

    def test_cli_uses_private_temp_when_home_cache_is_read_only(self):
        for error in (errno.EACCES, errno.EROFS):
            with self.subTest(error=error), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                install, home = root / "install", root / "home"
                self.copy_install(install, "codex")
                home_cache = home / ".tiny-factory" / "skill-bundles" / "codex"
                real_mkdir = Path.mkdir

                def mkdir(path, *args, **kwargs):
                    if path == home_cache:
                        raise OSError(error, "Home cache is read-only")
                    return real_mkdir(path, *args, **kwargs)

                args = ["load_skill_bundle", "--runtime", "codex", "--package", str(install)]
                with (
                    patch("sys.argv", args),
                    patch("sys.stdout", new_callable=io.StringIO) as output,
                    patch.object(Path, "home", return_value=home),
                    patch.object(Path, "mkdir", mkdir),
                    patch.object(loader.tempfile, "tempdir", directory),
                ):
                    self.assertEqual(loader.main(), 0)
                    bundle = json.loads(output.getvalue())
                    self.assertTrue(Path(bundle["instructions"]).is_file())
                    self.assertTrue(Path(bundle["root"]).relative_to(root).parts[0].startswith("tiny-factory-bundle-"))
