[All challenges](README.md) / EC-01

# Can a correction move a witness statement?

[Volodymyr Pavlyshyn: Tiramemsu](https://www.linkedin.com/posts/pavlyshyn_aiagents-agentmemory-knowledgegraphs-activity-7511301529694543873-mxsG) inspired this question.
[WWAA v5.6, p. 101, `temporal`](../docs/v5.6/02-memory-and-provenance.md#page-101)

An agent exports a corrected employment record. The receiving agent sees a witness beside the new employer. Did the witness actually confirm the change?

**Reproduce.** On Tuesday Alice confirms revision r1: "I work at Acme." On Friday an editor records r2: "Alice worked at Beta from Monday." The correction is backdated. Export both revisions, the original confirmation and the supersession edge. Import them in reverse order into a fresh store.

**Proposed behavior.** Keep the witness attached to r1. A query asking what was known on Tuesday should still return Acme. A query on Friday about Monday can return the corrected claim with its own source. If Alice independently confirms r2, that new confirmation can travel with it.

**What would fail?** Copying every annotation to r2 invents testimony. Deleting r1 erases the explanation for Tuesday's decision. A late import of r1 must not make it current again.

**Bring back** a two-store export and the answers to both queries, including revision IDs. Which annotations can safely follow a correction, and how should a reader distinguish a carried note from a renewed attestation?

## Try it

Run the [small, offline illustration](../tools/challenge_examples.py) from the repository root:

```sh
python -B tools/challenge_examples.py -v -k test_01
```

[Share a result or counterexample](https://github.com/worldwideagent/wwaa-spec/issues/new?title=%5BEC-01%5D%20Can%20a%20correction%20move%20a%20witness%20statement%3F&body=WWAA%20v5.6%20p.%20101%20%2F%20temporal%20%2F%20EC-01%0A%0AImplementation%20and%20version%3A%0A%0ASynthetic%20inputs%20and%20ordered%20steps%3A%0A%0AExpected%20vs.%20observed%20(including%20control)%3A%0A%0ALimits%20or%20counterexample%3A%0A%0AProposed%20change%20or%20question%3A%0A) · [Contribution guide](README.md#contribute-a-result)
