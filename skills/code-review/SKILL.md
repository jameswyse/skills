---
name: code-review
description: Review a change before completion, push, merge or PR, or when asked to review a branch, PR or diff.
---

# Code review

Reuse a completed review of the same revision, including a detailed review, unless asked to review again. Check later fixes as below and review unrelated new work separately. A review request alone authorises no edits.

## Scope

Run `python3 <skill-dir>/scripts/review_scope.py`. Pass `--base <ref>` for a specified base or to include branch commits alongside uncommitted work. By default a dirty tree is compared with HEAD. Ask if the base is unclear. Include each dirty submodule separately. On an empty scope remove the packet and report nothing to review. Keep secrets and sensitive data out of briefs and diffs.

## Review

Use "delegation" for one independent reviewer, two in parallel for complex changes or credible risks to security, privacy, money, stored data or concurrency. Honour explicit reviewer choices. Send three only on request.

Give each reviewer the original request, relevant requirements and constraints, checkout and `scope.diff`. Omit your implementation summary. For another author's work use their repository's rules, PR and ticket. Keep the checkout unchanged until all replies arrive.

> Review the diff independently, read-only. What problem does it solve? Is this the simplest correct solution to the request? What breaks, and where else? Report each verified issue's location, trigger and impact. Flag unanswered questions only if they could change your verdict. Say if it's clean.

## Decide and finish

Verify findings and investigate open questions yourself using code or tests. Prefer fixes that simplify code. A failed or missing review isn't a clean result.

For authorised fixes, use the review packet. If it is gone, run `review_scope.py --base HEAD` before editing and keep that snapshot even if the diff is empty. Batch the fixes and rerun affected checks.

If fixes change behaviour or leave serious doubts, send one reviewer one follow-up. Ask specific questions only about the fixes and affected callers. Include findings, evidence and `fixes.diff` from `review_scope.py --packet <packet>`. Verify later fixes yourself and disclose any without independent review. For bot fixes follow [Check bot fixes](../open-pr/references/bot-review.md#check-bot-fixes).

Remove the temporary packet. Report who reviewed, what changed, unresolved risks and verification gaps in a few lines. For a requested review include all findings with evidence and the merge recommendation inline.
