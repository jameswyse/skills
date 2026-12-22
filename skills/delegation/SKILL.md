---
name: delegation
description: Use before delegating work to another model or provider through T3's `delegate_task`, before a Codex session changes CloudFormation templates in an `aws` repository, and when a skill or instruction asks for an advisor or a contrarian check.
---

# Cross-provider delegation

The caller decides whether the work goes cross-provider. This skill picks the provider, model, and effort.

## Route the work

Read the session's provider and model from `orchestrator_capabilities` (`inheritedProviderInstanceId` and `inheritedModel`), not from your own model name, unless the T3 tools are absent.

| Work                                                                | Model                                           |
| ------------------------------------------------------------------- | ----------------------------------------------- |
| Taste subagents for code, architecture and UI                       | Opus                                            |
| Well-defined work you can check cheaply, including edits            | DeepSeek V4.1 Flash 1214                        |
| Changes to an `aws` repository with CloudFormation templates        | Opus                                            |
| Advisor on a complex or large task                                  | Fable, or Astra from a Fable session            |
| Investigations, including debugging, computer use and visual checks | Sol                                             |
| A skill's cross-provider step                                       | Sol from Claude, Opus from Codex                |
| Contrarian check                                                    | Grok plus Astra from Claude or Fable from Codex |

In an Astra session, keep implementation, design and investigations in the main thread unless the user or a skill asks for delegation. The exceptions here are CloudFormation changes and well-defined work for Flash.

In a Codex session, delegate every change to an `aws` repository with CloudFormation templates, such as `dms-aws`, to Opus, including small edits, the design and review fixes. GPT models overcomplicate this infrastructure. Give Opus the outcome and constraints, not a design of your own, and don't add resources, parameters or abstractions to what it returns.

### Well-defined work for Flash

From a top-level Claude or Codex thread, give Flash well-defined work, including edits, when all of these hold:

- You can check the result with a command, a test or a short diff, without redoing the work.
- Briefing and checking cost less than doing it yourself. Batch related small edits into one task, and do a quick lookup or a few-line change yourself.
- You have other work to do meanwhile, or the handoff keeps a lot of output out of your context.

Good fits are renames, deletions, file moves, repeating a pattern you've already applied once, inventories, reproducing a specific bug, a throwaway probe that confirms one expected behaviour, repeated test timings, sorting CI failures, test timeouts or compiler diagnostics, updating docs to match settled behaviour, tracing one mechanism and confirming that listed findings are fixed.

Keep design, interactive UI, sign-in, permissions, data migrations, CloudFormation, broad audits, judging whether something is still needed, and anything your next step waits on. Flash never replaces the usual investigator, reviewer, verifier, advisor or contrarian. Its edits are part of your change, so read the whole diff and review them as your own.

Select the exact Fireworks release labelled `DeepSeek V4.1 Flash 1214` from `dsh`. Call `delegate_task` with its catalogue ID unchanged, `role` set to `"research"` for read-only work or `"implementation"` for edits, and `target.options.reasoning_effort` set to `"high"` even if the default looks right. If the provider, release or high effort is unavailable, or the result is wrong or incomplete beyond a small fix, report why and finish the work by the original route. Never retry Flash or substitute another release.

In the brief:

- For edits, name the files it may change, an example to copy and the checks to run. Tell it to leave Git state alone unless it has its own worktree, and don't edit those files until it finishes.
- Ask for a report of at most 40 lines, with file and line references or exact commands and observed output, and any check that couldn't run.
- Tell it to report inaccessible inputs instead of recreating them.

Check its evidence against the original before relying on it.

### Code review

Unless the user specifies reviewers, use these defaults in every session, including standalone reviews and "review-pr". Send each axis its own task. Skip Spec without a spec. In fix rounds assign only the axes "code-review" selects.

| Model | Assignment          | Strength to use                                               |
| ----- | ------------------- | ------------------------------------------------------------- |
| Sol   | Standards           | Find gaps in test coverage and unnecessary complexity.        |
| Sol   | Spec                | Trace requirements to callers and observable results.         |
| Astra | Correctness         | Follow failures across callers, configurations and versions.  |
| Opus  | Focused Correctness | Exercise timing, shutdown, retries and migrations.            |
| Fable | Focused Correctness | Probe browser behaviour, loading order and access boundaries. |

**Standards for Astra's work.** If Astra added state to keep in sync, parallel paths, speculative fallbacks or layers around one operation, assign Standards to Opus in place of Sol. Use Fable if Opus is unavailable, then Sol if neither can run. Keep the full Standards brief. Apply this at either depth, only when Standards already runs. In a fix round judge only what the fixes added.

**Focused Correctness.** Only in round one of a full review, add a specialist for a concrete failure that could change the merge decision. Always cover credible risks of unauthorised access, exposure of private data or secrets, incorrect payments, or lost or corrupt records. Full depth alone adds no reviewer.

For each check, name the trigger, harm, reproduction or caller trace, and result that would change the decision. Prefer one specialist. A single browser test can cover a retry after reconnecting. Use both only when the second investigates a different serious failure the first check cannot settle, such as a tenant leak independent of a double debit. Group each specialist's checks in one call.

**Verification.** For each qualifying finding, try Fable, Opus and Sol in order. In an Opus session try Opus before Fable. If any Claude model reported it, move Sol to the front. Skip unavailable families and everyone who reported it on any axis. If none is eligible, verify it yourself and report the gap.

### Providers and options

| Model family | Provider      | `target.options`                                    |
| ------------ | ------------- | --------------------------------------------------- |
| Fable, Opus  | `claudeAgent` | `effort: "high"`                                    |
| Astra, Sol   | `codex`       | `reasoningEffort: "high"`, `serviceTier: "default"` |
| Grok         | `cursor`      | `reasoning_effort: "high"`, `fastMode: true`        |

- For the families in this table, pick the highest-versioned model from the provider's `models` list, not a remembered ID.
- Set each option in the table explicitly, using the option IDs the catalogue advertises for that model. For these families, leave out an option the catalogue doesn't list for the model. T3's defaults are unreliable.
- Taste subagents, and an advisor on the session's own provider, run as native subagents. Use `delegate_task` for everything else, and for those two when the native tool can't select the model.
- For a skill's generic cross-provider step, switch only from Fable or Opus on `claudeAgent` and Astra or Sol on `codex`. Otherwise keep the caller's same-provider path.

## Delegate

- Call `delegate_task` once per independent piece of work with `mode: "async"`, all in the same step. `mode: "wait"` runs the children in series. Then finish any independent work and end the turn.
- T3 wakes you on each completion. While other tasks from the same step are still running, end that turn without deciding anything from the reports that have arrived, such as which findings to fix or verify. Weigh them together once every task has completed or failed, which is when the calling skill continues.
- Give each call a distinct `clientRequestId`, stable across retries of that call, and a `role` that matches the work.
- Set `interactionMode` to `default` and `runtimeMode` to `inherit`. Never request a broader runtime mode, even when it would spare the child approval prompts.
- The child gets only the task prompt, in the parent's checkout. Write it to stand alone: the objective, the context and paths, a done condition, and the report you expect as plain text in its final message. For an investigation, ask for what it observed, without fixes.
- When the child shares your checkout, give its absolute path in the prompt and tell the child not to use any other checkout of the repository. Told only "the shared checkout", a child in a worktree can switch to the repository's main checkout and report on the wrong revision.
- For read-only work, say that the child must not modify files, run formatters, create commits, fetch, or change Git state, even when its checkout's instructions say to at the start of a task. Name one absolute directory outside the checkout where it may write probes and scratch files.
- Read-only also rules out side effects, so put these limits in the same prompt. Run anything that stages files, installs packages or builds in a copy inside that directory. Stop only processes the child started, by PID, never by name or port. Block outbound network access for any probe that runs application code, unless you authorise a named call, because a stub can fail and let the request reach a live service.
- For implementation that moves code between modules or components, or changes what one owns, also tell the child to read engineering's Design reference before its first edit.
- Put these rules, the no-delegation rule below, and the skills the child must load for its own work in the task prompt itself, before any brief, packet, or manifest path. A child may follow its checkout's start-of-task instructions before it opens a file the prompt points to.
- In every prompt, say that the child must not start agents or subagents, delegate, or apply this routing itself. It loads the same skills, so it would otherwise delegate back.

Treat the child's report as leads under the calling skill's verification rules.

## Fall back

Use the caller's same-provider path, which is a native subagent on the session's provider or your own work when there is none, when the T3 tools are absent, the target provider reports `canRunCrossProviderChildTask: false`, its catalogue lacks the target family, or the delegation fails. Report the provider and model that did the work, or the reason for the fallback. This fallback is a standing instruction from the user, so it isn't the unasked switch that T3 Code's own rules forbid.

## Advisor

Use when the global instructions ask for an advisor. They decide when to ask.

- Send the advisor your brief, routed as above with `role: "review"`, read-only. Give it the goal and constraints, your draft plan or the decision with your leaning, the alternatives you rejected and why, and the relevant paths. Ask for the biggest risks, a simpler approach if one exists, and its recommendation with reasons, and to say your approach holds instead of inventing changes. On a repeat consult, add its earlier advice and what has changed.
- Its advice is a lead. Adopt a suggestion that adds scope, a safeguard, or a mechanism only when it names a failure this system has, shown by a code path, a reproduction, or a stated requirement that you check yourself.
- Skip the consult, and report why, when you're a delegated task or subagent, the catalogue lacks the advisor's model, or its call fails. Never substitute another model.

## Contrarian

Use when a calling skill asks a contrarian to argue against a judgement you've made. The calling skill decides which judgements qualify, keeping to those where a wrong call would be costly. Two contrarians answer, Grok and the second model the routing table names. Grok is slow and Cursor usage is limited, so send every qualifying item in one call to each contrarian, both in the same step, never retry a failed call, and skip the check when nothing qualifies.

- Delegate as above with `role: "review"`.
- Keep the brief short. Give it each judgement, your reasoning, and the evidence quoted inline, such as the few lines of code, spec, or output it rests on, with secrets left out. List the most relevant files by absolute path. Ask it to argue from the brief first and open or search files only to test a specific objection.
- Ask for the strongest evidence-based case against each part in at most three sentences, without restating the brief, and for "no real objection" where it finds none.
- An objection changes your judgement only when it shows something you can check, such as a code path, a reproduction, a stated requirement, or an error in your reasoning, and it holds when you check it. One that restates the possibility, or argues from how bad the outcome would be, changes nothing. Two contrarians agreeing isn't evidence.
- Skip one contrarian, and report why, when a Fall back condition applies to it or its call fails. The other's reply still counts.
- Skip the whole check, and report why, when you're a delegated task or subagent, delegation is restricted, or the session already runs on Cursor.
- Never ask a contrarian to argue its own finding. Grok gets every qualifying item it didn't report, in one call. For each item, also ask the second model in the table unless it reported the item. In that case, use the other of Astra and Fable only if it neither reported the item nor leads the session. Otherwise Grok argues it alone.
- Never substitute another model for a contrarian that can't run.
