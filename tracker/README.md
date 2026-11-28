# Token usage tracker

[Submit measured token usage](https://github.com/Kazooie64/tiny-factory/issues/new?template=token-usage.yml) after a real run. Each report covers one API request or one CLI turn with a usage total. Submit measured counts, including for failed or retried work where available. Keep estimates, prompts, logs, file paths and sensitive information out of the form.

The issue is public. The owner reviews it, then GitHub Actions converts it to a CSV and opens a pull request. The CSV becomes part of the dataset after owner approval and merge. Each accepted issue gets one file under [submissions](submissions/), which lets independent reports merge without editing the same file.

## Use the dataset

From the repo root, export all accepted rows to one CSV:

```sh
python scripts/token_tracker.py export build/token-usage.csv
```

The export reads committed-format CSVs in numeric issue order. Use a new filename or remove the previous export before refreshing it. Group by runtime, model family, model ID, effort, factory role, and measurement scope before comparing totals. The export reads earlier reports without a model family and derives it only for recognized model IDs. Compare planned reading with actual input where available. Requests and aggregate CLI turns are different units. When a turn already includes requests, submit only one view of that usage to avoid counting it twice.

| Column | Meaning |
| --- | --- |
| `schema_version`, `issue_number`, `submitted_at_utc` | Format version, public issue reference, and submission time. |
| `runtime`, `model_family`, `model_id`, `reasoning_effort` | Client, family, exact reported ID or alias, and effort. An example is `codex`, `gpt`, `gpt-6.2-astra`, `max`. |
| `measurement_scope`, `factory_role` | Unit of measurement and where it fits in the workflow. |
| `planned_reading_tokens` | Optional estimate of the reading allowance for this seat. |
| `input_tokens`, `output_tokens` | Provider or runtime totals, inclusive of breakdowns below. |
| `cache_read_tokens`, `cache_write_tokens`, `reasoning_tokens` | Optional counts already included in the corresponding total. A blank means unknown. |

Reports are self-reported observations. Use the count distributions to refine assumptions and price them with the applicable provider rates. [Pricing guide](../docs/pricing.md)

## Factory run snapshot

[factory-runs.csv](factory-runs.csv) contains a sanitized snapshot of the local factory ledger. These rows cover complete runs or partial measurements across the factory. Keep them separate from per-request and per-turn submissions. Lead model metadata describes the lead, and the total can include other models used by workers. Use `actual_tokens` from complete rows for estimate comparisons. For partial rows, `observed_tokens` is the usage captured so far.

Generate a new snapshot from a local ledger, then review the output before proposing it in a PR:

```sh
python scripts/token_tracker.py export-runs /path/to/runs.csv build/factory-runs.csv
```

The export includes lead family, model and effort, measurement status, team size, the reading estimate per member, estimated and measured token counts, and retries. It omits work orders, notes, timestamps, run and session IDs, and charges.

## Maintain the intake

Review the issue, then run **Stage token usage report** from Actions on `main` with its issue number. Review the generated CSV in the bot PR and approve it before merging. If an issue has changed after staging, close the PR and delete its intake branch before staging the corrected version. The workflow returns the existing PR on repeat runs and skips issue numbers already merged.
