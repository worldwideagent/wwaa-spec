# Rejoining after a partition

**23 December 2026 · Research draft for joint branch review · WWAP-RECONCILE/0.1-draft**

When two WWAA communities reconnect, can they reconstruct what each saw, correct dependent claims and honor earned rights without paying twice? The proposal separates the history they can share, the decisions each authority can recognize and the obligations only an authorized owner can spend.

| Review task | Start here |
| --- | --- |
| Read the study | [27-page PDF](WWAA-Reconciliation.pdf) or [searchable Markdown](WWAA-Reconciliation.md) |
| See what was corrected after the study was written | [Corrections](CORRECTIONS.md) |
| Evaluate the proposed protocol changes | [REC-01 through REC-10 and six proposed record types](PROPOSAL.md) |
| Examine the wire examples | [JSON Schema](wire/records.schema.json), [examples](wire/examples.json) and [validation cases](wire/records.py) |
| Compare existing behavior with the experiments | [Pinned revisions and commands](baseline/README.md) and [combined replay](joined.json) |

This branch leaves the [v5.6.2 proposal](../../docs/v5.6.2/README.md), Epoch-0 parameters and runtime behavior unchanged. The record types carry evidence only. No record grants access, releases a hold or authorizes a payment. The study reports the branch landscape at the time of the research, before this review branch was created.

### Review alongside other work

Compare the [correction](../../challenges/01-corrections.md) and [license change](../../challenges/04-license-change.md) challenges with the [composition checks](../../composition/PRODUCTS.md). Look especially at who owns the original allocation rule, which evidence survives a restore and which authority can resolve a missing payment acknowledgment.

The review branch [adds four malformed-input regression tests](model/test_reconcile.py) to the original 30. Strict checks reject incorrectly typed evidence flags, clocks, generations, financial inputs and quorum claims. The integration review adds [two more tests and several corrections](CORRECTIONS.md). The study, 27-page PDF and saved model observations are unchanged.

## Fast offline replay

From the repository root, enter this directory once. Run all subsequent commands here.

```sh
cd research/partition-reconciliation
```

Use Python 3.10 or later. The standard-library run verifies all packaged file digests, runs 36 unit tests, compares the saved synthetic histories, economic simulation and joined example byte-for-byte, and checks the generated record files. It has no dependency on a WWAA signer, node or ledger.

```sh
python3 -B verify.py
python3 -B verify.py --benchmark
```

The optional graph benchmark replays every changed allocation against the full comparator and checks counts and cohort identifiers. Timings and memory are machine specific. To measure a new run use `python3 -B graph/benchmark.py > new-benchmark.json` and leave the reference capture untouched.

## Optional real Automerge and JSON Schema checks

Use Node 22+ and Python jsonschema 4.x with Draft 2020-12 support. This package intentionally contains no vendored runtimes, node_modules or downloaded binaries. Install once before going offline or bring the required caches. The following command assumes the environment already has jsonschema. With a populated npm cache add `--offline` to npm ci.

```sh
(cd automerge && npm ci --ignore-scripts --no-audit --no-fund)
python3 -B verify.py --wire --automerge --benchmark
```

The Automerge probe was run with 3.6.0 on Node 24.24.0. Its separate JSON fixture is compared to real library output. The optional wire tests use no signing keys. Symbolic strings such as "fixture-only" are deliberately unverified.

## Map of the work

- [EC-01 and EC-04](challenges/README.md) exercise two stores and grants at time of use.
- [Automerge](automerge/README.md) checks all six arrival orders, native conflicts, ViewPoints and missing heads.
- [Incremental replay](graph/README.md) walks dependencies and recomputes integer shares selectively.
- [Owner model](model/reconcile.py) checks finite funding and competing routes. See [inputs](model/scenario.json), [results](model/expected.json) and [failure tests](model/test_reconcile.py).
- [Combined replay](join.py) combines the evidence, authority and economic examples without combining their balances. [Results](joined.json) include two mutually exclusive answers to a lost payment reply.
- [Wire sketches](wire/examples.json) and [schema](wire/records.schema.json) give six typed evidence sidecars. [Generator and negative controls](wire/records.py) show why syntactic acceptance alone cannot justify payment.

## Boundaries

The packet transport, grant signatures, anti-rollback witness, professional adjudicators and monetary discharges are assumptions or synthetic inputs. The generation check stands in for durable authority external to a stale snapshot. It grants no protection if copied along with the book. The tests deliberately reproduce that failure. The simple in-memory model deep-copies state per command and is for safety reasoning, never performance testing. No benchmark predicts a live deployment. No external program should treat these example records as payment or access credentials.
