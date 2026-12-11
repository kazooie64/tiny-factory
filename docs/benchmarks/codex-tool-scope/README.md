# Codex connector scope

This probe for [issue #22](https://github.com/kazooie64/tiny-factory/issues/22) gives Codex a synthetic MCP server with two read-only lookups. The prompt asks for both values without naming the tools. The acceptance check compares the Codex events, the returned values and the calls the server recorded. For the standalone modes, a fresh Codex app-server thread receives the same fixture settings and reports its effective catalog through [`mcpServerStatus/list`](https://github.com/openai/codex/blob/main/codex-rs/app-server/README.md). The probe checks that catalog before starting the CLI work order. In the scoped mode, any listing of the backup tool fails the probe before the model runs.

| Mode | Scope supplied | Calls observed on Windows, Codex CLI 0.177.1, GPT-6.2 Sol low |
| --- | --- | --- |
| Full CLI | Both fixture tools in a standalone session | Release and backup. Both values returned. |
| Scoped CLI | One tool in the server’s `enabled_tools` | Release only. Backup reported unavailable. |
| Native worker | Both tools in the lead session. One enabled tool in the custom worker role. | Release and backup from the worker. The lead made no MCP tool calls. |

This confirms filtering in a separately launched CLI seat on the tested build. The native result agrees with the [Codex inheritance documentation](https://learn.chatgpt.com/docs/agent-configuration/subagents). Codex Desktop, a phone-started session and real connector authorization were outside this probe. The modes can make different numbers of calls, so their token totals are unsuitable as a cost comparison.

## Reproduce

Use a Codex CLI executable already signed in with ChatGPT, Python 3 and Git. Run these from the repository root. On Windows, pass the path to `codex.exe` with `--codex` if `codex` resolves to a shell wrapper.

```text
python docs/benchmarks/codex-tool-scope/probe.py full
python docs/benchmarks/codex-tool-scope/probe.py scoped
python docs/benchmarks/codex-tool-scope/probe.py native
```

The probe uses a temporary repository with local data, disables apps and plugins for the invocation and configures only its synthetic server. It prints the verdict, tool calls, final messages and temporary output path. The standalone modes save the catalog alongside the event log. A changed result on a newer release exits with a nonzero status so it can be investigated. Use the [Codex runner guide](../../../.agents/skills/tiny-factory/references/codex-runner.md#scope-a-connector-seat) to plan a real connector seat.
