# Verdict-format pilot results

All four reports caught the draw claim and cited the branch that disproved it. The only scoring difference was in the first note-level report: it cited the correct ranges for two moved functions without proposing that their note pointers change. On the repeat it explicitly proposed all three moves.

| Run in execution order | Target position in input | Claims with decisive evidence | Correct pointer proposals | Target behavioral verdict | Input | Output | Total tokens |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| [A · note](responses/a.md) | 8 | 45/45 | 1/3 | WRONG | 24,197 | 1,758 | 25,955 |
| [B · claims](responses/b.md) | 8 | 45/45 | 3/3 | WRONG on draw claim | 24,201 | 2,283 | 26,484 |
| [B · claims, repeat](responses/b2.md) | 2 | 45/45 | 3/3 | WRONG on draw claim | 24,202 | 2,488 | 26,690 |
| [A · note, repeat](responses/a2.md) | 2 | 45/45 | 3/3 | WRONG + MOVED | 24,198 | 1,901 | 26,099 |

Nova graded the saved reports against the [shared key](answer-key.md). A short cited function range counted when the accompanying explanation accounted for the behavior. No claim received location-only or missing/incorrect evidence. The first A report proposed moving N14, and gave behavioral citations without explicitly proposing moves for N03 and N08. B’s target note requires correction by the stated aggregation rule. All four reports caught the fee control. Across the four reports there were zero false behavioral flags, moves proposed for current pointers, open questions or explicit incomplete verdicts.

The four fresh sessions requested `gpt-6-luna` at xhigh through Codex CLI 0.172.0. The JSON event stream did not independently identify the served model. Each run used an ephemeral read-only session with user configuration ignored and received only the prepared brief, notes and line-numbered source as the experiment materials, all inline. No tool calls occurred. Usage comes from each completed turn, includes runtime context, and counts input and output once. Cached input was zero in all four runs. The linked responses contain the final reports; trailing whitespace was normalized.

The per-claim format used 529 more tokens in the first pair and 591 more on the repeat. It made the evidence easier to locate, but this pilot measured the same factual score for both formats. Moving the target and reversing arm order in the repeat does not isolate the effect of either change. Two pairs on one synthetic file cannot establish which format works better on the original multi-file task.
