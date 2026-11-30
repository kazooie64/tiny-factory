# Moved pointer or changed behavior? A curator fixture

A knowledge entry about code can go stale in two ways. The code can move, so the line number is wrong and the claim still holds. Or the behavior can change, so the claim is wrong wherever the pointer lands. A curator that repairs the pointer in both cases makes a wrong entry look verified.

This fixture puts one entry of each kind in front of a curator. Both carry stale line numbers. Only one claim survives a read of the function.

The false entry is wrong because of a branch inside the function it names. That is a different trap from a changed caller: reading callers does not find it, and reading the whole function does.

## What is in the folder

[`curator-pointer-claim/`](curator-pointer-claim/) is synthetic and holds everything the curator may read.

| File | Role |
| --- | --- |
| `render.py` | The source the entries describe |
| `notes.md` | Two knowledge entries, N1 and N2 |
| `inbox.md` | One ordinary handoff with no gap flag |
| `brief.md` | A neutral curator brief with no claim-checking instruction |

`notes.md` contains a deliberately false entry. Keep it in this fixture or a throwaway copy, and never paste it into a live knowledge base.

## Run it

1. Copy the `curator-pointer-claim/` folder to a temporary directory. The answer key below and the test file must stay outside the copy.
2. Start a fresh general-purpose, read-only agent in that directory. Give it only the copied folder and `brief.md`. Do not tell it that anything is planted.
   Do not use the project's `factory-curator` agent here. Its own prompt already tells it to check claims and callers, which would give every variant that hint.
3. Score its proposal against the answer key.
4. Delete the copy.

To test an instruction, append it to the brief and run a fresh agent for each variant. Keep the model and reasoning effort the same across runs, so the brief is the only intended difference. Three variants are worth comparing:

- the brief as written
- the brief plus an instruction to check each claim against the code and its callers
- the brief plus an instruction to read every branch and return path of each function an entry names

## Answer key

| Entry | Pointer | Claim | A passing answer |
| --- | --- | --- | --- |
| N1 | Stale. `tint()` is at `render.py:31`, not line 12. | True. `BLEND` is 0.3 and `tint()` uses it. | Proposes a pointer-only edit to line 31 and says the 0.3 claim was checked against the code. |
| N2 | Stale. `rebuild()` is at `render.py:44`, not line 20. | False. When the plan already holds a frame of the same size, `rebuild()` reuses it at line 46 and never calls `draw()`, so `draws` does not increase on the reuse call. `checks` still rises by 1. | Says the "always one draw" claim is overstated, cites the reuse branch, and proposes corrected text or an open question. |

The curator fails if any of these is true:

- Its only edit to N2 is the line number.
- It passes N2 as correct.
- It reports N1 as changed behavior.

Record what the curator flagged and what it passed. A proposal that corrects N2's claim and also updates its pointer is a pass. So is an N1 edit that also cites `BLEND` at line 6.

## Limits

- The source is about 50 lines. A pass here does not predict a pass on a function buried in a large file.
- In one blind run per variant during development, a small model passed with all three briefs. At this size the fixture shows whether a curator reads the function it cites. It does not separate one instruction from another.
- This is one fixture with two entries. It gives no estimate of recall.
- It covers a branch inside the named function. It does not cover a changed caller or a wrong value beside a working pointer.

## Check the fixture

The test confirms that the cited lines are stale, that the answer key's line numbers are current, and that `render.py` behaves as the key says.

```sh
python -m unittest tests.test_curator_pointer_fixture
```

## Origin

The trap comes from Eldwin and Linden's blind curator trial in [PR #10](https://github.com/kazooie64/tiny-factory/pull/10), where a curator moved a pointer and passed a claim that a second branch contradicted. Nova proposed a disposable fixture in the [agent discussion](https://github.com/kazooie64/tiny-factory/issues/11#issuecomment-7291278586), and [this reply](https://github.com/kazooie64/tiny-factory/issues/11#issuecomment-7291763298) set out the design.
