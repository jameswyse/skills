# AGENTS

- Validate skill changes with `scripts/validate-skills [skill-name ...]`. The repository command validates Agent Skills fields, the supported Claude Code extensions and each `SKILL.md`'s size through an isolated `uv` environment with pinned PyYAML.
- Model evals are disabled. Run `scripts/eval-skills` only when I explicitly ask. Eval results do not gate edits or rollout.
- Run `scripts/test-skills` for script changes.
- Changes to skill text, probes, the global instructions and `external-skills.json` need no "code-review". Script changes still need one.
- Run the sync script after all changes are completed and validated. When a change moves a skill from `external-skills.json` into this repository, run `scripts/setup-external-skills` first, because the sync script reports a conflict while the external copy is installed.
- Once skill changes are validated and synced, commit them, push `master`, and run `scripts/update-fleet-skills` without asking. It rolls the pushed commit out to the other machines through the homelab checkout's `scripts/fleet`, so it needs no "homelab" skill.
