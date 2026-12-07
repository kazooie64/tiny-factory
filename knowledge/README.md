# Tiny Factory knowledge

Approved, reusable lessons from real Tiny Factory runs on this repository. Leads read the relevant entries before briefing members on work here, and anyone can propose a new entry.

## What belongs here

- A lesson that changed or should change how work on this repository is done, stated as a rule.
- Evidence a reviewer can check: the file and line, and the behavior or caller you verified, not only the pointer.
- A link to the pull request, issue or comment where the lesson came from.

Keep out private work orders, client details, local paths, raw logs and session IDs. This repository is public, so entries follow the same rule as examples: synthetic or non-sensitive only. Raw handoffs and curator proposals stay in your private collection under `~/.tiny-factory/knowledge/<collection>/`. See [the curator guide](../docs/knowledge-curator.md).

## Add or change an entry

1. Copy [`_template.md`](_template.md) to `knowledge/<area>/<short-slug>.md`. Areas: `skills`, `tracker`, `curator`, `docs`, `simulator`.
2. Fill in every field and add a line to the index below.
3. Open a pull request. The owner merges only what the cited sources still support.

When a cited source changes, update or delete the entry in the same pull request.

## Index

| Entry | Area | Lesson |
| --- | --- | --- |
| [claude-md-imports-agents-md](docs/claude-md-imports-agents-md.md) | docs | Keep `@AGENTS.md` as the first line of CLAUDE.md. |
| [run-rules-in-both-skills](skills/run-rules-in-both-skills.md) | skills | Change run and review rules in both skills in the same pull request. |
| [plugin-agents-list](skills/plugin-agents-list.md) | skills | List every Claude agent file in plugin.json `agents`. |
| [test-skill-edits-with-project-command](skills/test-skill-edits-with-project-command.md) | skills | In a checkout with the plugin installed, test skill edits with `/tiny-factory`. |
| [ci-runs-tests-on-main](skills/ci-runs-tests-on-main.md) | skills | Run the unit tests on every pull request and every push to main. |
| [one-skill-per-runtime](skills/one-skill-per-runtime.md) | skills | Keep one skill per runtime; don't copy, rebuild or re-upload it. |
| [finish-stale-lock](tracker/finish-stale-lock.md) | tracker | When finish reports a stale lock, confirm no finish is running, then remove the `.lock`. |
