![Tiny Factory workshop illustration: a work order goes to three specialists, then through human review at an approval gate.](docs/tiny-factory-workshop.svg)

# Tiny Factory

One work order goes to a lead, who briefs the specialists and brings their reviewed draft back for your approval.

[**Open the live simulator →**](https://tiny-software-factory.promptsolutions.chatgpt.site)

[Download the HTML guide](https://raw.githubusercontent.com/Kazooie64/tiny-factory/main/docs/README.html) · [Contribute](CONTRIBUTING.md)

## Try the simulator

Pick **3–5 workers**, set each seat's model and effort, and compare **tokens** and **estimated API cost**. Click **Send work order** to step through a CSV export assignment, a revision, and human approval. The demo makes zero model calls. [Offline simulator source](site/index.html)

## Run a real work order

Clone the repo and start your client in that checkout. Both clients discover their bundled project skill without a separate install.

| Client | Example input | Bundled skill |
| --- | --- | --- |
| **Codex** | `$tiny-factory Estimate a CSV export work order` | [`.agents/skills/tiny-factory`](.agents/skills/tiny-factory/SKILL.md) |
| **Claude Code** | `/tiny-factory Estimate a CSV export work order` | [`.claude/skills/tiny-factory`](.claude/skills/tiny-factory/SKILL.md) |

Select **Tiny Factory** in the Codex skill picker or use the input above in the CLI or IDE extension. In Claude Code, start with the slash command. Give the lead the project paths it needs and review its team and advisory usage estimate before dispatch.

<details>
<summary>Use the skill in other projects</summary>

Copy the whole skill folder into the matching `.agents/skills/` or `.claude/skills/` directory in your other checkout. For user-wide access, use `~/.agents/skills/` for Codex or `~/.claude/skills/` for Claude Code. [Codex skill discovery](https://developers.openai.com/codex/skills#where-to-save-skills) · [Claude Code skill locations](https://code.claude.com/docs/en/skills#choose-where-skills-load)

</details>

[Claude setup notes](CLAUDE.md) · [Tool-neutral agent briefs](agents/README.md)

## Help improve the token estimates

The skills record real runs locally and can automatically queue measured usage for review if you opt in. Approved reports update the [master token CSV](tracker/master-token-usage.csv). For an individual request, [submit your measured token counts](https://github.com/Kazooie64/tiny-factory/issues/new?template=token-usage.yml). [Tracker setup](tracker/README.md#record-a-run-from-the-skill)

## Build your own factory

Generate a standalone interactive factory with **3–30 seats** and your own roster. Run from the repo root, then open the generated HTML.

```sh
python scripts/build_factory.py examples/large-factory.json build/large-factory.html
```

[Custom factory guide](docs/custom-factory.md) · [Pricing assumptions](docs/pricing.md) · [OpenAI API pricing](https://developers.openai.com/api/docs/pricing) · [Claude API pricing](https://platform.claude.com/docs/en/about-claude/pricing)

Factories of any size, new orchestration methods, examples, and small fixes are welcome. [Contribution guide](CONTRIBUTING.md) · [MIT License](LICENSE)
