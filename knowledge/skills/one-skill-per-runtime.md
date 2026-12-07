---
area: skills
verified_at: 956609f
sources: [AGENTS.md, README.md, tests/test_claude_plugin.py]
origin: https://github.com/kazooie64/tiny-factory/issues/17
---

# Keep one Tiny Factory skill per runtime, and don't copy, rebuild or re-upload it

**Why.** The project owner asked for this after a session rebuilt the skill as a summary instead of updating it. Plugin users get updates from `main`, and a copy doesn't update itself.

**Evidence.** `AGENTS.md` states the rule. `README.md` asks users to remove older copies. `tests/test_claude_plugin.py` (`test_plugin_uses_the_project_skill_without_a_copy`) fails if a root `skills/` copy appears.

**Apply when.** A brief proposes copying, summarizing or uploading a skill, or a user's copy is out of date.
