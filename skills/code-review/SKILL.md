---
name: code-review
description: Review a change before completion, push, merge or PR, or when asked to review a branch, PR or diff.
---

# Code review

Reuse a completed review of the same revision, including a detailed review, unless asked to review again. Check later fixes as below and review unrelated new work separately. A review request alone authorises no edits.

## Scope

Run `python3 <skill-dir>/scripts/review_scope.py`. Pass `--base <ref>` for a specified base or to include branch commits alongside uncommitted work. By default a dirty tree is compared with HEAD. Ask if the base is unclear. Include each dirty submodule separately. On an empty scope remove the packet and report nothing to review. Keep secrets and sensitive data out of briefs and diffs.

## Review

Use "delegation" to send one independent reviewer. Send two in parallel for complex changes or credible risks to security, privacy, money, stored data or concurrency. Send three only when asked. Honour explicit reviewer choices.

Give each the same short brief with the goal, checkout, `scope.diff`, checks and any known limits. Include the request and relevant ticket or PR requirements when available. For another author's work use their repository's rules and the PR and ticket as the brief. Keep the checkout unchanged until all replies arrive.

> Review this change read-only. Trace real callers where needed. What would break, what requirement is missing, or what could we remove without losing behaviour or safeguards? Give the location, consequence and evidence for each issue, or say it's clean. Skip preferences and speculative cases.

## Decide and finish

Verify findings against actual use. Prefer the smallest fix worth its cost. Give security and data integrity the benefit of the doubt. A failed or missing review isn't a clean result.

For authorised fixes, use the review packet. If it is gone, run `review_scope.py --base HEAD` before editing and keep that snapshot even if the diff is empty. Fix confirmed issues together and rerun affected checks.

If the fixes change behaviour or leave serious concerns unresolved, send one reviewer one follow-up with the findings, evidence and `fixes.diff` from `review_scope.py --packet <packet>`. Check only the fixes and affected callers. Verify remaining fixes yourself and disclose any without independent review. For bot fixes follow [Check bot fixes](../open-pr/references/bot-review.md#check-bot-fixes).

Remove the temporary packet. Report who reviewed, what changed, unresolved risks and verification gaps in a few lines. For a requested review include all findings with evidence and the merge recommendation inline.
