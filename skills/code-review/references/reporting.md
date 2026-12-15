# Reporting a review

For an explicit review request, give the findings and full run report inline. When review is part of implementation, save the detail separately.

1. Write the findings with their outcomes and the complete run report, including the table, legend and every bullet, to `~/.local/share/code-review/<packet-basename>.md`. Use the temporary packet directory's name, including `code-review-`. Keep the file readable only by its owner with mode `0600`. Leave out secrets and raw sensitive data.

   For the Astra trial, include `Astra trial: lighter` or `Astra trial: comparison` in the depth bullet. Record each distinct fix once with all its reporters and the finding IDs it covers across axes. Keep the per-axis counts in the table.

2. Add any later draft checks and bot rounds to the same report. Flag any confirmed defect the review missed and name the check that caught it. The pull request description keeps the shorter version defined by "open-pr".
3. Read back the file to check it covers every round. In "Verification", link it by absolute path and give the round count, number of distinct actionable findings, highest priority and how many were fixed. For a clean review, the round count and verdict suffice alongside the link. If you can't save the report, say why and include it inline.

Keep unresolved findings, accepted risks and significant gaps in verification visible in the reply, even when the report is linked.
