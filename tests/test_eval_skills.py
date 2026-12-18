from __future__ import annotations

import importlib.machinery
import importlib.util
import io
import itertools
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "eval-skills"


def load_eval_skills():
    loader = importlib.machinery.SourceFileLoader("eval_skills", str(SCRIPT))
    spec = importlib.util.spec_from_loader("eval_skills", loader)
    module = importlib.util.module_from_spec(spec)
    sys.modules["eval_skills"] = module
    loader.exec_module(module)
    return module


class EvalSkillsExitStatusTest(unittest.TestCase):
    def setUp(self) -> None:
        self.eval_skills = load_eval_skills()
        self.out = tempfile.TemporaryDirectory(prefix="eval-skills-test-")
        self.addCleanup(self.out.cleanup)
        self.evals = tempfile.TemporaryDirectory(prefix="eval-skills-probes-")
        self.addCleanup(self.evals.cleanup)
        Path(self.evals.name, "sample.toml").write_text(
            'skill = "sample"\n\n[[probe]]\nid = "only-probe"\nkind = "decision"\n'
            "prompt = 'Question.'\nexpect = 'Pass: answer.'\n"
        )

    def run_main(self, passes: dict[str, bool], *arguments: str) -> int:
        def evaluate(cell, base, out):
            return {
                "skill": cell.probe.skill,
                "probe": cell.probe.id,
                "arm": cell.arm,
                "model": cell.model,
                "run": cell.run,
                "pass": passes[cell.arm],
                "score": None,
            }, None

        argv = ["eval-skills", *arguments, "--models", "opus", "--out", self.out.name]
        with (
            mock.patch.object(self.eval_skills, "evaluate", evaluate),
            mock.patch.object(self.eval_skills, "EVALS", Path(self.evals.name)),
            mock.patch.object(sys, "argv", argv),
        ):
            with mock.patch("sys.stdout"):
                return self.eval_skills.main()

    def test_fails_when_a_probe_passes_before_and_fails_after(self) -> None:
        status = self.run_main({"none": False, "before": True, "after": False}, "sample", "--probe", "only-probe")

        self.assertEqual(status, 1)

    def test_succeeds_when_after_keeps_every_pass(self) -> None:
        status = self.run_main({"none": False, "before": True, "after": True}, "sample", "--probe", "only-probe")

        self.assertEqual(status, 0)

    def test_fails_when_no_probe_matches_the_selection(self) -> None:
        with self.assertRaises(SystemExit) as raised:
            self.run_main({}, "sample", "--probe", "sample/only-probe")

        self.assertNotEqual(raised.exception.code, 0)


class JevShadowTest(unittest.TestCase):
    def setUp(self):
        self.script = load_eval_skills()
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.script.EVALS = self.root
        (self.root / "sample.toml").write_text(
            'skill = "sample"\n[[probe]]\nid = "colour"\nprompt = "Choose a colour."\n'
            'expect = "Pass: green. Fail: red."\n'
        )
        self.requests = []
        self.answers = itertools.count()
        self.stderr = io.StringIO()

    def run_probe(self, count, response, *flags):
        def command(args, **options):
            if args[0] == "executor":
                self.requests.append(options["input"])
                if isinstance(response, Exception):
                    raise response
                if isinstance(response, dict):
                    output = json.dumps(response)
                else:
                    output = json.dumps({"status": "completed", "execution": {"ok": True, "value": response}})
            elif args[0] in ("bash", "git"):
                output = ""
            elif "<answer>" in options["input"]:
                output = json.dumps({"pass": True, "reason": "official reasoning"})
            else:
                output = f"green {next(self.answers)}"
            return subprocess.CompletedProcess(args, 0, output, "")

        argv = ["eval-skills", "sample", "--arms", "none", "--runs", str(count), "--jobs", "1",
                "--models", "opus", "--out", str(self.root), *flags]
        with (
            mock.patch.object(sys, "argv", argv),
            mock.patch.object(sys, "stderr", self.stderr),
            mock.patch.object(subprocess, "run", command),
        ):
            return self.script.main()

    def test_comparison_is_opt_in_and_only_sends_new_judgements(self):
        self.assertEqual(self.run_probe(1, []), 0)
        self.assertFalse(self.requests)
        self.assertEqual(self.run_probe(4, [self.reply(p) for p in (0.01, 0.98, 0.99)], "--jev-shadow"), 0)
        self.assertEqual(self.run_probe(4, [], "--jev-shadow"), 0)
        request, = self.requests
        self.assertNotIn("green 0", request)
        self.assertNotIn("official reasoning", request)
        report, = self.root.glob("jev-shadow-*.json")
        data = json.loads(report.read_text())
        self.assertEqual([row["action"] for row in data["results"]], ["fail", "defer", "pass"])
        self.assertEqual(data["disagreements"], 1)
        self.assertEqual(data["results"][0]["input_tokens"], 100)
        self.assertEqual(data["results"][0]["elapsed_ms"], 120)
        self.assertNotIn("green", report.read_text())
        official = json.loads((self.root / "results.json").read_text())
        self.assertEqual([row["pass"] for row in official], [True] * 4)

    def reply(self, probability, version="jev-1.16.0"):
        return {"status": "fulfilled", "value": {
            "model": version, "elapsed_ms": 120, "usage": {"input_tokens": 100, "output_tokens": 38},
            "answers": {"meets": {"type": "noul", "noul": probability}, "violation": {"type": "noul", "noul": 0}},
        }}

    def test_failures_do_not_count_as_decisions_or_fail_the_run(self):
        responses = [self.reply(True), self.reply(1, "different"), {"status": "rejected"}, self.reply(1)]
        self.assertEqual(self.run_probe(4, responses, "--jev-shadow"), 0)
        report, = self.root.glob("jev-shadow-*.json")
        data = json.loads(report.read_text())
        self.assertEqual((data["errors"], data["decisions"]), (3, 1))

    def test_live_fixture_stays_local_in_a_mixed_run(self):
        self.script.REPOSITORY = self.root
        skill = self.root / "skills/sample"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text("Choose green.")
        (self.root / "fixtures/example/repo").mkdir(parents=True)
        with (self.root / "sample.toml").open("a") as file:
            file.write('[[live]]\nid = "fixture"\nfixture = "example"\nprompt = "Local fixture."\n'
                       'expect = "Pass: green. Fail: red."\n')
        self.assertEqual(self.run_probe(1, [self.reply(1)], "--jev-shadow", "--arms", "after",
                                        "--kinds", "decision,live"), 0)
        official = json.loads((self.root / "results.json").read_text())
        self.assertEqual([row["kind"] for row in official], ["decision", "live"])
        request, = self.requests
        self.assertIn(official[0]["answer"], request)
        self.assertNotIn(official[1]["answer"], request)
        self.assertNotIn("Local fixture.", request)

    def test_unavailable_diagnostic_preserves_primary_decision(self):
        missing, invalid = self.reply(0.99), self.reply(0.01)
        del missing["value"]["answers"]["violation"]
        invalid["value"]["answers"]["violation"]["noul"] = 2
        self.assertEqual(self.run_probe(2, [missing, invalid], "--jev-shadow"), 0)
        report, = self.root.glob("jev-shadow-*.json")
        data = json.loads(report.read_text())
        self.assertEqual((data["decisions"], data["disagreements"]), (2, 1))
        self.assertEqual([row["violation"] for row in data["results"]], [None, None])

    def test_paused_batch_is_distinct_from_unsent_work(self):
        pending = {"status": "approval-required", "approvalUrl": "sensitive-link"}
        self.assertEqual(self.run_probe(self.script.JEV_BATCH_SIZE + 1, pending, "--jev-shadow"), 0)
        report, = self.root.glob("jev-shadow-*.json")
        rows = json.loads(report.read_text())["results"]
        self.assertEqual(rows[0]["error"], "approval-required")
        self.assertEqual(rows[-1]["error"], "not submitted")
        self.assertIn("approval", self.stderr.getvalue())
        self.assertNotIn("sensitive-link", report.read_text() + self.stderr.getvalue())

    def test_timeout_leaves_the_official_result_intact(self):
        self.assertEqual(self.run_probe(1, subprocess.TimeoutExpired("executor", 60), "--jev-shadow"), 0)
        report, = self.root.glob("jev-shadow-*.json")
        self.assertEqual(json.loads(report.read_text())["errors"], 1)
        self.assertTrue(json.loads((self.root / "results.json").read_text())[0]["pass"])
        self.assertIn("timed out", self.stderr.getvalue())
        self.assertIn("may have received", self.stderr.getvalue())


class RunCodexToolUseTest(unittest.TestCase):
    def setUp(self) -> None:
        self.eval_skills = load_eval_skills()

    def run_codex(self, *events: dict) -> dict:
        completed = subprocess.CompletedProcess(
            args=["codex"],
            returncode=0,
            stdout="\n".join(json.dumps(event) for event in events),
            stderr="",
        )
        with mock.patch.object(self.eval_skills.subprocess, "run", return_value=completed):
            return self.eval_skills.run_codex("Question.", Path("."), "gpt-6.1-sol", live=False)

    def test_feature_warning_is_not_tool_use(self) -> None:
        result = self.run_codex(
            {
                "type": "item.completed",
                "item": {
                    "id": "item_0",
                    "type": "error",
                    "message": "Under-development features enabled: default_mode_request_user_input.",
                },
            },
            {"type": "item.completed", "item": {"id": "item_1", "type": "agent_message", "text": "Answer."}},
        )

        self.assertEqual(result, {"answer": "Answer.", "used_tools": False})

    def test_command_execution_is_tool_use(self) -> None:
        result = self.run_codex(
            {
                "type": "item.completed",
                "item": {"id": "item_0", "type": "command_execution", "command": "ls", "exit_code": 0},
            },
            {"type": "item.completed", "item": {"id": "item_1", "type": "agent_message", "text": "Answer."}},
        )

        self.assertEqual(result, {"answer": "Answer.", "used_tools": True})


if __name__ == "__main__":
    unittest.main()
