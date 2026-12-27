# Detailed review assignments

Unless the user specifies reviewers, use these defaults for this detailed review. In round one, keep Correctness independent. For light reviews give Standards and Spec to the Standards reviewer in one task. For full reviews send them separately. Skip Spec without a spec.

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

**Fix rounds.** Use one reviewer for the batch. Choose Astra for behaviour changes or mixed fixes. Otherwise use the Standards reviewer for Standards alone and Sol for Spec alone. Judge the Standards choice on the fixes. Add a focused reviewer only as Fix rounds directs.

**Verification.** For each qualifying finding, try Fable, Opus and Sol in order. In an Opus session try Opus before Fable. If any Claude model reported it, move Sol to the front. Skip unavailable families and everyone who reported it on any axis. If none is eligible, verify it yourself and report the gap.
