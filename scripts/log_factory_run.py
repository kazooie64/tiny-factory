"""Record a factory run locally and optionally queue measured usage for public review."""

import argparse
import csv
import os
from pathlib import Path
import re
import shutil
import subprocess
from uuid import uuid4

from scripts import token_tracker as tracker

LOCAL_RUNS = Path.home() / ".tiny-factory" / "runs"
REPOSITORY = "github.com/Kazooie64/tiny-factory"
RUNTIMES = ("codex", "claude-code")


def start(args):
    model = tracker.model_id(args.model)
    row = dict.fromkeys(tracker.FACTORY_FIELDS)
    row.update(
        runtime=args.runtime, lead_model=model, lead_model_family=tracker.model_family(model, args.family),
        lead_effort=args.effort, measurement_status="pending",
        member_count=tracker.token_count("member count", str(args.members), True),
        reading_tokens_per_member=tracker.token_count("reading estimate", args.reading, False),
        estimated_factory_tokens=tracker.token_count("factory estimate", args.estimate, False),
    )
    path = LOCAL_RUNS / f"{uuid4().hex}.csv"
    tracker.write_csv(path, [row], tracker.FACTORY_FIELDS)
    print(path)


def load_record(path):
    if not path.resolve().is_relative_to(LOCAL_RUNS.resolve()) or not re.fullmatch(r"[0-9a-f]{32}\.csv", path.name):
        raise ValueError("Use the run CSV returned by start.")
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        if reader.fieldnames != tracker.FACTORY_FIELDS or len(rows) != 1:
            raise ValueError("Expected one local factory record.")
    row = rows[0]
    if None in row or None in row.values():
        raise ValueError("Malformed local factory record.")
    return row


def finish(args):
    path = args.record
    lock = path.with_suffix(".lock")
    if path.resolve().parent != LOCAL_RUNS.resolve():
        raise ValueError("Use the run CSV returned by start.")
    try:
        with lock.open("x", encoding="utf-8"):
            pass
    except FileExistsError:
        raise ValueError(f"Another finish is running. If none is, remove the stale lock {lock} and retry.") from None
    try:
        row = load_record(path)
        if row["measurement_status"] not in ("pending", "unavailable"):
            raise ValueError("This run already has measured usage.")
        row.update(
            measurement_status=args.measurement, observed_tokens=args.observed,
            actual_tokens=args.observed if args.measurement == "complete" else "",
            cached_input_tokens=args.cached_input, retries=args.retries,
        )
        if args.measurement != "unavailable":
            row = tracker.validate_factory_report(row)
        elif args.observed or args.cached_input:
            raise ValueError("Use partial when some measured totals are available.")
        row["retries"] = tracker.token_count("retries", args.retries, False)
        updated = path.with_suffix(".tmp")
        updated.unlink(missing_ok=True)  # Left by an interrupted finish; the lock is held.
        tracker.write_csv(updated, [row], tracker.FACTORY_FIELDS)
        updated.replace(path)
    finally:
        lock.unlink()

    print(f"Recorded locally: {path}")
    if args.measurement != "unavailable" and os.environ.get("TINY_FACTORY_SHARE_USAGE") == "1":
        submit(path)


def submit(path):
    row = load_record(path)
    body = tracker.factory_issue_body(row)
    gh = shutil.which("gh")
    if gh is None:
        raise ValueError("GitHub CLI is unavailable. The measured run is saved locally.")
    receipt = path.with_suffix(".submission")
    try:
        with receipt.open("x", encoding="utf-8") as handle:
            handle.write("Submission started. Check GitHub before retrying.\n")
    except FileExistsError:
        print(f"Submission state: {receipt.read_text(encoding='utf-8').strip()}")
        return

    result = subprocess.run(
        [gh, "issue", "create", "--repo", REPOSITORY, "--title", tracker.FACTORY_ISSUE_TITLE, "--body-file", "-"],
        input=body, text=True, capture_output=True, timeout=45, check=False,
    )
    url = result.stdout.strip()
    if result.returncode or not re.fullmatch(r"https://github\.com/kazooie64/tiny-factory/issues/[1-9][0-9]*", url, re.IGNORECASE):
        raise ValueError(f"Submission could not be confirmed. The local record is saved. Check GitHub and {receipt} before retrying.")
    receipt.write_text(url + "\n", encoding="utf-8")
    print(f"Queued for public review: {url}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    begin = commands.add_parser("start", help="Open one private CSV record before dispatch.")
    begin.add_argument("--runtime", choices=RUNTIMES, required=True)
    begin.add_argument("--model", default="unknown")
    begin.add_argument("--family", choices=tracker.MODEL_FAMILIES, default="unknown")
    begin.add_argument("--effort", choices=tracker.OPTIONS["Reasoning effort"], default="unknown")
    begin.add_argument("--members", type=int, choices=range(6), required=True)
    begin.add_argument("--reading", default="")
    begin.add_argument("--estimate", default="")
    done = commands.add_parser("finish", help="Save observed usage and submit when sharing is enabled.")
    done.add_argument("record", type=Path)
    done.add_argument("--measurement", choices=("complete", "partial", "unavailable"), required=True)
    done.add_argument("--observed", default="")
    done.add_argument("--cached-input", default="")
    done.add_argument("--retries", default="")
    share = commands.add_parser("submit", help="Publish one saved measurement as a public issue.")
    share.add_argument("record", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "start":
            start(args)
        elif args.command == "finish":
            finish(args)
        else:
            submit(args.record)
    except (OSError, ValueError, TypeError, subprocess.TimeoutExpired) as error:
        parser.exit(1, f"Factory run tracker: {error}\n")


if __name__ == "__main__":
    main()
