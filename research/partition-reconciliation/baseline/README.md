# Baseline and evidence log

The comparison uses all nine visible public Git branches on 23 December 2026. [pins.json](pins.json) preserves their Git commit and tree IDs, ancestry counts and four web response digests. These are point-in-time observations. Local agent buffers, unpublished work, forks outside the inspected organization and independent legal recognition cannot be inferred from a Git branch search.

## GitHub disposition

- [Spec PR 1](https://github.com/worldwideagent/wwaa-spec/pull/1) remained open. Its history diverges from main. The main v5.6.2 master already carries the proposed composition language.
- [Spec PR 2](https://github.com/worldwideagent/wwaa-spec/pull/2) merged. The integrated v5.6.2 documents in main and the observer review branch have identical master PDF and Markdown. The README, verifier and checksums differ within this edition.
- [SDK PR 1](https://github.com/worldwideagent/wwaa/pull/1), [SDK PR 2](https://github.com/worldwideagent/wwaa/pull/2) and [OpenStay PR 1](https://github.com/worldwideagent/wwaa-poc/pull/1) were merged. Every non-main public SDK and OpenStay tip was a main ancestor.
- [WWAA manifest](https://worldwideagent.ai/wwap/manifest) listed proposed v5.6.2, 815 folios, application subprotocol wwap.v5.6.2, retained WWAP/5.3 frame, commerce closure reference-only. [HIA research](https://thehigherintelligenceagency.com/research/) advertised v5.3. The two sites were inspected through direct HTTP reads. No transaction, account login or public test was submitted.

## Replay the public checks independently

Use disposable checkouts of the main pins in [pins.json](pins.json). Set SPEC, SDK and POC to absolute paths. Use the respective repo dependencies. The SDK required its native liboqs build. Keep the two Python distributions isolated because each defines a different wwaa_core package.

```sh
cd "$SPEC"
python -B tools/challenge_examples.py -v
python -B composition/check.py fast

cd "$SDK"
python -B -m pytest -p no:cacheprovider --disable-warnings -q \
  tests/test_spine_composition.py tests/test_liquidity*.py \
  tests/test_vouch_d183.py tests/test_economic_composition.py \
  tests/test_cross_authority.py tests/test_commerce_t17.py \
  tests/test_commerce_composition.py
PYTHONPATH="$SDK" python -B "$SPEC/composition/exercise_products.py" --case JNY-02

cd "$POC"
PYTHONPATH=protocol python -B -m pytest tests/protocol/money/test_royalty_properties.py
```

The first two checks passed 10 examples and 21 checker tests. The SDK selection passed 180 with one dependency warning after the native build. [JNY-02.json](JNY-02.json) records 11 observations, including three partial ones. OpenStay passed four arithmetic properties. An extra attempt to run tests/protocol/ledger_service/test_act2_royalty.py stopped before collection at its missing oqs dependency. A separate socket capability check returned EPERM. Treat that case as code inspection only.

## Traceability

| Proposal | Baseline target | Local probe or missing gate |
| --- | --- | --- |
| REC-01 | RES-015, IBC-009–012, pp390–391 and 430 | challenges/test_ec_replay.py and automerge/experiment.mjs. Multi-operator cursor proofs remain to be built. |
| REC-02 | CORE-101 p37a, temporal p101 | Full ViewPoint, masked replay and missing head. Cross-document proof is proposed. |
| REC-03 | CMP-SPINE-001, EC-01, pp102a and 105a | Two-store witness and graph/replay.py. Admission fencing remains authority-specific. |
| REC-04 | RGT-014–019, EC-04, JNY-02 | challenges/fixtures.json, join.py. Remote entitlement status simulated. |
| REC-05 | MOD-005–008, p142, CMP-ROYALTY-001 | graph/test_replay.py and worked integer allocation. |
| REC-06 | FRK-015–019, IBC-013–024, CLR-001–006 | model/test_reconcile.py single abstract writer and explicit clone counterexample. |
| REC-07 | DSP-001–018 pp392–395, AK pp614–615 | Member-specific gate and shared-cause simulation. Real recognition out of scope. |
| REC-08 | DSP-007, DSP-015–017, care continuity | Synthetic controller mapping and 100,000 membership checks. Assisted access needs a pilot. |
| REC-09 | IBC-015, IBC-025–028, AR p626 | wire/examples.json. Portable views require source refresh and accepted verifier. |
| REC-10 | CORE-101, HLD-017–020, LIQ-001–002 | Simulated restore and route ordering. Real fencing, lawful retention and insolvency processes need independent evidence. |

No native cryptographic behavior was modified or qualified. This study covers decision composition, replay, and accounting, with synthetic inputs for the new components.
