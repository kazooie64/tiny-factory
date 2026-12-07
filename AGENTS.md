# Tiny Factory repository instructions

- Keep the simulator self-contained. Open `site/index.html` directly in a browser to check the exported ChatGPT Sites version.
- Keep the hosted snapshot separate from generated custom factories. Document the origin of price changes and distinguish estimates from actual charges.
- Use the Tiny Factory skill when asked to run a factory: [Codex](.agents/skills/tiny-factory/SKILL.md) (`$tiny-factory`) or [Claude Code](.claude/skills/tiny-factory/SKILL.md) (`/tiny-factory`). Confirm the work order and seats, and show the advisory usage estimate before dispatch. Use the [role briefs](agents/README.md) when adapting the method to another runtime.
- The skill lives only in `.agents/skills/tiny-factory/` (Codex) and `.claude/skills/tiny-factory/` (Claude Code). Plugin users get updates automatically, so a merge to `main` is the update. Don't copy, summarize, rebuild or re-upload the skill elsewhere. If a user's copy is out of date, point them to the install steps in the README.
- Before briefing members on work in this repository, read the relevant entries in [knowledge/](knowledge/README.md). Add entries only through a reviewed pull request with evidence, and never copy private handoffs into them.
- Check documentation links, browser controls, review and revision paths, and cost calculations before submitting changes. Run the tests from the repository root with `python -m unittest discover -s tests`. Use synthetic work orders and sample data in public examples.
