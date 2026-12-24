# Coverage of the inherited requirements in v5.6.2

**Most requirements have no direct test.** This review found none for 873 of 1,013.
It records one strongest example for each of the other 140. Nothing here qualifies a product.
A row covers only the assertion described in exercised.psv. Other conditions can still fail.
The table records what the test code checks, not the result of a run. An empty row can also mean that the review missed a check.

The register directly names 89 candidates. The other 924 have review routes only.
Of the directly named candidates, 65 have no identified test.
Of the routed candidates, 116 have one. A link gives no test credit.
Page numbers are printed folios in the integrated master.
The baseline excludes decisions, fixture labels and the additions CORE-101 and LIQ-001 through LIQ-025.

## Reading coverage.csv

Normative means an operative clause or definition within its chosen profile in this draft.
Proposal marks the proposed plurality calculation TRU-016 and the legacy reference calculation SYS-011.
This is an editorial distinction. Illustrative numbers and worked examples impose no independent duty.

Harm records one main consequence. Effect means an unauthorized lasting action. Money includes duplicate settlement.
Disclosure exposes restricted information. Earned covers lost rights or support. Attribution assigns work or fault wrongly.
Evidence means misleading or altered records. Authority grants excess power. Restore revives stale effects.
Control concentrates decisions. Recovery blocks independent recovery or exit. Quality concerns reliability.
None in the harm column means a definition alone.

Needed describes a suggested check. Document means inspect the contract. Unit means test one implementation.
Pair means test cooperating programs. Operator needs independent control. People calls for human or institutional review.

Strongest describes the evidence actually found. Structure checks file form. Model checks a finite example.
SDK exercises real SDK code in one process. Process uses at least two programs or processes.
Operator needs independently managed participants. Production requires operational qualification.
None means no direct test was identified. No level implies a higher one or covers the entire clause.

## Nine categories that are never exchanged

| Category | Inherited requirements | Proposed test cases |
| --- | --- | --- |
| Normative specification | 1,013 inherited candidates of v5.6, a draft. Two of them are proposals |  |
| Research proposal | 76 clauses and decisions proposed since v5.6 |  |
| Illustrative example | 7 labelled fixtures in v5.6, and every worked example |  |
| Structural validation | 0 | 8 |
| Finite model coverage | 22 | 24 |
| SDK implementation coverage | 85 | 18 |
| Cross-process integration coverage | 33 | 19 |
| Independent deployment evidence | 0 | 0 |
| Production qualification | 0 | 0 |

Proposed cases that no program runs yet: 0. See the [list of cases](../../docs/v5.6.3/conformance.csv).

A category is no step towards the next one. Nobody may present a model as a test of software, or a test on one machine as evidence from independent operators.

## Harm by strongest evidence

| Harm | none | structure | model | sdk | process | operator | production | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| effect | 78 | 0 | 2 | 11 | 16 | 0 | 0 | 107 |
| money | 220 | 0 | 8 | 38 | 5 | 0 | 0 | 271 |
| disclosure | 72 | 0 | 1 | 10 | 1 | 0 | 0 | 84 |
| earned | 107 | 0 | 3 | 6 | 0 | 0 | 0 | 116 |
| attribution | 26 | 0 | 0 | 3 | 0 | 0 | 0 | 29 |
| evidence | 165 | 0 | 3 | 6 | 0 | 0 | 0 | 174 |
| authority | 117 | 0 | 2 | 5 | 7 | 0 | 0 | 131 |
| restore | 12 | 0 | 1 | 3 | 3 | 0 | 0 | 19 |
| control | 14 | 0 | 1 | 0 | 0 | 0 | 0 | 15 |
| recovery | 27 | 0 | 1 | 2 | 0 | 0 | 0 | 30 |
| quality | 34 | 0 | 0 | 1 | 1 | 0 | 0 | 36 |
| none | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| Total | 873 | 0 | 22 | 85 | 33 | 0 | 0 | 1013 |

## Thirty priorities with no identified test

The review gives priority to irreversible actions, repeated payments, permanent disclosures and loss of care.
Within those risks it favours failures that cross owners or survive retries.

- **CORE-24** (p. 44) Missing consent or invalid instruments could transfer property without authority.
- **CORE-59** (p. 71) Replayed source signatures could authorize unintended destination operations.
- **CORE-64** (p. 71) False custody signals can transfer exclusive physical control without authority.
- **CORE-71** (p. 76) Replacing recovery policy could create a global key or erase claims.
- **RLK-006** (p. 437) An old owner could issue an exclusive right again after handover.
- **PRV-010** (p. 414) A race could consume one nullifier twice and grant duplicate admissions.
- **FRK-021** (p. 425) Replayed certificates or new relayers could credit the same entitlement twice.
- **IBC-010** (p. 430) Duplicate delivery could execute one operation twice.
- **IBC-015** (p. 431) Header-only proofs could create unbacked spendable native balances.
- **CLR-006** (p. 146) An infeasible circulation could discharge debt without conserving participant balances.
- **BND-008** (p. 407) Concurrent claims can exceed caps and pay out the same capacity twice.
- **BND-018** (p. 409) Timeout-based release double-spends reserves needed for pending claims.
- **CARE-006** (p. 309) Accepted work may lack reserved funds, leaving providers unpaid.
- **HCE-010** (p. 164) Two care orders could rely on the same funding reserve.
- **CMS-015** (p. 511) Reused or split credits can settle the same value twice.
- **HLD-012** (p. 503) Overlapping slices reuse backing and corrupt remaining refund entitlements.
- **HLD-016** (p. 504) A service could proceed before its funding owner confirms a reservation.
- **CARE-007** (p. 309) Unauthorized discovery could expose identities, home locations, and sensitive care needs.
- **CARE-014** (p. 311) Care data could be exposed or reused beyond its authorized purpose.
- **CARE-015** (p. 311) Predictable hashes would let observers link receipts to recipients and diagnoses.
- **RGT-011** (p. 125) A routing summary could expose protected inputs without release approval.
- **SCA-014** (p. 136) A cached summary could publish restricted content.
- **ELG-009** (p. 320) Unrelated technical or provider events can silently remove baseline support rights.
- **CARE-023** (p. 315) Provider review could interrupt support recipients have already qualified to receive.
- **BND-005** (p. 406) Unreviewed forfeiture can seize earned pay, unrelated guarantees, or care funding.
- **BDR-005** (p. 190) Distributing unreserved value can leave external earned obligations without funding.
- **HCE-014** (p. 166) A policy update could confiscate a provider's earned claim.
- **DSP-007** (p. 393) A billing dispute could cut off funded care before a substitute arrives.
- **FRK-017** (p. 424) Overlapping buckets could double-spend value or erase committed entitlements.
- **PRV-017** (p. 416) Stale or rolled-back status could admit revoked credentials for unauthorized actions.

## Rebuild

Run from the repository root with Python 3.11 or later. Leave out `--check` to write the files.

```sh
python -B composition/coverage/coverage.py --check --sdk PATH_TO_SDK --poc PATH_TO_OPENSTAY
python -B composition/coverage/test_priority.py --sdk PATH_TO_SDK
python -B composition/coverage/controls.py --sdk PATH_TO_SDK
```

The first command needs `docs/v5.6.3/requirements.csv` and `conformance.csv`. Without a product path it skips only the search for that product's tests.
[risk.psv](risk.psv) holds the harm and the kind of test for each requirement, [exercised.psv](exercised.psv) the evidence. Both are edited by hand.
The second command runs twelve checks that were added for this report. The third one breaks one rule of the SDK at a time and expects the check to fail.
Paths in both tables start in `composition/`, except those that begin with `sdk/` or `poc/`. `test_priority.py` is in this folder.
