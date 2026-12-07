# Build a custom interactive factory

The [Sites export](../site/index.html) has a three-to-five-member slider. The local builder uses that same simulator and adds a configurable title, roster, and starting team size. It produces one standalone HTML file.

Run from the project root with Python 3:

```sh
python scripts/build_factory.py examples/large-factory.json build/large-factory.html
```

Open `build/large-factory.html` in your browser. Adjust the team slider, then choose models and effort on each card. The included example starts with 12 members. Copy the example JSON to define 3–30 ordered roles and set `initial_team_size` anywhere from 3 to the number of listed members. Use a new output filename for each build. The stock work order and scripted review demonstrate the CSV export flow.

## Turn the design into a real work order

| Size | Suggested setup |
| --- | --- |
| Tiny, 3–5 members | Give the lead a work order, clear acceptance checks, and a budget. Assign one deliverable per worker. |
| Medium, 6–10 members | Group independent tasks into waves. Hand accepted outputs to dependent workers and compare aggregate estimates with real usage. |
| Large, 11+ members | Organize multiple teams around distinct outputs. Give each team a lead and designate one integration lead for dependencies, combined checks and final human review. |

Start with the [agent briefs](../agents/README.md). Check the live session’s model access and concurrency limit. Use waves or explicit handoffs to fit that limit. The [Codex skill](../.agents/skills/tiny-factory/SKILL.md) and the [Claude Code skill](../.claude/skills/tiny-factory/SKILL.md) each staff 3–5 members per factory. For a large job, run that pattern per team and account for the extra reviews and handoffs in your estimate. The HTML models a single lead and counts simulated usage. It makes no model calls.
