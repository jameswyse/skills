#!/usr/bin/env python3
"""Collect code review run reports and round outcome files from this machine's T3 Code threads."""

from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
from collections import Counter
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path


DEFAULT_DATABASE = Path.home() / ".t3" / "userdata" / "statev2.sqlite"
REPORT_DIRECTORY = Path.home() / ".local/share/code-review"
REPORT_PATH = re.compile(rf"{re.escape(str(REPORT_DIRECTORY))}/code-review-[\w-]+\.md\b")
DELEGATED_THREAD_PREFIX = "thread:delegated-task"
REPORT_COLUMNS = ["Round", "Reviewer", "Standards", "Spec", "Correctness"]
SEPARATOR_CELL = re.compile(r":?-+:?")
FINDING_COUNT = re.compile(r"(\d+) of (\d+)")
HEREDOC = re.compile(r"cat\s*>+\s*(\S+)\s*<<-?\s*['\"]?(\w+)['\"]?\n(.*?)\n\2\b", re.DOTALL)
OUTCOME_FILE_NAME = re.compile(r"outcome|findings|round", re.IGNORECASE)
OTHER_PACKET_FILE_NAME = re.compile(
    r"manifest|common|context|spec|contrarian|verif", re.IGNORECASE
)


class CollectionError(Exception):
    pass


@dataclass(frozen=True)
class Review:
    reported_at: str
    rounds: int
    reported: int
    actionable: int
    rows: list[list[str]]
    notes: list[str]


@dataclass(frozen=True)
class OutcomeFile:
    written_at: str
    name: str
    body: str


@dataclass
class Thread:
    thread_id: str
    title: str
    project: str
    scope_runs: int = 0
    reviews: list[Review] = field(default_factory=list)
    unparsed_reports: list[str] = field(default_factory=list)
    outcome_files: list[OutcomeFile] = field(default_factory=list)


@dataclass(frozen=True)
class Table:
    rows: list[list[str]]
    notes: list[str]


def table_cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def is_table_line(line: str) -> bool:
    return line.strip().startswith("|")


def report_tables(text: str) -> list[Table]:
    lines = text.splitlines()
    tables: list[Table] = []
    index = 0
    while index < len(lines):
        if not is_table_line(lines[index]):
            index += 1
            continue
        end = index
        while end < len(lines) and is_table_line(lines[end]):
            end += 1
        rows = [table_cells(line) for line in lines[index:end]]
        if any(cell.startswith("Round") for cell in rows[0]):
            notes_end = end
            while notes_end < len(lines) and not (
                is_table_line(lines[notes_end]) or lines[notes_end].startswith("#")
            ):
                notes_end += 1
            notes = [line.strip() for line in lines[end:notes_end] if line.strip()]
            tables.append(Table(rows, notes))
        index = end
    return tables


def is_numbered_round(row: list[str]) -> bool:
    return row[0].isdigit()


def finding_counts(rows: list[list[str]]) -> list[tuple[int, int]] | None:
    counts: list[tuple[int, int]] = []
    for row in rows:
        for cell in row[2:]:
            match = FINDING_COUNT.fullmatch(cell)
            if match:
                counts.append((int(match.group(1)), int(match.group(2))))
            elif cell not in ("", "Clean"):
                return None
    return counts


def review_from(table: Table, reported_at: str) -> Review | None:
    header, *body = table.rows
    data = [row for row in body if not all(SEPARATOR_CELL.fullmatch(cell) for cell in row)]
    if header != REPORT_COLUMNS or any(len(row) != len(REPORT_COLUMNS) for row in data):
        return None
    numbered = [row for row in data if is_numbered_round(row)]
    counts = finding_counts(numbered)
    if not numbered or counts is None:
        return None
    return Review(
        reported_at=reported_at,
        rounds=len({row[0] for row in numbered}),
        reported=sum(reported for _, reported in counts),
        actionable=sum(actionable for actionable, _ in counts),
        rows=data,
        notes=table.notes,
    )


def round_results(review: Review) -> list[list[str]]:
    return [[row[0], *row[2:]] for row in review.rows if is_numbered_round(row)]


def created_file_body(diff: str) -> str | None:
    header, hunk_marker, hunk = diff.partition("\n@@")
    if not header.startswith("--- /dev/null") or not hunk_marker:
        return None
    return "\n".join(line[1:] for line in hunk.splitlines()[1:] if line.startswith("+"))


def is_outcome_file(name: str) -> bool:
    return bool(OUTCOME_FILE_NAME.search(name)) and not OTHER_PACKET_FILE_NAME.search(name)


def written_files(item_type: str, payload: dict[str, object]) -> list[tuple[str, str]]:
    if item_type == "file_change":
        path, diff = payload.get("fileName"), payload.get("diffStr")
        body = created_file_body(diff) if isinstance(diff, str) else None
        return [(path, body)] if isinstance(path, str) and body is not None else []
    command = payload.get("input")
    if not isinstance(command, str):
        return []
    return [(match.group(1), match.group(3)) for match in HEREDOC.finditer(command)]


def payload_object(raw: str, context: str) -> dict[str, object]:
    payload = json.loads(raw)
    if not isinstance(payload, dict):
        raise CollectionError(f"{context} doesn't hold an object")
    return payload


def linked_report(path: Path, reported_at: str) -> Review | None:
    try:
        if path.is_symlink() or not path.is_file():
            return None
        tables = report_tables(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError):
        return None
    return review_from(tables[0], reported_at) if len(tables) == 1 else None


def collect_reports(connection: sqlite3.Connection, since: str) -> dict[str, Thread]:
    projects = dict(connection.execute("select project_id, title from projection_projects"))
    messages = connection.execute(
        """select m.thread_id, m.created_at, m.payload_json, t.title, t.project_id
           from orchestration_v2_projection_messages m
           join orchestration_v2_projection_threads t on t.thread_id = m.thread_id
           where m.role = 'assistant' and m.created_at >= ?
             and (m.payload_json like '%| Round%' or instr(m.payload_json, ?) > 0)
           order by m.created_at""",
        (since, str(REPORT_DIRECTORY)),
    )
    threads: dict[str, Thread] = {}
    saved_reports: dict[str, Review | None] = {}
    for thread_id, created_at, raw, title, project_id in messages:
        if thread_id.startswith(DELEGATED_THREAD_PREFIX):
            continue
        text = payload_object(raw, f"Message in thread {thread_id}").get("text")
        if not isinstance(text, str):
            continue
        newly_linked: list[Review | None] = []
        linked_results: list[list[list[str]]] = []
        for path in REPORT_PATH.findall(text):
            if path not in saved_reports:
                saved_reports[path] = linked_report(Path(path), created_at)
                newly_linked.append(saved_reports[path])
            saved = saved_reports[path]
            if saved is not None:
                linked_results.append(round_results(saved))
        shown = [review_from(table, created_at) for table in report_tables(text)]
        only_shown = [
            review
            for review in shown
            if review is None or round_results(review) not in linked_results
        ]
        for review in [*only_shown, *newly_linked]:
            thread = threads.setdefault(
                thread_id, Thread(thread_id, title, projects.get(project_id, project_id))
            )
            if review is None:
                thread.unparsed_reports.append(created_at)
            else:
                thread.reviews.append(review)
    return threads


def collect_work(connection: sqlite3.Connection, since: str, thread: Thread) -> None:
    items = connection.execute(
        """select type, updated_at, payload_json from orchestration_v2_projection_turn_items
           where thread_id = ? and updated_at >= ? and type in ('command_execution', 'file_change')
           order by updated_at, ordinal""",
        (thread.thread_id, since),
    )
    bodies: set[str] = set()
    for item_type, updated_at, raw in items:
        payload = payload_object(raw, f"Turn item in thread {thread.thread_id}")
        command = payload.get("input")
        if isinstance(command, str) and "review_scope.py" in command and "--packet" not in command:
            thread.scope_runs += 1
        for path, body in written_files(item_type, payload):
            name = path.strip("\"'").rsplit("/", 1)[-1]
            if is_outcome_file(name) and body not in bodies:
                bodies.add(body)
                thread.outcome_files.append(OutcomeFile(updated_at, name, body))


def build_report(since: str, threads: list[Thread]) -> dict[str, object]:
    reviews = [review for thread in threads for review in thread.reviews]
    by_rounds = Counter(review.rounds for review in reviews)
    uncounted_rows = Counter(
        row[0] for review in reviews for row in review.rows if not is_numbered_round(row)
    )
    return {
        "summary": {
            "since": since,
            "threads": len(threads),
            "reviews": len(reviews),
            "reviews_by_rounds": {str(rounds): by_rounds[rounds] for rounds in sorted(by_rounds)},
            "reported_findings": sum(review.reported for review in reviews),
            "actionable_findings": sum(review.actionable for review in reviews),
            "uncounted_row_labels": dict(sorted(uncounted_rows.items())),
            "unparsed_reports": sum(len(thread.unparsed_reports) for thread in threads),
            "threads_reporting_more_reviews_than_they_ran": [
                thread.title for thread in threads if len(thread.reviews) > thread.scope_runs
            ],
        },
        "threads": [asdict(thread) for thread in threads],
    }


def collect(database: Path, since: str) -> dict[str, object]:
    if not database.is_file():
        raise CollectionError(f"T3 Code's database isn't at {database}")
    try:
        connection = sqlite3.connect(f"{database.as_uri()}?mode=ro", uri=True, timeout=120)
        try:
            threads = list(collect_reports(connection, since).values())
            for thread in threads:
                collect_work(connection, since, thread)
        finally:
            connection.close()
    except sqlite3.Error as error:
        raise CollectionError(f"T3 Code's database at {database} can't be read: {error}") from error
    return build_report(since, threads)


def utc_time(value: str) -> str:
    time = datetime.fromisoformat(value)
    if time.tzinfo is not None:
        time = time.astimezone(timezone.utc)
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def parse_arguments(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--since",
        type=utc_time,
        required=True,
        help="earliest report time as an ISO date or time, read as UTC unless it has an offset",
    )
    parser.add_argument(
        "--database",
        type=Path,
        default=DEFAULT_DATABASE,
        help=f"T3 Code's state database (default: {DEFAULT_DATABASE})",
    )
    parser.add_argument("--output", type=Path, help="write JSON here instead of stdout")
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    arguments = parse_arguments(argv)
    try:
        report = collect(arguments.database, arguments.since)
    except CollectionError as error:
        print(error, file=sys.stderr)
        return 1
    output = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if arguments.output:
        arguments.output.write_text(output)
    else:
        sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
