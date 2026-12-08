---
name: tiny-factory
description: Run Tiny Factory when the user wants one Codex lead to staff a work order with 3 to 5 GPT members, estimate it against solo work, and review and integrate the results.
---

# Tiny Factory

Before acting on a Tiny Factory work order, resolve the instructions again on every factory turn, including follow-ups after a resume. Keep the user's work order, approvals, and accepted work from the conversation.

- From a checkout or a standalone copy, read [instructions.md](instructions.md) beside this file. Resolve references relative to that file or its checkout.
- For the installed marketplace skill, take the package root three levels above the skill directory in the path supplied by Codex. Run `python "<package>/scripts/load_skill_bundle.py" --runtime codex --package "<package>"` using the available Python 3 executable and resolved absolute paths. Read the returned `instructions` file and use that bundle for instructions, helper paths, and role briefs for the remainder of this turn.

Use the bundle for factory resources. Keep project reads, writes, and approved output destinations in the work-order project. If the installed bundle cannot be read, report the failure and wait for it to become available before starting or dispatching factory work. Use the last approved scope when continuing. Leave current work in progress. Re-read the current bundle on the next factory turn.
