# Chapter 18 — Finance evaluation profile

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Chapter 17 — Trust and outcome evidence](17-trust-and-outcome-evidence.md) · [Contents](README.md) · [Chapter 19 — Multiple ledgers and compartments →](19-multiple-ledgers-and-compartments.md)

<a id="page-248"></a>

## FINANCE-EVAL / different publishers, explicit claims

<sub>[PDF page 248](wwaa-master-specification-v5.6.1.pdf#page=261) · section key `finance_scope`</sub>

A financial-research vertical composes the existing ten modules; it needs additional domain contracts and tested adapters, not a new core plane.

FINANCE-EVAL/1.0 links private research, priced access, delayed evaluation and owner-controlled action. Configuration and cryptographic records alone cannot establish quality. Define source, forecast population, oracle, scoring, rights and funding contracts before consequential use. \[[204](references.md#ref-204)\]

| Publisher or service | What the claim can establish | What remains separate |
| --- | --- | --- |
| Data producer / feed | A stated observation, source vintage and release record. | Accuracy, lawful downstream use and later revisions. |
| Human or model analyst | A conditional thesis or probability for a defined event. | Future outcome, execution cost and suitability for a particular portfolio. |
| Benchmark evaluator | A label and score under a pinned data/resolution policy. | Independence, completeness and a causal claim of investment skill. |
| Execution service | An accepted order, acknowledgments and observed fills. | Research quality, portfolio policy and later market performance. |

**FEV-001 / Typed evidence.** Bind epistemic_kind, subject revision, target_digest, evaluation_profile_digest, resolution_policy_digest and population_digest. evaluation_descriptor_digest identifies the pre-agreed evaluation contract; a generated forecast receives its own content digest after computation. Observations, deterministic test results, probabilistic forecasts, scenarios and professional judgments need different acceptance criteria. A compilation or engineering test verifies its named predicate under stated inputs; it does not establish every relevant fact immediately.

**FEV-002 / Existing owners.** SPINE owns admitted revisions and history; WWAP owns exchange, rights and quotes; VOUCH owns funded effects; EigenVouch owns observer-relative evaluation; ROUTE chooses eligible paths; WWAAA enforces the owner's mandate. Optional computation retains its own execution profile. A forecast can be a Note; promoting a record of an approved policy does not turn its forecast into a known future fact.

> **KEEP THE AXES INDEPENDENT**
>
> A public forecast may resolve late; private data may be a present observation. Crowding, embargo, audience, use rights, capacity and epistemic status are independent fields. A seat cap constrains accepted access, not every trade or all competing discoveries.

<a id="page-249"></a>

## Point-in-time evidence / availability before hindsight

<sub>[PDF page 249](wwaa-master-specification-v5.6.1.pdf#page=262) · section key `finance_time`</sub>

The economic period described by a datum, its release, its local arrival and the forecast horizon are different times.

| FEV-003 / temporal field | Required interpretation |
| --- | --- |
| observed_at / reference_period | When the measurement was taken, or the period a macroeconomic value describes. It is not necessarily when anyone could obtain it. |
| source_released_at / source_revision | When this exact source vintage became available to the declared access class; retain provider evidence and timestamp precision. |
| received_at / recorded_at | When this publisher received the source and durably recorded its revision. Retain source bytes/digest, transformation/model version and access evidence. |
| issued_at / witnessed_at | The declared publication time and independent observation of the committed bytes. A publisher’s clock alone does not establish timely publication. |
| as_of / valid window / resolution | The information cutoff, exact target interval, label availability deadline and correction/finality policy. These are not interchangeable expiry fields. |

**FEV-004 / Vintage admission.** Reconstruct the authorized information set at as_of, including model-training and retrieval cutoffs. Later-trained models require an explicit retrospective-simulation label unless that information boundary is established. Reject or mark unproven a late input; do not replace the original vintage with today's revision. A correction appends a linked revision and restated analysis, never a backdated original forecast. ALFRED provides historical vintages; date-level periods alone do not prove an intraday release time. \[[226](references.md#ref-226)\]

**FEV-005 / Market resolution.** Pin persistent instrument and benchmark identities, listing/currency, calendar and timezone versions, session/auction or timestamp cutoffs, price source, dividends, splits, delistings, mergers, identifier succession and missing-price rules. Choose price return versus total return and benchmark treatment before observation. Do not silently drop failed or delisted instruments. CRSP illustrates permanent identifiers and active/inactive security histories; selecting a vendor does not validate the whole evaluation. \[[227](references.md#ref-227)\]

An independent timestamp can support existence by a stated time under its trust assumptions; it does not prove discovery time, source truth, lawful access or a complete forecast population. Record witness accuracy/finality and reject a late anchor as evidence of an earlier deadline. \[[228](references.md#ref-228)\]

<a id="page-250"></a>

## Track-record completeness / declare the population first

<sub>[PDF page 250](wwaa-master-specification-v5.6.1.pdf#page=263) · section key `finance_completeness`</sub>

An append-only root binds a submitted history. It cannot reveal forecasts, accounts or branches that were never submitted.

**FEV-006 / Population registry.** Before issuing the scored program and observing its resolution outcomes, register the stable publisher, program, streams/branches, audience-policy digests, instrument/task universe, forecast schedule, revision rule, epoch boundaries and scoring eligibility. Changes take effect prospectively. Model variants and retired identities remain linked; a winning branch cannot replace the declared population after results arrive.

| FEV-007 / scoped completeness evidence | Implementation and limit |
| --- | --- |
| Issue and witness | Bind each forecast digest to registry, stream, sequence and epoch. Require accepted publication/sale paths to obtain inclusion and witness acknowledgment before their deadline. An anchor created later cannot certify an earlier issue. |
| Close the epoch | Commit stream inventory, ordered leaf count, start/end sequence, prior checkpoint and issue cutoff. Independent witnesses retain acknowledged entries and compare closure/consistency proofs against their observed inventory. |
| Score the declared set | Bind the scorer's population digest and publish eligible, due, opened, scored, pending, void and withheld counts. Completeness is relative to that program and witnesses, not all of an analyst's private activity. |

**FEV-008 / Selective openings.** Salt private commitments and bind the opening policy before sale. On expiry, an authorized evaluator may inspect all due entries without publishing licensed source data or buyer identities. Missing openings remain visible as coverage failures; do not silently score only winners. A complete-population claim stays inadmissible while required entries are absent. Any contractual consequence needs its own agreed rule and review.

**FEV-009 / Equivocation scope.** Opposite forecasts in distinct authorized branches, or two leaves under one root, are not conflicting checkpoints. Equivocation needs two valid incompatible commitments for the same complete coordinate: stable issuer, ledger, registered branch/view scope, checkpoint schema/profile, epoch and sequence. A single-forecast covenant may prohibit conflicting audience calls, but proving that breach is a separate comparison against its terms.

Merkle inclusion and consistency proofs support specified membership and append-only checks, as illustrated by Certificate Transparency. They do not supply missing inventory or establish undeclared off-platform conduct. Witnesses establish observed issue timing, not that the publisher never privately knew an outcome. Witness independence and access remain explicit assumptions. \[[229](references.md#ref-229)\]

<a id="page-251"></a>

## Score a forecast / do not substitute investment returns

<sub>[PDF page 251](wwaa-master-specification-v5.6.1.pdf#page=264) · section key `finance_scoring`</sub>

A probability score evaluates a stated event distribution; a trading metric evaluates a separately specified strategy and execution history.

**FEV-010 / Target and metric.** A direction, expected return, interval and event probability are different payload types. Define event boundaries and the scoring rule before issue. For a binary event, the loss convention Brier = mean((p - y)^2), y in {0,1}, is lower-is-better. Proper scoring rewards a stated belief in expectation under its assumptions; it does not make one losing forecast fraudulent or prevent selection outside the declared set. \[[230](references.md#ref-230)\]

| Synthetic event | Outcome y | A: p | A: loss | B: p | B: loss |
| --- | --- | --- | --- | --- | --- |
| Quarter 1 | 1 | 0.70 | 0.0900 | 0.55 | 0.2025 |
| Quarter 2 | 0 | 0.60 | 0.3600 | 0.55 | 0.3025 |
| Quarter 3 | 1 | 0.40 | 0.3600 | 0.55 | 0.2025 |
| Mean / n = 3 |  |  | 0.270000 |  | 0.235833 |

Each event is the same predeclared instrument/benchmark total-return comparison for both analysts. B has the lower loss in this hypothetical complete set; a constant 0.50 forecast scores 0.25. Three observations do not demonstrate calibration, persistent skill or tradable profit. These figures are calculated examples, not market results.

**FEV-011 / Return lens.** A Sharpe or excess-return claim additionally pins positions, executable entry/exit rules, capital/currency, benchmark or risk-free series, leverage, spread, fees, slippage, market impact and borrowing assumptions. Distinguish paper fills from actual fills. Report sampling uncertainty, overlapping horizons and serial dependence; naive annualization can misstate a Sharpe ratio. \[[231](references.md#ref-231)\]

**FEV-012 / Selection and drift.** Freeze comparison cohorts and disclose tested variants, training/selection windows and prospective evaluation. Retain delisted names and model changes; inspect changing regimes and capacity. Backtest selection can inflate apparent performance. \[[232](references.md#ref-232)\]

**FEV-013 / Missing outcomes.** Preserve pending, unobservable, disputed and corrected labels plus coverage. A late label appends a new score projection. No observation is not success, and incomplete cohorts cannot silently become comparable complete scores.

<a id="page-252"></a>

## Research fees / separately funded outcome obligations

<sub>[PDF page 252](wwaa-master-specification-v5.6.1.pdf#page=265) · section key `finance_contracts`</sub>

A flat fee pays for the accepted research service. A contingent payment requires a complete, finite contract and available backing.

| Proposed requirement | Financial contract |
| --- | --- |
| FEV-014 / Flat service fee | Bind deliverable, access/use rights, duration, tariff, beneficiaries and remedy terms. An unfavorable market outcome alone does not reverse an accepted flat research charge. |
| FEV-015 / Contingent liability | Name payer, beneficiaries, registered asset, maximum amount, funding reservation, predicate, epoch, expiry and mutually exclusive payout/refund rules. Reserve each exposure once; never promise unlimited investor-loss reimbursement. |
| FEV-016 / Oracle and review | Pin evaluator identity, source vintages, resolution/correction policy, challenge evidence, decision authority, timeout/default allocation and appeal. Oracle disagreement pauses the affected decision; a local timeout cannot silently pay both sides or release an uncertain transfer. |

### A bounded hypothetical purchase

A buyer pays $100 for a three-forecast research package under its accepted tariff and separately reserves at most $20 for a completion-and-score bonus. The bonus contract requires the registered complete population, a final accepted mean Brier loss at most 0.25 and no unresolved oracle dispute. The example analyst B meets the numerical criterion; A does not. Each contract needs its own acceptance and budget. This threshold bonus is not itself a strictly proper scoring payment and carries no truth-telling guarantee.

The maximum buyer authorization is $120 per such purchase, plus only separately accepted costs. A zero bonus leaves the $100 service payment unchanged. A refund guarantee would be a different contract with its own backing. Later statistical restatement does not silently rewrite a finalized monetary decision; apply the accepted correction/remedy policy through linked effects.

**FEV-017 / Source rights and allocations.** Pin vendor rights for raw data, derived outputs, evaluation access, redistribution and model use. A citation or SPINE-BOM edge does not grant those rights or create an automatic 28% entitlement. Apply 70/28/2 only where the accepted tariff and actual beneficiary rights support it; reserve upstream claims under their adopted terms. FRED itself distinguishes API availability from third-party data permissions. \[[233](references.md#ref-233)\]

Scarcity reservations, disclosure-consumed slots, outcome reserves and audit budgets are different resources. Refund or expiry cannot undo information already released. Do not spend a Commons reserve/buyback allocation again on benchmark evaluation. This is an illustrative contract, not a compensation recommendation or eligibility determination.

<a id="page-253"></a>

## Research receipt / independent authority to trade

<sub>[PDF page 253](wwaa-master-specification-v5.6.1.pdf#page=266) · section key `finance_authority`</sub>

**Proposed v5.6.1 application** · [279a / Decide what a receipt can establish](21-cooperative-compute.md#page-279a)

A signed forecast enters as evidence. It cannot place an order, alter an account mandate or authorize a live experiment.

| Requirement | Execution boundary |
| --- | --- |
| FEV-018 / Separate capabilities | Keep research retrieval, paper evaluation, live trading and money movement under distinct credentials and policies. A paid receipt, high rank or local memory promotion supplies none of the other capabilities. |
| FEV-019 / Live mandate | Bind account, instrument, side, order type, maximum notional/quantity, currency, price limits, expiry, position/exposure bounds and approval authority. Recheck current data and authority immediately before submission; reconcile unknown broker operations before retry. |
| FEV-020 / Withdrawal | Append a signed correction and invalidate dependent evidence for review. Preserve original forecasts and prior decisions. A stale thesis does not automatically liquidate a position, revoke a filled order or prove deceptive intent. |
| FEV-021 / Conflicts | Bind disclosed positions, self-use restrictions, access classes, timing and audit rights to a versioned covenant. Signatures prove the attestation, not absence of undisclosed accounts, related-party positions or off-platform trading. |

Paper trading tests the stated simulation. The proposed 0.25% starter allocation would be a real trade, not a paper canary or universal safe size. Any percentage mandate needs its valuation denominator, timestamp, leverage treatment and maximum cash exposure. Simulated fill assumptions cannot establish actual liquidity or capacity.

### Activity determines the regulatory boundary

A purpose: research-only field is not a blanket exemption. In the United States, compensated securities analysis and the publisher exclusion have statutory conditions; effecting transactions for others raises separate broker questions. Performance-based advisory compensation has restrictions and exceptions. Classify the actual service, recipients, compensation and execution role before enabling that deployment capability. This profile makes no eligibility determination. \[[234](references.md#ref-234), [235](references.md#ref-235), [236](references.md#ref-236)\]

If performance is marketed by an adviser within the rule's scope, hypothetical results and gross/net presentations require their applicable treatment. Preserve assumptions and audience-specific fee effects; do not imply that a protocol score is regulator-approved. \[[238](references.md#ref-238), [237](references.md#ref-237)\]

<a id="page-254"></a>

## Delayed evidence / bounded routing and review

<sub>[PDF page 254](wwaa-master-specification-v5.6.1.pdf#page=267) · section key `finance_trust`</sub>

Financial outcomes add scoped observations to EigenVouch; they do not create one global ranking of truth or skill.

| Proposed requirement | Admission and consequence |
| --- | --- |
| FEV-022 / Observer policy | Bind task population, time horizon, evaluator/control relationships, metric, coverage, uncertainty, maturity and source/profile revisions. Retain separate probability, return, drawdown and service-quality evidence; observers may choose different eligible lenses. |
| FEV-023 / Loss versus misconduct | An adverse outcome can change a calibrated local score without establishing fraud. Fabrication, conflicting commitments or covenant breach need evidence of the precise violated duty, review, scoped remedy authority and appeal. |
| FEV-024 / Enablement gate | Require Appendix S fixtures, reproducible point-in-time data, population completeness tests, oracle recovery and bounded funding before consequential deployment. Schema parsing or a manifest flag alone is not a working financial-research platform. |

Paid receipts show eligible consumption, not investment skill. Effective-funder clustering, concave weights and pairwise/window caps can constrain known related activity; they do not identify every controller or make wash-trading impossible. Multiple correlated auditors or many revisions of one forecast cannot supply independent evidence. Preserve the budgeted trust recurrence and its nonnegative transition semantics.

Negative findings remain typed observations, confidence/calibration changes or eligibility decisions; do not insert negative PageRank edges without a different specified algorithm. A successful score can influence a consumer's topic- and horizon-scoped route policy only after rights, freshness and capability gates pass. It cannot guarantee price power, execution profit or universal exclusion of a poorly performing analyst.

Exploration is a configured, funded routing budget, not an inherited mandatory 5% rate. New publishers may have unknown evidence rather than bad evidence. Retain prospective evaluation opportunities and alternatives without relaxing required authorization or data rights.

> **CORRECTION, REVIEW AND MONEY REMAIN SEPARATE**
>
> A report may start a case or a justified local restriction. It does not itself enter BREACH_CONFIRMED, slash a bond or recall published data. Timely correction can qualify for an adopted, scoped safe harbor; it does not prove innocence or erase every accepted obligation.

The reference implementation should first evaluate synthetic and historical replay cohorts, then a prospective research-only pilot. Live execution, compensated advice, contingent fees and private-position audits remain separately qualified capabilities with explicit owners.

[← Chapter 17 — Trust and outcome evidence](17-trust-and-outcome-evidence.md) · [Contents](README.md) · [Chapter 19 — Multiple ledgers and compartments →](19-multiple-ledgers-and-compartments.md)
