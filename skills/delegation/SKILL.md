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

Read [Flash](references/flash.md) before deciding what to give Flash. It covers eligibility, provider settings, checks and fallback.

### Code review

Unless the user specifies reviewers, use these defaults in every session, including standalone reviews and "review-pr". In round one, keep Correctness independent. For light reviews give Standards and Spec to the Standards reviewer in one task. For full reviews send them separately. Skip Spec without a spec.

| Model | Assignment          | Strength to use                                               |
| ----- | ------------------- | ------------------------------------------------------------- |
| Sol   | Standards           | Find gaps in test coverage and unnecessary complexity.        |
| Sol   | Spec                | Trace requirements to callers and observable results.         |
| Astra | Correctness         | Follow failures across callers, configurations and versions.  |
| Opus  | Focused Correctness | Exercise timing, shutdown, retries and migrations.            |
| Fable | Focused Correctness | Probe browser behaviour, loading order and access boundaries. |

**Standards for Astra's work.** If Astra added state to keep in sync, parallel paths, speculative fallbacks or layers around one operation, assign Standards to Opus in place of Sol. Use Fable if Opus is unavailable, then Sol if neither can run. Keep any assigned Spec checks.

**Focused Correctness.** In round one, add a specialist only for a full review with a concrete failure that could change the merge decision. Always cover credible risks of unauthorised access, exposure of private data or secrets, incorrect payments, or lost or corrupt records. Full depth alone adds no reviewer.

For each check, name the trigger, harm, reproduction or caller trace, and result that would change the decision. Prefer one specialist. A single browser test can cover a retry after reconnecting. Use both only when the second investigates a different serious failure the first check cannot settle, such as a tenant leak independent of a double debit. Group each specialist's checks in one call.

**Fix rounds.** Use one reviewer for the batch. Choose Astra for behaviour changes or mixed fixes. Otherwise use the Standards reviewer for Standards alone and Sol for Spec alone. Judge the Standards choice on the fixes. Add a focused reviewer only as "code-review" directs.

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
- Read-only also rules out side effects, so put these limits in the same prompt. Run anything that stages files, installs packages or builds in a copy inside that directory. Leave `.git` out of the copy, because a worktree's `.git` still points at the shared repository, and never link its `node_modules` or other dependencies back to the checkout. Run a tool in the checkout by its path, such as `node_modules/.bin/<tool>`, because `pnpm exec` and `pnpm run` can install packages and run `prepare` hooks first. Stop only processes the child started, by PID, never by name or port. Block outbound network access for any probe that runs application code, unless you authorise a named call, because a stub can fail and let the request reach a live service.
- Put these rules, the no-delegation rule below, and the skills the child must load for its own work in the task prompt itself, before any brief, packet, or manifest path. A child may follow its checkout's start-of-task instructions before it opens a file the prompt points to.
- In every prompt, say that the child must not start agents or subagents, delegate, or apply this routing itself. It loads the same skills, so it would otherwise delegate back.

Treat the child's report as leads under the calling skill's verification rules.

## Fall back

Use the caller's same-provider path, which is a native subagent on the session's provider or your own work when there is none, when the T3 tools are absent, the target provider reports `canRunCrossProviderChildTask: false`, its catalogue lacks the target family, or the delegation fails. Report the provider and model that did the work, or the reason for the fallback. This fallback is a standing instruction from the user, so it isn't the unasked switch that T3 Code's own rules forbid.

## Advisor

When the global instructions call for an advisor, read [Advisor](references/advisor.md) for when to skip the consult and how to brief and assess it.

## Contrarian

The calling skill selects judgements where a wrong call would be costly. Group them into one `delegate_task` per model with `role: "review"`, sent together. Skip when nothing qualifies. Skip and say why for subagents, delegated tasks, restricted delegation or a session on Cursor.

Never assign a finding to its reporter. Send every qualifying item to Grok and the second model in the routing table, excluding each model's own findings. If the second model reported an item, use the other of Astra and Fable for that item unless it also reported it or leads the session. In that case Grok argues it alone. If a model can't run or fails, report the gap and use the other reply. Never retry or substitute another model.

In a short brief, quote the evidence without secrets and give your reasoning and relevant absolute paths. Ask them to argue from the brief without restating it, reading files only to test a specific objection. Request the strongest objection in up to three sentences per item or "no real objection". Act only on evidence you verify. Agreement, speculation and severity alone prove nothing.
