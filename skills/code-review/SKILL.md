---
name: code-review
description: Review a change before completion, push, merge or PR, or when asked to review a branch, PR or diff.
---

# Code review

Reuse any completed review of this revision unless asked to repeat it. Review unrelated work separately. A review request alone authorises no edits.

## Scope

Run `python3 <skill-dir>/scripts/review_scope.py`. A dirty tree defaults to HEAD. Use `--base <ref>` for a specified base or to include branch commits. Ask if unclear. Scope dirty submodules separately. If empty, remove the packet and report nothing to review. Exclude secrets and sensitive data from briefs and diffs.

## Review

Use "delegation" for one independent reviewer, two in parallel for complex changes or credible risks to security, privacy, money, stored data or concurrency. Honour explicit reviewer choices. Send three only on request.

Give each reviewer the original request, requirements, checkout and `scope.diff`. Omit your implementation summary. For another author's work use their repository's rules, PR and ticket. Keep the checkout unchanged until all reply.

- **First reviewer.** What problem does this solve? Is this the simplest correct solution to the request? What breaks, and where else?
- **Second reviewer, when needed.** Try to break the change in realistic use. Follow the most relevant scenario beyond the diff, such as another entry point, a different environment or retrying after an interruption.

Review independently, read-only. Report each verified issue's location, trigger and impact or say it's clean. Flag only questions that could change the verdict.

## Decide and finish

Verify findings and open questions yourself. Try to reproduce credible security and data loss risks safely, regardless of rarity or rating. Prefer simpler fixes. A failed or missing review isn't clean.

If the packet is gone, run `review_scope.py --base HEAD` before editing and keep even an empty snapshot. Batch authorised fixes and rerun affected checks.

If fixes change behaviour or leave serious doubts, send one reviewer one follow-up on the fixes and affected callers. Include specific questions, findings, evidence and `fixes.diff` from `review_scope.py --packet <packet>`.

Verify later fixes yourself. If they introduce or leave a credible security, access or data loss risk, get one final independent check of that risk. Refresh `fixes.diff` with `--reviewed-tree <tree>` using the follow-up's reviewed `tree` ID. For bot fixes follow [Check bot fixes](../open-pr/references/bot-review.md#check-bot-fixes).

Remove the packet. Briefly report reviewers, changes, unresolved risks, verification gaps and fixes without independent review. For requested reviews include all findings, evidence and the merge recommendation inline.
