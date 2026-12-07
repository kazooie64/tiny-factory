---
area: skills
verified_at: 956609f
sources: [.claude-plugin/plugin.json, tests/test_claude_plugin.py, agents/lead.md, agents/member.md]
origin: https://github.com/kazooie64/tiny-factory/issues/17
---

# List every Claude agent file in plugin.json `agents`

**Why.** Setting `agents` in plugin.json replaces the default `agents/` scan, so the tool-neutral briefs in the root `agents/` folder never register as plugin agents. The validator still warns that they have no front matter; that warning is harmless. [Plugin reference](https://code.claude.com/docs/en/plugins-reference.md)

**Evidence.** `.claude-plugin/plugin.json` lists the three `.claude/agents/` files. `tests/test_claude_plugin.py` (`test_every_project_agent_is_listed`) requires the list to match the files on disk.

**Apply when.** A brief adds, renames or moves an agent file, or edits a brief under `agents/`.
