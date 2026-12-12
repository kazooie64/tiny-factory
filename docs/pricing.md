# Pricing and token estimates

The [ChatGPT Sites snapshot](../site/index.html) uses uncached Standard API rates. The original rates were captured on November 23, 2026. GPT-6.3 Astra was verified on December 11, 2026. The rate table stores USD per million input and output tokens. The display divides each rate by one million for a per-token value. Treat the snapshot as a dated estimate and check the provider’s current model and tier before budgeting.

- [OpenAI API pricing and service tiers](https://developers.openai.com/api/docs/pricing)
- [Claude API pricing and context tiers](https://platform.claude.com/docs/en/about-claude/pricing)

## GPT-6.3 Astra

OpenAI Standard API prices in USD per million tokens. Above 272,000 input tokens, apply the long-context rates to the entire request. [GPT-6.3 Astra model pricing](https://developers.openai.com/api/docs/models/gpt-6.3-astra)

| Input per request | Uncached input | Cached input | Output | 30-minute cache write | 12-hour cache write |
| --- | ---: | ---: | ---: | ---: | ---: |
| Up to 272,000 | $8.00 | $0.40 | $40.00 | $10.00 | $20.00 |
| Over 272,000 | $16.00 | $0.80 | $60.00 | $20.00 | $40.00 |

The snapshot and worksheet price uncached input and output. Cached read and write rates apply when estimating from reported API cache usage. Subscription allowances and credit usage follow the provider’s plan terms.

## How estimates are calculated

For each request, multiply input and output tokens by their respective rates and add the results. Apply context thresholds per request. Sum the lead's coordination, worker runs, and review or revision calls to estimate the factory. Compare that with the same job run solo. Reading allowances and effort multipliers approximate usage. Repeated work, cache activity, tokenization, and tool charges can change the result. A solo estimate beyond the model's context is theoretical and usually needs multiple requests.

The [Codex estimate guide](../.agents/skills/tiny-factory/references/estimate.md) documents the GPT worksheet formula, including retries. The [Claude Code skill](../.claude/skills/tiny-factory/SKILL.md) states its own planning worksheet in step 3. Keep estimates separate from provider-reported token counts and actual charges. Use the [public token tracker](../tracker/README.md) to submit or analyze measured usage.
