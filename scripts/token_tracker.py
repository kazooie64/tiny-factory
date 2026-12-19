"""Stage reviewed GitHub issue form responses and export accepted token reports."""

import argparse
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SUBMISSIONS = ROOT / "tracker/submissions"
FACTORY_SNAPSHOT = ROOT / "tracker/factory-runs.csv"
FACTORY_REPORTS = ROOT / "tracker/factory-submissions"
FACTORY_ISSUE_TITLE = "[Factory token usage]"
FACTORY_MARKER = "<!-- tiny-factory-run:v1 -->"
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
MODEL_FAMILIES = ("gpt", "claude", "other", "unknown")
CONFIRMATION = "These are measured counts and I agree to include them in the public tracker."
V1_FIELDS = [
    "schema_version", "issue_number", "submitted_at_utc", "runtime", "model_id",
    "reasoning_effort", "measurement_scope", "factory_role", *COUNTS.values(),
]
FIELDS = [*V1_FIELDS[:4], "model_family", *V1_FIELDS[4:]]
RUN_COUNTS = [
    "member_count", "reading_tokens_per_member", "estimated_factory_tokens",
    "actual_tokens", "observed_tokens", "cached_input_tokens", "retries",
]
RUN_FIELDS = ["lead_model_family", "lead_model", "lead_effort", "measurement_status", *RUN_COUNTS]
FACTORY_FIELDS = ["runtime", *RUN_FIELDS]
FACTORY_REPORT_FIELDS = ["issue_number", *FACTORY_FIELDS]
MASTER_FIELDS = [
    "source", "issue_number", "measurement_scope", "factory_role", "runtime", "model_family",
    "model_id", "reasoning_effort", "measurement_status", "member_count", "planned_reading_tokens",
    "estimated_factory_tokens", "input_tokens", "output_tokens", "cache_read_tokens",
    "cache_write_tokens", "reasoning_tokens", "actual_tokens", "observed_tokens",
    "cached_input_tokens", "retries",
]


def form_responses(body):
    if not isinstance(body, str) or len(body) > 6000:
        raise ValueError("Expected a token tracker issue body of at most 6000 characters.")
    sections = re.split(r"^### (.+)$", body.replace("\r\n", "\n"), flags=re.MULTILINE)
    headings = {*OPTIONS, *COUNTS, "Model ID", "Public data confirmation"}
    labels = sections[1::2]
    actual = set(labels)
    if (sections[0].strip() or len(labels) != len(actual)
            or actual not in (headings, headings | {"Model family"})):
        raise ValueError("Expected exactly one answer for every field in the token tracker issue form.")
    return {label: value.strip() for label, value in zip(labels, sections[2::2])}


def token_count(label, value, required):
    if not required and value in ("", "_No response_"):
        return None
    if not re.fullmatch(r"(0|[1-9][0-9]{0,9})", value):
        raise ValueError(f"{label} must be a whole number with no separators.")
    return int(value)


def model_id(value):
    if (not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:/@-]{0,95}", value)
            or "//" in value or value.lower().startswith(("sk-", "ghp_", "github_pat_"))):
        raise ValueError("Model ID must be a single model ID or alias of up to 96 characters.")
    return value


def model_family(model, reported="unknown"):
    if reported not in MODEL_FAMILIES:
        raise ValueError("Choose a supported value for Model family.")
    identifier = model.lower().rsplit("/", 1)[-1]
    if identifier.startswith(("gpt-", "codex-")):
        inferred = "gpt"
    elif identifier.startswith("claude-"):
        inferred = "claude"
    else:
        return reported
    if reported not in ("unknown", inferred):
        raise ValueError("Model family conflicts with the model ID.")
    return inferred


def factory_issue_body(row):
    public = validate_factory_report({field: row[field] for field in FACTORY_FIELDS})
    payload = json.dumps(public, indent=2)
    return (
        f"{FACTORY_MARKER}\n\n{CONFIRMATION}\n\n"
        f"```json\n{payload}\n```\n"
    )


def validate_factory_report(row):
    if not isinstance(row, dict) or set(row) != set(FACTORY_FIELDS):
        raise ValueError("Expected only the factory usage tracker fields.")
    if row["runtime"] not in ("codex", "claude-code"):
        raise ValueError("Expected codex or claude-code as the runtime.")
    model = model_id(row["lead_model"])
    family = model_family(model, row["lead_model_family"])
    if row["lead_effort"] not in OPTIONS["Reasoning effort"]:
        raise ValueError("Invalid lead effort.")
    counts = {
        key: token_count(key, "" if row[key] is None else str(row[key]), False)
        for key in RUN_COUNTS
    }
    if not 0 <= (counts["member_count"] if counts["member_count"] is not None else -1) <= 5:
        raise ValueError("Member count must be between zero (solo) and five.")
    observed = counts["observed_tokens"]
    actual = counts["actual_tokens"]
    if observed is None or observed <= 0:
        raise ValueError("A shareable report requires positive observed token usage.")
    status = row["measurement_status"]
    if status == "complete":
        if actual != observed:
            raise ValueError("Complete usage requires matching actual and observed totals.")
    elif status != "partial" or actual is not None:
        raise ValueError("Partial usage has an observed total and leaves actual usage blank.")
    if (counts["cached_input_tokens"] or 0) > observed:
        raise ValueError("Cached input cannot exceed observed tokens.")
    return row | {"lead_model": model, "lead_model_family": family} | counts


def stage_factory_issue(issue, number):
    if (issue.get("number") != number or issue.get("state") != "open"
            or "pull_request" in issue or issue.get("title") != FACTORY_ISSUE_TITLE):
        raise ValueError("Expected an open factory usage issue.")
    body = issue.get("body")
    if not isinstance(body, str) or len(body) > 6000:
        raise ValueError("Invalid factory usage issue body.")
    wrapper = re.fullmatch(
        re.escape(f"{FACTORY_MARKER}\n\n{CONFIRMATION}\n\n```json\n") + r"(.+)\n```\n?",
        body.replace("\r\n", "\n").strip() + "\n",
        re.DOTALL,
    )
    if not wrapper:
        raise ValueError("Expected the sanitized factory report and public data confirmation.")
    return {"issue_number": number} | validate_factory_report(json.loads(wrapper[1]))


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
    model = model_id(parsed["Model ID"])
    family = model_family(model, parsed.get("Model family", "unknown"))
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
        "schema_version": 2, "issue_number": number, "submitted_at_utc": created_at.astimezone(timezone.utc).isoformat(),
        "runtime": parsed["Runtime"], "model_family": family, "model_id": model,
        "reasoning_effort": parsed["Reasoning effort"],
        "measurement_scope": parsed["Measurement scope"],
        "factory_role": parsed["Factory role"], **counts,
    }


def write_csv(output, rows, fields=FIELDS):
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def accepted_reports():
    csv_files = sorted(SUBMISSIONS.glob("*.csv"), key=lambda path: int(path.stem))
    for path in csv_files:
        with path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            rows = list(reader)
            if reader.fieldnames not in (V1_FIELDS, FIELDS) or len(rows) != 1:
                raise ValueError(f"Expected the tracker header and one row in {path.name}.")
            row = rows[0]
            if None in row or None in row.values() or row["issue_number"] != path.stem:
                raise ValueError(f"Invalid CSV row in {path.name}.")
            version = "1" if reader.fieldnames == V1_FIELDS else "2"
            if row["schema_version"] != version:
                raise ValueError(f"Invalid schema version in {path.name}.")
            if version == "1":
                row["schema_version"] = "2"
                row["model_family"] = model_family(model_id(row["model_id"]))
            yield row


def factory_run_rows(source):
    """Project only approved metrics and model metadata from the private run ledger."""
    with source.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required_fields = set(RUN_FIELDS) - {"lead_model_family"}
        if not required_fields.issubset(reader.fieldnames or []):
            raise ValueError("Input CSV is missing required factory run fields.")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"Malformed factory run at line {reader.line_num}.")
            status = row["measurement_status"].strip().lower()
            if status not in ("complete", "partial"):
                continue
            model = model_id(row["lead_model"].strip())
            family = model_family(model, row.get("lead_model_family", "").strip().lower() or "unknown")
            effort = row["lead_effort"].strip().lower() or "unknown"
            if effort not in OPTIONS["Reasoning effort"]:
                raise ValueError(f"Invalid lead effort at line {reader.line_num}.")
            counts = {key: token_count(key, row[key], False) for key in RUN_COUNTS}
            if status == "complete" and counts["actual_tokens"] is None:
                raise ValueError(f"Complete run at line {reader.line_num} is missing actual tokens.")
            if status == "partial":
                counts["actual_tokens"] = None
            run = {
                "lead_model_family": family, "lead_model": model,
                "lead_effort": effort, "measurement_status": status, **counts,
            }
            # Hold exported rows to the same rules as finished runs and issue reports, so one
            # invalid complete or partial row stops the export instead of reaching the snapshot.
            # The ledger has no runtime column; "codex" only satisfies the validator's field set.
            try:
                validate_factory_report({"runtime": "codex", **run})
            except ValueError as error:
                raise ValueError(f"Invalid factory run at line {reader.line_num}: {error}") from None
            yield run


def master_factory_row(row, source):
    return {
        "source": source, "issue_number": row.get("issue_number"),
        "measurement_scope": "factory-run", "runtime": row.get("runtime"),
        "model_family": row["lead_model_family"], "model_id": row["lead_model"],
        "reasoning_effort": row["lead_effort"], "measurement_status": row["measurement_status"],
        "planned_reading_tokens": row["reading_tokens_per_member"],
        **{key: row[key] for key in RUN_COUNTS if key != "reading_tokens_per_member"},
    }


def master_rows():
    for row in factory_run_rows(FACTORY_SNAPSHOT):
        yield master_factory_row(row, "seed")
    for row in accepted_reports():
        public = {key: value for key, value in row.items() if key in MASTER_FIELDS}
        yield public | {"source": "request-report", "measurement_status": "complete"}
    for path in sorted(FACTORY_REPORTS.glob("*.csv"), key=lambda item: int(item.stem)):
        with path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            rows = list(reader)
            if reader.fieldnames != FACTORY_REPORT_FIELDS or len(rows) != 1:
                raise ValueError(f"Expected one factory report in {path.name}.")
        row = rows[0]
        if (None in row or None in row.values() or row.pop("issue_number") != path.stem):
            raise ValueError(f"Invalid factory report in {path.name}.")
        yield master_factory_row(validate_factory_report(row) | {"issue_number": path.stem}, "factory-report")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    prepare = modes.add_parser("prepare", help="Convert a GitHub issue JSON response to one CSV.")
    prepare.add_argument("issue_json", type=Path)
    prepare.add_argument("number", type=int)
    export = modes.add_parser("export", help="Combine accepted submissions into a CSV.")
    export.add_argument("output", type=Path)
    runs = modes.add_parser("export-runs", help="Export a shareable snapshot of a local factory ledger.")
    runs.add_argument("source", type=Path)
    runs.add_argument("output", type=Path)
    master = modes.add_parser("master", help="Generate the combined public master tracker.")
    master.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        if args.mode == "prepare":
            if args.number <= 0:
                raise ValueError("Issue number must be positive.")
            issue = json.loads(args.issue_json.read_text(encoding="utf-8-sig"))
            if issue.get("title") == FACTORY_ISSUE_TITLE:
                path = FACTORY_REPORTS / f"{args.number}.csv"
                write_csv(path, [stage_factory_issue(issue, args.number)], FACTORY_REPORT_FIELDS)
            else:
                path = SUBMISSIONS / f"{args.number}.csv"
                write_csv(path, [stage_report(issue, args.number)])
            print(path.relative_to(ROOT).as_posix())
        elif args.mode == "export":
            if args.output.resolve().is_relative_to(SUBMISSIONS.resolve()):
                raise ValueError("Write the aggregate export outside the submissions directory.")
            write_csv(args.output, list(accepted_reports()))
        elif args.mode == "export-runs":
            if args.output.resolve().is_relative_to(SUBMISSIONS.resolve()):
                raise ValueError("Write the factory run snapshot outside the submissions directory.")
            write_csv(args.output, list(factory_run_rows(args.source)), RUN_FIELDS)
        else:
            if any(args.output.resolve().is_relative_to(folder.resolve()) for folder in (SUBMISSIONS, FACTORY_REPORTS)):
                raise ValueError("Write the master CSV outside the submission directories.")
            write_csv(args.output, list(master_rows()), MASTER_FIELDS)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"Token tracker: {error}\n")


if __name__ == "__main__":
    main()
