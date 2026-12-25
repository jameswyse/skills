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

Decide per fix before choosing the round or its axes. Leave these fixes out of both decisions
and out of the reviewers' assignments, even when another fix needs review:

- An isolated `P3` fix, such as wording that changes no behaviour or requirement.
- A test-only correction when you reproduced the failure, saw the corrected test pass and
  confirmed it still exercises the same behaviour with no weaker assertions or coverage.
  Record the failing and passing results. A test that used to pass without checking the
  behaviour needs the usual review.

Keep the usual review when a fix affects production behaviour, security, privacy, data integrity
or concurrency, when the fixes depend on each other or when unsure. Keep the original priorities.
If no fixes remain to review, go to End the review after the affected checks and final verification.

Apply these thresholds to the remaining fixes. Count at most three rounds even when the scope grows.

- Round two runs after a full review for any fix above `P3`, or after a light review for a
  `P0` or `P1` fix.
- Round three runs for a `P0` or `P1` fix from round two. Run only the Spec and Correctness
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

Report each fix above `P3` that had no independent review and why, even when the review
stopped after one round.

Never accept a finding just to end the loop. When you have rejected a finding twice and it is raised
again, stop arguing it and report both sides as a decision for the user, numbered as a `Q` item
under its axis.

## Run a later round

Run `review_scope.py --packet <packet>`. It refreshes `scope.diff` and writes `fixes.diff` with only
the changes since the previous round. Apply the Code review assignments in "delegation" to the
fixes, including the Standards choice for Astra's work. Give each reviewer `fixes.diff`, the
full `scope.diff` and `context.md` for context, and the earlier findings with their outcomes: fixed,
accepted as a risk, or rejected with a reason.

A later round confirms the fixes. Name the finding IDs assigned to each reviewer.
Ask each reviewer to check that each assigned fix resolves its finding and breaks nothing,
to report anything else inside or outside `fixes.diff` only when it would be `P0` or `P1`,
and to raise an accepted risk or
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
