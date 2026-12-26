# Well-defined work for Flash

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
