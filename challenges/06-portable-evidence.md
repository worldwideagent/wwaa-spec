[All challenges](README.md) / EC-06

# Does importing a receipt change what it proves?

[Otto Jongerius: Agent Receipts](https://www.linkedin.com/posts/ottojongerius_agent-receipts-activity-7445602410850471936-hdBC) inspired this question.
[WWAA v5.6, p. 197, `execution_scope`](../docs/v5.6/14-portable-execution-evidence.md#page-197)

A mail agent records a request to send message M. A provider acknowledges acceptance. A second client imports both receipts and displays "delivered." Which record supports that last claim?

**Reproduce.** Stage three synthetic assertions: the agent requested M, the provider accepted M, and a designated recipient service reported delivery of M. Give a fresh verifier the first two in both orders. Add a delivery receipt for another message before supplying the correct one. Assume the issuer roles were established independently.

**Proposed behavior.** Retain each assertion's issuer, role, event, operation ID and scope. With only the first two, acceptance is supported and delivery remains unknown. The last matching receipt supports delivery to the named service only. It says nothing about a human reading the message.

**What would fail?** Treating a signed statement as proof of every downstream event, joining on subject line alone or upgrading an agent's own claim to a provider's attestation. Repeating the same evidence must not create another event.

**Bring back** a minimal Agent Receipts example and a WWAA import/export mapping. Strip addresses and body text. Which field or external trust decision is essential to stop a receiving client strengthening the claim? This is an illustrative application of scoped portable assertions, not a new mail standard.

## Try it

Run the [small, offline illustration](../tools/challenge_examples.py) from the repository root:

```sh
python -B tools/challenge_examples.py -v -k test_06
```

[Share a result or counterexample](https://github.com/worldwideagent/wwaa-spec/issues/new?title=%5BEC-06%5D%20Does%20importing%20a%20receipt%20change%20what%20it%20proves%3F&body=WWAA%20v5.6%20p.%20197%20%2F%20execution_scope%20%2F%20EC-06%0A%0AImplementation%20and%20version%3A%0A%0ASynthetic%20inputs%20and%20ordered%20steps%3A%0A%0AExpected%20vs.%20observed%20(including%20control)%3A%0A%0ALimits%20or%20counterexample%3A%0A%0AProposed%20change%20or%20question%3A%0A) · [Contribution guide](README.md#contribute-a-result)
