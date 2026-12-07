---
area: skills
verified_at: 956609f
sources: [.claude-plugin/plugin.json, .claude/skills/tiny-factory/SKILL.md, .agents/skills/tiny-factory/SKILL.md]
origin: https://github.com/kazooie64/tiny-factory/issues/17
---

# Change run and review rules in both skills in the same pull request

**Why.** Plugins don't load CLAUDE.md or AGENTS.md, so plugin users get the run rules only from the skill. The Claude skill had drifted: it lacked five rules the Codex skill had (members never merge or delegate, the retry count, the approve or reject step, verifying blockers, the final report table). [Plugin reference](https://code.claude.com/docs/en/plugins-reference.md)

**Evidence.** Compare the "Run and review" sections of `.claude/skills/tiny-factory/SKILL.md` and `.agents/skills/tiny-factory/SKILL.md`. `.claude-plugin/plugin.json` ships only the Claude skill folder and agent files.

**Apply when.** A brief changes run, review, retry, approval or final-report rules in either SKILL.md.
