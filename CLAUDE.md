@AGENTS.md

# Claude Code

- Start a work order with `/tiny-factory <work order>`. In this checkout it loads the [project skill](.claude/skills/tiny-factory/SKILL.md) from your working tree. If you also installed the plugin, `/tiny-factory:tiny-factory` runs the installed copy instead, so use `/tiny-factory` to test edits.
- The `.claude/agents/` folder holds the `factory-lead` and `factory-curator` agents and three member profiles. The skill picks a profile for each assignment. `factory-member` is the lean default, with file and shell tools only. `factory-member-web` reads files and the web but can't edit or run commands. `factory-member-full` has every tool, for assignments that need a connector, browser or app tool. A plugin install prefixes each name with `tiny-factory:`. The [tool-neutral role briefs](agents/README.md) describe the same roles.
- Price Claude seats with the [Claude API pricing](https://platform.claude.com/docs/en/about-claude/pricing). The Codex worksheet calculator covers GPT price labels only.
