from __future__ import annotations

import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from collections.abc import Sequence
from pathlib import Path
from unittest.mock import patch


COLLECT_SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "skills"
    / "code-review"
    / "scripts"
    / "collect_review_fixes.py"
)

SCHEMA = """
create table projection_projects (project_id text primary key, title text not null);
create table orchestration_v2_projection_threads (
    thread_id text primary key, project_id text not null, title text not null
);
create table orchestration_v2_projection_messages (
    message_id integer primary key, thread_id text not null, role text not null,
    created_at text not null, payload_json text not null
);
create table orchestration_v2_projection_turn_items (
    turn_item_id integer primary key, thread_id text not null, ordinal integer not null,
    type text not null, updated_at text not null, payload_json text not null
);
"""

RUN_REPORT = """The change is ready.

| Round | Reviewer         | Standards | Spec   | Correctness |
| ----- | ---------------- | --------- | ------ | ----------- |
| 1     | GPT-6.2-Sol      | 1 of 3    | Clean  |             |
| 1     | GPT-6.2-Astra    |           |        | 1 of 5      |
| 1     | Claude Fable 5.2 |           |        | 2 of 4      |
| 2     | GPT-6.2-Sol      | Clean     |        | Clean       |
| Bot 1 | Codex            | 1 of 1    | Clean  | Clean       |

Cells show actionable findings, of those reported.

- Full review, because the change touches payments.

## Decisions

- Kept the retry."""

CLEAN_REPORT = """| Round | Reviewer      | Standards | Spec  | Correctness |
| ----- | ------------- | --------- | ----- | ----------- |
| 1     | GPT-6.2-Sol   | Clean     | Clean |             |
| 1     | GPT-6.2-Astra |           |       | Clean       |

- Light review, because the change is tests only."""

OTHER_REPORT = """| Round | Reviewer      | Standards | Spec  | Correctness |
| ----- | ------------- | --------- | ----- | ----------- |
| 1     | GPT-6.2-Sol   | 2 of 2    | Clean |             |
| 1     | GPT-6.2-Astra |           |       | Clean       |"""

PER_PULL_REQUEST_REPORT = """| PR   | Round | Reviewer    | Standards | Spec  | Correctness |
| ---- | ----- | ----------- | --------- | ----- | ----------- |
| #698 | 1     | GPT-6.2-Sol | Clean     | Clean | Clean       |"""

OLD_FORMAT_REPORT = """| Round | Reviewer    | Standards | Spec  | Correctness |
| ----- | ----------- | --------- | ----- | ----------- |
| 1     | GPT-6.2-Sol | 9 / 5     | 5 / 5 | -           |"""

FOLLOW_UP_REPORT = """| Round       | Reviewer      | Standards | Spec  | Correctness |
| ----------- | ------------- | --------- | ----- | ----------- |
| 1           | GPT-6.2-Sol   | 2 of 2    | Clean |             |
| Follow-up 1 | GPT-6.2-Sol   | 2 of 3    | Clean |             |
| Follow-up 1 | GPT-6.2-Astra |           |       | 1 of 2      |"""


def message(thread_id: str, created_at: str, text: str, role: str = "assistant") -> tuple[str, ...]:
    return (thread_id, role, created_at, json.dumps({"text": text}))


def command(thread_id: str, updated_at: str, text: str) -> tuple[str, ...]:
    return (thread_id, "command_execution", updated_at, json.dumps({"input": text}))


def written_file(thread_id: str, updated_at: str, path: str, diff: str) -> tuple[str, ...]:
    payload = {"fileName": path, "diffStr": diff}
    return (thread_id, "file_change", updated_at, json.dumps(payload))


def scope_run(thread_id: str, updated_at: str) -> tuple[str, ...]:
    return command(thread_id, updated_at, "python3 ~/.claude/skills/code-review/scripts/review_scope.py")


class CollectReviewFixesTest(unittest.TestCase):
    def run_collect(
        self,
        messages: Sequence[tuple[str, ...]],
        items: Sequence[tuple[str, ...]] = (),
        since: str = "2026-12-01",
    ) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory(prefix="review-fixes-test-") as directory:
            database = Path(directory) / "state.sqlite"
            connection = sqlite3.connect(database)
            connection.executescript(SCHEMA)
            connection.execute("insert into projection_projects values ('project-1', 'Shop')")
            thread_ids = {row[0] for row in [*messages, *items]}
            connection.executemany(
                "insert into orchestration_v2_projection_threads values (?, 'project-1', ?)",
                [(thread_id, f"Title of {thread_id}") for thread_id in sorted(thread_ids)],
            )
            connection.executemany(
                """insert into orchestration_v2_projection_messages
                   (thread_id, role, created_at, payload_json) values (?, ?, ?, ?)""",
                messages,
            )
            connection.executemany(
                """insert into orchestration_v2_projection_turn_items
                   (thread_id, ordinal, type, updated_at, payload_json) values (?, 0, ?, ?, ?)""",
                items,
            )
            connection.commit()
            connection.close()
            return subprocess.run(
                [sys.executable, str(COLLECT_SCRIPT), "--database", str(database), "--since", since],
                check=False,
                capture_output=True,
                text=True,
            )

    def report(
        self,
        messages: Sequence[tuple[str, ...]],
        items: Sequence[tuple[str, ...]] = (),
        since: str = "2026-12-01",
    ) -> dict[str, object]:
        result = self.run_collect(messages, items, since)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def thread(self, report: dict[str, object], thread_id: str) -> dict[str, object]:
        threads = [thread for thread in report["threads"] if thread["thread_id"] == thread_id]
        self.assertEqual(len(threads), 1, report["threads"])
        return threads[0]

    def test_counts_a_review_from_the_numbered_rounds_of_its_run_report(self) -> None:
        report = self.report([message("thread-a", "2026-12-02T01:00:00.000Z", RUN_REPORT)])

        thread = self.thread(report, "thread-a")
        self.assertEqual(thread["title"], "Title of thread-a")
        self.assertEqual(thread["project"], "Shop")
        [review] = thread["reviews"]
        self.assertEqual(review["reported_at"], "2026-12-02T01:00:00.000Z")
        self.assertEqual(review["rounds"], 2)
        self.assertEqual(review["reported"], 12)
        self.assertEqual(review["actionable"], 4)
        self.assertIn(["Bot 1", "Codex", "1 of 1", "Clean", "Clean"], review["rows"])
        self.assertIn("- Full review, because the change touches payments.", review["notes"])
        self.assertNotIn("- Kept the retry.", review["notes"])
        self.assertEqual(report["summary"]["reviews"], 1)
        self.assertEqual(report["summary"]["reviews_by_rounds"], {"2": 1})
        self.assertEqual(report["summary"]["reported_findings"], 12)
        self.assertEqual(report["summary"]["actionable_findings"], 4)

    def test_lists_a_report_it_cannot_read_instead_of_dropping_it(self) -> None:
        for unreadable in (PER_PULL_REQUEST_REPORT, OLD_FORMAT_REPORT):
            with self.subTest(unreadable.splitlines()[0]):
                report = self.report([message("thread-a", "2026-12-02T01:00:00.000Z", unreadable)])

                thread = self.thread(report, "thread-a")
                self.assertEqual(thread["reviews"], [])
                self.assertEqual(thread["unparsed_reports"], ["2026-12-02T01:00:00.000Z"])
                self.assertEqual(report["summary"]["reviews"], 0)
                self.assertEqual(report["summary"]["unparsed_reports"], 1)

    def test_counts_each_linked_review_once_alongside_inline_reports(self) -> None:
        with tempfile.TemporaryDirectory() as home:
            reports = Path(home) / ".local/share/code-review"
            reports.mkdir(parents=True)
            first = reports / "code-review-abc.md"
            second = reports / "code-review-xyz.md"
            first.write_text(RUN_REPORT)
            second.write_text(CLEAN_REPORT)
            link = f"[Full review report]({first})"
            with patch.dict(os.environ, HOME=home):
                report = self.report(
                    [
                        message("a", "2026-12-02T01:00:00Z", link),
                        message("a", "2026-12-02T02:00:00Z", f"{link} [Follow-up]({second}:1)"),
                        message("b", "2026-12-02T03:00:00Z", OTHER_REPORT),
                    ]
                )

        self.assertEqual(report["summary"]["reviews"], 3)
        self.assertEqual(report["summary"]["reported_findings"], 14)
        self.assertEqual(self.thread(report, "a")["reviews"][0]["rounds"], 2)

    def test_counts_a_review_once_when_its_message_shows_the_table_and_links_the_report(self) -> None:
        with tempfile.TemporaryDirectory() as home:
            reports = Path(home) / ".local/share/code-review"
            reports.mkdir(parents=True)
            saved = reports / "code-review-abc.md"
            saved.write_text(RUN_REPORT.replace("| GPT-", "| OpenAI GPT-"))
            with patch.dict(os.environ, HOME=home):
                report = self.report(
                    [
                        message(
                            "a",
                            "2026-12-02T01:00:00Z",
                            f"{RUN_REPORT}\n\n[Full review report]({saved})",
                        ),
                    ]
                )

        self.assertEqual(report["summary"]["reviews"], 1)
        self.assertEqual(report["summary"]["reported_findings"], 12)

    def test_counts_a_review_once_when_its_saved_report_gained_a_bot_round_later(self) -> None:
        shown_before_the_bot_round = "\n".join(
            line for line in RUN_REPORT.splitlines() if not line.startswith("| Bot 1")
        )
        with tempfile.TemporaryDirectory() as home:
            reports = Path(home) / ".local/share/code-review"
            reports.mkdir(parents=True)
            saved = reports / "code-review-abc.md"
            saved.write_text(RUN_REPORT)
            with patch.dict(os.environ, HOME=home):
                report = self.report(
                    [
                        message(
                            "a",
                            "2026-12-02T01:00:00Z",
                            f"{shown_before_the_bot_round}\n\n[Full review report]({saved})",
                        ),
                    ]
                )

        self.assertEqual(report["summary"]["reviews"], 1)
        self.assertEqual(report["summary"]["reported_findings"], 12)
        self.assertEqual(report["summary"]["uncounted_row_labels"], {"Bot 1": 1})

    def test_counts_a_review_once_when_a_later_message_repeats_its_table_and_link(self) -> None:
        with tempfile.TemporaryDirectory() as home:
            reports = Path(home) / ".local/share/code-review"
            reports.mkdir(parents=True)
            saved = reports / "code-review-abc.md"
            saved.write_text(RUN_REPORT)
            link = f"[Full review report]({saved})"
            with patch.dict(os.environ, HOME=home):
                report = self.report(
                    [
                        message("a", "2026-12-02T01:00:00Z", link),
                        message("b", "2026-12-02T02:00:00Z", f"{RUN_REPORT}\n\n{link}"),
                    ]
                )

        self.assertEqual(len(self.thread(report, "a")["reviews"]), 1)
        self.assertEqual(report["summary"]["reviews"], 1)

    def test_counts_both_reviews_when_a_message_shows_one_and_links_another(self) -> None:
        with tempfile.TemporaryDirectory() as home:
            reports = Path(home) / ".local/share/code-review"
            reports.mkdir(parents=True)
            saved = reports / "code-review-abc.md"
            saved.write_text(CLEAN_REPORT)
            with patch.dict(os.environ, HOME=home):
                report = self.report(
                    [
                        message(
                            "a",
                            "2026-12-02T01:00:00Z",
                            f"{OTHER_REPORT}\n\n[Earlier review]({saved})",
                        ),
                    ]
                )

        self.assertEqual(report["summary"]["reviews"], 2)
        self.assertEqual(report["summary"]["reported_findings"], 2)

    def test_flags_missing_invalid_and_symlinked_reports_without_reading_other_files(self) -> None:
        with tempfile.TemporaryDirectory() as home:
            reports = Path(home) / ".local/share/code-review"
            reports.mkdir(parents=True)
            outside = Path(home) / "code-review-other.md"
            outside.write_text(RUN_REPORT)
            (reports / "code-review-link.md").symlink_to(outside)
            (reports / "code-review-empty.md").write_text("Incomplete")
            links = " ".join(
                f"[Report]({reports}/code-review-{name}.md)"
                for name in ("link", "empty", "missing")
            )
            with patch.dict(os.environ, HOME=home):
                report = self.report(
                    [
                        message("a", "2026-12-02T01:00:00Z", f"{links} [Other]({outside})"),
                    ]
                )

        self.assertEqual(report["summary"]["reviews"], 0)
        self.assertEqual(report["summary"]["unparsed_reports"], 3)

    def test_keeps_two_threads_reviews_that_have_the_same_table(self) -> None:
        report = self.report(
            [
                message("thread-a", "2026-12-02T01:00:00.000Z", CLEAN_REPORT),
                message("thread-b", "2026-12-02T02:00:00.000Z", CLEAN_REPORT),
            ]
        )

        self.assertEqual(len(self.thread(report, "thread-a")["reviews"]), 1)
        self.assertEqual(len(self.thread(report, "thread-b")["reviews"]), 1)
        self.assertEqual(report["summary"]["reviews"], 2)

    def test_keeps_two_reviews_one_thread_ran_that_have_the_same_table(self) -> None:
        report = self.report(
            [
                message("thread-a", "2026-12-02T01:00:00.000Z", f"The first change.\n\n{CLEAN_REPORT}"),
                message("thread-a", "2026-12-02T03:00:00.000Z", f"The second change.\n\n{CLEAN_REPORT}"),
            ],
            [
                scope_run("thread-a", "2026-12-02T00:30:00.000Z"),
                scope_run("thread-a", "2026-12-02T02:30:00.000Z"),
            ],
        )

        reviews = self.thread(report, "thread-a")["reviews"]
        self.assertEqual(
            [review["reported_at"] for review in reviews],
            ["2026-12-02T01:00:00.000Z", "2026-12-02T03:00:00.000Z"],
        )
        self.assertEqual(report["summary"]["threads_reporting_more_reviews_than_they_ran"], [])

    def test_names_the_rows_it_leaves_out_of_the_totals(self) -> None:
        report = self.report(
            [
                message("thread-a", "2026-12-02T01:00:00.000Z", RUN_REPORT),
                message("thread-b", "2026-12-02T02:00:00.000Z", FOLLOW_UP_REPORT),
            ]
        )

        [review] = self.thread(report, "thread-b")["reviews"]
        self.assertEqual(review["reported"], 2)
        self.assertEqual(
            report["summary"]["uncounted_row_labels"], {"Bot 1": 1, "Follow-up 1": 2}
        )

    def test_names_a_thread_that_reports_more_reviews_than_it_ran(self) -> None:
        report = self.report(
            [
                message("worker", "2026-12-02T01:00:00.000Z", RUN_REPORT),
                message("coordinator", "2026-12-02T02:00:00.000Z", f"{RUN_REPORT}\n\n{OTHER_REPORT}"),
            ],
            [
                scope_run("worker", "2026-12-02T00:30:00.000Z"),
                command(
                    "worker",
                    "2026-12-02T00:45:00.000Z",
                    "python3 review_scope.py --packet /tmp/code-review-abc",
                ),
                scope_run("coordinator", "2026-12-02T01:30:00.000Z"),
            ],
        )

        self.assertEqual(self.thread(report, "worker")["scope_runs"], 1)
        self.assertEqual(self.thread(report, "coordinator")["scope_runs"], 1)
        self.assertEqual(
            report["summary"]["threads_reporting_more_reviews_than_they_ran"],
            ["Title of coordinator"],
        )

    def test_collects_outcome_files_written_by_a_command_or_as_a_new_file(self) -> None:
        heredoc = (
            "cat > \"/tmp/code-review-abc/round1-outcomes.md\" <<'EOF'\n"
            "- F1 fixed: the total is rounded once.\n"
            "EOF\n"
            "cat > /tmp/code-review-abc/round2-context.md <<'EOF'\nCallers are trusted.\nEOF"
        )
        new_file = (
            "--- /dev/null\n+++ /tmp/code-review-abc/round2-outcomes.md\n@@ -0,0 +1,2 @@\n"
            "+- F2 rejected: no caller sends it.\n+- R1 accepted risk."
        )
        edited_file = (
            "--- /tmp/code-review-abc/round2-outcomes.md\n"
            "+++ /tmp/code-review-abc/round2-outcomes.md\n@@ -1,1 +1,1 @@\n-old\n+new"
        )

        report = self.report(
            [message("thread-a", "2026-12-02T05:00:00.000Z", RUN_REPORT)],
            [
                command("thread-a", "2026-12-02T01:00:00.000Z", heredoc),
                command("thread-a", "2026-12-02T01:30:00.000Z", heredoc),
                written_file(
                    "thread-a",
                    "2026-12-02T02:00:00.000Z",
                    "/tmp/code-review-abc/round2-outcomes.md",
                    new_file,
                ),
                written_file(
                    "thread-a",
                    "2026-12-02T03:00:00.000Z",
                    "/tmp/code-review-abc/round2-outcomes.md",
                    edited_file,
                ),
            ],
        )

        self.assertEqual(
            self.thread(report, "thread-a")["outcome_files"],
            [
                {
                    "written_at": "2026-12-02T01:00:00.000Z",
                    "name": "round1-outcomes.md",
                    "body": "- F1 fixed: the total is rounded once.",
                },
                {
                    "written_at": "2026-12-02T02:00:00.000Z",
                    "name": "round2-outcomes.md",
                    "body": "- F2 rejected: no caller sends it.\n- R1 accepted risk.",
                },
            ],
        )

    def test_leaves_out_earlier_reports_other_roles_and_reviewer_threads(self) -> None:
        report = self.report(
            [
                message("thread-a", "2026-12-02T00:59:59.000Z", RUN_REPORT),
                message("thread-b", "2026-12-02T01:00:00.000Z", OTHER_REPORT),
                message("thread-c", "2026-12-02T02:00:00.000Z", RUN_REPORT, role="user"),
                message("thread:delegated-task:1", "2026-12-02T02:00:00.000Z", RUN_REPORT),
            ],
            since="2026-12-02T11:00:00+10:00",
        )

        self.assertEqual(
            [thread["thread_id"] for thread in report["threads"]], ["thread-b"]
        )

    def test_reports_a_missing_database_as_an_error(self) -> None:
        with tempfile.TemporaryDirectory(prefix="review-fixes-test-") as directory:
            result = subprocess.run(
                [
                    sys.executable,
                    str(COLLECT_SCRIPT),
                    "--database",
                    str(Path(directory) / "absent.sqlite"),
                    "--since",
                    "2026-12-01",
                ],
                check=False,
                capture_output=True,
                text=True,
            )

        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertNotIn("Traceback", result.stderr)
        self.assertIn("absent.sqlite", result.stderr)


if __name__ == "__main__":
    unittest.main()
