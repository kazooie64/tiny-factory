# Pricing and token estimates

The [ChatGPT Sites snapshot](../site/index.html) uses standard, uncached API rates captured on November 23, 2026. The rate table stores USD per million input and output tokens. The display divides each rate by one million for a per-token value. Treat the snapshot as a dated estimate and check the provider’s current model and tier before budgeting.

- [OpenAI API pricing and service tiers](https://developers.openai.com/api/docs/pricing)
- [Claude API pricing and context tiers](https://platform.claude.com/docs/en/about-claude/pricing)

For each request, multiply input and output tokens by their respective rates and add the results. Apply context thresholds per request. Sum the lead's coordination, worker runs, and review or revision calls to estimate the factory. Compare that with the same job run solo. Reading allowances and effort multipliers approximate usage. Repeated work, cache activity, tokenization, and tool charges can change the result. A solo estimate beyond the model's context is theoretical and usually needs multiple requests.

The [Codex estimate guide](../.agents/skills/tiny-factory/references/estimate.md) documents the GPT worksheet formula, including retries. The [Claude Code skill](../.claude/skills/tiny-factory/SKILL.md) states its own planning worksheet in step 3. Keep estimates separate from provider-reported token counts and actual charges. Use the [public token tracker](../tracker/README.md) to submit or analyze measured usage.
