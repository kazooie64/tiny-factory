# How far can one Astra lead go?

Across 159,600 synthetic publications, a Tiny Factory with a knowledge curator matched solo Astra on **336 of 336 rules** for **$6.68 versus $31.85** in estimated API cost. The curator also proposed correct replacements for all **84 stale handbook entries**.

## One work order, three independent runs

For each of 28 portfolios, the task was to identify the latest adopted rule in three publication books. Each answer had to give the exact value, exception and publication ID. The sources included drafts, withdrawals and superseded decisions.

| Setup | Calls | Total tokens | API-equivalent cost | Rules correct |
| --- | ---: | ---: | ---: | ---: |
| Astra solo | 28 | 4,374,258 | $31.85 | 336/336 |
| Astra + three Terra members | 113 | 6,419,255 | $6.27 | 336/336 |
| Same roster + Luna curator | 153 | 7,361,778 | $6.68 | 336/336 |

Solo Astra 6.2 xhigh read all three books. In each factory, Astra wrote the briefs and three Terra 6.1 medium members each read one book. They returned findings with citations. Astra reviewed those excerpts and the independent check results. In the curated run, Astra rejected seven worker returns with notes. The totals include the corrections and subsequent reviews.

## Where the savings came from

Solo Astra processed **4,374,258 tokens**. As lead, Astra used **707,058** in the factory and **829,863** in the independently rerun factory with a curator. Terra handled the bulk reading. With Luna on the team, Astra’s own token use fell **81.0%** and estimated API cost fell **79.0%**, even as total team tokens increased. The benchmark measured token usage. Subscription quota consumption and actual charges were outside its scope.

## What the curator added

After each delivery, Luna xhigh compared handbook entries with the accepted work and its cited sources. It proposed precise corrections for **84 of 84 planted stale entries**. The experiment ended at proposal. In a user’s factory, the knowledge owner decides which edits to apply. [Curator setup](docs/knowledge-curator.md)

Luna’s 28 calls used **626,580 tokens** and cost **3.34¢ combined** at the modeled rates. The **$0.41** gap between the two factory totals also reflects differences in planning, member work, retries, review and cache use across the independent runs.

## Reading the comparison

All three setups completed the same portfolios with the same acceptance test and opportunity to revise. Each call started a fresh read-only Codex CLI session with source material supplied in context. Other work orders, team sizes and cache conditions can produce different results.

Token totals include input and output, with cached input counted once. The run used the following standard rates per million tokens. [OpenAI API pricing](https://developers.openai.com/api/docs/pricing)

| Model | Ordinary input | Cached input | Output |
| --- | ---: | ---: | ---: |
| Astra 6.2 | $8 | $0.40 | $40 |
| Terra 6.1 | $1 | $0.05 | $5 |
| Luna | $0.10 | $0.01 | $0.50 |

Pricing all input as uncached gives **$35.53** for solo Astra, **$11.65** for the factory and **$12.85** with curation. The comparison excludes three preflight calls totaling 62,453 tokens. [Per-call measurements (CSV)](docs/benchmarks/astra-factory-calls.csv) · [Download or print this report (HTML)](https://github.com/Kazooie64/tiny-factory/raw/refs/heads/main/Astra-factory-findings.html)
