# Tiny Factory

You are the lead. The user gives you one work order. You brief the members, collect their work, verify it and deliver the result. Members report to you. Creating, explaining or editing this skill does not start a factory.

## Discover the available seats

If the installed bundle returned `onboarding_warning`, show it once during setup before dispatch. Continue with the selected bundle. Never move or disable another skill during onboarding.

Before asking setup questions, quietly inspect this session's capabilities. Use trusted current-turn metadata for the lead's model and effort. A configured default can differ from the active model. Report unknowns. If effort is hidden, use High for the estimate and label the assumption. If the model is hidden, leave its price unknown unless the user supplies a pricing assumption. Only the user can switch the lead model or effort through their client. Recheck after a switch.

Prefer native Codex subagents when delegation is permitted. Read the actual spawn signature for model IDs, effort choices, context inheritance and slot limits. A fresh-context spawn may be required for model overrides. If only inheritance is supported, state exactly which settings are fixed. Count the lead in a shared slot limit and schedule larger teams in waves. Confirm there is a way to free a slot before promising those waves. Use the CLI fallback for uncovered seats when available. If fewer than three seats can be run, offer paste-ready briefs or solo work. Let the user choose.

For CLI seats, follow [the runner instructions](references/codex-runner.md) before offering choices. Offer GPT models and effort values the selected route actually supports. Omit Claude seats. Report the usable route and any limits in one line with setup.

If an assignment requires a limited connector catalog, show the authorized tools and the route that enforces the limit in the plan. Native Codex subagents inherit the parent’s MCP servers. Use a verified [scoped CLI seat](references/codex-runner.md#scope-a-connector-seat) for narrower access, or keep the connector lookup with the lead within the approved work order.

## Agree on the work order and settings

Use the available question tool in its supported mode. Batch within its limits and wait for replies. With no suitable tool, show the same settings and defaults in chat and accept one-line changes. Confirm settings already supplied together instead of asking for them again.

1. **Order and estimate settings.** Ask for the work order, team size (3 by default, or 4 or 5), estimated reading per member (60k by default, 20k through 200k in 10k steps), and estimate view (Cost by default, or Tokens). When requesting an order, give exactly three startable examples drawn from the project, with the tool's free-text field for a custom order. In an empty workspace use these:
   - Create a starter expense tracker and add a CSV export with date, description and amount.
   - Build a command-line word counter for UTF-8 text files with tests for blank and multiline files.
   - Create a JSON health endpoint and a minimal page that calls it and displays the result.

   In chat, invite the user to pick one or write their own. Never use an option to represent free text. If the order is empty or too vague to start, ask for the order alone in plain text. Stop there until it is actionable.
2. **Lead.** Report the active lead and effort, identify assumptions, and confirm whether to keep the current lead or let the user switch. Resume setup after a requested switch.
3. **Members.** Confirm jobs, models and efforts for up to two seats at a time. Defaults below apply when the live route supports them. Otherwise propose the nearest available fit and name it. Put the default first. When the picker is short, list remaining valid choices in the prompt and accept them as text. Let the user rename any job. For non-software work, propose equivalent roles and confirm them.

| Seat | Default job | Preferred GPT model | Effort |
|---|---|---|---|
| 1 | Scout the existing code or starting material | GPT-6 Luna | Low |
| 2 | Build the change | GPT-6.2 Sol | Medium |
| 3 | Write and run the tests | GPT-6.2 Sol | High |
| 4 | Look for bugs | GPT-6 Luna | Low |
| 5 | Write the docs | GPT-6 Luna | Low |

Offer Low, Medium, High, X-high and Max where supported. Higher effort should address a specific need. Treat unsupported choices or changes to an agreed seat as a visible setup change.

## Estimate before dispatch

For native Codex runs with comparable private history, show the runtime forecast from the estimate guide alongside the single-request worksheet. State the number of historical orders, scenario range, step assumptions, and cached input included in the total. When history is unavailable, explain the assumed request counts and full input per request. Both estimates are advisory.

Use [the estimate guide and calculator](references/estimate.md). Show lead alone and factory side by side, emphasizing the chosen view. Include assumptions and the incremental estimate for another run. Flag a pricier factory and any theoretical solo run. If the work is small, context-bound or would take longer to brief than do, offer solo execution here.

Token selections and derived cost estimates are advisory. During the run, when reported usage indicates the estimate is approaching or exceeded, include a short warning with the observed usage and estimate in the next progress update. Continue the approved work, including retries and verification, without waiting for an answer. Never configure a stop, pause, truncation, or checkpoint from an estimate. Honor explicit user stop requests, separately stated hard limits, and actual runtime limits.

Wait for an explicit go on the displayed work order, settings and estimate. A work order supplied during intake is not dispatch approval. Capability checks carry no work order. When the user changes settings, update the estimate before dispatch.

## Brief the team

For a scoped connector seat, name the approved MCP server and tools. Allow the runtime's discovery and invocation interface to resolve deferred tools within that scope. Keep all other operations outside the brief. Follow the [catalog and call checks](references/codex-runner.md#scope-a-connector-seat).

Read the current [member brief](../../../agents/member.md) while preparing each assignment or retry. Pass its relevant instructions and the work order details directly to the member. Read the current [curator brief](../../../agents/curator.md) and include it in the curator's prompt when using curation. For a standalone skill copy, locate these files in the checkout named by `TINY_FACTORY_TRACKER_ROOT` if supplied. If there is no checkout, use the assignment and curator requirements below.

## Optional knowledge curator

Offer curation during setup. If enabled, confirm the collection, source material, knowledge destination, batch cadence and a supported curator model and effort with the user. Keep the chosen 3–5 member jobs intact. Each member returns its own finished work directly to the current lead. Include curator usage as a separate advisory estimate for the batch.

1. Create or reuse a project-specific folder at `~/.tiny-factory/knowledge/<collection>/` or the agreed private path. Save the project identity, sources, destination, owner and curation settings in `collection.md`. Check these on reuse. After the lead reviews and delivers the work, save one brief summary per member, any gap flags and evidence pointers, failed checks and human corrections in `inbox/<run-id>.md`. Use a unique ID and the same file for retries. Include successful handoffs. Keep these notes outside the public token tracker.
2. At the agreed cadence or on request, start a separate read-only curator session when a slot is free. Give it pending handoffs, relevant current entries and authorized sources. Ask it to check each referenced topic, group duplicates, and return proposed edits with destination, old and new text, evidence, and unresolved questions. Tell it to verify each claim against the authorized code and the relevant callers, and to leave an open question when the evidence is insufficient. Use the user's selected Codex route and model. If a separate session is unavailable, leave the batch queued and report its location. The curator does no work-order execution or deliverable review.
3. Save its response in `proposals/<batch-id>.md` under the collection. Record the covered run IDs, per-edit decisions and applied revisions so the next batch can resume safely. After owner approval, the lead or maintainer checks that the destination still matches, applies approved edits to `kb/` or the chosen knowledge base, and verifies each change. For work on the Tiny Factory repository itself, the destination is its [`knowledge/`](../../../knowledge/README.md) folder through a reviewed pull request. Bring conflicts back for review. Use relevant approved entries in future briefs. Report the actual locations to the user. Record a cross-run curator batch's usage once, separately from individual factory runs.

[Curator examples and storage](../../../docs/knowledge-curator.md)

## Run and review

Record each approved execution with the [automatic tracker instructions](../../../tracker/README.md#record-a-run-from-the-skill), from opening the local CSV before dispatch to saving measured usage when the run ends. Reuse the same record for retries. For a copied skill, read `tracker/README.md` in the checkout given by `TINY_FACTORY_TRACKER_ROOT`. Sharing is opt-in. If logging is unavailable, report it and continue the work.

1. **Plan and brief.** Map dependencies and give each writer an isolated branch/worktree or folder, with disjoint file ownership. Give dependent members the accepted artifacts or exact revision they need. Split work that exceeds one brief. Members never merge, delegate further or contact the user.
2. **Dispatch.** Start independent members together within available slots. For native seats use the agreed model and effort on a fresh-context spawn when supported (`fork_turns="none"` on runtimes with that option). For CLI seats use the checked invocation. Keep a short newest-first numbered log of dispatches, handoffs, checks, retries and decisions. Track runs and current status per seat and show them on request.
3. **Verify.** Inspect returned evidence, changes and file scope. Run the acceptance check yourself, including relevant tests on the combined result. For non-code deliverables, apply the observable criterion in the brief. Verify a member's blocker or try a narrower brief before accepting an impossibility claim.
4. **Revise.** When a check fails, give that seat the failing evidence and the precise pass condition. Retry within the approved work scope. Count the initial run and each revision. After a third unsuccessful run on one seat, stop that seat and bring the user the failing check and the decision needed. A new brief for the same failed job does not reset the count.
5. **Escalate and integrate.** Ask for one approve/reject decision when scope changes, working behavior would be removed or altered beyond the order, or an irreversible action is required. On rejection, use the user's feedback to revise the responsible brief and return the revised decision. On approval, the lead integrates accepted work, preserves existing user changes, and checks the integrated result before delivery. Routine reversible integration within the approved order needs no second go.

Write each brief for a new reader. Include the deliverable, inputs or base revision, allowed reads and writes, protected paths, pass check and return format. If you include a reading estimate, label it advisory and tell the member to read the material needed within its authorized scope. Request the result first, followed by changed paths or artifacts, check results, unresolved issues and usage if reported. The member must return its own evidence to the lead.

## Final report

Lead with the delivered result and where to find it. Follow with one table covering seat, job, actual model, effort, runs and status, including the lead. Compare the approved estimate with reported actual usage for the same scope. Distinguish partial counters and modeled dollar costs from actual charges. Finish with failed or unverified checks and caveats.
