# Automerge interoperation probe

This isolated experiment uses the actual JavaScript library. It changes no WWAA repositories or accounts. The fixture fixes the change timestamps and author and actor IDs. The IDs are synthetic and carry no authentication. Results were reproduced with Node 24.24.0 and `@automerge/automerge` 3.6.0.

## Run

From this directory, install the single lockfile dependency and compare two independent local runs.

```sh
npm ci --ignore-scripts --no-audit --no-fund
node experiment.mjs > actual.json
cmp expected.json actual.json
npm test --silent | cmp expected.json -
```

For an air-gapped repeat, prefill the npm cache with the first command on a connected system. Copy the cache and add `--offline` to the install command on the test machine. The experiment itself makes no network calls. Dependencies are excluded from the research bundle.

## Fixture and observations

| Step | Assertion on the actual library |
| --- | --- |
| Checkpoint | The document describes a scientific source r1 with an old attribution and grant g1. |
| Concurrent edits | A updates the source, attribution and grant. B creates procedure p1 referencing r1 and g1. Both changes cite only the common checkpoint. |
| Downstream use | C adds an asserted 100-unit use of p1 on B's branch. Its only direct predecessor is B. A document assertion carries no independent payment authority. |
| Convergence | Both merge orders yield two heads and equivalent content. All six delivery orders, repeated twice per receiver, yield four unique changes including the checkpoint. The three orders delivering C ahead of B expose a missing dependency. |
| Native conflict check | Automerge reports zero conflicting map properties. A separate control concurrently writes the same status field and produces exactly one conflict. |
| Semantic check | The procedure references a withdrawn source and a revoked grant. Its use cites the prior payee. All three facts survive clean convergence. They require separate decisions. |
| Historical replay | Save, reload and reconstruct B's earlier ViewPoint. Masking A at the checkpoint on the reloaded replica retains all four changes and the same two heads but displays the old status. Bare heads inherit that mask. The earlier explicit full ViewPoint displays the withdrawal. |
| Missing evidence | On this pinned runtime, the checkpoint lacks the two merged heads. A direct, unguarded view rendered as an empty object. The adapter rejects missing heads, missing frontier hashes and unspecified write frontiers before rendering. |
| External controls | The simulated review refuses absent knowledge repairs, stale grants, unrelated cases, insufficient reservations or an exhausted entitlement. Complete synthetic evidence reaches only `RECHECK_AT_OWNER_COMMIT`. The previous 60-unit receipt stays intact. No financial writes occur. |

## Scope and implications

This probes one document with separate maps. Explicitly bind the document identity, exact heads and write frontier of **every** relevant document, and bind authoritative external checkpoints separately. Reject missing evidence even if rendering succeeds. The missing-head output above is a version-specific observation. Do not rely on that output or an exception. An empty map cannot certify nonexistence.

A change dependency establishes document ancestry. It cannot prove actual perception, a party's legal knowledge, beneficial ownership, valid authority, or current settlement status. Masking changes what a replica shows. The bytes are still retained. The fixture's status fields describe assertions, and the external test object stands in for verified owner evidence. No production receipt verification, policy engine, Keyhive authorization, payment adapter or distributed transaction is implemented here.

## Primary references

- [Change heads](https://automerge.org/automerge/api-docs/js/functions/getHeads.html)
- [Conflicting properties](https://automerge.org/docs/reference/documents/conflicts/)
- [View and write-frontier semantics](https://automerge.org/automerge/api-docs/js/functions/view.html)
- [ViewPoint snapshots](https://automerge.org/automerge/api-docs/js/functions/getViewPoint.html)
- [Author masking](https://automerge.org/automerge/api-docs/js/functions/maskAuthor.html)
- [Check availability of heads](https://automerge.org/automerge/api-docs/js/functions/hasHeads.html)
