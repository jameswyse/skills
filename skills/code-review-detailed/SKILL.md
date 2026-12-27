---
name: code-review-detailed
description: Run the three-axis review with specialist checks, fix rounds and a full report, or calibrate it against past bot feedback. Only on explicit request.
disable-model-invocation: true
---

# Three-axis code review

Review three axes and keep their findings apart: a change can pass one and fail another, so never merge or rerank findings across axes.

- **Standards**: repository rules and code smells.
- **Spec**: the originating request, issue, or PRD.
- **Correctness**: defects in the changed behaviour, including places outside the diff that it reaches.

This replaces the default review for the same change. Use the shared scripts and references in `../code-review/`. In those references `<skill-dir>` means that shared directory.

## 1. Fix the scope

For someone else's change, read [Another author's change](../code-review/references/another-author.md) before choosing the spec and standards. Use "review-pr" to draft or post a review comment.

Run `python3 <skill-dir>/../code-review/scripts/review_scope.py`, with `--base <ref>` when the user gave a fixed point. It writes `scope.diff` and its file and commit lists to a private packet directory and prints their paths as JSON. The diff runs from the merge base to a snapshot of the working tree, so commits, uncommitted changes, and untracked files form one scope. With no fixed point it reviews a dirty tree against `HEAD`, and a clean one against the pull request's base or the remote's only default branch. When it reports a bad ref or no unambiguous base, ask for a fixed point. The diff doesn't reach inside submodules, so run the script again inside each path listed under `dirty_submodules` and review that scope too. When `changed_files` is 0 and no submodule is dirty, report that there is nothing to review and stop.

Keep secrets and raw sensitive data away from reviewers. Redact them in `scope.diff` and review those hunks yourself.

**Spec.** The spec is what the change was asked to do, combined from every source that exists: the user's request for the change in this conversation, each ticket or issue that the request, the branch name, or a commit message references, which you look up, and a path the user supplied. A request only to review the change isn't a spec. Fall back to a matching Markdown file under `docs/` or `specs/` only when none of those exists. Write the spec to `<packet>/spec.md`. With no spec, skip the Spec axis and report "no spec available".

**Context.** Start `<packet>/context.md` with the script's `context_question` and your answer. Answer nobody only when the change touches no front-end code or route and alters nothing people see or do, even from a backend, such as results, errors, emails, reports, alerts, command output or logs they act on. Describe actual use. Name the callers and whether they're trusted, the writers, processes and data, and whether this is product code, tooling or tests. Cite the source of each fact, including what the change deliberately leaves unhandled and why. Leave out inferred callers, output and effects you can't substantiate. Recommend adding missing facts that will matter again to the repository's `AGENTS.md` or equivalent rule file.

**Depth.** Run a full review when the change touches a trust boundary, authentication, authorisation, sensitive data, secrets, permissions, money, stored data or a migration, concurrency or background work, a public interface, or the dependency graph, or when the user asks for one. Every other change gets a light review. When unsure, run a full one.

**Standards sources.** The repository's rule files come first and override everything below. Tell the Standards reviewer to load "engineering" for the baseline rules. Then add what the diff touches:

- Code: the matching sections of [Code standards](../code-review/references/code-standards.md), plus the engineering [Design](../engineering/references/design.md) reference for ownership, interface, or seam placement.
- Tests: [Testing](../code-review/references/testing.md).
- Files or directories added, moved, renamed, split, merged, or deleted: [Codebase organisation and naming](../code-review/references/organisation-and-naming.md).
- React code: the React Doctor section of Code standards.
- A trust boundary, authentication, authorisation, sensitive data, secrets, permissions, security configuration, or the dependency graph: security is part of Standards, scoped to the diff.

## 2. Run the reviewers

Delegate every review, light or full. Track each candidate's axis, reporters and outcome from round one for the run report.

Don't edit the checkout while reviewers or the verifier are running, because a changed tree makes their findings stale. Make fixes only after step 3 has verified and weighed the round's findings, and read [Fix rounds](../code-review/references/fix-rounds.md) before the first.

### Delegated review

Use [Detailed review assignments](references/reviewers.md) for every round and verifier. Use "delegation" only for providers, call rules and contrarian checks. Record the failure, proposed check and evidence that would change the merge decision for each focused reviewer in `context.md`. Include the packet name in every brief.

- **Call rules.** Send one `delegate_task` per assignment with `role: "review"`, all in the same step, even on the session's own provider. Follow the Delegate section of "delegation".
- **Replacement rule.** If T3, the provider or the model is unavailable or a call fails, use a native subagent without parent history. For a missing Claude reviewer, prefer the other Claude model when selectable and it didn't just fail. Otherwise use the session's model. Preserve the assignments and never duplicate a model on an axis. If no distinct replacement can run, cover the gap yourself. Report any lost coverage.
- **No delegation at all.** Review the axes yourself, one at a time, with separate notes, and report that it ran without delegation and why.

### Brief the reviewers

Give each assignment one manifest in the packet with its axes, packet path, `context.md`, source paths, applicable instructions, step 3 priorities and reply format. For combined assignments label each finding by axis. In round one Standards reads the standards sources and Spec reads `spec.md`. Every Correctness manifest, including focused and fix checks, lists [Missed findings](../code-review/references/missed-findings.md) and [Over-fix patterns](../code-review/references/over-fix-patterns.md) to read before the diff. Answer the script's `standards_question` from the diff and record both in the Standards manifest. Use that answer to choose the Standards reviewer.

Give each reviewer only the skills its checks need. Standards owns engineering conventions and UX. Unless `context.md` answers nobody, load "ux" to pick specialists for the scope being reviewed. Tell Standards alone to load "ux" and each applicable specialist by name before reading the diff. Spec and Correctness still trace user impact.

In every task prompt, including native ones, name the skills and set these limits before the manifest path. Review only your assigned checks. Trace callers beyond the packet as needed. Never edit files or Git state, recapture scope, run this skill or start agents. Skip failures `context.md` rules out. Report evidence that contradicts it.

Use these instructions in round one. For later rounds use [Check a batch of fixes](../code-review/references/fix-rounds.md#check-a-batch-of-fixes).

- **Standards.** Compare the whole solution with the simplest way existing code could meet the request. For a simplification, name the code to remove and how real callers keep the required behaviour and safeguards. Report each breach or smell with its source, quoted hunk and concrete cost. Separate rules from judgement calls. For a test gap, name the regression that could escape and check adjacent coverage. Repository rules come first. Skip what tooling enforces.
- **Spec.** Report missing or partial requirements, unrequested behaviour or scope creep, and requirements whose implementation looks wrong. Quote the spec line for each.
- **Correctness.** Trace changed paths from inputs to outputs and side effects. Check empty, padded, boundary, malformed and duplicate inputs, failure, retry, actual concurrency and supported versions. Follow callers, configuration, builds, deployment and CI beyond the diff. Check the relevant Missed findings patterns. The default reviewer covers the whole scope. A focused reviewer checks only its assigned scenarios. Skip standards and style.

Reply format, most important first:

```text
1. [P1] src/orders/total.ts:42 Who encounters what consequence and when.
   Evidence: cite the caller, rule or requirement. Say what you reproduced or inferred and what remains unknown.
   Response: the smallest useful change and what it adds.
VERDICT: FINDINGS 1
```

A reviewer with nothing to report replies `VERDICT: CLEAN`. When a reply lists fewer findings than its count, ask for the rest. A reply without a verdict line, a timeout, or a failure is not a clean review.

### Gather verification evidence

After round one, check each Correctness candidate anyone marked `P0` or `P1` against step 3. Get independent verification only when the trigger, harm or need to block remains uncertain or disputed. Skip a separate verifier for an undisputed reproduction with a real caller and clear impact. A constructed input alone leaves reachability open.

Exclude all reporters when choosing a verifier. Group claims and original priorities by verifier, without your verdict. Ask each to reproduce or refute them read-only, identify real triggers and lasting harm, and give the cheapest fix. If no verifier can run, gather the evidence yourself and report the gap.

## 3. Verify and report

Verify every candidate yourself. Reuse evidence already checked against this revision, including from the previous step.

1. Re-open the cited hunk and its surrounding context.
2. Read the cited rule or spec line from its source. A requirement to keep behaviour identical covers only the inputs this system receives.
3. Check who can trigger the problem, which callers or settings allow it, what existing protections catch, and what still goes wrong. Separate a reproduced effect from evidence that the trigger occurs. A failing test of a constructed input establishes only the former. If missing context would change the decision, check it at the source or report the specific uncertainty.
4. Reject findings that are unsupported, duplicated, outside the scope, or already handled. Reject a Correctness finding whose trigger this system doesn't have: a future code edit, a caller, configuration, or data shape that doesn't exist, input a boundary already refuses, or concurrency the deployment lacks. A cheap fix alone never justifies a change.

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

Use Contrarian in "delegation" to challenge rejected findings that would be `P0` or `P1` if real and accepted risks involving security, data loss or corruption. For each fix that adds logic, ask whether it is necessary, how to simplify it and whether one change could replace several fixes. Skip duplicates and plainly refuted claims.

Before finishing, check the whole scope yourself once for high-risk correctness or security issues the reviewers missed.

Write actionable findings and Spec decisions in your own words under `## Standards`, `## Spec`, and `## Correctness`, and accepted risks under `## Accepted risks`. Merge duplicates within an axis. Number the items in the order presented: `F1` for an actionable finding, `Q1` for a Spec decision, `R1` for an accepted risk. A later round keeps an item's ID and continues after the highest number used. Start each item with its ID, its priority when it has one, and every reviewer that reported it, such as `F1 [P1] GPT-6.2-Astra, Claude Fable 5.2`. Use "Primary" for your own final pass.

Read [Reporting](../code-review/references/reporting.md) before writing the merge recommendation, findings and run report. Follow its rules for what to save or give inline.

## 4. Fix and repeat

When the task authorises fixes, make them as Fix rounds describes. Otherwise delete the packet directory and end the review with the report.

## Calibrate against bot comments

When asked to calibrate reviews, or to check what bot reviewers caught that this review missed, read [Calibration](../code-review/references/calibration.md).
