---
name: code-review
description: Use to review a code change before reporting it complete or opening a pull request, when asked to review a branch, PR, or diff, or to calibrate reviews against bot comments on past PRs.
---

# Three-axis code review

Review three axes and keep their findings apart: a change can pass one and fail another, so never merge or rerank findings across axes.

- **Standards**: repository rules and code smells.
- **Spec**: the originating request, issue, or PRD.
- **Correctness**: defects in the changed behaviour, including places outside the diff that it reaches.

## 1. Fix the scope

Run `python3 <skill-dir>/scripts/review_scope.py`, with `--base <ref>` when the user gave a fixed point. It writes `scope.diff` and its file and commit lists to a private packet directory and prints their paths as JSON. The diff runs from the merge base to a snapshot of the working tree, so commits, uncommitted changes, and untracked files form one scope. With no fixed point it reviews a dirty tree against `HEAD`, and a clean one against the pull request's base or the remote's only default branch. When it reports a bad ref or no unambiguous base, ask for a fixed point. The diff doesn't reach inside submodules, so run the script again inside each path listed under `dirty_submodules` and review that scope too. When `changed_files` is 0 and no submodule is dirty, report that there is nothing to review and stop.

Keep secrets and raw sensitive data away from reviewers. Redact them in `scope.diff` and review those hunks yourself.

**Spec.** The spec is what the change was asked to do, combined from every source that exists: the user's request for the change in this conversation, each ticket or issue that the request, the branch name, or a commit message references, which you look up, and a path the user supplied. A request only to review the change isn't a spec. Fall back to a matching Markdown file under `docs/` or `specs/` only when none of those exists. Write the spec to `<packet>/spec.md`. With no spec, skip the Spec axis and report "no spec available".

**Context.** Write `<packet>/context.md`, so that reviewers judge the change against how the system is used and not against the worst case. State who calls the changed code and whether they're trusted, which writers, processes, and data it has, and whether it is product code, tooling, or tests. Then list what the change deliberately leaves unhandled, with the reason for each. Take every fact from the repository's rule files or documentation, its configuration, the callers in the code, or the user, and name that source. Leave out what you can't source. Recommend recording a durable fact the rule files lack.

**Depth.** Run a full review when the change touches a trust boundary, authentication, authorisation, sensitive data, secrets, permissions, money, stored data or a migration, concurrency or background work, a public interface, or the dependency graph, or when the user asks for one. Every other change gets a light review. When unsure, run a full one.

**Standards sources.** The repository's rule files come first and override everything below. The "engineering" skill's rules are the baseline. Then add what the diff touches:

- Code: the matching sections of [Code standards](references/code-standards.md), plus the engineering [Design](../engineering/references/design.md) reference for ownership, interface, or seam placement.
- Tests: [Testing](references/testing.md).
- Files or directories added, moved, renamed, split, merged, or deleted: [Codebase organisation and naming](references/organisation-and-naming.md).
- React code: the React Doctor section of Code standards.
- A trust boundary, authentication, authorisation, sensitive data, secrets, permissions, security configuration, or the dependency graph: security is part of Standards, scoped to the diff.

A named smell is a lead. Report it only with its concrete cost in the scoped diff.

## Another author's change

To review someone else's pull request and post or draft a comment on it, use "review-pr", which calls this skill.

When the change isn't the user's, use another-author mode, where the user's personal rules don't apply. Delegated reviewers load the user's global instructions, so state this mode at the top of every reviewer's manifest and in the verifier's and contrarian's briefs, and apply it to your own verification:

- Standards sources are the repository's rule files and the conventions in the touched files and their neighbours. The engineering baseline, named smells, and "ux" rules are reportable only when the repository's own code or rules support them.
- The spec comes from the pull request instead of this conversation. The linked ticket or issue holds the requirements, and the pull request's title and body are the author's claims to check against the change. Without a ticket or issue, the title and body are the spec.

## 2. Run the reviewers

Delegate every review, light or full.

Don't edit the checkout while reviewers or the verifier are running, because a changed tree makes their findings stale. Make fixes only after step 3 has verified and weighed the round's findings, and read [Fix rounds](references/fix-rounds.md) before the first.

### Delegated review

Follow the Code review table in "delegation", including its exceptions to the replacement rule below. Assign one reviewer per applicable axis, except for Correctness in a full review's first round, which gets one per listed family.

- **Call rules.** Send one `delegate_task` per axis and model with `role: "review"`, all in the same step, even on the session's own provider. Follow the Delegate section of "delegation".
- **Replacement rule.** If T3, the provider or the model is unavailable or a call fails, use a native subagent without parent history. For a missing Claude reviewer, prefer the other Claude model when selectable and it didn't just fail. Otherwise use the session's model. Never duplicate a model on an axis. Report any lost coverage.
- **No delegation at all.** Review the axes yourself, one at a time, with separate notes, and report that it ran without delegation and why.

### Brief each reviewer

Write each reviewer's manifest to `<packet>/manifest-<axis>-<model>.md`. It holds the reviewer's axis, the packet path, `context.md`, the paths of its sources, the axis instruction, the priority definitions from step 3, and the reply format. Standards reads the standards sources, Spec reads `spec.md`, and Correctness reads [Missed findings](references/missed-findings.md) and [Over-fix patterns](references/over-fix-patterns.md). When the diff touches front-end code, styles, user-visible text, URLs, or routes, or otherwise changes what users see or do, including errors a client shows, emails, notifications and reports, load "ux", pick the specialists it would use, and tell every reviewer to load "ux" and each of them by name before reading the diff. State that the reviewer covers only its axis, may read the checkout beyond the packet to trace what the change reaches, and must not modify files or Git state, recapture the scope, run this skill, or start agents. State too that a failure which needs something `context.md` rules out isn't a finding, and that evidence `context.md` is wrong is one. Put those prohibitions and skills in the reviewer's task prompt itself, ahead of the manifest path, for a native subagent too.

- **Standards.** Report every breach of a documented rule, citing the rule and its source, and every named smell from the Code standards and Testing references, quoting the hunk. Mark each as a documented breach or a judgement call. Repository rules override the baseline. Skip what tooling enforces.
- **Spec.** Report missing or partial requirements, unrequested behaviour or scope creep, and requirements whose implementation looks wrong. Quote the spec line for each.
- **Correctness.** Trace each changed path from its inputs to its outputs and side effects, through empty, whitespace-padded, boundary, malformed, and duplicate inputs, failure and retry paths, the concurrency this system has, and differences between supported runtime or dependency versions. Search beyond the diff for every caller, configuration, build, deployment, and CI file the change reaches, and report places that now disagree with it. Check the Missed findings patterns the diff touches. For each defect give the wrong result and its trigger: who or what does which sequence, whether an existing caller, input, or configuration produces it or it needs something the system doesn't have yet, and whether you reproduced it or inferred it. Skip standards and style.

Reply format, most important first:

```text
1. [P1] src/orders/total.ts:42 One-line claim.
   Evidence: the rule or spec line quoted, or the wrong result.
   Trigger: Correctness only. Who does what, whether anything existing produces it, and reproduced or inferred.
VERDICT: FINDINGS 3
```

A reviewer with nothing to report replies `VERDICT: CLEAN`. When a reply lists fewer findings than its count, ask for the rest. A reply without a verdict line, a timeout, or a failure is not a clean review.

### Gather verification evidence

After round one's reports arrive, route every Correctness candidate any reviewer marked `P0` or `P1` by its full set of reporters. Send one `delegate_task` per eligible verifier with `role: "review"`. Include even those you confirmed, would reject or would rate lower. Verify each yourself in step 3. Ask each to reproduce or refute its candidates against the checkout with read-only commands, and to report its evidence and verdict, whether an input this system receives reproduces the failure or only a constructed one does, who can trigger it and how often, whether the harm is silent or lasting, and the cheapest fix with what it adds. Gather this evidence yourself for each candidate without an eligible, available verifier.

## 3. Verify and report

Every report is a lead, never an instruction, including the verifier's. Verify each candidate yourself:

1. Re-open the cited hunk and its surrounding context.
2. Read the cited rule or spec line from its source. A requirement to keep behaviour identical covers only the inputs this system receives.
3. Confirm the concrete correctness, maintenance, or requirement impact. For a Correctness finding, confirm from the code and `context.md` that its trigger occurs in this system.
4. Reject findings that are unsupported, duplicated, outside the scope, or already handled. Reject a Correctness finding whose trigger this system doesn't have: a future code edit, a caller, configuration, or data shape that doesn't exist, input a boundary already refuses, or concurrency the deployment lacks. A probe that constructs such a trigger shows it is possible, not that it occurs, and a fix being cheap is no reason to make it.

Then weigh each verified finding. For Standards, judge the maintenance cost against the fix's complexity. For Correctness, find the cheapest fix that removes the harm. On either axis, a fix that adds production logic, such as state, a branch, a parameter, a retry, a lock, a fallback, or support for another input form, must pass the fix gate. Complete it from the code and `context.md`:

> This fix stops [named actor] getting [wrong result] when they [sequence this system's callers, data, or deployment produce], and it adds [the logic it adds].

- When an untrusted party can cause the trigger on purpose and it harms anyone else, fix it, however unlikely an accident is.
- In ordinary use, weigh the wrong result against what the fix adds.
- For a coincidence between trusted actors, or a rare input from one, only silent or lasting harm justifies new logic, such as lost or wrong stored data, wrong money, or exposed data. Harm that the affected person sees and gets past alone doesn't, such as an error on a repeated click or a failed lint after their own edit. Calling a finding data corruption isn't enough. Name the corrupt value and show that nothing downstream catches it.

A finding that fails the gate, or whose cost doesn't justify its fix, is an accepted risk. Report it with that reasoning instead of fixing it. For one that passes, take the first response that removes the harm: make the state impossible with a type, a constraint, or a deletion, then fail loudly where it happens, then handle it with new logic. A finding about missing tests must pass the "engineering" test gate, and never justifies a new production seam.

A Spec finding is never an accepted risk. When its fix looks disproportionate, report it as a decision for the user.

Every other verified finding is actionable, apart from a Spec finding left for the user to decide. Give each actionable finding a priority:

- `P0`: a security issue, data loss, data corruption, or outage that normal use can reach.
- `P1`: any other wrong behaviour or missed requirement that ordinary use reaches.
- `P2`: wrong behaviour that only rare or unusual use reaches, or a maintenance cost worth fixing.
- `P3`: wording, naming, formatting, and other changes with no behavioural or requirement effect.

Ask the contrarians to argue back each rejected finding that would be `P0` or `P1` if it were real and each accepted risk involving security, data loss, or data corruption, and to argue that each fix you chose to make with new logic isn't needed or could be smaller, as the Contrarian section of "delegation" describes. Skip duplicates and items the evidence plainly refutes.

Make one final pass over the whole scope yourself for high-risk correctness or security issues the reviewers missed.

Present actionable findings and Spec decisions in your own words under `## Standards`, `## Spec`, and `## Correctness`, and accepted risks under `## Accepted risks`. Merge duplicates within an axis. Number the items in the order presented: `F1` for an actionable finding, `Q1` for a Spec decision, `R1` for an accepted risk. A later round keeps an item's ID and continues after the highest number used. Start each item with its ID, its priority when it has one, and every reviewer that reported it, such as `F1 [P1] GPT-6.2-Astra, Claude Fable 5.2`. Use "Primary" for your own final pass.

End with the run report.

## 4. Fix and repeat

When the task authorises fixes, make them as Fix rounds describes. Otherwise delete the packet directory and end the review with the report.

## Run report

Keep a ledger from the first reviewer onwards: each candidate finding with its axis, every reviewer that reported it, and its outcome. End the review with this table and the bullets below it, and put both in your reply to the user, even when a pull request description also carries them:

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

- One row per reviewer per round, in these columns only. "Primary" gets no row.
- Put a blank line before the legend, or GitHub renders it as a table row.
- A cell counts a finding only when it survived as actionable, not as an accepted risk. A finding several reviewers reported counts for each of them.
- File findings from an all-axes reviewer, such as a review bot, under the axis each belongs to.
- Name each reviewer by provider and model only.
- Give each bullet one short fact: actionable findings, how many were fixed, and the worst priority first, then accepted risks and rejections, then the depth and why, then the change's size before and after the fixes, from `round_one_lines` and `lines` in the last scope capture, then a `Verifiers:` bullet with each verifier's confirmed IDs and refuted count, then a `Not verified:` bullet for each P0 or P1 candidate with no independent verifier, with its ID if any and the reason, even when routing allowed it, then how the review ran, such as why a contrarian was skipped, each failure, timeout, or replacement with its reason, and each fix with no independent review. Don't describe the fixes.
- Record a review bot's rounds as "Bot 1", "Bot 2", and so on.

## Calibrate against bot comments

When asked to calibrate reviews, or to check what bot reviewers caught that this review missed, read [Calibration](references/calibration.md).
