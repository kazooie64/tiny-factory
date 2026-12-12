"""Estimate worksheet usage in thousands of tokens and optional native history in whole tokens."""

import argparse
import json
import os
from decimal import Decimal
from pathlib import Path

from runtime_forecast import forecast


D = Decimal
EFFORT = {name: D(value) for name, value in (
    ("low", "0.5"), ("medium", "0.75"), ("high", "1"),
    ("xhigh", "1.5"), ("max", "2.5"),
)}
# Worksheet price labels. GPT-6.3 Astra uses the Standard rates verified on 2026-12-11.
RATES = {
    "6.3-astra": (8, 40),
    "6.2-astra": (8, 40), "6.2-sol": (2, 10),
    "6.1-terra": (1, 5), "6.1-sol": (2, 10),
    "6-luna": (D("0.10"), D("0.50")), "6-astra": (10, 50),
    "6-sol": (2, 10),
}


def seat(value):
    label, sep, effort = value.rpartition(":")
    if not sep or not label or effort not in EFFORT:
        raise argparse.ArgumentTypeError("use price-label:effort, e.g. 6.2-sol:high")
    return label, EFFORT[effort]


def override(value):
    if value.lower() == "auto":
        return None
    count = int(value)
    if count < 0:
        raise argparse.ArgumentTypeError("use auto or a nonnegative integer")
    return count


def request(label, inputs, outputs):
    cost = None
    if label in RATES:
        input_rate, output_rate = RATES[label]
        if inputs > 272:
            input_rate *= 2
            output_rate *= D("1.5")
        cost = (inputs * input_rate + outputs * output_rate) / 1000
    return {"input_k": inputs, "output_k": outputs, "total_k": inputs + outputs,
            "usd": cost}


def total(rows):
    return {key: None if any(row[key] is None for row in rows)
            else sum(row[key] for row in rows) for key in rows[0]}


def estimate(reading, lead, members):
    n = len(members)
    label, effort = lead
    solo = request(label, 30 + n * reading, (6 + D("0.1") * n * reading) * effort)
    coordination = request(label, 30 + 3 * n, (6 + D("1.5") * n) * effort)
    reprompt = request(label, 3, D("1.5") * effort)
    seats = [request(model, D("1.1") * reading, D("0.1") * reading * level)
             for model, level in members]
    return {
        "price_source": "Uncached Standard API estimate (worksheet 2026-11-23, GPT-6.3 Astra verified 2026-12-11)",
        "solo": solo, "factory": total([coordination, *seats]),
        "solo_exceeds_worksheet_single_request_limit":
            solo["input_k"] > 922 or solo["output_k"] > 128,
        "factory_lead": coordination, "member_runs": seats, "lead_reprompt": reprompt,
        "increment_per_retry_by_seat": [total([reprompt, row]) for row in seats],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reading", type=int, choices=range(20, 201, 10), default=60)
    parser.add_argument("--lead", type=seat, required=True)
    parser.add_argument("--members", type=seat, nargs="+", required=True)
    parser.add_argument("--runtime-history", type=Path, metavar="RUNS_CSV",
                        help="add a workload forecast from completed native Codex runs")
    parser.add_argument("--sessions-dir", type=Path, default=Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "sessions")
    parser.add_argument("--steps", type=override, nargs="+", help="metered steps, lead then each member (auto uses history, 0 skips a seat)")
    parser.add_argument("--mean-input-tokens", type=override, nargs="+", help="full input per step for each seat, in whole tokens or auto")
    args = parser.parse_args()
    if len(args.members) not in (3, 4, 5):
        parser.error("choose 3, 4 or 5 members")
    result = estimate(args.reading, args.lead, args.members)
    for values in (args.steps, args.mean_input_tokens):
        if values is not None and (not args.runtime_history or len(values) != len(args.members) + 1):
            parser.error("overrides require --runtime-history and one value for the lead and each member")
    if args.runtime_history:
        result["worksheet_basis"] = "Single request per seat; excludes repeated runtime context."
        try:
            labels = [s[0] for s in [args.lead, *args.members]]
            result["runtime_forecast"] = forecast(args.runtime_history, args.sessions_dir, labels,
                                                  args.steps, args.mean_input_tokens)
        except (OSError, ValueError, KeyError) as exc:
            parser.error(str(exc))
    print(json.dumps(result, indent=2, default=float))


if __name__ == "__main__":
    main()
