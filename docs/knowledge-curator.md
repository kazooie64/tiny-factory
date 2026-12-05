# Knowledge curator

Use a curator when several work orders depend on the same body of knowledge. An astronomy group might keep an observing handbook, an author might keep a story bible, and an automation team might keep a field dictionary in a wiki. Each chooses its own sources and approval owner.

## Set up a collection

During setup, the lead offers curation and confirms the collection, sources, curator model and effort, and when to run a batch. Choose a model and effort that recover known mistakes from examples of your own work. Small curators can omit a sourced correction even when every edit they propose is valid. Luna missed gaps at some efforts in our replay. Haiku 5.5 recovered all 12 on the same fixture. [Compare the measured results](benchmarks/curator-comparison.md)

The curator sits outside the three to five member seats. Estimate its call separately. It can run after a slot frees up. Anyone can request a batch by saying “curate the pending handoffs for this collection.”

The default working folder is inside the user's home directory at `~/.tiny-factory/knowledge/<collection>/`. Pick a unique collection name for each project or client. Confirm the resolved path on first use. The user can choose a different private folder and an existing knowledge destination. Create folders on first use. Local files work with any client that can read and write Markdown.

| Location | What goes there | Who writes it |
| --- | --- | --- |
| `collection.md` | Project identity, allowed sources, canonical KB destination, owner, curator choice and batch cadence | Lead and user at setup |
| `inbox/<run-id>.md` | A short summary per member, gap flags, failed checks and human corrections | Lead, after review |
| `proposals/<batch-id>.md` | Sources, suggested edits, open questions and decisions | Curator drafts, owner decides |
| `kb/` or the user's selected destination | Approved, reusable knowledge | Lead or authorized maintainer after approval |

On later runs, open the collection settings and verify the project and destination before adding a handoff. Use unique run and batch IDs. On retry, update the same record. Keep evidence in its original place and link to the smallest relevant excerpt the curator may read. Keep private handoffs in this collection and send only the existing allowlisted metrics to the public token tracker. Approved lessons from real runs on this repository can go into the repo-level [knowledge/](../knowledge/README.md) folder through a reviewed pull request. Private handoffs, proposals and drafts stay in the collection and are never committed.

## From finished work to reusable knowledge

1. **Return the work.** Each member sends the deliverable and its checks directly to the selected lead. Add an optional gap flag when a rule is missing, contradicted or unclear. Include what happened and the source to check. An ordinary successful handoff still gets a one-line summary.
2. **Review the deliverable.** The lead accepts it or sends a specific revision to its author. With curation enabled, the lead records the short summaries, failed checks and human corrections in the inbox. Delivery can finish while the knowledge batch is pending.
3. **Investigate a batch.** Start an independent curator with the pending inbox entries, relevant current KB entries, and access to the agreed sources. Group duplicates by topic. Verify each proposed change against the current authority. Check the claim, not only the pointer: if the source still backs the entry and only moved, propose the new pointer; if the behavior changed, flag the entry itself. Updating a line number on an unchecked claim stamps a wrong entry as verified. If sources disagree or access is missing, record an open question. Keep one-off preferences local to their task. For a changing value, record where to look it up. The curator's only output is a proposal.
4. **Decide and apply.** Show the owner each proposed edit, its source and exact destination. Record approval or rejection per edit. Before applying an approved edit, re-read the destination. If it has changed since the proposal, bring the revised edit back for review. Use a normal reviewed PR for a Git-backed KB when required. For this repository, the destination is `knowledge/<area>/<slug>.md` in a pull request. For a notebook, wiki or database, use its authorized editor or give the owner a paste-ready patch. Verify the saved value and record its link or revision. Keep unconfirmed writes pending.
5. **Reuse it.** On the next related order, the lead includes the relevant approved entries in member briefs. Track which inbox records a batch covers, carry open questions forward, and skip edits already applied. For work on this repository, include the relevant entries from `knowledge/`. Report the collection path, proposal location, and destination that actually changed.

### Entries that describe code

The risky entry is the one whose pointer still works. Suppose a handbook says "`queue_write()` (store.rs:210): a failed write is tried again on the next tick." The function is on that line and has not changed. Its caller now advances the timer before it writes, so a failed write waits for the next full interval. Reading only the function makes the entry look right. Reading the caller shows it is wrong, and "I need to check the caller" is a good answer; a clean pass is the miss.

When a collection holds entries like this, plant one false entry of each kind before trusting a curator with it: a wrong value beside a working pointer, and a true function with a changed caller. Plant them in a disposable copy or a test fixture, never in the live knowledge base, and discard the copy after scoring. Score the curator on what it flags and on what it passes. [One trial on real notes](benchmarks/curator-code-notes.md) A third kind hides inside the named function: a branch that skips what the entry says always happens. [A small fixture](benchmarks/curator-pointer-claim.md) covers it.

### Example from a fiction project

A continuity reader returns a finished chapter check and mentions that the story bible calls a river *Westmere* while the approved map labels it *Glasswater*. The lead reviews the chapter. Later, the curator checks the map edition, proposes changing that single entry and cites the map. Once the author approves, the maintainer updates the story bible. The next chapter brief uses *Glasswater*.

This adapts the worker-flag and independent-curator loop described in [LangChain's knowledge factory](https://www.langchain.com/blog/knowledge-factory).
