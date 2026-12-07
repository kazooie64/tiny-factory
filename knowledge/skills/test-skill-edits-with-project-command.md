---
area: skills
verified_at: 956609f
sources: [CLAUDE.md, README.md, CONTRIBUTING.md]
origin: https://github.com/kazooie64/tiny-factory/issues/17
---

# In a checkout with the plugin installed, test skill edits with `/tiny-factory`

**Why.** `/tiny-factory` loads the skill from the working tree. `/tiny-factory:tiny-factory` loads the copy the plugin installed, so it ignores your uncommitted edits.

**Evidence.** `CLAUDE.md`, `README.md` and `CONTRIBUTING.md` each state the rule.

**Apply when.** A brief edits SKILL.md, a Claude agent file or an `agents/` brief and needs a run to test it.
