[All challenges](README.md) / EC-02

# Can two valid checkouts buy twice the quantity?

[Nick Lambert: Truvera and AP2](https://www.linkedin.com/posts/nick-lambert-gb_i-think-most-people-missed-a-major-update-activity-7488564195211386881-_F9M) inspired this question.
[WWAA v5.6, p. 736, `close_successor`](../docs/v5.6/40-commerce-closure-and-replacement.md#page-736)

A buyer wants one pair of tickets for Saturday. Two agents each find a pair for GBP 140. Both purchases together cost GBP 280, below the GBP 300 ceiling. The money check passes even when the buyer gets four tickets.

**Reproduce.** Give both agents the same exclusive choice, slice and generation. Synchronize them immediately before reservation. Run both commit orders, lose the winner's reply, then restart the other agent. Repeat with two explicitly independent choices and enough budget for both.

**Proposed behavior.** Atomically claim the private choice before dispatch. With two healthy contenders exactly one can proceed; an uncertain result keeps the choice occupied. For two independent choices both should succeed. Do not infer exclusivity from dates or send a private choice ID to the merchant.

**What would fail?** A spending cap alone allows both. A blanket lock per customer rejects two legitimate purchases. Releasing the choice on timeout allows a delayed duplicate.

**Bring back** a redacted AP2-to-WWAA mapping and two transaction histories showing the order of claims and dispatches. Which component can serialize the choice across merchants without linking the buyer's unrelated purchases? See CLS-016 and CLS-T11. This is a proposed adapter test, not a claim about AP2 implementations.

## Try it

Run the [small, offline illustration](../tools/challenge_examples.py) from the repository root:

```sh
python -B tools/challenge_examples.py -v -k test_02
```

[Share a result or counterexample](https://github.com/worldwideagent/wwaa-spec/issues/new?title=%5BEC-02%5D%20Can%20two%20valid%20checkouts%20buy%20twice%20the%20quantity%3F&body=WWAA%20v5.6%20p.%20736%20%2F%20close_successor%20%2F%20EC-02%0A%0AImplementation%20and%20version%3A%0A%0ASynthetic%20inputs%20and%20ordered%20steps%3A%0A%0AExpected%20vs.%20observed%20(including%20control)%3A%0A%0ALimits%20or%20counterexample%3A%0A%0AProposed%20change%20or%20question%3A%0A) · [Contribution guide](README.md#contribute-a-result)
