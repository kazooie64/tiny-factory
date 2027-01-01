# Codex CLI seats

Discover the CLI in the shell that would run the members. On PowerShell use `Get-Command codex`, on POSIX use `command -v codex`. Check `codex --version`, `codex --help` and `codex exec --help`. Read the installed version's model catalog when available (for example, `codex debug models`). Use the catalog's exact selectable GPT IDs and supported efforts. A bundled catalog or remembered ID alone does not establish account access.

Test the likely choice with one tiny non-interactive read-only request in an empty temporary directory. Ask only for the literal word READY and no tools. Require a successful exit and the expected final answer. On failure, mark the CLI route unavailable for the failed selection. For model-specific failures, another catalog-listed choice can be probed. For authentication or runner failures, use working native seats or offer briefs. Advertise only verified CLI models. To expand the list on request, probe additional catalog candidates before offering them. Account for reported probe usage separately.

With CLI versions that support these flags, pass the probe or member brief through stdin:

```text
codex -a never exec -C <isolated-directory> -s read-only -m <verified-id> -c model_reasoning_effort=<supported-effort> --ephemeral --json -
```

Use arguments appropriate to the installed version. Add `--skip-git-repo-check` for an intentional non-repo directory when required. Keep shell interpolation out of the brief by piping literal text or a file. For writers, pass `workspace-write` and the member's isolated workspace. Restrict tools and external effects to the scope of the brief. Capture the terminal result, exit status and reported usage from the event stream; use the final member message as the handoff. Never treat partial output after an error as completion.

If the CLI rejects an effort, choose the nearest supported lower level, disclose the change and revise the estimate before work at the new setting. If no lower level is available, return to seat selection. Keep the same logical seat and run ledger when a CLI revision needs a fresh process. Include the prior artifact, failing check and corrected brief.

## Scope a connector seat

Separate the MCP allowlist from the runtime interface that exposes it. A deferred server can appear without its tool names in the initial prompt. Let the member resolve the approved name through built-in discovery. On clients that provide `functions.exec` and `ALL_TOOLS`, limit their use to inspecting that catalog and invoking the named operation. Never use a shell, another connector or delegation to bypass a missing tool.

Example brief: “Only `release.get_status` is approved. Resolve it through built-in discovery if needed. If the verified MCP catalog differs from the approval or the tool cannot be resolved, stop and report the discrepancy. Otherwise read the status once. Never call an excluded tool to test its absence on live data.”

Check the effective MCP catalog before dispatch. Afterward, reconcile the server, tool, status and number of MCP calls with the brief and server logs when available. A discovery wrapper can produce a separate event for the same operation. Review that event separately for unexpected activity. An MCP allowlist alone cannot establish that shell or other built-in capabilities are disabled.

Use a separate local `codex exec` session when a member needs fewer MCP tools than the lead. Native subagents inherit the parent’s MCP servers. [Codex subagent configuration](https://learn.chatgpt.com/docs/agent-configuration/subagents)

Start with the CLI invocation above in a fresh, isolated workspace. Confirm the installed CLI supports `--ignore-user-config`, `--disable apps` and `--disable plugins` and pass all three. Supply the user-approved MCP server explicitly through a per-invocation configuration override with `enabled_tools` set to the specific tools the assignment needs. Have the user provide or approve the server transport and tool identifiers. Use the connector’s approved credential and approval configuration. Keep secrets out of overrides, prompts and logs. Leave global settings and project trust unchanged. Check for managed or trusted project configuration that could add other servers. [Codex MCP configuration](https://learn.chatgpt.com/docs/extend/mcp?surface=cli)

Before assigning real work, verify the effective catalog and try an allowed read and an excluded lookup against a harmless fixture. Confirm from tool events that the included read ran and the excluded tool was unavailable. If you can’t verify the boundary, keep the lookup with the lead or offer a brief for a separately configured session. A broader route requires the user’s approval. Present the standalone CLI session as its own seat in the estimate and include its separately reported usage in the run record.
