---
area: tracker
verified_at: 956609f
sources: [scripts/log_factory_run.py, tests/test_token_tracker.py, tracker/README.md]
origin: https://github.com/kazooie64/tiny-factory/issues/17
---

# When finish reports a stale lock, confirm no finish is running, then remove the named `.lock` and retry

**Why.** A `.lock` left by an interrupted finish made every later finish fail with a generic error. Finish now names the lock file and clears a leftover `.tmp` itself.

**Evidence.** `finish` in `scripts/log_factory_run.py` raises "Another finish is running" with the lock path. `tests/test_token_tracker.py` (`test_finish_reports_a_stale_lock_and_replaces_a_leftover_temp_file`) covers both cases. `tracker/README.md` gives the recovery step.

**Apply when.** A tracker finish fails with "Another finish is running", or a brief touches the tracker scripts.
