[All challenges](README.md) / EC-07

# Which searchable cards are safe to route to?

[Kin Lane: APIs.io Agent Card discovery](https://www.linkedin.com/posts/kinlane_most-published-agent-cards-are-not-actually-activity-7488198224982441984-qmqt) inspired this question.
[WWAA v5.6, p. 267, `route_forwarding`](../docs/v5.6/20-routing-and-discovery.md#page-267)

A catalog can help a person find a useful project even when a client cannot yet establish that the endpoint is eligible for this request.

**Reproduce.** Index three public synthetic cards for a translation service. A is reachable but advertises the wrong audience. B has a permitted audience but expired reachability evidence. C satisfies all policy checks but has the lowest popularity score. Refresh B, then change its endpoint while retaining the old evidence.

**Proposed behavior.** Assuming catalog publication is permitted, show all three with explicit eligibility reasons. Route only to C initially. B becomes eligible after fresh verification, then needs a new check for its changed endpoint. Apply hard constraints before ranking, and require separate permission to send data or spend.

**What would fail?** Choosing A on popularity, carrying verification across an endpoint change or deleting every unverified entry from the human catalog. Private discovery metadata must still stay private.

**Bring back** sanitized examples of real card shapes or synthetic equivalents, a table of index and route decisions, and how the client handles stale evidence. Which checks should a registry report and which must the caller repeat?

## Try it

Run the [small, offline illustration](../tools/challenge_examples.py) from the repository root:

```sh
python -B tools/challenge_examples.py -v -k test_07
```

[Share a result or counterexample](https://github.com/worldwideagent/wwaa-spec/issues/new?title=%5BEC-07%5D%20Which%20searchable%20cards%20are%20safe%20to%20route%20to%3F&body=WWAA%20v5.6%20p.%20267%20%2F%20route_forwarding%20%2F%20EC-07%0A%0AImplementation%20and%20version%3A%0A%0ASynthetic%20inputs%20and%20ordered%20steps%3A%0A%0AExpected%20vs.%20observed%20(including%20control)%3A%0A%0ALimits%20or%20counterexample%3A%0A%0AProposed%20change%20or%20question%3A%0A) · [Contribution guide](README.md#contribute-a-result)
