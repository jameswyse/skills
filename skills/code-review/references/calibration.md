# Calibration

The goal is a review that catches what should be fixed and fixes nothing else. It can fail in two
directions: a miss, which is a real defect a bot reviewer caught after this review passed the
change, and an over-fix, which is a fix this review made that adds more than the system needs. A
pull request that bots have nothing to say about isn't the goal, because much of what they say is
noise. Every inline bot comment on a reviewed pull request is a candidate miss, and every fix this
review made that added production logic is a candidate over-fix.

## Collect

Run `python3 <skill-dir>/scripts/collect_bot_comments.py --since <YYYY-MM-DD> --output <temporary-json-path>`.
It searches pull requests the user authored and merged since that date and collects top-level inline
comments from bot accounts. It counts pull requests, reported as `counted_pull_requests`, only in
the `bot_commented_repositories` where a bot left an inline comment during that period. Pass
`--author`, `--limit`, or a repeated `--bot` to change the defaults shown by `--help`. Each month's
`comments_per_pull_request` is the candidate rate, which includes noise. The repository filter
approximates which pull requests a bot reviewed, so treat the rates as a trend rather than exact
values. When `limit_reached` is true, narrow `--since` before comparing months.

The script skips review bodies and conversation comments. Bots use those for summaries, approval
verdicts, and status receipts, while their findings arrive inline.

A pull request that merges late carries comments on reviews an earlier run measured. Classify and
count only the comments whose `created_at` falls after the last run in
[Calibration history](calibration-history.md).

Then run `python3 <skill-dir>/scripts/collect_review_fixes.py --since <ISO-time> --output <temporary-json-path>`
with the time of the last run. It reads round outcomes and both inline and linked run reports
from local T3 Code threads. It counts one review for each report table, and its
totals count only the rows of numbered rounds. Before computing a share from it, read:

- Each thread message at a time listed in `unparsed_reports`. Check its links and tables.
  Note any missing report as a gap in the sample.
- Every thread in `threads_reporting_more_reviews_than_they_ran`, which repeats another thread's
  report or restates its own.
- Every pair of reviews in one thread with the same `reported_at`. A message that shows its table
  and links its saved report yields the same review twice.
- Every review with a row whose label `uncounted_row_labels` lists, apart from a review bot's row
  and the `Draft` row for a pull request description check. Any other label marks a second review in
  the same table.

Leave out the repeats and the reviews of other authors' changes, and count each second review
separately.

## Classify

Read each comment with enough of the pull request's diff to judge it. Classify it as:

- **Miss.** A real defect or requirement gap the review should have caught.
- **Accepted risk.** Real, but the code-review verification step's weighing would leave it unfixed.
  It isn't a miss.
- **Noise.** Wrong, already handled, or a preference with no concrete cost.

For noise that recurs, recommend tuning that bot, such as repository instructions for Copilot,
instead of changing this review.

Then sample the fixes this review made in the same period, from the collected run reports and
outcome files and the commits that followed each round. Note whether each fix added production
logic, and for one that did, complete the fix gate from step 3 of the skill against the code as
merged. Classify every sampled fix as:

- **Earned.** The fix removes a real cost and adds no more than that needs. For production logic,
  the gate passes, because a named actor reaches the failure through a sequence the system produces
  and the harm justifies what the fix added.
- **Over-fix.** The trigger needs a future edit, a caller, input, or environment that doesn't exist,
  or a coincidence whose harm shows itself and passes, or the fix adds more than a cheaper response
  would have.
- **Unclear.** The evidence doesn't settle it.

## Update the checklists

Group misses into patterns a reviewer can check without the original pull request, then update
[Missed findings](missed-findings.md) and keep it ordered by how often each pattern was missed.
Refine an existing pattern before adding one, and remove a pattern that no longer recurs once the
review catches it. When a miss belongs to an existing axis prompt or standards reference rather than
a checklist pattern, change that source instead.

Group over-fixes the same way into [Over-fix patterns](over-fix-patterns.md). Before adding a
Missed findings pattern, check that it doesn't invite an over-fix already listed there, and word it
so that it names the actor or input the system must have.

## Report

Compute the miss rate for each month as classified misses per counted pull request, and add a row
for each month to [Calibration history](calibration-history.md) with the method
`Script: merged PRs, bot-commented repositories, new comments`. Add the over-fix sample to the same file with the method
`Sample: fixes from run reports and round commits`, as the fixes sampled and how many were earned,
over-fixes, and unclear, split by whether the fix added production logic. Report the date
range, pull requests examined, the candidate and miss rates by month and their trend in the history,
the over-fix share and its trend, the patterns added, changed, or removed, and recommended bot
tuning.
