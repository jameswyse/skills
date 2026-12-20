# Reporting a review

Lead with what, if anything, should hold the merge and why. Separate improvements worth making alongside the change from blockers. Priority describes impact. Base the recommendation on actual use and the cost of the fix. This judgement does not change which authorised fixes you make.

For each finding, say who encounters the problem, when, what goes wrong and how you know. Cite the decisive caller, requirement, test or observation. Distinguish a current failure from a missing test or a maintenance cost. Give the smallest response, what it adds and why it earns that cost or why you would leave it alone. Say what remains unverified. A sentence can cover a small finding.

Briefly explain any reported `P0` or `P1` you rejected or downgraded, including the evidence that changed the decision. Count duplicates once in the summary. Keep each axis's IDs and each reviewer's credit in the detail.

Record each actual change to the implementation or merge decision once, with the finding IDs and reporters behind it. Distinguish a recommendation from a fix made or a release held. Give each focused check and any Claude Standards review for simplicity a line in the detail. Name the question, what changed and what the regular reviewers missed or also found. Include code removed or avoided. Say when a check changed nothing.

For an explicit review request, give the findings and full run report inline. When review is part of implementation, save the detail separately.

1. Write the findings with their outcomes and the complete run report, including the table, legend and every bullet, to `~/.local/share/code-review/<packet-basename>.md`. Use the temporary packet directory's name, including `code-review-`. Keep the file readable only by its owner with mode `0600`. Leave out secrets and raw sensitive data.
2. Add any later draft checks and bot rounds to the same report. Flag any confirmed defect the review missed and name the check that caught it. The pull request description keeps the shorter version defined by "open-pr".
3. Read back the file to check it covers every round. In "Verification", link it by absolute path and give the round count, number of distinct actionable findings, highest priority and how many were fixed. For a clean review, the round count and verdict suffice alongside the link. If you can't save the report, say why and include it inline.

Keep unresolved findings, accepted risks and significant gaps in verification visible in the reply, even when the report is linked.
