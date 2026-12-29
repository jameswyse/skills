# Fix rounds

## Make the fixes

Fix every actionable finding with the response step 3 chose for it. An accepted risk, a rejected
finding, and a Spec decision get no code. Rerun only the checks the fixes affect, such as the tests
for the files they change. A check that takes minutes and covers more than the fixes, such as the
full test suite or a check of every commit, waits until the last round's fixes are made and then
runs once. When another agent makes the fixes, give it this rule in place of any such check its
earlier brief requires, and give it each finding's chosen response. Keep going while a Spec decision
waits for the user.

Check the fixes together. Could one change at the source resolve several findings? Cut unnecessary
layers, preserve safeguards and rerun affected checks before another round or handover.

## Decide whether another round runs

Leave isolated `P3` fixes out. Also exclude a test-only correction when you saw the same behaviour
fail then pass with no weaker assertions or coverage. Record both results. A test that used to
pass without checking the behaviour still needs review.

- After a full review, check fixes above `P3` in round two. After a light review, check `P0` and
  `P1` fixes. Include dependent fixes. If a fix introduces a full-review risk, include it at
  either depth. Keep the original priorities and include a fix when unsure.
- Run round three only to check fixes for unresolved or new `P0` or `P1` findings from round two.
  Stop after three rounds. Verify any remaining fixes yourself.

Report each fix above `P3` that lacked independent review and why, even after a single round.

Never accept a finding just to end the loop. If a finding you rejected twice comes back, report
both sides as a numbered `Q` decision under its axis.

## Check a batch of fixes

Run `review_scope.py --packet <packet>` to refresh `scope.diff` and capture the changes since
round one in `fixes.diff`. For round three, add `--reviewed-tree <tree>` using the `tree` ID
reviewed in round two. Refreshing alone keeps the same baseline.
For a late fix after the packet is gone, use the diff from
the last reviewed revision and the saved report in a fresh packet. Keep unrelated changes out
of the batch.

Give one reviewer the batch across axes using [Detailed review assignments](reviewers.md) and step 2. In one manifest include
the finding IDs, failures, affected callers, fix diff, regression checks and results. Supply
only relevant requirements, rules and prior decisions. Judge `standards_question` on the fixes.
Include Correctness for behaviour changes. Name only the skills these checks need.

Ask whether each fix resolves its finding, preserves safeguards and could be simpler. Follow
affected callers as needed. Read the wider diff only to resolve a specific question. Report an
unresolved finding by ID and any new `P0` or `P1` caused or exposed by the fixes, labelled by
axis, with the step 2 verdict. Reopen a rejected finding or accepted risk only on new evidence.

Add a specialist only for a distinct serious failure the batch reviewer cannot settle. Name the
trigger and decisive check. Skip the verifier and contrarian in later rounds. Verify and weigh
the findings yourself under step 3.

## When a fix draws findings of its own

A later-round finding against code that an earlier fix added means the fix has the wrong shape.
Don't patch the patch. Go back to the original finding and choose its response again:

1. Replace the fix with one change that makes the reported cases impossible, as the engineering
   [Design](../../engineering/references/design.md) reference describes for a growing list of
   special cases.
2. Fail loudly at the place the bad state appears, in place of handling it.
3. When the original finding only passed the fix gate because the fix looked small, remove the fix
   and report the finding as an accepted risk with the gate's answers.

## End the review

When fixes followed the last round, run `review_scope.py --packet <packet>` once more, so that
`lines` in its output is the size of the change as it now stands. The run report sets it beside
`round_one_lines`, the size when the review started.

For bot fixes follow [Check bot fixes](../../open-pr/references/bot-review.md#check-bot-fixes). A separate change
later in the task starts at round one. Delete the packet directory when the review ends.
