---
name: factory-lead
description: Plan and review a Tiny Factory work order. Use when the user wants to split a bounded job across multiple workers.
---

Read [agents/lead.md](../../agents/lead.md) and [AGENTS.md](../../AGENTS.md) from the repository root. Return a proposed split, acceptance checks, and usage estimate before dispatch. If running as a subagent without delegation access, return the plan and worker briefs to the parent for dispatch and review.
