# What does a knowledge curator add?

For a small indexing job, the lead alone produced the correct deliverable at the lowest cost. When a three-member factory was already doing the work, a Haiku 5.5 curator added 21,144 tokens and about $0.0046 per replay to produce 12 verified correction proposals. Luna xhigh was the lowest-cost GPT configuration to find every gap on both replays.

## Matched execution

Each replay consisted of three batch work orders. Together they covered 72 synthetic handoffs across automation, archives, fiction, astronomy, music and gardening. The delivery task was to index 18 distinct knowledge entries with the exact signed value, source and occurrence count. The curation task was to identify the 12 stale entries in the old knowledge base. Each correction needed the right key, replacement and source, with duplicates counted as errors.

The solo lead and the factory lead both used GPT-6.2 Sol low. For each batch the factory lead created three briefs, three GPT-6.1 Terra medium members indexed their assigned records, and the lead checked and combined their outputs against the originals. Each alternative curator received the **same actual member returns and reviewed result**, plus the underlying handoffs and sources. The shared factory work appears once in each alternative. Each role call started a fresh CLI session. The experiment ended at the proposal stage.

| Setup | Tokens | API-equivalent USD | Added tokens / USD vs. factory | Delivered entries | KB corrections |
| --- | ---: | ---: | ---: | ---: | ---: |
| Lead alone | 80,315 | $0.03330 | — | 18/18 | Unassigned |
| Lead + three members | 376,444 | $0.11826 | Baseline | 18/18 | Unassigned |
| Factory + Haiku 5.5 default | 397,588 | $0.12281 | +21,144 / $0.00455 | 18/18 | 12/12 |
| Factory + Luna xhigh | 444,056 | $0.12416 | +67,612 / $0.00590 | 18/18 | 12/12 |
| Factory + Terra medium | 456,738 | $0.13223 | +80,294 / $0.01397 | 18/18 | 12/12 |
| Factory + Sol 6.2 low | 455,401 | $0.14579 | +78,957 / $0.02753 | 18/18 | 12/12 |

Numbers are means over two complete replays. Both runs produced the displayed scores. The factory used 4.69× the solo tokens and 3.55× the estimated spend on this easily parallelized but small job. Adding Haiku increased factory tokens by 5.6% and estimated spend by 3.9%. Adding Luna xhigh increased them by 18.0% and 5.0%. The comparison measures the immediate cost of curating. Any savings on later work orders would need a separate measurement.

## Curator model and reasoning sweep

For this controlled comparison, every configuration received identical fixed handoffs and signed reference cards, in the same three batches as the prior benchmark. Each configuration got two fresh replays. The Sol 6.2 low baseline ran first. The execution comparison above used generated factory outputs, so its curator costs can differ from these figures.

| Curator | Gaps found in replay 1 / replay 2, out of 12 each | Mean tokens | API-equivalent USD | All input at uncached rate |
| --- | ---: | ---: | ---: | ---: |
| GPT-6.2 Sol low | 12 / 12 | 74,049 | $0.03668 | $0.15026 |
| GPT-6.1 Sol medium | 12 / 12 | 72,994 | $0.07665 | $0.14815 |
| GPT-6.1 Sol low | 12 / 12 | 72,993 | $0.07665 | $0.14815 |
| GPT-6.1 Terra xhigh | 12 / 12 | 81,563 | $0.03493 | $0.08308 |
| GPT-6.1 Terra high | 12 / 12 | 78,591 | $0.03781 | $0.07976 |
| GPT-6.1 Terra medium | 12 / 12 | 72,843 | $0.02174 | $0.07408 |
| GPT-6 Luna max | 10 / 12 | 71,778 | $0.00491 | $0.00786 |
| GPT-6 Luna xhigh | 12 / 12 | 71,304 | $0.00709 | $0.00762 |
| Claude Haiku 5.5 default | 12 / 12 | 18,338 | $0.00381 | $0.00252 |

Every proposed correction passed the exact-match check. Misses were omissions. On two earlier full-handoff replays, Luna low recovered 9 and 6. Higher effort alone offered no guarantee of better coverage. These are repeated runs on one synthetic dataset with supplied sources. They provide no estimate of real-world recall for other projects or for source retrieval.

## How cost was calculated

Counts come from Codex CLI 0.172.0 and Claude Code 2.1.332 with the tools unused. Token totals include client context. The two clients use different prompts and tokenizers, so the cross-client results measure the installed setups end to end. Input and output counts include their reported subcategories only once.

We priced each call at standard short-context API rates, applying separate rates to ordinary input, cached reads, cache writes and output. The calls used signed-in clients. Dollar amounts are modeled API equivalents. For example, Sol 6.1 low used fewer tokens than Sol 6.2 low but had fewer cached reads, so its estimated spend was higher. Haiku's one-hour cache writes carried a premium. The last column reprices all input at the ordinary input rate to show the difference.

The [per-call CSV](curator-calls.csv) contains all 114 scored-experiment calls, including the planning and member calls. Rep is the replay number and batch is the domain pair. For factory-only, sum `plan`, `memberA`, `memberB`, `memberC` and `review`. For a curated factory add the `followup` or `followupAlt` rows for just the chosen curator. Use `sweep` for the independent model comparison. The [synthetic fixture](curator-fixture.json) includes the exact sweep prompt and expected changes for each batch. [OpenAI rates](https://developers.openai.com/api/docs/pricing) · [Claude rates](https://platform.claude.com/docs/en/about-claude/pricing)
