# Selective reconciliation on a pinned cohort

Run from this directory with Python 3.10+ and its standard library.

```sh
python -B -m unittest -v test_replay
python -B benchmark.py
```

The scripts only read synthetic records. [benchmark.json](benchmark.json) captures one run. Regenerate into a new file to compare timings. The hashes and counts should repeat for the same inputs. Machine, timing and peak allocations may differ.

## What the experiment does

1. **Check the historical cut.** A fixture producer pins all supplied records using `pin`. The reader rejects a mismatched pin, conflicting duplicates, missing parents and cycles, then builds immutable indexes and a full per-use allocation trace. A matching pin cannot prove that a remote owner supplied every record. Production needs independently authenticated coverage, contiguous positions, retained evidence and an agreed rights namespace. Unavailable evidence must stay unresolved.
2. **Find dependent work.** A factual withdrawal reaches a set of revision IDs through reverse edges. Within a support clause all parents are required. The clauses are alternatives. A derivative with a complete clause outside the affected set is a candidate for local reevaluation. The algorithm never promotes it. If its child relies on the old revision, the child still needs review. The model assumes mandatory source dependency unless the stored clauses establish a genuine alternative.
3. **Consider a separate attribution hypothesis.** Only explicitly scoped use IDs that traversed an edited split receive a proposal. A factual withdrawal alone changes no money. The caller supplies historical terms and correction scope. Any chain of authority, recognition, defense, limitation period, payment status and remedy still has to be evaluated outside this calculator.
4. **Recompute affected cash flows.** Each node is one rounding context per use. Parallel incoming amounts combine before that node splits them, only if that was the original policy. Give separately rounded paths separate IDs. Stable node order prevents premature calculation at converging paths. Recompute all siblings when one leg changes. Propagate only nonzero output differences. Shared descendants receive the sum of incoming changes once. A patch may change weights and payees. Internal destinations and rounding profile must stay fixed. Unsupported structural changes require a new separately verified comparison.
5. **Check conservation.** Each allocation is integer and conserves its input. Beneficiary differences sum to zero per use. No entry in the proposal, even a negative difference, can debit anyone. Original evidence and original allocation remain available. This model has no posting interface.

## Rounding counterexamples

Two one-unit sales with ordered equal weights B then A yield B two units and A zero. Applying the same split to one combined two-unit pot yields one unit each. Group common evidence to save work, but retain each contract's original allocation boundary.

For a single unit and equal weights B then A, OpenStay's [policy order](https://github.com/worldwideagent/wwaa-poc/blob/63d24e6a594568a43a12de6efb7ef8940e8f17f4/protocol/wwaa_core/vouch/royalty.py#L85-L100) selects B. The SDK's [account order](https://github.com/worldwideagent/wwaa/blob/7dd2e9cc4989a974c050456dc452c5e6e566fde5/wwaa_core/vouch.py#L76-L89) selects A. In the SDK, presence of the designated audit pool instead directs all floor residue to that pool. The demo names these three choices `policy_order`, `account_order` and `audit_residue`. Its `@audit` is a stand-in. The references are different local profiles. This example compares integer allocation semantics only.

The OpenStay helper recursively validates nested weights. In an isolated Python 3.12.16 arithmetic probe with recursion limit 1,000, a chain of 500 nested single-child weights worked. A chain of 1,100 failed during policy construction. Application admission limits were outside that probe. The demo uses iterative traversal.

## Cost and limits

For V nodes, E edges and U uses, graph validation and indexing take O(V + E) work plus sorting the record IDs for the fixture pin. Building original traces also requires a complete initial allocation for each use. Their retained size grows with the sum of the per-use reachable graphs, potentially O(U × (V + E)). Production would need range checkpoints, shared immutable evidence and separately retained rounding information.

A withdrawal walk costs the affected vertices and edges plus the support clauses and use references scanned. A proposal scans the comparison scope and postings lists for changed split IDs. It then sorts the candidate use IDs and schedules each affected split with a heap. For K scheduled contexts and degrees d at recomputed nodes, the additional work is O(K log(K + 1) + Σ d log(d + 1)) across uses. Auxiliary state scales with the traversed contexts, edges and results. High fan-out, edits near roots or weak indexing can still require a complete replay.

The chain benchmark edits one terminal split on a path of 10,001 contexts. The broad case reaches 10,000 uses from a withdrawal but edits the payout plan for only 100. Each full comparator replays all in-scope uses and the driver checks all final beneficiary totals against the incremental result. The seven tests include 250 deterministic diamond cases with two uses each. The full comparator and patch calculator share the rounding function, so separate exact vectors test rounding directly.

Index build time is one untraced run. Peak bytes are extra Python allocations during a separate traced build, excluding existing input objects. Operation times are medians of five warm, in-memory runs. They exclude ledger settlement, network transfer, external authentication and disk. These examples do not establish production throughput or arbitrary-scale safety.
