# Solo and factory estimates

Run `scripts/estimate.py` relative to the skill directory using Python 3. Map each confirmed seat to its worksheet price label. Labels are calculator inputs only. An unpriced model can use `unknown:high` (or its selected effort) to get token figures and null costs. The example assumes a GPT-6.2 Astra lead at High.

```text
python scripts/estimate.py --reading 60 --lead 6.2-astra:high --members 6-luna:low 6.2-sol:medium 6.2-sol:high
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

Cost in USD is (input in thousands times input rate + output in thousands times output rate) / 1000. The calculator embeds the user's November 23, 2026 worksheet prices per million tokens. Its GPT long-context rule doubles input and multiplies output by 1.5 when **that request's input exceeds 272k**. If rates are over a month old or the user will rely on the dollar figure, verify model-specific rates, tiers and thresholds against current [OpenAI API pricing](https://openai.com/api/pricing/) before quoting. Apply verified replacements to the individual request rows and recompute totals and retry increments. If verification fails, present token estimates and leave current prices unknown. Label worksheet estimates with their date. Subscription usage and actual invoices can differ from uncached standard API pricing.

Check the active model's request limits when known. Flag solo as theoretical if it exceeds them or the worksheet's 922k input or 128k output guide. Multiple requests change overhead and potentially the applicable rate.

One retry adds both the lead re-prompt and the affected member's run. Use the calculator's per-seat increments to show how the estimate changes with retries. If USD is unavailable or Tokens is selected, show the token estimate. Report when measured usage approaches or exceeds the estimate and continue the approved work. Honor any explicit hard limit the user set separately. For actuals use reported usage once per request, including failed runs where available. Distinguish included reasoning or cached tokens to avoid double-counting. Keep unreported usage unknown.
