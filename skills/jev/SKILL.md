---
name: jev
description: Use for TypeSafe's Jev through Executor or to classify, filter or score many records against fixed criteria. Skip deterministic checks and open-ended reasoning.
---

# Jev

Use Jev for a judgement you can express as a yes or no, a choice from a list or an ordered rating. Use code for exact matches, counts and thresholds. Keep diagnosis, approvals and final review with the responsible agent.

## Call Jev

1. Send only the fields needed for the judgement. Leave out secrets. Check that TypeSafe is approved for any private or client data before sending it. Approval for another provider doesn't cover TypeSafe.
2. Search Executor's `jev` namespace and describe `tools.jev.evaluate`. Use the linked account ID from discovery. If no account is available, ask the user to connect one in Executor. Never ask for a key in chat.
3. Pass `{ accountId, input: { model: "jev-1.16.0", state, questions } }`. Use the exact version unless the user requests another. The default `jev-latest` has resolved to 1.14.0, and `listModels` can omit working version IDs. Check the returned `model` and report any mismatch or unavailable version.
4. Put the text or JSON to assess in `state`. Give each question its own ID in `questions` and read the matching entry in `answers`. Batch independent questions about one record in one call. For many records, use Executor's `execute` to process small batches, keep record IDs and return only the needed results and any failures.

## Ask one thing at a time

- `noul` returns the probability of yes in `noul`. Define both outcomes, including what to do with missing evidence.
- `choice` returns a label. Map each allowed label to its meaning in `criteria`. Include an unknown option when the evidence may be incomplete.
- `score` returns a zero-based position in an ordered `criteria` array of two to ten descriptions. Check the legend. Confidence is separate from the rating.

This question checks the last attempt in a CI log.

```json
{
  "unresolved": {
    "type": "noul",
    "instructions": "Did the test still fail on its final attempt?",
    "criteria": {
      "true": "The final attempt shows a test failure.",
      "false": "The test passed on retry or no final failure is recorded."
    }
  }
}
```

Check borderline, conflicting or consequential results against the source. A high probability can still miss an exception or a conditional action. Never count missing answers or failed calls as passes. When evaluating skills, keep Jev's judgements separate from the official verdicts in `scripts/eval-skills`.
