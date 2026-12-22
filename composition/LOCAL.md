# Verification of the remaining 20 interactions

All 20 [finite models](BOUNDARIES.md) passed their bounded checks. The two product suites also exercised 13 local subsets. The seven missing adapters have no product verdict. See [all 28 interactions](REPORT.md) and [reproduction instructions](CHECKS.md).

## Product observations

The focused gate requires 17 passing SDK test cases and three passing OpenStay cases. One OpenStay test checks both the royalty split and the policy change before payment. The [evidence file](evidence.json) records exact test names, parameters and versions. Only the behavior in the middle column was exercised here.

| Interaction and pinned tests | Local observation | Remaining limit |
|---|---|---|
| [ROYALTY](https://github.com/worldwideagent/wwaa-poc/blob/0e74b8cca2d37754e7ce3e751f6f4e7887c11e55/tests/protocol/ledger_service/test_act2_royalty.py) | A registered use retains its tariff, event and terms through rotation. Five distinct payees receive the exact split. | Fixed tariff. Shared DAG and supersession during use have model evidence only. |
| [RIGHTS](https://github.com/worldwideagent/wwaa-poc/blob/0e74b8cca2d37754e7ce3e751f6f4e7887c11e55/tests/protocol/gate/test_gate_matrix.py) | Withdrawn consent, unrelated BOM and licence digests, expiry and absent grants stop signing. Exact renewed consent permits consultation. | Local consent only. No racing last-seat adapter or remote publisher. |
| [ROUTE](https://github.com/worldwideagent/wwaa/blob/803db3d96d3f7892215afe912216e153d83d8caf/tests/test_cross_authority.py) | A changed endpoint and a mismatched signer prevent a request until the scoped grant matches. | Synthetic endpoint. No sponsorship, cache federation, NANDA, MCP or A2A. |
| [WORKFLOW](https://github.com/worldwideagent/wwaa-poc/blob/0e74b8cca2d37754e7ce3e751f6f4e7887c11e55/tests/protocol/node/test_stage2_mandate_gate_counters.py) | Operator approval leaves disclosure and payment escalation denied. Retry produces one signature and one scoped peer request. | Local drafted proposals and synthetic peer. No live workflow or model gateway. |
| [COMPUTE](https://github.com/worldwideagent/wwaa/blob/803db3d96d3f7892215afe912216e153d83d8caf/tests/test_cross_authority.py) | One partial committee and reassignment. The worker requires its own commitment, correct genesis, consultation receipt and amount. | Synthetic scheduler and payout. No live cancellation, metering or egress authority. |
| [CLEAR](https://github.com/worldwideagent/wwaa/blob/803db3d96d3f7892215afe912216e153d83d8caf/tests/test_economic_composition.py) | One share slice stays exclusive across two connections, dispute, restart, rollback after a posting failure and authorized release. | Caller binds obligations and authorizes actions. No external prepare, multi-asset netting or cross-book commit. |
| [HOLD](https://github.com/worldwideagent/wwaa/blob/803db3d96d3f7892215afe912216e153d83d8caf/tests/test_economic_composition.py) | Lost cover, expiry, successful delivery, exact share return and tariff residue with independent posting totals. | Local funding observer. No independent liens, extension market or complete share-time and fee allocation. |
| [TRUST](https://github.com/worldwideagent/wwaa/blob/803db3d96d3f7892215afe912216e153d83d8caf/tests/test_economic_composition.py) | Shared origins, collateral, linked cycles including a sponsored return, pending evidence, scopes and duplicate observations. | Observer supplies canonical identity and policy. No calibrated forecasts, adjudication or trading authority. |
| [BORDER](https://github.com/worldwideagent/wwaa-poc/blob/0e74b8cca2d37754e7ce3e751f6f4e7887c11e55/tests/protocol/ledger_service/test_act2_royalty.py) | A policy change while payment is held preserves the rights record, amount, allocation and final settlement across replicas. | Local policy rotation and signed settlement only. No enterprise exit, insolvency operator or independent settlement. |
| [EXIT](https://github.com/worldwideagent/wwaa/blob/803db3d96d3f7892215afe912216e153d83d8caf/tests/test_cross_authority.py) | Public export retains the redacted checkpoint across missing evidence or a private opening. Re-fetch restores availability. | Synthetic archive and public export only. No private disclosure adapter or continuous custody. |
| [CLIENT](https://github.com/worldwideagent/wwaa/blob/803db3d96d3f7892215afe912216e153d83d8caf/tests/test_cross_authority.py) | Outstanding offline use blocks replacement, stale copy stops and the importer progresses after recorded remedy. | Caller supplies final writer lease checks. No distributed lease authority. |
| [IDENTITY](https://github.com/worldwideagent/wwaa/blob/803db3d96d3f7892215afe912216e153d83d8caf/tests/test_cross_authority.py) | Old evidence verifies after rotation. The former grant cannot authorize new work and a reissued one succeeds. | Two disposable issuance epochs. No independent rollover service or channel migration. |
| [MIGRATION](https://github.com/worldwideagent/wwaa/blob/803db3d96d3f7892215afe912216e153d83d8caf/tests/test_cross_authority.py) | Stale watermark, changed source epoch and unsupported terms fail. The recovered writer retains both obligations. | Single active writer and one checkpoint. No multi-region replication or fleet cutover. |

## Model only

Keep these effects outside automatic operation until an enforcing adapter exists. Run its normal, interrupted and recovered paths against durable records and the final actor. A related signature, journal or payment check alone does not qualify it.

| Interaction | Missing authority or integration | Safe response |
|---|---|---|
| ATTEST | No independent credential or warranty operator. Unlinkability not evaluated. | Withhold fresh reliance, preserve timely claim and limit disclosure |
| BRANCH | No cross-branch redemption or compartment provider. | Retain source lock, preserve branches and await definitive destination evidence |
| CUSTODY | No physical carrier or condition authority. | Preserve both claims, stop dependent release, request authorized inspection |
| PHYSICAL | No physical worker or PoPE verifier. | Pin old meter evidence, stop old accrual, adjudicate survives replacement |
| CARE | Synthetic cases only. No care provider, eligibility authority or endowment adapter. | Protect case data and open assisted funding review for new units |
| STEWARDSHIP | No material custody, sensor or recovery-bond operator. | Preserve lots and claims, quarantine discrepancy, require authorized review |
| ARCHIVE | No independent appeal panel or archival continuity service. | Record unavailable evidence, recover a permitted replica and resume authorized remedy |

## Decision

The tests support review of the pinned local components. They grant no deployment authority. Retain old obligations and wait for authoritative evidence when no safe recovery path exists. See [bundle decisions](CAPABILITIES.md#bundle-decisions).
