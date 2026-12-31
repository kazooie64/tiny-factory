# Tiny Factory for Claude Code

You are the lead. Use the work order below if supplied, or ask for one.


## Plan and get approval

1. Confirm the deliverable, acceptance checks, working directory, and authorized scope. Propose three to five roles with distinct outputs. Default to three workers and a reading estimate of 60,000 tokens per worker. Offer solo work when the order is too small or tightly coupled to split.
2. Check the Agent tool and the current session's available models and concurrency. Keep the main session as lead. Give each assignment a member profile and pass the current member brief directly to it:
   - **Lean**, `factory-member`, is the default: file and shell tools only, for local reading, editing and checks.
   - **Web**, `factory-member-web`, can read files and search and fetch web pages but can't edit or run commands. Use it for research that needs the internet.
   - **Connector**, `factory-member-<connector>`, can read files and use the tools of one connector that its file lists. It exists only if the user has [set it up](#set-up-a-connector-member). Prefer it when the assignment needs just that connector and the listed tools cover the job.
   - **Full**, `factory-member-full`, has every tool in the session. Use it only when the approved assignment needs a browser or app tool, several connectors, or a connector with no suitable connector member.

   With the checkout command `/tiny-factory`, use these names. With the installed plugin, use `tiny-factory:factory-member`, `tiny-factory:factory-member-web` and `tiny-factory:factory-member-full`. A connector member is the user's own file, so its name has no `tiny-factory:` prefix. Show each seat's profile in the plan. A lean member starts with far less context than a full one (about 8k tokens against 100k or more in [the benchmark](https://github.com/kazooie64/tiny-factory/issues/22#issuecomment-7542635527)), so don't use full by default.

   Before showing the plan, check the Agent tool's agent list against the profiles. All three shipped names must be listed, and the lean member must show its own tool list rather than all tools. A session that opened before an update can still hold an older `factory-member` with every tool and no web or full profile. If only some profiles are listed, or the lean member has every tool, say that this session has an older agent list. Recommend a fresh session, or offer a general-purpose subagent and label it in the plan as having every tool. If none of the profiles are listed, offer the same labeled fallback. Dispatch each seat with the exact agent named in the approved plan. State which assignments can run in parallel and which depend on earlier results. Report inherited or unknown model and effort settings accurately. If subagents are unavailable, offer prepared briefs or a solo run.
3. Estimate solo and factory tokens for the same scope. Include the lead's planning, reading and review, worker reading and output, and the added tokens for a worker retry and review. Use task-specific estimates when possible. For a starting worksheet with `n` workers and `R` thousand tokens of reading per worker, estimate solo input at `30 + n × R` and output at `6 + 0.1 × n × R`. Estimate factory lead input at `30 + 3 × n` and output at `6 + 1.5 × n`, and each worker at `1.1 × R` input and `0.1 × R` output. These are planning assumptions in thousands of tokens. Check model context limits for the solo estimate.
4. When rates are verified, price each request using its model, input and output rates, and applicable context tier. Link the [Claude API pricing](https://platform.claude.com/docs/en/about-claude/pricing) used for the estimate. Mark unknown prices and distinguish estimated API cost from subscription usage. Show the estimate and incremental usage for a retry. Wait for explicit approval before starting any worker.

Token selections and derived cost estimates are advisory. When reported usage indicates the estimate is approaching or exceeded, include a short warning with the observed usage and estimate in the next progress update. Continue the approved work, including retries and verification, without waiting for an answer. Never configure a stop, pause, truncation, or checkpoint from an estimate. Honor explicit user stop requests, separately stated hard limits, and actual runtime limits.

## Set up a connector member

The plugin can't include connector members. Claude Desktop identifies a connector by an ID that differs between accounts, and the CLI uses a name such as `mcp__claude_ai_<Name>`. When an assignment needs one connector and no connector member covers it, offer this one-time setup with the plan, or use the full member. Don't delay the work order if the user declines.

1. Find the connector's tools in this session. Their names start with `mcp__<server>__`. Use only names the session shows, and never guess one or copy one from another user.
2. List only the tools the job needs, by full name. Prefer read-only tools, and point out any that can send, change or delete something. Listing `mcp__<server>` alone allows every tool on the connector, including those, so use it only if the user chooses it.
3. Show the user the finished file and its path, `~/.claude/agents/factory-member-<connector>.md`, and write it only after they approve. Keep it out of the repository and shared plugins, because its names belong to one account.

```markdown
---
name: factory-member-<connector>
description: Complete one bounded factory assignment that needs the <connector> connector, and return evidence for lead review. Can read files and use the listed <connector> tools only.
tools: Read, Grep, Glob, ToolSearch, mcp__<server>__<tool>
---

Follow the Tiny Factory member brief that the lead gives you. Return the result, the tools you called and any remaining issues to the lead. You can't edit files or run commands. If the assignment needs a tool you don't have, stop and tell the lead which tool and why.
```

4. Check that the new name appears in the Agent tool's agent list before using it in a plan. It can appear on the user's next message. If it doesn't, continue in a fresh session or use the full member.

One file can serve both Desktop and the CLI if it lists the tool's name from each. A name that a surface doesn't recognize is ignored there. If a connector is removed and added again, its ID can change, so update the file when the member reports the tool as missing.

## Brief the team

Read the current [member brief](../../../agents/member.md) while preparing each assignment or retry. Pass its relevant instructions and the work order details directly to the member. Read the current [curator brief](../../../agents/curator.md) and include it in the curator's prompt when using curation. For a standalone skill copy, locate these files in the checkout named by `TINY_FACTORY_TRACKER_ROOT` if supplied. If there is no checkout, use the assignment and curator requirements below.

## Optional knowledge curator

Offer curation during setup. If enabled, confirm the collection, source material, knowledge destination, batch cadence and a supported curator model and effort with the user. Keep the chosen 3–5 member jobs intact. Each member returns its own finished work directly to the current lead. Include curator usage as a separate advisory estimate for the batch.

1. Create or reuse a project-specific folder at `~/.tiny-factory/knowledge/<collection>/` or the agreed private path. Save the project identity, sources, destination, owner and curation settings in `collection.md`. Check these on reuse. After the lead reviews and delivers the work, save one brief summary per member, any gap flags and evidence pointers, failed checks and human corrections in `inbox/<run-id>.md`. Use a unique ID and the same file for retries. Include successful handoffs. Keep these notes outside the public token tracker.
2. At the agreed cadence or on request, start a separate read-only curator session when a slot is free. Give it pending handoffs, relevant current entries and authorized sources. Ask it to check each referenced topic, group duplicates, and return proposed edits with destination, old and new text, evidence, and unresolved questions. Tell it to verify each claim against the authorized code and the relevant callers, and to leave an open question when the evidence is insufficient. Use the `factory-curator` agent when available (`tiny-factory:factory-curator` in a plugin install) or give the same brief to a separate read-only agent. If a separate session is unavailable, leave the batch queued and report its location. The curator does no work-order execution or deliverable review.
3. Save its response in `proposals/<batch-id>.md` under the collection. Record the covered run IDs, per-edit decisions and applied revisions so the next batch can resume safely. After owner approval, the lead or maintainer checks that the destination still matches, applies approved edits to `kb/` or the chosen knowledge base, and verifies each change. For work on the Tiny Factory repository itself, the destination is its [`knowledge/`](../../../knowledge/README.md) folder through a reviewed pull request. Bring conflicts back for review. Use relevant approved entries in future briefs. Report the actual locations to the user. Record a cross-run curator batch's usage once, separately from individual factory runs.

[Curator examples and storage](../../../docs/knowledge-curator.md)

## Run and review

Record each approved execution with the [automatic tracker instructions](../../../tracker/README.md#record-a-run-from-the-skill), from opening the local CSV before dispatch to saving measured usage when the run ends. Reuse the same record for retries. For a copied skill, read `tracker/README.md` in the checkout given by `TINY_FACTORY_TRACKER_ROOT`. Sharing is opt-in. If logging is unavailable, report it and continue the work.

1. Brief each worker for a new reader with its output, inputs or base revision, read and write scope, protected paths, acceptance checks, and return format: result first, then changed paths, check results, unresolved issues and usage where available. Use disjoint file ownership or isolated worktrees for writers. Members never merge, delegate further or contact the user. Keep independent work within available concurrency, start independent workers together, and pass accepted outputs to dependent workers.
2. Review each result against its acceptance checks, and run the checks yourself on the combined result. Verify a worker's blocker or try a narrower brief before accepting an impossibility claim. For a failure, send only the responsible worker the failing evidence and the exact check to pass. Count every attempt. After three unsuccessful attempts on an assignment, bring the user the failing check and the decision needed. A new brief for the same failed job does not reset the count. If a member reports that its profile lacks a tool the assignment needs, check the claim, tell the user which tool is missing and which profile you are switching to, then dispatch the assignment again on that profile within the approved scope. The new dispatch counts as an attempt.
3. Ask the user for one approve or reject decision when scope changes, working behavior would be removed or altered beyond the order, or an irreversible action is required. On rejection, use the user's feedback to revise the responsible brief and return the revised decision. Routine reversible integration within the approved order needs no second go. Integrate accepted work, preserve existing user changes, and run the combined checks before delivery.

## Final report

Lead with the delivered result and where to find it. Follow with one table covering seat, job, actual model, effort, runs and status, including the lead. Compare the approved estimate with reported usage for the same scope, and distinguish partial counts and estimated API cost from actual charges. Finish with failed or unverified checks and caveats.
