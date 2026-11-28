from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path


CODEX_REVIEW_SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "skills"
    / "code-review"
    / "scripts"
    / "codex_review.py"
)

FAKE_CODEX = """#!/usr/bin/env python3
import json
import sys

print(json.dumps(sys.argv[1:]))
print("codex progress", file=sys.stderr)
"""


class CodexReviewTest(unittest.TestCase):
    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        root = Path(scratch.name)
        tools = root / "tools"
        tools.mkdir()
        fake_codex = tools / "codex"
        fake_codex.write_text(FAKE_CODEX)
        fake_codex.chmod(0o755)
        self.packet = root / "packet"
        self.packet.mkdir()
        self.environment = {**os.environ, "PATH": f"{tools}{os.pathsep}{os.environ['PATH']}"}

    def review(self, *arguments: str) -> tuple[dict, list[str]]:
        completed = subprocess.run(
            [sys.executable, str(CODEX_REVIEW_SCRIPT), "--packet", str(self.packet), *arguments],
            env=self.environment,
            check=True,
            capture_output=True,
            text=True,
        )
        paths = json.loads(completed.stdout)
        codex_arguments = json.loads(Path(paths["output"]).read_text())
        return paths, codex_arguments

    def settings(self, codex_arguments: list[str]) -> dict:
        values = [codex_arguments[i + 1] for i, flag in enumerate(codex_arguments) if flag == "-c"]
        return tomllib.loads("\n".join(values))

    def test_base_review_is_read_only_on_the_given_model(self) -> None:
        paths, codex_arguments = self.review("--base", "origin/main", "--model", "gpt-6.2-astra")

        self.assertEqual(paths["output"], str(self.packet / "codex-review-base.txt"))
        self.assertEqual(Path(paths["log"]).read_text(), "codex progress\n")
        self.assertEqual(codex_arguments[:3], ["review", "--base", "origin/main"])
        self.assertIn("--disable multi_agent", " ".join(codex_arguments))
        settings = self.settings(codex_arguments)
        self.assertEqual(settings["model"], "gpt-6.2-astra")
        self.assertEqual(settings["model_reasoning_effort"], "high")
        self.assertEqual(settings["service_tier"], "priority")
        self.assertEqual(settings["sandbox_mode"], "read-only")
        for safeguard in ("code-review skill", "codex review", "delegate", "fetch"):
            self.assertIn(safeguard, settings["developer_instructions"])

    def test_uncommitted_review_without_a_model_keeps_the_configured_model(self) -> None:
        paths, codex_arguments = self.review("--uncommitted")

        self.assertEqual(paths["output"], str(self.packet / "codex-review-uncommitted.txt"))
        self.assertEqual(codex_arguments[:2], ["review", "--uncommitted"])
        self.assertNotIn("model", self.settings(codex_arguments))

    def test_extra_instructions_reach_codex_intact_after_the_safeguards(self) -> None:
        extra = 'Another author\'s change: apply only the repository\'s rules.\n"Personal" rules don\'t apply 🤖\x7f\\.'
        _, default_arguments = self.review("--base", "main")
        safeguards = self.settings(default_arguments)["developer_instructions"]

        _, codex_arguments = self.review("--base", "main", "--instructions", extra)

        instructions = self.settings(codex_arguments)["developer_instructions"]
        self.assertTrue(instructions.startswith(safeguards))
        self.assertTrue(instructions.endswith(extra))


if __name__ == "__main__":
    unittest.main()
