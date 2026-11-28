"""Stage reviewed GitHub issue form responses and export accepted token reports."""

import argparse
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SUBMISSIONS = ROOT / "tracker/submissions"
OPTIONS = {
    "Runtime": ("codex", "claude-code", "openai-api", "anthropic-api", "other"),
    "Reasoning effort": ("unknown", "none", "minimal", "low", "medium", "high", "xhigh", "max", "ultra"),
    "Measurement scope": ("api-request", "reported-turn"),
    "Factory role": ("solo", "lead-plan", "lead-review", "lead-other", "worker", "worker-retry"),
}
COUNTS = {
    "Planned reading tokens": "planned_reading_tokens",
    "Total input tokens": "input_tokens",
    "Total output tokens": "output_tokens",
    "Cache read tokens": "cache_read_tokens",
    "Cache write tokens": "cache_write_tokens",
    "Reasoning tokens": "reasoning_tokens",
}
REQUIRED_COUNTS = {"input_tokens", "output_tokens"}
CONFIRMATION = "These are measured counts and I agree to include them in the public tracker."
FIELDS = [
    "schema_version", "issue_number", "submitted_at_utc", "runtime", "model_id",
    "reasoning_effort", "measurement_scope", "factory_role", *COUNTS.values(),
]


def form_responses(body):
    if not isinstance(body, str) or len(body) > 6000:
        raise ValueError("Expected a token tracker issue body of at most 6000 characters.")
    sections = re.split(r"^### (.+)$", body.replace("\r\n", "\n"), flags=re.MULTILINE)
    headings = {*OPTIONS, *COUNTS, "Model ID", "Public data confirmation"}
    labels = sections[1::2]
    if sections[0].strip() or len(labels) != len(headings) or set(labels) != headings:
        raise ValueError("Expected exactly one answer for every field in the token tracker issue form.")
    return {label: value.strip() for label, value in zip(labels, sections[2::2])}


def token_count(label, value, required):
    if not required and value in ("", "_No response_"):
        return None
    if not re.fullmatch(r"(0|[1-9][0-9]{0,9})", value):
        raise ValueError(f"{label} must be a whole number with no separators.")
    return int(value)


def stage_report(issue, number):
    labels = {label["name"] for label in issue.get("labels", [])}
    if issue.get("number") != number or issue.get("state") != "open" or "pull_request" in issue or "token-usage" not in labels:
        raise ValueError("Expected an open issue with the token-usage label.")
    parsed = form_responses(issue.get("body"))
    if parsed["Public data confirmation"] not in {f"- [{mark}] {CONFIRMATION}" for mark in ("x", "X")}:
        raise ValueError("The public data confirmation must be checked.")
    for label, choices in OPTIONS.items():
        if parsed[label] not in choices:
            raise ValueError(f"Choose a supported value for {label}.")
    model = parsed["Model ID"]
    if (not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:/@-]{0,95}", model)
            or "//" in model or model.lower().startswith(("sk-", "ghp_", "github_pat_"))):
        raise ValueError("Model ID must be a single model ID or alias of up to 96 characters.")
    counts = {
        column: token_count(label, parsed[label], column in REQUIRED_COUNTS)
        for label, column in COUNTS.items()
    }
    if counts["input_tokens"] + counts["output_tokens"] == 0:
        raise ValueError("At least one of the two token totals must be positive.")
    if (counts["cache_read_tokens"] or 0) + (counts["cache_write_tokens"] or 0) > counts["input_tokens"]:
        raise ValueError("Cache reads and writes together cannot exceed total input tokens.")
    if (counts["reasoning_tokens"] or 0) > counts["output_tokens"]:
        raise ValueError("Reasoning tokens cannot exceed total output tokens.")
    created_at = datetime.fromisoformat(issue["created_at"].replace("Z", "+00:00"))
    if created_at.tzinfo is None:
        raise ValueError("Expected a GitHub issue timestamp with a timezone.")
    return {
        "schema_version": 1, "issue_number": number, "submitted_at_utc": created_at.astimezone(timezone.utc).isoformat(),
        "runtime": parsed["Runtime"], "model_id": model,
        "reasoning_effort": parsed["Reasoning effort"],
        "measurement_scope": parsed["Measurement scope"],
        "factory_role": parsed["Factory role"], **counts,
    }


def write_csv(output, rows):
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def accepted_reports():
    csv_files = sorted(SUBMISSIONS.glob("*.csv"), key=lambda path: int(path.stem))
    for path in csv_files:
        with path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            rows = list(reader)
            if reader.fieldnames != FIELDS or len(rows) != 1:
                raise ValueError(f"Expected the tracker header and one row in {path.name}.")
            row = rows[0]
            if None in row or None in row.values() or row["issue_number"] != path.stem:
                raise ValueError(f"Invalid CSV row in {path.name}.")
            yield row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    prepare = modes.add_parser("prepare", help="Convert a GitHub issue JSON response to one CSV.")
    prepare.add_argument("issue_json", type=Path)
    prepare.add_argument("number", type=int)
    export = modes.add_parser("export", help="Combine accepted submissions into a CSV.")
    export.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        if args.mode == "prepare":
            if args.number <= 0:
                raise ValueError("Issue number must be positive.")
            issue = json.loads(args.issue_json.read_text(encoding="utf-8-sig"))
            write_csv(SUBMISSIONS / f"{args.number}.csv", [stage_report(issue, args.number)])
        else:
            if args.output.resolve().is_relative_to(SUBMISSIONS.resolve()):
                raise ValueError("Write the aggregate export outside the submissions directory.")
            write_csv(args.output, list(accepted_reports()))
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"Token tracker: {error}\n")


if __name__ == "__main__":
    main()
