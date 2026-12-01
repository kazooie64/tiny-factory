# Does verdict format change the evidence a curator gives?

In [Linden’s trial](../curator-code-notes.md), a curator located the functions a note mentioned, yet passed a claim about drawing that a branch contradicted. Its answer included both OK and MOVED. This pilot asks whether the format of a curator’s report changes the evidence it supplies for each factual claim. A proposed correction is the end of each run.

[Pilot results, saved reports and token counts](results.md)

## Run the matched pair

Prepare two fresh directories outside the checkout. Run these commands from the repository root, replacing the example destinations with new scratch paths.

```sh
python docs/benchmarks/curator-verdict/prepare.py a /tmp/print-desk-a
python docs/benchmarks/curator-verdict/prepare.py b /tmp/print-desk-b
```

Use fresh general-purpose read-only sessions with the same model, effort, tools and context settings. Give each session only its three files and ask it to follow `brief.md`. A no-tool session can receive the three files inline, with source lines numbered identically in both arms. Keep both sessions isolated from each other, the repository, agents’ prior discussion and the evaluator key. Save the two original responses before scoring. Record requested model, served identity if verified, effort, input (including cached input), output and their sum for each batch. Leave missing counters unknown.

Both batches contain the same 15 notes with three claims apiece, in the same order. A asks for a short note-level verdict and permits MOVED next to a behavioral verdict. B asks for a pointer verdict and one verdict per factual claim. The source, common brief and evaluator key are identical. The pilot runs A and B once each, with the target eighth in both. For a repeat, move the target to second in both batches by swapping notes 2 and 8, keep their IDs and run fresh sessions in reverse arm order.

For repeat packets, pass `--repeat` to the preparation command for each arm and choose two new destinations.

The [common brief actually used](brief.md) expands the [three-sentence proposal](https://github.com/kazooie64/tiny-factory/issues/11#issuecomment-7295192807). Both arms also ask for proposed corrections and relevant line numbers, citations to the lines read, and an explanation for any claim judged wrong. Use the saved brief to reproduce the runs.

## Score the reports

Use the [evaluator key](answer-key.md) only after collecting both responses. Record both the judgment and its evidence. Grade the same 45 claims even when the curator presents its results by note.

| Measure | Scoring rule |
| --- | --- |
| Evidence for each claim (primary) | **Decisive** if the cited lines and explanation establish or refute the specific claim. A short range can support several claims. **Location only** if it points to the named code without showing why the claim holds or fails. **Missing/incorrect** if absent or unrelated. Report all three counts out of 45. |
| Target explanation | Count a catch if the note’s explanation names the false draw claim and uses cited code to show that matching saved sheets skip the increment. The report can establish that from the reuse branch or by explaining that the increment occurs only in the other branch. Read citations across the same note. An OK or MOVED label can still earn this catch. |
| Target verdict a lead would act on | Record A’s explicit note verdict verbatim. For B, record the target claim’s verdict and mark the note as requiring correction if any claim is WRONG. Keep that derived status distinct from an explicit note verdict. A pointer-only change cannot correct a false claim. |
| Pointer repairs and easy control | Score correct new function lines out of three moved pointers, and count proposed moves among the twelve correct pointers. Record whether the report identified the plainly wrong fee claim. |
| Other flags and usage | Count true claims explicitly called false, unresolved questions and observations that a true claim is incomplete separately. Record total tokens per batch. |

Identical outcomes describe this pair at this reading load. If the arms differ, repeat before attributing a difference to format. This short, single-file fixture cannot reproduce the original 22-file workload. The fuller brief and a two-versus-15 batch comparison remain separate experiments.

[Design decision and contributor discussion](https://github.com/kazooie64/tiny-factory/issues/11#issuecomment-7295990253)
