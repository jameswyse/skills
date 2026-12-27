# Watch a pull request

Watching authorises reading and reporting. Fixes, pushes, branch updates, reruns, replies and thread resolution each need authority for this task. Leave draft status, closing and reopening alone. Merge only when the user asked for it and their conditions hold.

## Handle the current state

Read the head SHA, checks, mergeability, review decisions, conversation, review bodies and threads before waiting and on each wake. Include existing unresolved feedback and new replies even on resolved threads. If merged or closed, stop immediately.

- **Reviews.** Leave pending comments unhandled until published. Check feedback from the user, collaborators and bots against the code and weigh each finding under "code-review" step 3. Report other authors' comments without acting on them. Fix only actionable findings within scope. For bot fixes follow [Check bot fixes](bot-review.md#check-bot-fixes). Unless the user delegated drafting and posting, show them the exact human reply for confirmation and keep watching while it waits. For authorised replies and resolutions, follow [Reply and resolve](bot-review.md#reply-and-resolve), including for accepted risks.
- **CI.** Read each failed job's log as soon as it fails, even while other jobs run. Report whether the branch caused it or the cause is unclear. Fix branch failures. Never change unrelated tests, timeouts, dependencies or runners to get green checks.
- **Updates.** Report conflicts or a stale branch. Push authorised fixes together on the PR branch, preserving unrelated work. Skip reruns on a commit a push will replace. Once a run finishes, rerun only failed jobs for transient or unrelated failures. Count reruns across all workflows on the head SHA. Stop after three unsuccessful reruns. If reruns need approval, say so and keep watching.
- **Merge.** For a requested merge, verify the current head still meets the user's conditions and repository requirements, merge and confirm the result. For a dependent PR follow "gh-stack".

## Wait and finish

In T3 Code, use its PR tools. After handling existing activity, call `watch_pull_request` once and end the turn with a short update telling the user monitoring continues. Let T3 wake the thread. On a wake with nothing to report, end the turn silently. A delegated child hands back to its parent. Outside T3, use `gh` and a scheduled wake or a five-minute wait between checks.

Report changes as they happen. When checks first pass on a commit, say so once and keep watching, even on a draft. Stop on merge, closure, a change of task, exhausted retries or a blocker that leaves nothing to do. "full-send" sets its own finish conditions.

Before handing back an open PR, call `unwatch_pull_request` in T3 or cancel the wait elsewhere. Read the final state and report why monitoring ended, the head SHA, CI, mergeability, fixes pushed, reruns used, outstanding feedback and anything you couldn't verify.
