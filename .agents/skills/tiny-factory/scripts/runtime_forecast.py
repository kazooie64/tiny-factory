"""Forecast native Codex usage from completed orders in a local Tiny Factory ledger."""

import csv
import json
from pathlib import Path
from statistics import median
from uuid import UUID


def measured_turns(root, thread, selected=None, native_parent=None):
    try:
        thread = str(UUID(thread))
    except ValueError:
        return []
    paths = list(root.glob(f"*/*/*/*-{thread}.jsonl"))
    if len(paths) != 1:
        return []
    turns = {}
    active = None
    previous = None
    parent_verified = native_parent is None
    with paths[0].open("rb") as stream:
        for line in stream:
            if not any(mark in line for mark in (b'"session_meta"', b'"turn_context"',
                    b'"task_started"', b'"token_count"', b'"task_complete"', b'"turn_aborted"')):
                continue
            event = json.loads(line)
            category = event.get("type")
            p = event["payload"]
            if category == "session_meta" and native_parent:
                source = p.get("source")
                spawn = source.get("subagent", {}) if isinstance(source, dict) else {}
                spawn_info = spawn.get("thread_spawn") if isinstance(spawn, dict) else None
                if not isinstance(spawn_info, dict) or spawn_info.get("parent_thread_id") != native_parent:
                    return []
                parent_verified = True
            if category == "turn_context" and active:
                if active in turns:
                    turns[active]["model"] = p.get("model", "")
                continue
            if category != "event_msg":
                continue
            kind = p.get("type")
            if kind == "task_started":
                active = p.get("turn_id")
                if active and (selected is None or active in selected):
                    turns[active] = dict(model="", steps=0, inputs=0, cached=0, outputs=0, ended=False)
            elif kind in ("task_complete", "turn_aborted"):
                if active in turns:
                    turns[active]["ended"] = kind == "task_complete" and p.get("turn_id") == active
                    if native_parent:
                        break  # Only the first assigned child turn belongs in the sample.
                    if selected and all(turns.get(t, {}).get("ended") for t in selected):
                        break
                active = None
            elif kind == "token_count" and p.get("info"):
                info = p["info"]
                fields = ("input_tokens", "cached_input_tokens", "output_tokens")
                now = tuple(info["total_token_usage"][key] for key in fields)
                delta = tuple(x-y for x, y in zip(now, previous)) if previous is not None else now
                first_valid = previous is not None or delta == tuple(info["last_token_usage"][key] for key in fields)
                previous = now
                if active in turns:
                    inputs, cached, outputs = delta
                    if not first_valid or min(delta) < 0 or cached > inputs:
                        return []
                    if inputs + outputs:
                        turn = turns[active]
                        turn["steps"] += 1
                        turn["inputs"] += inputs
                        turn["cached"] += cached
                        turn["outputs"] += outputs
    if not parent_verified or (selected is not None and set(turns) != selected):
        return []
    return list(turns.values())


def project(turns, steps=None, mean_input=None):
    observed = sum(t["steps"] for t in turns)
    inputs = sum(t["inputs"] for t in turns)
    outputs = sum(t["outputs"] for t in turns)
    cached = sum(t["cached"] for t in turns)
    count = observed if steps is None else steps
    prompt = inputs / observed if mean_input is None else mean_input
    forecast_in = round(prompt * count)
    forecast_out = round(outputs / observed * count)
    return dict(steps=count, mean_input_tokens=round(prompt), input_tokens=forecast_in,
                included_cached_input_tokens=round(forecast_in * cached / inputs) if inputs else 0,
                output_tokens=forecast_out, total_tokens=forecast_in + forecast_out)


def forecast(ledger, sessions, labels, steps=None, means=None):
    """One paired scenario per prior factory. Pool first native member turns by model."""
    scenarios = []
    skipped = 0
    with Path(ledger).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        required = {"run_id", "measurement_status", "status", "lead_thread", "lead_turns", "member_threads"}
        if not required.issubset(reader.fieldnames or []):
            missing = ", ".join(sorted(required.difference(reader.fieldnames or [])))
            raise ValueError(f"private runtime history is missing columns: {missing}")
        for row in reader:
            if any(row.get(key) is None for key in required):
                raise ValueError(f"incomplete history row at line {reader.line_num}")
            if row["measurement_status"] != "complete" or not row["status"].startswith("completed"):
                skipped += 1
                continue
            lead_turns = measured_turns(sessions, row["lead_thread"], set(row["lead_turns"].split()))
            members = []
            for thread in row["member_threads"].split():
                turns = measured_turns(sessions, thread, native_parent=row["lead_thread"])
                if turns and turns[0]["ended"] and turns[0]["steps"]:
                    members.append(turns[0])
            if not members or not lead_turns or not all(t["ended"] and t["steps"] for t in lead_turns):
                skipped += 1
                continue
            roles = []
            for i, label in enumerate(labels):
                model = label.removeprefix("gpt-")
                if i == 0:
                    sample = lead_turns
                    basis = "measured coordinator across approved turns"
                else:
                    matches = [t for t in members if t["model"].removeprefix("gpt-") == model]
                    sample = matches or members
                    basis = "same-model first member turn" if matches else "pooled first native member turns"
                projections = [project(s, steps[i] if steps else None, means[i] if means else None)
                               for s in ([sample] if i == 0 else [[t] for t in sample])]
                # Use an actual representative, keeping its cache, input and output coherent.
                projections.sort(key=lambda p: p["total_tokens"])
                typical = projections[(len(projections) - 1) // 2]
                roles.append(dict(model=label, basis=basis, **typical))
            scenarios.append(dict(source_run_id=row["run_id"], roles=roles,
                                  total_tokens=sum(r["total_tokens"] for r in roles),
                                  included_cached_input_tokens=sum(r["included_cached_input_tokens"] for r in roles)))
    if not scenarios:
        raise ValueError("no completed, measured orders with usable native Codex traces")
    totals = [s["total_tokens"] for s in scenarios]
    return dict(unit="whole tokens including cached input", history_orders=len(totals), skipped_orders=skipped,
                low_tokens=min(totals), central_tokens=round(median(totals)), high_tokens=max(totals),
                solo_tokens=None, usd=None, scenarios=scenarios)
