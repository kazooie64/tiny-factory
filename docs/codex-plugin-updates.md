# Codex skill updates

The repository is a Git marketplace with one plugin. The marketplace entry packages the root so the Codex skill, calculator, forecast fixtures, curator guide and tracker ship together. A checkout and a marketplace install use the same skill source in `.agents/skills/tiny-factory/`. The marketplace follows the configured Git branch. A merged skill or helper change needs no separate release or version bump. The CLI may display the installed package version as `local`.

## Refreshing an open conversation

The installed skill is a stable entry point. On each factory turn it resolves its installed package and reads the current workflow. Codex uses the installed skill path from its own picker. The Claude selector looks for an active project or local marketplace install, then a user marketplace install, then the plugin root above Claude's loaded skill base directory. The Python loader makes a content-addressed local snapshot under `~/.tiny-factory/skill-bundles/` or a private temporary directory if the home cache is read-only. It retries when files change during a read. The lead uses the snapshot's instructions, helper paths and role briefs for that turn and passes the briefs at dispatch. Claude Code's curator agent keeps its read-only tool list.

The first upgrade from the old full-text skill requires reselecting it once in an existing conversation. The stable entry point can then resolve subsequent installed revisions. It follows the installed package, so while the client's background download is still pending the last installed bundle is eligible. An explicit refresh before a CLI launch can close that window. Compacted-conversation pickup is still pending verification. [Windows experiments and tradeoffs](https://github.com/kazooie64/tiny-factory/issues/17)

In the Windows Claude Code probe, desktop-started sessions skipped the CLI updater. The loader can pick up a revision only after the client installs it. [Claude Code test notes](https://github.com/kazooie64/tiny-factory/issues/17#issuecomment-7471474033)

Claude Desktop can pass its managed package directly to a Code session. The CLI may list a stale `tiny-factory@synced` copy instead. The selector uses the loaded skill's base directory for a Desktop fallback. The Windows Desktop probe used that package and picked up the updated instructions, helper and live worker brief in an open conversation. Its install path stayed the same. Updates arrived on roughly hourly full syncs. [Desktop probe and correction](https://github.com/kazooie64/tiny-factory/issues/17#issuecomment-7508459410)

The CLI also syncs claude.ai plugins on its own, into `~/.claude/plugins/synced/`. Each update lands in a new folder beside the one an open chat is using: `name`, then `name~g2`, `name~g3` and so on. The bucket's `manifest.json` records the current generation. When the loaded base is under `plugins/synced/`, the selector reads that manifest and uses the current folder, so an open chat picks up the new instructions, helper and briefs. Chats opened before this selector change keep their original stub and need one fresh start.

A Windows Codex app-server probe used the packaged loader, delayed the marketplace download, and checked the same conversation before and after pickup. Afterward, the native worker's first request carried the new brief. The model endpoint was a local stand-in, so the probe checked which brief Codex sent.

## What the original marketplace update test exercised

On Windows with Codex CLI 0.172.0, the test registered an isolated Git marketplace served over loopback and installed the plugin into an empty `CODEX_HOME`. The working project was an unrelated empty directory. Both revisions had distinguishable skill instructions and an executable Python helper. A local test endpoint captured the skill text Codex sent for each turn, so the check used no model credits.

| Action | Observed result |
| --- | --- |
| Select the plugin skill in a fresh conversation on revision 1 | Codex included the v1 instructions in the model request. The installed helper printed v1. |
| Push revision 2 to the tracked branch and start the Codex app-server normally | Codex refreshed the installed package in the background. No update command, version bump or marketplace toggle was used. |
| Select the skill in a fresh conversation after pickup | The request contained the v2 instructions and the installed helper printed v2. |
| Resume the first conversation and continue without selecting the skill | The model request still contained the original v1 instructions from history. |
| Select the plugin skill again in that conversation | The request contained the new v2 instructions after the original v1 instructions. |
| Add a customized standalone skill with the same name | The picker API listed both names. The personal copy kept its contents and the qualified plugin entry resolved to v2. |
| Run the bundled calculator and tracker | The calculator produced solo and factory estimates from the unrelated working directory. The tracker started and finished a synthetic run in a disposable user home. |

The helper checks ran Python against the skill path returned by Codex. The conversation checks used the actual app-server protocol with a local stand-in for the model. Desktop UI behavior, compacted conversations and other operating systems were outside this test. Startup checks run in the background, so a conversation opened immediately can precede update pickup.

## Repeat the release check

1. In a disposable Git remote with this branch’s manifests, add a unique marker to the skill instructions and a helper that prints a matching marker. Commit both to a test branch.
2. Use a disposable `CODEX_HOME` and register the remote with `codex plugin marketplace add <git-url> --ref <test-branch>`. Install with `codex plugin add tiny-factory@tiny-factory`. Open an unrelated project, select the qualified skill, and verify both markers. Save the conversation for the resume check.
3. Change both markers and push to the same branch. Start Codex normally and let its background check run. In a fresh conversation, select the skill and verify the new instructions and helper. Run the resume checks in the table using the original conversation.
4. Keep synthetic markers on the disposable remote. Run `python -m unittest discover -s tests` in the checkout to check the shipped manifest, estimator and tracker.
