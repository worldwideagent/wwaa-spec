[All challenges](README.md) / EC-05

# Can a read-only lookup quietly create a booking?

[Vatsal Patel: Agent Interaction Control](https://www.linkedin.com/posts/vatsal-patel-38251b115_github-vpai-grokaic-open-source-behavioral-activity-7500226482376482817-evEo) inspired this question.
[WWAA v5.6, p. 744, `close_tests_a`](../docs/v5.6/40-commerce-closure-and-replacement.md#page-744)

A booking request never reaches the merchant. Both the human interface and an agent tool return "not found" on lookup. One also schedules a purchase in the background.

**Reproduce.** Start each interface from an identical empty order store and a dropped request. Run STATUS twice through the UI, WebMCP and a direct API if available. Inspect the order journal, holds, queued commands and worker activity. Restart the worker and drain pending work. Run an authorized EXECUTE separately as a positive control.

**Proposed behavior.** STATUS may write diagnostic logs but must never schedule execution, create an order or reserve funds. The positive control must create one order and a duplicate delivery must not add another. Compare effects as well as return values. See CLS-T04.

**What would fail?** Identical responses conceal a queued retry. An empty order table sampled before the worker runs is inconclusive. A disabled worker also makes a broken test appear safe.

**Bring back** a small AIC behavior contract or equivalent trace with one compliant path and one intentionally faulty local stub. Which observations would make the result inconclusive when a queue or downstream service is outside the tester's view?

## Try it

Run the [small, offline illustration](../tools/challenge_examples.py) from the repository root:

```sh
python -B tools/challenge_examples.py -v -k test_05
```

[Share a result or counterexample](https://github.com/worldwideagent/wwaa-spec/issues/new?title=%5BEC-05%5D%20Can%20a%20read-only%20lookup%20quietly%20create%20a%20booking%3F&body=WWAA%20v5.6%20p.%20744%20%2F%20close_tests_a%20%2F%20EC-05%0A%0AImplementation%20and%20version%3A%0A%0ASynthetic%20inputs%20and%20ordered%20steps%3A%0A%0AExpected%20vs.%20observed%20(including%20control)%3A%0A%0ALimits%20or%20counterexample%3A%0A%0AProposed%20change%20or%20question%3A%0A) · [Contribution guide](README.md#contribute-a-result)
