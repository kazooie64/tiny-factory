# Tiny Factory repository instructions

- Keep the simulator self-contained. Open `site/index.html` directly in a browser to check the exported ChatGPT Sites version.
- Keep the hosted snapshot separate from generated custom factories. Document the origin of price changes and distinguish estimates from actual charges.
- Use the [Tiny Factory skill](.agents/skills/tiny-factory/SKILL.md) when asked to run a factory. Confirm the work order and seats, and show the advisory usage estimate before dispatch. Use the [role briefs](agents/README.md) when adapting the method to another runtime.
- The skill lives only in `.agents/skills/tiny-factory/` (Codex) and `.claude/skills/tiny-factory/` (Claude Code). Users get updates through the plugin, so a merge to `main` is the update. Don't copy, summarize, rebuild or re-upload the skill elsewhere. If a user's copy is out of date, point them to the plugin install in the README.
- Check documentation links, browser controls, review and revision paths, and cost calculations before submitting changes. Use synthetic work orders and sample data in public examples.
