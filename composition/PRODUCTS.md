# What the journey runner actually exercises

[Run the component checks](exercise_products.py) against a reviewed **public**
SDK checkout. The seven [journeys](journeys.json) remain contract examples.
A pass here means the SDK produced the checked observations for this fixture.
It does not certify a deployment, a bundle, or an entire journey.

The [additional 20-interaction review](LOCAL.md) reruns these journeys before checking
the named product cases. Combining results from separate tests does not demonstrate
a single end-to-end deployment.

## Reproduce

Use Python 3.12 with the SDK dependencies and the pinned liboqs 0.16.0
native build. Check out the [pinned SDK](https://github.com/worldwideagent/wwaa/tree/21efdfcf00b59dc00aa3a50173e64051cf3590e8).
The original observations came from `669fc239dcbfb5d0b53a6112d066dfa413589c1f`.
Compare a new run with [the recorded observations](product-results.json)
before relying on a different revision. Use the reviewed SDK working
directory as the only Python path. From the specification repository run

```sh
export SDK=/absolute/path/to/wwaa
export PYTHONPATH="$SDK"
export OQS_INSTALL_PATH="$SDK/.build/pqc/native"
python -B composition/exercise_products.py
python -B composition/exercise_products.py --case JNY-02
```

If the native library is already installed elsewhere, set
`WWAA_LIBOQS_PATH` to its absolute shared library file. An unavailable SDK,
missing required algorithm, bad receipt, wrong result or suppressed Python
assertions fails the run. No download, running node, wallet or network access
is required. The runner creates fresh keys, virtual clocks and temporary
SQLite stores for each case. Only test records are signed. Randomized
envelopes and identifiers stay out of the output.

Read the JSON in event order within each case. Each `checked` field is an
SDK observation or its stated translation compared to the expected value at
that prefix. `evidence` describes the component boundary.
`unmeasured_changes` lists other changes at that event and
`unobserved_events` lists skipped events. Empty deltas can still have a
measurable invariant, such as the balance after a replay. The script never
advances an SDK by applying expected vector deltas. It also checks total
VOUCH shares and balanced postings by operation at every reported prefix.

## Coverage and remaining obligations

| Journey | Prefixes / values | Exercised in the public SDK | Outside this measurement |
| --- | ---: | --- | --- |
| JNY-01 · Walnut table | 11 / 18 | Scope and CAD refusal, SPINE ingress and approval, rights checks, one advisory reservation, commit and opening checks, the 95/3/2 compute tariff, purchase and 85/12/3 allocation, refusal of a free alternative, a local carrier hold and interrupted settlement | Live discovery, a real advisory license counter, independent compute quorum, delivery, physical custody, damage liability and interoperator CLEAR |
| JNY-02 · Paid derivative | 11 / 14 | Dependent SPINE heads and projection, signed historical use, 8 paid and 2 held, worker handoff, withdrawal, refusal of stale dispatch, late 2 settled once, corrected approval and compute | Independent royalty entitlement, distributed work scheduling, remote execution and automated review |
| JNY-03 · Transfer | 7 / 13 | One unresolved provider operation, retained signed snapshot and hold, old writer refused, no capacity on absence, confirmation after migration, one payment despite duplicate proof | Offline issuance, a second independent branch journal, return protocol, actual grant redemption and atomic branch closure |
| JNY-04 · Installation | 8 / 9 | Signed fixture observations, revision replacement, rights refusal on old use, prior earned amount of 2, idempotent transfer of 4 from a test balance of 10 | Physical installation, PoPE, an independent meter, warranty adjudication, real collateral and enforcement |
| JNY-05 · Assisted support | 6 / 10 | Stale grant and expired mandate independently deny a new free unit, worker handoff, earlier receipt and retained 3-unit payment, exhaustion and new separate lot | Care dispatch, assessment, real attestations, appeal, referral, funding approval and actual services |
| JNY-06 · Enterprise exit | 6 / 9 | Public and restricted signed receipts, handoff of only a selected reference, old worker excluded, outstanding 7 settled once, historical verification | Archive access control, enterprise erasure, statutory exit, internal netting and border settlement |
| JNY-07 · Indexed dispute | 7 / 9 | Selected backing and lien holds, timed D183 valuation, one independent fee posting, encrypted client handoff, late evidence at expiry, withheld retry and continuing exposure | External funding authority, guarantee extension, actual CLEAR credit consumption, dispute judgment, authorized continuation and earlier-edition migration |

The recorded total is 56 event prefixes and 82 named values. The same
underlying invariant may be measured several times. No coverage percentage
or independent certification follows from those counts.

## Boundaries between components

**JNY-01** binds the promoted revision to the compute assignment and binds
the resulting claim and source to the purchase intent. The payment owner
calls `Vouch.settle` through its own SQLite transaction. Repeating the
instruction preserves the allocation. The order and inventory outcomes are
deliberately missing. The zero-price substitute would pass standalone mandate
admission. The outstanding purchase blocks it. The later 12-unit carrier
lot exercises rollback and a repeated local posting. The tariff and purchase
use separate holds in a disposable ledger. Eight locally generated commitments
exercise the SDK checks without establishing eight independent operators.

**JNY-02 through JNY-06** use explicit fixture decisions. A worker snapshot
is signed, checked, fenced and migrated by the SDK's local `WorkerLease`.
Its zero-based fence is displayed as the vector's one-based generation.
A snapshot preserves historical obligations. It cannot authorize a fresh
use of a withdrawn source. In JNY-02 an actual queue revision depends on
the old approval. A staged dispatch passes evaluation before withdrawal
and fails at decision time. Zero denotes an absent head. A newly promoted
local dispatch record marks the corrected revision. Ledger facts and
grant changes are test inputs. The runner explicitly connects verified
evidence to VOUCH postings. Those connections do not supply a distributed
authorization protocol. JNY-03 and JNY-05 recover a single provider through
`Broker.reconcile`. They cannot clear an independent owner's exposure.

**JNY-07** uses the SDK's Q64.64 clock with a 110,000,000-second horizon.
The displayed index step uses a 1,000-share reference lot whose live value
falls to 900. The 100-unit complement is arithmetic on that lot. It is the allowance for decay: after the step the lot still backs the claims of 800 and 100, with nothing left over. The vector's separate `cover` of 100 is a guarantee funded outside the lot. Its use for the extension takes nothing from the lot. No Commons
transfer is claimed. The actual 800 and 100 holds each use independently
rounded shares. The funding callback observes their live identities and
shares. The fee lot settles separately and contributes no additional
coverage credit. The payment role supplies an owner decision only. The
broker compares an encrypted snapshot with the same authoritative journal.
The fixture changes writer authority externally.

## Replay a failing receipt order

JNY-03 additionally runs all 24 orders of a prior confirmation, its replay,
a changed outcome without a matching signature, and a competing request.
The runner checks status and remaining budget after each of 96 prefixes.
For an assertion failure it searches order-preserving subsequences by
increasing length and reports the first shorter reproducer it finds. To
run only one single-provider sequence, use for example

```sh
python -B composition/exercise_products.py --case JNY-03 --replay conflicting,alternative,prior
```

This smaller run covers only the selected broker sequence. The two valid
delivery labels represent copies of exactly the same signed evidence.
