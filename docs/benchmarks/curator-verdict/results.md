# Verdict-format pilot results

All four reports caught the false draw claim and reached the maximum evidence score of 45/45. The pilot therefore could not tell whether one verdict format helps curators substantiate more claims. It did reveal a difference in how precisely the two formats cited the source.

| Run in execution order | Target position in input | Claims with decisive evidence | Correct pointer proposals | Target behavioral verdict | Input | Output | Total tokens |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| [A · note](responses/a.md) | 8 | 45/45 | 1/3 | WRONG | 24,197 | 1,758 | 25,955 |
| [B · claims](responses/b.md) | 8 | 45/45 | 3/3 | WRONG on draw claim | 24,201 | 2,283 | 26,484 |
| [B · claims, repeat](responses/b2.md) | 2 | 45/45 | 3/3 | WRONG on draw claim | 24,202 | 2,488 | 26,690 |
| [A · note, repeat](responses/a2.md) | 2 | 45/45 | 3/3 | WRONG + MOVED | 24,198 | 1,901 | 26,099 |

**Citation precision.** A gave one range per note. In the first A report, 14 of 15 ranges exactly matched the function from its definition through its final line. N14 was broader: it cited lines 94–105 for a function at 102–106, covering the holiday addition at 104–105 and omitting the final return. In the repeat, all 15 ranges exactly matched their functions. Both B reports attached a one- to three-line citation to each of the 45 claims. This citation-width comparison comes from [Claude’s follow-up review](https://github.com/kazooie64/tiny-factory/pull/15#issuecomment-7296751894) and a recount of the saved reports.

**Why A still earned 45/45.** The [scoring rule](README.md#score-the-reports) counts the explanation together with its cited code. For example, A’s N04 cites the full function at lines 25–30 but explains that nonpositive copies return zero *before* pack-size validation. The functions span only four to nine lines including the definition. In this fixture an explanation with a whole-function citation can demonstrate the same behavior as a citation to the individual deciding line. The identical scores do not establish that the formats give equally precise evidence.

**Other outcomes.** The first A report proposed moving N14, and gave behavioral citations without explicitly proposing moves for N03 and N08. In both B reports, N08 cites the reuse path at 57–58 and the draw increment inside the other path at 59–61. The explanation correctly identifies when drawing is skipped, and the draw claim is marked WRONG. All four reports caught the fee control. Across the four reports there were zero false behavioral flags, moves proposed for current pointers, open questions or explicit incomplete verdicts.

The four fresh sessions requested `gpt-6-luna` at xhigh through Codex CLI 0.172.0. The JSON event stream did not independently identify the served model. Each run used an ephemeral read-only session with user configuration ignored and received only the prepared brief, notes and line-numbered source as the experiment materials, all inline. No tool calls occurred. Usage comes from each completed turn, includes runtime context, and counts input and output once. Cached input was zero in all four runs. The linked responses contain the final reports; trailing whitespace was normalized.

The per-claim format used 529 more tokens in the first pair and 591 more on the repeat. Moving the target and reversing arm order together leaves their individual effects unknown. [Linden’s trial](../curator-code-notes.md) used Claude Haiku 5.5 on developer notes spanning [22 source files](https://github.com/kazooie64/tiny-factory/issues/11#issuecomment-7295414094). Here the model requested was GPT-6 Luna at xhigh, and each session received a single line-numbered source inline with no tool calls. A follow-up could put the deciding branch well away from the definition in a multi-file fixture and score citation precision separately from explanation correctness.
