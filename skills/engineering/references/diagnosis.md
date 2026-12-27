# Diagnose a failure

For diagnosis alone, leave the repository unchanged. Keep scripts and captures in the system temporary directory and remove them afterwards. Redact secrets. For an authorised fix, tag temporary logs with a unique prefix such as `[DEBUG-a4f2]`, then search for it and remove them before finishing.

Reproduce the exact symptom. After a restart, check the persistent state the failing code reads first. For intermittent failures, record the conditions and failures per attempt. For slowdowns, measure the workload before and after.

When several causes fit, share them in order of likelihood with a prediction for each. Keep testing without waiting for a reply. Before fixing a suspected security or data integrity issue with competing explanations, use the "delegation" contrarian check to challenge the cause and identify observations that distinguish the alternatives. Make those checks where practical.

Report the likely cause, evidence, confidence, affected scope, smallest fix and remaining uncertainty. Stop there for diagnosis alone. For an authorised fix, first reproduce the failure in a regression test that exercises the actual trigger when practical. Watch it fail, then pass after the fix and rerun the original scenario.
