# Tiny Factory in Claude Code

Follow the repository guidance in [AGENTS.md](AGENTS.md). Start a real work order with `/tiny-factory <your work order>`. Claude Code loads the [project skill](.claude/skills/tiny-factory/SKILL.md) from the checkout. The [lead and member briefs](agents/README.md) describe the roles, and the `.claude/agents/` folder includes reusable project agents.

Check which subagents and models your session can use. Present the work order, actual seat options, and advisory estimate before asking for dispatch approval. Use [Claude API pricing](https://platform.claude.com/docs/en/about-claude/pricing) for Claude seats. The Codex worksheet calculator covers GPT price labels.
