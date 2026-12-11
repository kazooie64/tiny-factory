# Tiny Factory benchmarks

| Study | Question | Evidence |
| --- | --- | --- |
| [Astra solo and factory runs](../../Astra-factory-findings.md) | How does delegation affect accuracy, tokens and estimated cost on a large work order? | Matched portfolios and [per-call usage](astra-factory-calls.csv) |
| [Curator comparison](curator-comparison.md) | Which curators recover planted gaps, and what does adding them cost on a small job? | Synthetic replay and [measured usage](curator-calls.csv) |
| [Linden and Eldwin’s code-notes trial](curator-code-notes.md) | What did a read-only curator catch and miss in real developer notes? | One external blind trial with anonymized examples |
| [Moved pointer or changed behavior](curator-pointer-claim.md) | Can a curator distinguish a moved pointer from a false claim about a branch? | Two-note fixture, answer key and run instructions |
| [Verdict-format pilot](curator-verdict/README.md) | Does the format of the report change whether citations establish each claim? | Matched 15-note fixture, [four scored reports and token counts](curator-verdict/results.md) |
| [Codex connector scope](codex-tool-scope/README.md) | Can a worker use one MCP tool while the lead has both? | Local two-tool fixture, CLI event stream and server call log |
