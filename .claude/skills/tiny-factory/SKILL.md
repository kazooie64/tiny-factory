---
name: tiny-factory
description: Plan and run one work order with a Claude lead and three to five subagents. Show a solo versus team estimate, review each result, and coordinate revisions.
argument-hint: "[work order]"
disable-model-invocation: true
---

# Tiny Factory for Claude Code

Before acting on a Tiny Factory work order, resolve the instructions again on every factory turn, including follow-ups after a resume. Keep the user's work order, approvals, and accepted work from the conversation.

- For the checkout command `/tiny-factory` or a standalone copy, read [instructions.md](instructions.md) beside this file. Resolve references relative to that file or its checkout.
- For the installed command `/tiny-factory:tiny-factory`, run `claude plugin list --json` from the work-order project. Among enabled `tiny-factory@tiny-factory` records, prefer a project or local record marked `projectEnabled`. If none match, use an enabled user record. Require exactly one record at the selected level and ask the user if multiple records match. Use its absolute `installPath`. Run `python "<installPath>/scripts/load_skill_bundle.py" --runtime claude --package "<installPath>"` using the available Python 3 executable and resolved absolute paths. Read the returned `instructions` file and use that bundle for instructions, helper paths, and role briefs for the remainder of this turn.

Do the installed lookup again each factory turn. The skill directory in an older conversation can point to a previously installed copy. Use the bundle for factory resources. Keep project reads, writes, and approved output destinations in the work-order project. If the current install or bundle cannot be read, report the failure and wait for it to become available before starting or dispatching factory work. Use the last approved scope when continuing. Leave current work in progress.

Work order, if supplied:

$ARGUMENTS
