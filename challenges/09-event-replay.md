[All challenges](README.md) / EC-09

# What should a webhook retry say after a refund?

[Stephan Ewen: Restate and webhook delivery](https://www.linkedin.com/posts/stephanewen_even-when-only-03-of-requests-fail-eg-activity-7419687978584952832-Woa1) inspired this question.
[WWAA v5.6, p. 733, `close_owner`](../docs/v5.6/40-commerce-closure-and-replacement.md#page-733)

A payment succeeds, an event is sent and the acknowledgment is lost. The buyer receives a refund before the next delivery attempt. The merchant needs current information and an accurate account of what happened.

**Reproduce.** Persist event E1 for a capture with revision 1. Simulate a lost reply. Append refund E2 at revision 2. Deliver E2 before retrying E1, restart the consumer, then redeliver both. Try reusing E1's identity with the changed amount as a negative control.

**Proposed behavior.** Keep E1's original event and identity stable. A separate, versioned current-state view may accompany it. Deduplicate by scoped event ID and check the bound content. Apply each effect once and never roll the projection back from revision 2. This adapts CLS-007's command rule to notifications; it is not a requirement that every transport envelope be identical.

**What would fail?** Regenerating the historical event from today's row, applying a second refund, or treating a different body under the same identity as an ordinary retry.

**Bring back** the event log, delivery attempts and the consumer's state after each step. Would you persist the enriched view at first delivery or refresh it independently, and what does a subscriber need to know to tell the difference?

## Try it

Run the [small, offline illustration](../tools/challenge_examples.py) from the repository root:

```sh
python -B tools/challenge_examples.py -v -k test_09
```

[Share a result or counterexample](https://github.com/worldwideagent/wwaa-spec/issues/new?title=%5BEC-09%5D%20What%20should%20a%20webhook%20retry%20say%20after%20a%20refund%3F&body=WWAA%20v5.6%20p.%20733%20%2F%20close_owner%20%2F%20EC-09%0A%0AImplementation%20and%20version%3A%0A%0ASynthetic%20inputs%20and%20ordered%20steps%3A%0A%0AExpected%20vs.%20observed%20(including%20control)%3A%0A%0ALimits%20or%20counterexample%3A%0A%0AProposed%20change%20or%20question%3A%0A) · [Contribution guide](README.md#contribute-a-result)
