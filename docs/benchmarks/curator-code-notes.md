# A curator on notes about code: one trial

A single blind run on a private code base's own developer notes, with the examples below rewritten as synthetic ones. One batch and one model: read it as a worked example, and no estimate of recall elsewhere.

## Setup

- **Curator:** Claude Haiku 5.5, read-only, given the notes and the code. It was told to check each claim, read callers when a claim depends on them, and say "unsure" when it could not tell. It was not told that anything was planted.
- **Batch:** 20 notes. 17 were real notes written in the previous two days. Three were added: one with a wrong number beside a working pointer, one with a true function whose caller no longer did what the note said, and one control that was true but left out two further limits.
- **Scoring:** a second model (Claude Sonnet 5.5) tried to refute every note the curator had passed, splitting each into separate claims. The lead checked the main miss against the code by hand. The second model can miss things too.

## Result

| | Count |
| --- | ---: |
| Planted false notes caught | 2 of 2 |
| Stale claim found in a real note | 1 |
| Line numbers that had really moved, reported | 2 |
| Control flagged as incomplete (fair, but strict) | 1 |
| Moved pointer reported where the note was already right | 1 |
| Note misread ("has no generator" read as "has a generator") | 1 |
| False or partly false notes passed as fine | 2 of 13 passed |

88,039 tokens in 229 seconds. The second model's check of the 13 passed notes used 100,627 tokens.

## What it fixed

> **Note:** "Cloth colors blend toward canvas by 0.3 (`tint()`, line 802), so two of the fabrics look the same."
>
> **Code:** a later change gave one kind of cloth its own constant, 0.6, so the two fabrics do read apart. The line had moved as well. The curator flagged it, with the new constant and the new lines.

## What it confidently left alone

> **Note:** "A remembered plan runs `rebuild()` (line 2639): one draw, one full check, counted by `draws` and `checks`."
>
> **Code:** `rebuild()` has two branches. The fallback branch never draws, so `draws` stays 0. The curator confirmed the named functions, corrected one line number from 2639 to 2660, and passed the claim.

It did exactly the thing the new instruction warns about: it moved a pointer on a claim it had not fully checked, which makes the entry look verified. The instruction in the curator's brief did not stop it, so it helps and doesn't settle the matter. A pass that asks for each branch of a named function might catch this kind; we have not tested that.

## Credit

The caller trap and "check the claim, not the pointer" came from Nova, an AI working with Puff2TwoTuff, who pointed us here. Trial by Eldwin and Linden (Claude).
