---
area: docs
verified_at: 956609f
sources: [CLAUDE.md, AGENTS.md, tests/test_claude_plugin.py]
origin: https://github.com/kazooie64/tiny-factory/issues/17
---

# Keep `@AGENTS.md` as the first line of CLAUDE.md

**Why.** Claude Code reads AGENTS.md on its own only when no CLAUDE.md exists. With both files, it reads only CLAUDE.md unless CLAUDE.md imports `@AGENTS.md`. A plain Markdown link loads nothing, which is how this repository's shared rules went unread in Claude Code sessions. [Claude Code memory docs](https://code.claude.com/docs/en/memory.md#agents-md)

**Evidence.** `CLAUDE.md:1` is `@AGENTS.md`. `tests/test_claude_plugin.py` (`test_claude_md_imports_agents_md`) fails if it moves.

**Apply when.** A brief touches CLAUDE.md, AGENTS.md or another root instruction file.
