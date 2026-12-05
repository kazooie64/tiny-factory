---
area: skills
verified_at: 956609f
sources: [.github/workflows/tests.yml, AGENTS.md, tests/test_claude_plugin.py]
origin: https://github.com/kazooie64/tiny-factory/issues/17
---

# Run the unit tests on every pull request and every push to main

**Why.** Each merge to `main` is a plugin update, so an untested merge reaches every plugin user. Until this run, no workflow ran the tests.

**Evidence.** `.github/workflows/tests.yml` runs `python -m unittest discover -s tests` on Ubuntu and Windows, the command in `AGENTS.md`. `tests/test_claude_plugin.py` (`test_no_pinned_version_so_each_merge_is_an_update`) keeps each merge an update.

**Apply when.** A brief changes code, tests, workflows, manifests or skill files.
