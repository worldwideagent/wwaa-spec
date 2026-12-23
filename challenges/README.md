# WWAA Open Engineering Challenges

Two agents each buy a pair of tickets. The buyer wanted one pair. Both
orders fit the budget. Where should the second order have stopped?

[Start with that case](02-exclusive-choice.md), or pick a problem below.
A failing trace, a competing design or a tiny adapter is a useful contribution.
You do not need a WWAA deployment or permission from the people cited here.

| ID | Engineering question | Starting point |
| --- | --- | --- |
| EC-01 | [Can a correction move a witness statement?](01-corrections.md) | [Volodymyr Pavlyshyn](https://www.linkedin.com/posts/pavlyshyn_aiagents-agentmemory-knowledgegraphs-activity-7511301529694543873-mxsG): Tiramemsu |
| EC-02 | [Can two valid checkouts buy twice the quantity?](02-exclusive-choice.md) | [Nick Lambert](https://www.linkedin.com/posts/nick-lambert-gb_i-think-most-people-missed-a-major-update-activity-7488564195211386881-_F9M): Truvera and AP2 |
| EC-03 | [Do two SDKs agree on the receipt bytes?](03-receipt-bytes.md) | [Sankalp Gilda](https://www.linkedin.com/posts/sankalp-gilda_oss-ai-agenticai-activity-7498817375375376384-xYaZ): A2A conformance vectors |
| EC-04 | [Which grant covers a quote after the terms change?](04-license-change.md) | [Erik Svilich](https://www.linkedin.com/posts/eriksvilich_iptc-c2pa-contentcredentials-activity-7504216917734248448-jukK): Encypher and publisher rights |
| EC-05 | [Can a read-only lookup quietly create a booking?](05-status-parity.md) | [Vatsal Patel](https://www.linkedin.com/posts/vatsal-patel-38251b115_github-vpai-grokaic-open-source-behavioral-activity-7500226482376482817-evEo): Agent Interaction Control |
| EC-06 | [Does importing a receipt change what it proves?](06-portable-evidence.md) | [Otto Jongerius](https://www.linkedin.com/posts/ottojongerius_agent-receipts-activity-7445602410850471936-hdBC): Agent Receipts |
| EC-07 | [Which searchable cards are safe to route to?](07-discovery.md) | [Kin Lane](https://www.linkedin.com/posts/kinlane_most-published-agent-cards-are-not-actually-activity-7488198224982441984-qmqt): APIs.io Agent Card discovery |
| EC-08 | [Does permission to inspect also allow sharing?](08-disclosure.md) | [Craig McLuckie](https://www.linkedin.com/posts/craigmcluckie_even-though-mcp-often-sits-on-familiar-oauth-activity-7427417987327938561-aTAi): Stacklok and MCP authorization |
| EC-09 | [What should a webhook retry say after a refund?](09-event-replay.md) | [Stephan Ewen](https://www.linkedin.com/posts/stephanewen_even-when-only-03-of-requests-fail-eg-activity-7419687978584952832-Woa1): Restate and webhook delivery |
| EC-10 | [What happens when a provider forgets the retry key?](10-retry-expiry.md) | [Damien Benveniste](https://www.linkedin.com/posts/damienbenveniste_how-can-durable-execution-for-ai-agents-survive-activity-7500943957695098882-uZGZ): Durable execution and payments |

These are open questions for anyone. The links credit public discussions;
they do not imply participation, endorsement or a defect in any named project.
The scenarios are our own. The challenges use the [published v5.6 draft](../docs/v5.6/README.md)
as a stable baseline. They do not amend it or establish conformance with
the [v5.6.2 review](../docs/v5.6.2/README.md).

**Related proposal.** Tim Zlomke asked what a receiver should do
when a material condition changes while a grant remains unrevoked. See
[proposed CORE-102 on Temporal Standing](../docs/proposals/temporal-standing/README.md) and its
[separate receiver tests](../composition/STANDING.md). This connects EC-04,
EC-05, EC-08, EC-09 and EC-10 without changing the original examples.

## Run the examples

From the repository root, with Python 3.9 or later:

```sh
python -B tools/challenge_examples.py -v
python -B tools/challenge_examples.py -v -k test_02
```

The [ten examples](../tools/challenge_examples.py) use only the standard
library and synthetic inputs. They illustrate a decision in each brief,
not the full challenge. They make no network requests, require no accounts
and move no money. A passing example is not evidence of a deployed guarantee.
For existing cross-component work, see the [composition checks](../composition/README.md).

## Contribute a result

1. Pick a brief and run its example. Change one assumption or reproduce it in an independent implementation.
2. Record versions, inputs, ordered events, expected and observed outcomes.
   Include one allowed case and one refusal, conflict or unknown result.
   Distinguish what you observed from what you could not inspect.
3. [Search for an existing issue](https://github.com/worldwideagent/wwaa-spec/issues) by EC number.
   Add your result there or use the brief's prefilled link. A counterexample
   is welcome even if you have no patch. Say how you would like to be credited.

Use synthetic or redacted traces only. Do not post credentials, private data
or confidential records. See [contribution and credit terms](../CONTRIBUTING.md)
before submitting code or proposed text. Keep proposed changes out of the
fixed editions. Cite other projects rather than copying their material.
