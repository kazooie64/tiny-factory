# Solo and factory estimates

## Native Codex usage

A native turn can make several requests, each carrying conversation context again. Use `--runtime-history` to estimate whole-run tokens from completed orders on the same machine. The existing worksheet continues to price a single request per seat. The runtime forecast provides neither a solo baseline nor a dollar estimate.

**Inputs.** Keep a private CSV with one row per factory order. Use the header in the [synthetic sample](../../../../tests/fixtures/native-forecast/history.csv). Assign a unique local `run_id`. For finished, fully measured orders use `status=completed` and `measurement_status=complete`. Copy the coordinator thread ID, space-separated coordinator turn IDs for this order, and space-separated native worker thread IDs into `lead_thread`, `lead_turns` and `member_threads`. Obtain the IDs from your own Codex session logs: `session_meta.payload.id` identifies a thread, `task_started` events carry turn IDs, and a native child's session metadata identifies its parent. A private ledger already containing these columns works directly. The standard tracker records aggregate counts and omits these IDs. Keep real manifests, session files and forecast output containing run IDs local.

Point `--sessions-dir` at the matching Codex sessions directory (default: `$CODEX_HOME/sessions` or `~/.codex/sessions`). From the repository root, try the complete synthetic example:

```sh
python .agents/skills/tiny-factory/scripts/estimate.py --lead 6.2-astra:high --members 6.1-terra:medium 6.1-terra:medium 6.1-terra:medium --runtime-history tests/fixtures/native-forecast/history.csv --sessions-dir tests/fixtures/native-forecast/sessions
```

The example projects three workers from one recorded worker sample. Expect 660 gross tokens, including 200 cached input tokens. To use your own history, substitute your two private paths.

Each historical scenario combines the coordinator's selected turns with the first completed turn of each usable native child. For each proposed worker, the calculator prefers a same-model sample from that order, then falls back to a representative native worker. Later worker turns, independent CLI seats and unmeasured orders supply no worker samples. Check whether the available orders reflect the intended task, retries, model and effort. Read `history_orders`, `skipped_orders` and the per-role basis alongside the minimum, median and maximum. These are observed scenarios. Crossing an estimate warrants a progress warning while the approved run continues.

To model different request counts, append `--steps 3 1 1 1` (lead first, then one value per worker). Use `--mean-input-tokens 20000 auto auto auto` to change the lead's full input per request. Both options accept `auto` for a historical value. Zero steps skips that seat in the projection. Cached input is already included in gross input. If usable history is missing, use explicit assumptions and label them.

## Single-request worksheet

Run `scripts/estimate.py` relative to the skill directory using Python 3. Map each confirmed seat to its worksheet price label. Labels are calculator inputs only. An unpriced model can use `unknown:high` (or its selected effort) to get token figures and null costs. The example assumes a GPT-6.3 Astra lead at High.

```text
python scripts/estimate.py --reading 60 --lead 6.3-astra:high --members 6-luna:low 6.2-sol:medium 6.2-sol:high
```

| Estimated usage | Lead alone | Factory, one run per seat |
|---|---:|---:|
| Input | 210k | 237k |
| Output | 24k | 24k |
| Total | 234k | 261k |
| Worksheet USD | $2.64 | $1.11 |

The exact factory cost is $1.1091, about 58% below solo with about 12% more tokens. Price each request under its own model. Large aggregate input across the team does not trigger a single request's long-context rate.

All token quantities below are thousands. Let n be the number of members and R the reading allowance in thousands. Effort factors are Low 0.5, Medium 0.75, High 1, X-high 1.5, Max 2.5.

| Request | Input | Output |
|---|---:|---:|
| Solo | 30 + nR | (6 + 0.1nR) times lead factor |
| Factory lead | 30 + 3n | (6 + 1.5n) times lead factor |
| Lead re-prompt | 3 | 1.5 times lead factor |
| Member, per run | 1.1R | 0.1R times member factor |

Cost in USD is (input in thousands times input rate + output in thousands times output rate) / 1000. The calculator uses the November 23, 2026 worksheet, with [GPT-6.3 Astra Standard rates](https://developers.openai.com/api/docs/models/gpt-6.3-astra) verified December 11, 2026. GPT-6.3 Astra is $8 input and $40 output per million tokens. When a request exceeds 272,000 input tokens, use $16 input and $60 output for the entire request. The worksheet applies the same 2× input and 1.5× output rule to its other GPT labels. If rates are over a month old or the user will rely on the dollar figure, verify model-specific rates, tiers and thresholds against the current [OpenAI API pricing](https://developers.openai.com/api/docs/pricing) before quoting. Apply verified replacements to the individual request rows and recompute totals and retry increments. If verification fails, present token estimates and leave current prices unknown. Label worksheet estimates with their date. Subscription usage and actual invoices can differ from uncached Standard API pricing.

Check the active model's request limits when known. Flag solo as theoretical if it exceeds them or the worksheet's 922k input or 128k output guide. Multiple requests change overhead and potentially the applicable rate.

One retry adds both the lead re-prompt and the affected member's run. Use the calculator's per-seat increments to show how the estimate changes with retries. If USD is unavailable or Tokens is selected, show the token estimate. Report when measured usage approaches or exceeds the estimate and continue the approved work. Honor any explicit hard limit the user set separately. For actuals use reported usage once per request, including failed runs where available. Distinguish included reasoning or cached tokens to avoid double-counting. Keep unreported usage unknown.
