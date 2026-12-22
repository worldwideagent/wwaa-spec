[All challenges](README.md) / EC-03

# Do two SDKs agree on the receipt bytes?

[Sankalp Gilda: A2A conformance vectors](https://www.linkedin.com/posts/sankalp-gilda_oss-ai-agenticai-activity-7498817375375376384-xYaZ) inspired this question.
[WWAA v5.6, p. 739, `close_records`](../docs/v5.6/40-commerce-closure-and-replacement.md#page-739)

Two SDKs parse a receipt into identical fields. That does not show that they constructed the same bytes for the issuer to sign.

**Reproduce.** Start with the [synthetic owner receipts](../docs/v5.6/conformance/receipts/README.md). Name a test-only encoding profile, version and domain. For the first example, reorder object members, vary whitespace and change only the placeholder signature. Then change the slice ID, or reverse two distinct array elements. Supply duplicate object members as raw text in a rejection case.

**Proposed behavior.** Under CLS-026 omit only the top-level signature from the covered members. Independent encoders should agree byte for byte for equivalent inputs and preserve meaningful differences. Reject duplicate members before converting them to a map. Keep signatures and live credentials out of this exercise.

**What would fail?** Round-tripping through a single library can hide a shared mistake. A schema pass alone cannot tell us what a second implementation would sign. The local example only covers an ASCII subset; it specifies no universal wire encoding.

**Bring back** two independent language runs, original inputs, expected bytes in hex and field-level explanations for mismatches. Would checked-in byte vectors, a reference encoder or both make a better SDK release check?

## Try it

Run the [small, offline illustration](../tools/challenge_examples.py) from the repository root:

```sh
python -B tools/challenge_examples.py -v -k test_03
```

[Share a result or counterexample](https://github.com/worldwideagent/wwaa-spec/issues/new?title=%5BEC-03%5D%20Do%20two%20SDKs%20agree%20on%20the%20receipt%20bytes%3F&body=WWAA%20v5.6%20p.%20739%20%2F%20close_records%20%2F%20EC-03%0A%0AImplementation%20and%20version%3A%0A%0ASynthetic%20inputs%20and%20ordered%20steps%3A%0A%0AExpected%20vs.%20observed%20(including%20control)%3A%0A%0ALimits%20or%20counterexample%3A%0A%0AProposed%20change%20or%20question%3A%0A) · [Contribution guide](README.md#contribute-a-result)
