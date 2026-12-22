[All challenges](README.md) / EC-10

# What happens when a provider forgets the retry key?

[Damien Benveniste: Durable execution and payments](https://www.linkedin.com/posts/damienbenveniste_how-can-durable-execution-for-ai-agents-survive-activity-7500943957695098882-uZGZ) inspired this question.
[WWAA v5.6, p. 732, `close_intent`](../docs/v5.6/40-commerce-closure-and-replacement.md#page-732)

A worker sends a USD 480 invoice payment on Friday at 17:00 UTC, then crashes before saving the receipt. The provider guarantees duplicate suppression for 24 hours. The worker resumes on Monday.

**Reproduce.** Use a fake clock and a local provider stub. Compare recovery just before expiry, exactly at the exclusive cutoff and on Monday. Repeat with revoked authority, changed payment details and an unavailable status endpoint. Model the deadline at provider acceptance, including any transit uncertainty.

**Proposed behavior.** A retry is eligible only while the same action, provider, principal, key and digest remain authorized and the remote guarantee still covers acceptance. Otherwise stop execution, retain the unresolved exposure and reconcile the original operation. A confirmed charge consumes the reservation once. A missing record alone does not free it. See CLS-006 and CLS-T05.

**What would fail?** Reissuing under a new key, assuming a durable local checkpoint extends provider retention, or treating a timeout as a rejection. When no authoritative resolution is possible, show the unresolved amount and a review path.

**Bring back** a restart trace with the provider's retention contract, clock assumptions, next permitted action and balance after each event. What evidence would justify another dispatch without risking a second payment?

## Try it

Run the [small, offline illustration](../tools/challenge_examples.py) from the repository root:

```sh
python -B tools/challenge_examples.py -v -k test_10
```

[Share a result or counterexample](https://github.com/worldwideagent/wwaa-spec/issues/new?title=%5BEC-10%5D%20What%20happens%20when%20a%20provider%20forgets%20the%20retry%20key%3F&body=WWAA%20v5.6%20p.%20732%20%2F%20close_intent%20%2F%20EC-10%0A%0AImplementation%20and%20version%3A%0A%0ASynthetic%20inputs%20and%20ordered%20steps%3A%0A%0AExpected%20vs.%20observed%20(including%20control)%3A%0A%0ALimits%20or%20counterexample%3A%0A%0AProposed%20change%20or%20question%3A%0A) · [Contribution guide](README.md#contribute-a-result)
