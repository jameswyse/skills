# Reporting a review

Lead with what, if anything, should hold the merge and why. Separate improvements worth making alongside the change from blockers. Priority describes impact. Base the recommendation on actual use and the cost of the fix. This judgement does not change which authorised fixes you make.

For each finding, say who encounters the problem, when, what goes wrong and how you know. Cite the decisive caller, requirement, test or observation. Distinguish a current failure from a missing test or a maintenance cost. Give the smallest response, what it adds and why it earns that cost or why you would leave it alone. Say what remains unverified. A sentence can cover a small finding.

Briefly explain any reported `P0` or `P1` you rejected or downgraded, including the evidence that changed the decision. Count duplicates once in the summary. Keep each axis's IDs and each reviewer's credit in the detail.

Record each actual change to the implementation or merge decision once, with the finding IDs and reporters behind it. Distinguish a recommendation from a fix made or a release held. Give each focused check and any Claude Standards review for simplicity a line in the detail. Name the question, what changed and what the regular reviewers missed or also found. Include code removed or avoided. Say when a check changed nothing.

For an explicit review request, give the findings and full run report inline. When review is part of implementation, save the detail separately.

1. Write the findings with their outcomes and the complete run report, including the table, legend and every bullet, to `~/.local/share/code-review/<packet-basename>.md`. Use the temporary packet directory's name, including `code-review-`. Keep the file readable only by its owner with mode `0600`. Leave out secrets and raw sensitive data.
2. Record any corrections from your own draft check in the detail and add bot rounds to the same report. Flag any confirmed defect the review missed and name the check that caught it. The pull request description keeps the shorter version defined by "open-pr".
3. Read back the file to check it covers every round. In "Verification", link it by absolute path and give the round count, number of distinct actionable findings, highest priority and how many were fixed. For a clean review, the round count and verdict suffice alongside the link. If you can't save the report, say why and include it inline.

Keep unresolved findings, accepted risks and significant gaps in verification visible in the reply, even when the report is linked.

## Run report

Track each candidate's axis, reporters and outcome from the first round. End the review with this table and the bullets below it.

```markdown
| Round | Reviewer         | Standards | Spec   | Correctness |
| ----- | ---------------- | --------- | ------ | ----------- |
| 1     | GPT-6.2-Sol      | 1 of 3    | Clean  |             |
| 1     | GPT-6.2-Astra    |           |        | 1 of 5      |
| 1     | Claude Fable 5.2 |           |        | 2 of 4      |

Cells show actionable findings, of those reported. Clean means none reported, blank means not reviewed.

- Actionable findings, all fixed: Standards 1, Spec 0, Correctness 2. The worst was P1, an unlocked price saved.
- Accepted risks: 1. Rejected: 9.
- Full review, because the change touches payments.
- The change went from +120 and -30 lines to +134 and -30 during review.
- Verifiers: Claude Opus 5.5 confirmed F1 and refuted 2; GPT-6.2-Sol confirmed F2 and refuted 2.
- Contrarian Grok 4.7 reversed 1 rejection.
```

- One row per reviewer per round. Fill every axis they checked, even in a combined task. "Primary" gets no row.
- Put a blank line before the legend, or GitHub renders it as a table row.
- A cell counts a finding only when it survived as actionable, not as an accepted risk. A finding several reviewers reported counts for each of them.
- File findings from an all-axes reviewer, such as a review bot, under the axis each belongs to.
- Name each reviewer by provider and model only.
- Give each bullet one short fact: actionable findings, how many were fixed, and the worst priority first, then accepted risks and rejections, then the depth and why, then the change's size before and after the fixes, from `round_one_lines` and `lines` in the last scope capture, then a `Verifiers:` bullet with each verifier's confirmed IDs and refuted count, then group `P0` and `P1` candidates without independent verification by reason, giving IDs where available, then how the review ran, such as why a contrarian was skipped, each failure, timeout, or replacement with its reason, and each fix with no independent review. Don't describe the fixes.
- Record a review bot's rounds as "Bot 1", "Bot 2", and so on.
