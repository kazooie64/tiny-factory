# Token usage tracker

The [master token tracker](master-token-usage.csv) includes the sanitized factory-run snapshot plus accepted submissions. Group by `measurement_scope` before analyzing the data. Factory runs, API requests and reported turns have different denominators. For partial factory runs, use `observed_tokens` as a lower bound and leave `actual_tokens` blank.

## Record a run from the skill

The Codex and Claude Code skills create a one-row CSV under `~/.tiny-factory/runs/` as soon as you approve a real execution. The same row includes usage from retries. Local recording is automatic with Python 3 available. For a skill copied outside the checkout, set `TINY_FACTORY_TRACKER_ROOT` to the Tiny Factory checkout so it can locate the scripts.

To opt into automatic public submissions, sign in to GitHub CLI and start your client with `TINY_FACTORY_SHARE_USAGE=1` in its environment. When measured counts are available, the skill queues them as a GitHub issue for review. GitHub displays the submitting account on the issue. The CSV payload contains only the public model ID, model family, effort, runtime, team size, reading estimate, retries, and usage counts. It has no work order, user name, local path, timestamps, session IDs, or raw logs. Use `unknown` for private model aliases.

<details>
<summary>Commands used by the skill</summary>

Run the tracker commands with the parent of this guide’s `tracker/` directory as the working directory. The Codex marketplace install includes that directory and the scripts, so you can run them from the installed package while doing the work order in another project. For a standalone skill copy, use the checkout pointed to by `TINY_FACTORY_TRACKER_ROOT`. If the guide and scripts are unavailable, report that tracking is unavailable and continue.

After the user approves dispatch and before launching any work, run `start` once. Replace the example settings with the active runtime, public lead model ID and effort, worker count (0 for solo), selected reading estimate, and estimated factory tokens. Omit unknown numeric estimates. Remember the returned CSV path and reuse it across retries.

```sh
python -m scripts.log_factory_run start --runtime codex --model gpt-6.2-astra --effort high --members 3 --reading 60000 --estimate 261000
```

When work ends or fails, run `finish` with the measured counts covering the same approved run. Use `complete` only when observations cover the run, including worker and retry usage. Use `partial` when only some usage is reported. If a call is still open or its final usage is missing, treat the recorded prefix as partial. Use `unavailable` and omit observed and cached counts when no measured total is available. Use `--cached-input` only when the runtime reports it as included in observed tokens. Never substitute a forecast or an unrelated session total. The example illustrates a partial observation.

```sh
python -m scripts.log_factory_run finish "/path/to/local-record.csv" --measurement partial --observed 83000 --cached-input 12000 --retries 1
```

If `finish` reports that another finish is running and none is, an earlier finish was interrupted. Remove the `.lock` file it names, then run `finish` again.

With sharing enabled by the user, `finish` submits measured data automatically. Leave the sharing setting as supplied. Otherwise the CSV stays local. To intentionally share a previously saved measurement, run `python -m scripts.log_factory_run submit "/path/to/local-record.csv"`. If a submission cannot be confirmed, check the issue list before retrying. The adjacent `.submission` receipt prevents repeated posts. If you verify there was no issue, remove that receipt before retrying.

</details>

For individual requests or reported turns, [submit measured token usage](https://github.com/Kazooie64/tiny-factory/issues/new?template=token-usage.yml). Keep estimates, prompts, logs, file paths and sensitive information out of the form.

## Use the dataset

From the repo root, export accepted request and turn reports, or rebuild the complete master CSV:

```sh
python scripts/token_tracker.py export build/token-usage.csv
python scripts/token_tracker.py master build/master-token-usage.csv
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

The export checks every complete and partial row with the same rules as `log_factory_run.py finish`. It stops at the first row that fails and names its line. A failing row might be older or hand-edited, for example with a blank team size or observed total. Correct that row in the ledger, or mark it `unavailable`, then export again.

## Maintain the intake

Review the issue, then run **Stage token usage report** from Actions on `main` with its issue number. The workflow validates the report and opens a bot PR with its own CSV and the refreshed master. Review both and approve the PR before merging. Request and turn reports live in `tracker/submissions/`. Factory-run reports live in `tracker/factory-submissions/`, which the workflow creates on first use.

Review one intake PR at a time so each refresh builds on the last accepted version. If an issue changes after staging, close the PR and delete its intake branch before staging the corrected version. The workflow returns the existing PR on repeat runs and skips issue numbers already merged.
