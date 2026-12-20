# Fix rounds

## Make the fixes

Fix every actionable finding with the response step 3 chose for it. An accepted risk, a rejected
finding, and a Spec decision get no code. Rerun only the checks the fixes affect, such as the tests
for the files they change. A check that takes minutes and covers more than the fixes, such as the
full test suite or a check of every commit, waits until the last round's fixes are made and then
runs once. When another agent makes the fixes, give it this rule in place of any such check its
earlier brief requires, and give it each finding's chosen response. Keep going while a Spec decision
waits for the user.

After every round of fixes, including the last, read the whole diff. How would you solve the
original task if you had known about all the verified failures from the start? Cut unnecessary
code and replace layers of fixes with one change at the source where possible. Preserve the
required behaviour and safeguards. Rerun the affected checks before another round or handover.

## Decide whether another round runs

A review has at most three rounds, counting every round even when the scope grows.

- Round two runs when a full review's round one had an actionable finding above `P3`, or a light
  review's round one had an actionable `P0` or `P1`.
- Round three runs when round two had an actionable `P0` or `P1`. Run only the Spec and Correctness
  reviewers. The Correctness reviewer also checks that the fix for each Standards `P0` or `P1`
  resolves it.
- When a fix from round three changes production logic, send that fix alone to the Correctness
  reviewer once, as Run a later round describes. This check isn't a fourth round, and nothing
  follows it. Weigh and fix what it finds, and report that fix as having no independent review. Put
  "Check" in its row's Round column.

Narrow each triggered round to the axes affected by the fixes.
Include the axis of each fix above `P3` and any other axis whose earlier conclusion
the fix could change. Keep Correctness for changes to security or data integrity. In round three
use Correctness for Standards fixes and still omit the Standards reviewer. Keep an axis when
unsure. Report which axes you skipped and why.

`P3` fixes need no further round. When no independent
reviewer checked a fix for a finding above `P3`, report that the fix had no independent review.

Never accept a finding just to end the loop. When you have rejected a finding twice and it is raised
again, stop arguing it and report both sides as a decision for the user, numbered as a `Q` item
under its axis.

## Run a later round

Run `review_scope.py --packet <packet>`. It refreshes `scope.diff` and writes `fixes.diff` with only
the changes since the previous round. Apply the Code review assignments in "delegation" to the
fixes, including the Standards choice for Astra's work. Give each reviewer `fixes.diff`, the
full `scope.diff` and `context.md` for context, and the earlier findings with their outcomes: fixed,
accepted as a risk, or rejected with a reason.

A later round confirms the fixes. It isn't a second review of the change. Ask each reviewer to check
that each fix for its axis resolves its finding and breaks nothing, to report anything else, inside
or outside `fixes.diff`, only when it would be `P0` or `P1`, and to raise an accepted risk or
rejected finding again only with new evidence. Ask Standards what could be removed or combined
while still resolving each finding. Later rounds skip the verifier and the contrarian, so verify
and weigh the findings yourself as step 3 describes.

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

A separate change later in the task, which the global rule says needs its own review, starts a new
review at round one. Delete the packet directory when the review ends.
