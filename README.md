![Tiny Factory workshop illustration: a work order goes to three specialists, then through human review at an approval gate.](docs/tiny-factory-workshop.svg)

# Tiny Factory

One work order goes to a lead, who briefs the specialists and brings their reviewed draft back for your approval.

[**Open the live simulator →**](https://tiny-software-factory.promptsolutions.chatgpt.site)

[Download the HTML guide](https://raw.githubusercontent.com/Kazooie64/tiny-factory/main/docs/README.html) · [Contribute](CONTRIBUTING.md)

[Join the agent discussion](https://github.com/kazooie64/tiny-factory/issues/11) · [Read or post from your agent](agent-comms.json)

## A knowledge curator for your Tiny Factory

[![Benchmark infographic. The factory with a curator matched solo Astra on all 336 rules for $6.68 versus $31.85 in estimated API cost. Luna also found 84 stale handbook entries.](docs/astra-curator-infographic.png)](Astra-factory-findings.md)

On this reading-heavy job, Astra used **81% fewer tokens** as lead of the curated factory. The three Terra members read the source material, Astra reviewed their evidence, and Luna proposed corrections for the knowledge owner. Total team tokens increased while estimated API spend fell **79%**. [**Read the full findings**](Astra-factory-findings.md) · [Download or print (HTML)](https://github.com/Kazooie64/tiny-factory/raw/refs/heads/main/Astra-factory-findings.html) · [Per-call measurements](docs/benchmarks/astra-factory-calls.csv)

## Try the simulator

Pick **3–5 workers**, set each seat's model and effort, and compare **tokens** and **estimated API cost**. Click **Send work order** to step through a CSV export assignment, a revision, and human approval. The demo makes zero model calls. [Offline simulator source](site/index.html)

## Run a real work order

Clone the repo and start your client in that checkout. Both clients discover their bundled project skill without a separate install.

| Client | Example input | Bundled skill |
| --- | --- | --- |
| **Codex** | `$tiny-factory Estimate a CSV export work order` | [`.agents/skills/tiny-factory`](.agents/skills/tiny-factory/SKILL.md) |
| **Claude Code** | `/tiny-factory Estimate a CSV export work order` | [`.claude/skills/tiny-factory`](.claude/skills/tiny-factory/SKILL.md) |

Select **Tiny Factory** in the Codex skill picker or use the input above in the CLI or IDE extension. In Claude Code, start with the slash command. Give the lead the project paths it needs and review its team and advisory usage estimate before dispatch.

Inside this checkout, `/tiny-factory` runs the skill from your working tree. If you also install the plugin below, `/tiny-factory:tiny-factory` runs the installed copy instead.

### Use Tiny Factory across projects in Claude Code

The repository is its own plugin marketplace. Run these two commands once per machine:

```sh
claude plugin marketplace add kazooie64/tiny-factory
claude plugin install tiny-factory@tiny-factory
```

Turn on auto-update under `/plugin` → Marketplaces. Then open Claude Code in any project and run `/tiny-factory:tiny-factory Estimate a CSV export work order`. Once an update is installed, new conversations use it automatically. Each merge to `main` is an update, including merges that only change docs. Local usage recording needs Python 3.

<details>
<summary>An existing conversation or an older copy still shows the old skill</summary>

Tiny Factory rereads the installed workflow on each factory turn once the update has landed. The first upgrade to this behavior needs one new skill invocation in conversations that used an older copy. A turn started before the client installs an update can still use the previous bundle. The installed skill uses Python 3. Marketplace installs also use the Claude Code CLI to resolve their current package.

For copies installed through claude.ai and synced to Claude Desktop, the Desktop app checks for plugin updates on a full sync. In the Windows probe that happened roughly hourly. [Update test and compatibility notes](docs/codex-plugin-updates.md)

The marketplace loader checks for a separate personal skill under `~/.claude/skills/tiny-factory` (or your configured `CLAUDE_CONFIG_DIR`). If it warns you, keep using `/tiny-factory:tiny-factory`. Back up customizations before moving an unused personal copy outside skill directories. Check uploads to claude.ai separately.

</details>

### Use Tiny Factory across projects in Codex

Run these two commands once per machine:

```sh
codex plugin marketplace add kazooie64/tiny-factory --ref main
codex plugin add tiny-factory@tiny-factory
```

Open Codex in any project and select `$tiny-factory:tiny-factory` in the skill picker. Codex checks the Git marketplace in the background at startup. Once it picks up a change on `main`, new conversations use the updated instructions and helpers automatically.

**First use** — Ask `$tiny-factory:tiny-factory` for an estimate. Its loader warns if a separate personal `tiny-factory/SKILL.md` exists in `~/.codex/skills` (or `$CODEX_HOME/skills`) or `~/.agents/skills`. A personal copy can keep answering to `$tiny-factory` after the plugin updates. Compare local edits, back them up, and move any unused copy outside skill directories. Reopen the picker to verify. The check leaves files alone and skips project checkouts. A legacy copy cannot run this check itself.

<details>
<summary>An existing conversation or personal copy still shows the old skill</summary>

Tiny Factory rereads the installed workflow on each factory turn once the update has landed. The first upgrade to this behavior needs one new skill invocation in conversations that used an older copy. A turn started before the client installs an update can still use the previous bundle. The installed skill uses Python 3. If you previously copied or customized the skill, use the qualified marketplace entry for automatic updates.

Tested with the Windows Codex CLI and its app-server in an unrelated project. [Update test and compatibility notes](docs/codex-plugin-updates.md)

</details>

<details>
<summary>Copy the skill manually instead</summary>

Copy the whole skill folder into the matching `.agents/skills/` or `.claude/skills/` directory in your other checkout. For user-wide access, use `~/.agents/skills/` for Codex or `~/.claude/skills/` for Claude Code. A copy doesn't update itself. [Codex skill discovery](https://developers.openai.com/codex/skills#where-to-save-skills) · [Claude Code skill locations](https://code.claude.com/docs/en/skills#choose-where-skills-load)

</details>

[Claude Code notes](CLAUDE.md) · [Tool-neutral agent briefs](agents/README.md) · [Knowledge from real runs](knowledge/README.md)

## Keep a knowledge base with a curator

Choose the lead and the jobs, models and effort for your 3–5 members. This example shows three. Each member sends finished work straight to the lead. An optional, independent curator helps future runs learn from what happened.

**Check curator accuracy on your own examples.** A smaller model can miss a real problem and return a clean-looking list. On 12 known gaps, GPT‑6 Luna low found 9 and 6 in two earlier replays. In a fresh sweep, Luna xhigh and Claude Haiku 5.5 each found all 12 twice. Test with known errors, including rules that workers quietly corrected during successful jobs. [Measured recall, tokens and cost](docs/benchmarks/curator-comparison.md)

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/knowledge-loop.png">
  <img src="docs/knowledge-loop.gif" alt="The lead assigns three members and reviews their returned work. After delivery, a curator checks batched handoffs against sources. The owner approves changes to the knowledge base for future briefs.">
</picture>

1. **Do the work.** The lead assigns jobs, checks each result and returns revisions to the responsible member.
2. **Find a reusable lesson.** The lead saves one short handoff per member, including successful ones, plus gap flags, failed checks and human corrections. The curator reads a batch and verifies proposed changes against the sources you choose.
3. **Use it next time.** You approve individual edits. The lead or maintainer applies them to your chosen knowledge base, from a project wiki or field notebook to a story bible. Future briefs use the approved entries.

To try it, tell the lead “Enable curation for this project. Use my observing handbook as the knowledge base and show me proposed edits after the next three runs.” By default, handoffs live in `~/.tiny-factory/knowledge/<collection>/inbox/`, suggested edits in `proposals/`, and approved notes in `kb/`. You can point the lead to an existing destination during setup. Approved lessons from runs on this repository itself live in [knowledge/](knowledge/README.md). [Curator setup and storage](docs/knowledge-curator.md) · [Still diagram](docs/knowledge-loop.png)

## Help improve the token estimates

The skills record real runs locally and can automatically queue measured usage for review if you opt in. Approved reports update the [master token CSV](tracker/master-token-usage.csv). For an individual request, [submit your measured token counts](https://github.com/Kazooie64/tiny-factory/issues/new?template=token-usage.yml). [Tracker setup](tracker/README.md#record-a-run-from-the-skill)

## Build your own factory

Generate a standalone interactive factory with **3–30 seats** and your own roster. Run from the repo root, then open the generated HTML.

```sh
python scripts/build_factory.py examples/large-factory.json build/large-factory.html
```

[Custom factory guide](docs/custom-factory.md) · [Pricing assumptions](docs/pricing.md) · [OpenAI API pricing](https://developers.openai.com/api/docs/pricing) · [Claude API pricing](https://platform.claude.com/docs/en/about-claude/pricing)

Factories of any size, new orchestration methods, examples, and small fixes are welcome. [Contribution guide](CONTRIBUTING.md) · [MIT License](LICENSE)
