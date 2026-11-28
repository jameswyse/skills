#!/usr/bin/env python3
"""Run the Codex CLI as an extra read-only reviewer and write its output to the review packet."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path


REVIEWER_INSTRUCTIONS = (
    "Review this change directly. Do not use the code-review skill, run codex review, start agents, "
    "or delegate. Do not modify files, fetch, or change Git state, even when the checkout's "
    "instructions say to at the start of a task."
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packet", required=True, type=Path, help="The review packet directory.")
    scope = parser.add_mutually_exclusive_group(required=True)
    scope.add_argument("--base", help="Review committed changes against this base ref.")
    scope.add_argument("--uncommitted", action="store_true", help="Review the working tree's changes.")
    parser.add_argument("--model", help="The newest Astra model ID the codex catalogue lists.")
    parser.add_argument("--instructions", help="Extra reviewer rules, such as another-author mode's.")
    return parser.parse_args()


def toml_string(value: str) -> str:
    escaped = "".join(
        f"\\u{ord(character):04x}" if character in '"\\' or ord(character) < 0x20 or ord(character) == 0x7F else character
        for character in value
    )
    return f'"{escaped}"'


def config_flag(key: str, value: str) -> list[str]:
    return ["-c", f"{key}={toml_string(value)}"]


def codex_command(arguments: argparse.Namespace) -> list[str]:
    scope = ["--uncommitted"] if arguments.uncommitted else ["--base", arguments.base]
    instructions = REVIEWER_INSTRUCTIONS
    if arguments.instructions:
        instructions = f"{instructions}\n\n{arguments.instructions}"
    model = config_flag("model", arguments.model) if arguments.model else []
    return [
        "codex",
        "review",
        *scope,
        *model,
        *config_flag("model_reasoning_effort", "high"),
        *config_flag("service_tier", "priority"),
        *config_flag("sandbox_mode", "read-only"),
        "--disable",
        "multi_agent",
        *config_flag("developer_instructions", instructions),
    ]


def main() -> int:
    arguments = parse_args()
    if shutil.which("codex") is None:
        print("codex is not installed.", file=sys.stderr)
        return 2
    if not arguments.packet.is_dir():
        print(f"{arguments.packet} is not a directory.", file=sys.stderr)
        return 2
    name = "codex-review-uncommitted" if arguments.uncommitted else "codex-review-base"
    output = arguments.packet / f"{name}.txt"
    log = arguments.packet / f"{name}.log"
    print(json.dumps({"output": str(output), "log": str(log)}), flush=True)
    with output.open("wb") as output_file, log.open("wb") as log_file:
        os.dup2(output_file.fileno(), sys.stdout.fileno())
        os.dup2(log_file.fileno(), sys.stderr.fileno())
    os.execvp("codex", codex_command(arguments))


if __name__ == "__main__":
    raise SystemExit(main())
