# Chapter 17 — Trust and outcome evidence

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Chapter 16 — Pricing and abuse controls](16-pricing-and-abuse-controls.md) · [Contents](README.md) · [Chapter 18 — Finance evaluation profile →](18-finance-evaluation-profile.md)

<a id="page-237"></a>

## EigenVouch: qualified service evidence

<sub>[PDF page 237](wwaa-master-specification-v5.6.1.pdf#page=250) · section key `vouch_admission`</sub>

Rank evidence about a service in a particular domain. Keep identity, payment, local acceptance and observed utility distinct.

EigenVouch evaluates service evidence across knowledge, compute, commerce, labor, care and stewardship. Biology, brand, wealth and bonds do not create provider quality. A private recipient support decision is not a global reputation label; risk, authority, eligibility and payment retain their own records.

| Evidence stage | What it establishes | What it does not establish |
| --- | --- | --- |
| Qualified paid consumption | Accepted economic value allocated to a unique consult under a trusted rail policy. | Independent counterparties or useful content. |
| PROMOTED_TO_STATE / NOTE | A named local authority accepted a revision under a pinned policy. | Independent success or an honest consumer. |
| Observed outcome | A specific test or downstream result was reported at a stated time. | Universal correctness outside the measured use case. |
| Independent evaluation | A separate eligible evaluator attested to a defined result. | Immunity from shared control, stale tests or future failures. |

Admit a vouch only after checking the service/output digest, observer identity, eligible consumption or observation, pinned policy, topic, maturity and non-reuse rule. Keep paid consumption, free operational evidence and reviewed findings distinct. Reversal, contradiction and withdrawal create scoped updates, not an automatic declaration of fraud.

Free usage can produce operational quality telemetry. It is labeled separately from proof of paid consumption. Internal credits receive weight only where the observer accepts the issuer's scarcity and funding policy; anyone can otherwise create a ledger and mint apparently impressive volume. PER keeps internal observation, external funding and outcomes separate. Underwriting needs actual scoped cover; proof history cannot fund a reserve or grant consensus authority.

> **ADMISSION BEFORE PROPAGATION**
>
> Exclude known self-dealing, cap related payers and require independent observations for sensitive uses. Graph propagation cannot repair evidence that the system admitted under a false independence assumption.

<a id="page-238"></a>

## Observer-relative trust computation

<sub>[PDF page 238](wwaa-master-specification-v5.6.1.pdf#page=251) · section key `trust_math`</sub>

Propagate bounded evidence from explicit seeds, then evaluate the result under a local acceptance policy.

**PROPOSED EIGENVOUCH RECURRENCE**

```
V_bucket = sum(eligible_funded_value_in_bucket)
a_ij = min(C_pair, sum(g(V_bucket) * outcome_weight
                      * freshness_weight))
P_ij = a_ij / sum_j(a_ij)  # zero row uses seeds s
T_ij = b_i * P_ij + (1-b_i) * s_j
tau_next = (1-d)*s + d*transpose(T)*tau
```

Aggregate spend by effective funder, counterparty, topic and fixed window before applying concave g; receipt splitting must not create weight. Apply hard expiry and caps. Set b_i = min(b_max, E_i/E0), with E_i the capped eligible outcome/freshness-weighted evidence and a positive policy threshold E0. Compute it before normalization. Unused mass returns to seeds; record all policy and evidence snapshots.

EigenTrust provides a precedent for normalized trust propagation with pretrusted peers. Graph-based Sybil defenses such as SybilRank depend on graph assumptions; neither precedent proves the security of this new composition. The proposed score is relative ranking mass, not a probability that an answer is correct. \[[17](references.md#ref-17), [18](references.md#ref-18)\]

| Constructed graph, d=0.85 | H / trusted seed | P | Q | Sybil group X |
| --- | --- | --- | --- | --- |
| H -&gt; P .75, Q .25; P,Q -&gt; H; X isolated | 0.54054 | 0.34459 | 0.11486 | 0 |
| H -&gt; P .70, Q .25, X .05; X retains incoming mass | 0.47828 | 0.28458 | 0.10163 | 0.13551 |

This constructed example takes b_i=1. A 5% admitted seed edge lets the isolated group retain about 13.6% of mass, showing why independent-edge admission matters. Production budgets reduce propagation from weak evidence; they do not establish general Sybil immunity.

Keep misconduct findings, coverage, risk associations, uncertainty and quarantine outside the nonnegative quality recurrence. Bonded exposure may determine admission capacity under a separate policy; it cannot buy truth or convert an observed treasury link into common ownership. PER carries scoped evidence; each observer recomputes its assessment. Presentations do not multiply events or transfer validator weight. NET max-flow is an optional shared-cap diagnostic, never a replacement merit score or funded cover. A SPINE-ATTEST predicate likewise supplies scoped evidence, not inherited merit or money.

<a id="page-239"></a>

## SPINE-BOM and declared completeness

<sub>[PDF page 239](wwaa-master-specification-v5.6.1.pdf#page=252) · section key `lineage_trust`</sub>

A result should disclose the limits of the dependency evidence on which its acceptance depends.

A SPINE-BOM manifest declares a bounded dependency set and evidence policy, not omniscient causal provenance. New utilization profiles bind the actual contribution snapshot and service event. Physical active-state, ecological flow and risk graphs retain distinct types; none may inflate a finite allocation through repeated ancestry.

| Bound field | Reason |
| --- | --- |
| Answer and manifest digest | Prevents transplanting good lineage onto a different answer. |
| Observer / topic / score policy | Trust is relative to the receiving policy and domain. |
| Evidence-graph root and timestamp | Fixes the inputs and their age. |
| Depth, node/edge limits and cycle rules | Makes traversal finite and reproducible. |
| Unknown and revoked dependencies | Distinguishes missing evidence from acceptable evidence. |
| Completeness label | States complete-for-declared-closure, truncated, missing witness or unknown source. |

For the MVP, disclose the allowed manifest and calculate acceptance locally. A later privacy proof may establish that every edge in a committed bounded adjacency closure satisfies a specific predicate. It cannot show that the publisher never consulted an undeclared real-world source.

The design proposes a minimum upstream EigenVouch score. That minimum must be tied to an observer's policy and evidence snapshot, and raw PageRank values are not a universal safety scale. Prefer a policy verdict combining criticality, minimum independent observations, freshness, known misconduct and domain tests.

> **UNKNOWN IS A FIRST-CLASS RESULT**
>
> A new source, a truncated graph and a revoked source are different conditions. An application can route uncertainty to review or a canary path; a strict profile rejects incomplete evidence instead of treating it as an empty trustworthy graph.

<a id="page-240"></a>

## Attack economics and correction incentives

<sub>[PDF page 240](wwaa-master-specification-v5.6.1.pdf#page=253) · section key `incentives`</sub>

Make manipulation costly and observable without claiming that every valuable attack becomes irrational.

An independent 2% audit sink makes a USD 10,000 collusive flow lose USD 200 before other costs if the coalition controls all remaining beneficiaries. But if the remaining 98% is recycled, starting capital C can generate a geometric gross volume approaching C / 0.02 = 50C. A USD 1,000 budget can therefore manufacture nearly USD 50,000 of nominal activity in that simplified model.

**THREAT-MODEL ACCOUNTING / NOT A SECURITY PROOF**

```
Expected attack profit = success_probability * external_value
  - audit_loss - compute_and_rail_cost
  - expected_recoverable_bond_loss - other_costs
```

The sign depends on the target's value, admitted influence, funding quality, reversals, collateral and detection. If a coalition controls the audit pool, obtains rebates or uses costless quotas, the supposed independent loss can disappear. Measure attack cost and rank concentration under explicit assumptions.

| Incident | Containment | Financial consequence |
| --- | --- | --- |
| Conflicting finalized checkpoint signatures | Reject the affected view and retain both artifacts. | Apply a pre-agreed, mechanically testable breach rule subject to the incident process. |
| Canary or semantic test failure | Quarantine the candidate and reproduce the failure. | A probabilistic failure requires evaluation; it is not automatically a fraud proof. |
| Timely correction | Append withdrawal and revalidate dependencies. | Safe harbor from deception penalties where agreed; quality history remains. |
| Suppressed correction allegation | Request authenticated notice and serving-history evidence. | Require proof of the applicable obligation and breach, not mere non-observation. |

Track independently substantiated corrections and harm. No reward per fabricated error/repair loop, and no automatic penalty based on victim wealth or claimed downstream centrality. SYSTEMIC, LABOR and ECOLOGY bind actual duties, recoverable collateral and decision authority; external rights remain outside unilateral protocol control.

<a id="page-241"></a>

## EigenVouch consensus / evaluate outcomes in context

<sub>[PDF page 241](wwaa-master-specification-v5.6.1.pdf#page=254) · section key `consensus_scope`</sub>

EIGENVOUCH-CONSENSUS/2.0 extends observer-relative evidence policy; it does not establish one authoritative truth across the mesh.

The proposed profile adds diverse evaluation, measured outcomes, bounded evaluator incentives and explicit misconduct review. A correctly identified model can still be inaccurate, poisoned or unsuitable. A signature binds a signer to an artifact; an execution profile establishes only its stated predicate under its assumptions. RATS appraisal does not turn a measured workload into a factual oracle. \[[168](references.md#ref-168), [179](references.md#ref-179)\]

| Source evidence rung | Illustrative multiplier | Admission meaning |
| --- | --- | --- |
| Qualified paid use | 0.05 | A qualifying receipt supports an economic event. Related parties, circular trades and reused funding remain possible. |
| Diverse peer agreement | 0.25 | Independent reports can expose disagreement. Family labels and agreement do not establish independent errors or truth. |
| Observed outcomes | 1.00-3.00 | Credit predeclared, observed endpoints and exposure. Elapsed time without reports is not demonstrated survival. |
| Domain evaluation | 2.50 | A funded review supplies a scoped judgment under a versioned rubric. Its incentive properties require separate validation. |

**TRU-001 / Predicate binding.** Every observation identifies the subject revision, model/service manifest, observer, domain/profile and evaluated predicate. Keep authenticity, execution conformance, answer quality, attribution, economic performance and real-world outcome evidence distinct.

**TRU-002 / Local authority.** An observer retains its seeds, trust budget, admission policy and permission boundaries. Scores inform routing or review; they cannot independently promote SPINE State, authorize a procedure or debit a balance.

**TRU-003 / Stage policy.** These multipliers are research parameters, not probabilities or established ratios. Pin caps, decay and calibration before use. A 2.50 audit weight is not uniformly above the proposed 3.00 outcome maximum.

**TRU-004 / Reuse limits.** Link observations to their underlying service and correlation group. Progressing through several rungs does not create several independent events. Deduplicate receipts and revisions, cap combined influence, and retain uncertainty and coverage.

<a id="page-242"></a>

## Diverse evaluation / inspect the dependence

<sub>[PDF page 242](wwaa-master-specification-v5.6.1.pdf#page=255) · section key `consensus_diversity`</sub>

A useful quorum exposes disagreement and common failure modes; a model-name count is insufficient evidence of independence.

| Requirement | Execution contract |
| --- | --- |
| TRU-005 / Independence evidence | Record operator/control cluster, base weights, adapters, model family, retrieval sources, declared training lineage and evaluation harness. Distinguish verified relationships, self-reports and unknown relationships. |
| TRU-006 / Claim comparison | Compare the same claim, conditions, units, time horizon and task. Retain supporting spans and SUPPORTS / CONTRADICTS / INCONCLUSIVE reports. An extracted Claim-DAG is another fallible observation. |
| TRU-007 / Bounded quorum | Pin eligibility, participant count, diversity constraints, timeout, abstention and aggregate cost. If the required independent coverage is unavailable, return INSUFFICIENT_COVERAGE; do not silently relax it. |

Three or more model/operator families are a possible policy choice, not a Byzantine fault threshold. Distinct models may share datasets, distilled behavior, retrieval inputs, operator control or evaluator bias. A SPINE-BOM reveals declared ancestry; it cannot prove that undeclared training or consultation never occurred. Preserve a credible minority report instead of declaring the outlier malicious.

### A small numerical example

For three independent binary errors, each with probability 0.10, majority error is 3p^2 - 2p^3 = 0.028. If all three errors are perfectly correlated, majority error remains 0.10. These are conditional calculations; naming three architectures does not establish either model of dependence.

Krum and Bulyan concern aggregation of training gradients under specified Byzantine-learning assumptions. Later work demonstrates small, coordinated poisoning in evaluated distributed-training settings. These results motivate testing correlated failures; they are not interchangeable algorithms for adjudicating natural-language answers. \[[180](references.md#ref-180), [181](references.md#ref-181), [182](references.md#ref-182)\]

> **A DISAGREEMENT IS A REVIEW INPUT**
>
> Quarantine a disputed candidate from privileged use when local policy requires it. A disagreement alone does not establish a protocol breach, confiscate collateral or identify which participant is correct. Re-evaluate against independent evidence and the task-specific rubric.

<a id="page-243"></a>

## Observed success / distinguish evidence from causation

<sub>[PDF page 243](wwaa-master-specification-v5.6.1.pdf#page=256) · section key `consensus_outcomes`</sub>

**Proposed v5.6.1 application** · [279a / Decide what a receipt can establish](21-cooperative-compute.md#page-279a)

A signed outcome report identifies an observation. It does not reveal the unobserved counterfactual or remove measurement bias.

| Requirement | What the implementation records |
| --- | --- |
| TRU-008 / Predeclared endpoint | Bind the recommendation and applied procedure, source/model revision, environment, outcome definition, baseline/comparator, exposure, observation window, label deadline and measurement authority before evaluation. |
| TRU-009 / Missingness | Separate not executed, label pending, observed outcome and unobservable/right-censored follow-up. Report denominators and loss to follow-up. A missing rollback or INVALIDATES event is not a success label. |
| TRU-010 / Authorized experiment | Run isolated simulation/replay first. A live canary needs the owner's separate procedure authority, bounded exposure, stop conditions and rollback plan. An evaluation request cannot itself authorize deployment. |

Compilation or a passing CI run establishes those test results, not absence of defects. An idle service can remain unchanged for 90 days without experiencing the relevant failure condition. Record actual workload and intervention exposure; use a capped, calibrated maturity rule rather than indefinitely compounding a score merely because time passed.

Outcome attribution needs a well-defined comparison. Prefer a predeclared control or randomized assignment where appropriate; otherwise report the observational design, confounding assumptions, changes to the environment and uncertainty. Censoring and selective reporting can bias the apparent success rate. The causal-inference literature supplies methods and assumptions, not an automatic attribution algorithm. \[[183](references.md#ref-183)\]

### Late outcomes repair the projection

Append delayed labels, revised telemetry or a withdrawn measurement as new events. Recompute affected evidence and its dependants at a new checkpoint, retaining the earlier decision and what was known then. A failure label can reduce support for that revision without proving deceptive intent or automatically reducing every endorser's credibility.

“Reality cannot be prompt-injected” is not an operational guarantee: measurement pipelines, selected cases, evaluators and downstream tool use can be manipulated. The release profile must cover those boundaries as well as the model execution.

<a id="page-244"></a>

## Evaluator incentives / blinded work with finite budgets

<sub>[PDF page 244](wwaa-master-specification-v5.6.1.pdf#page=257) · section key `consensus_audits`</sub>

Make inspection worthwhile while keeping synthetic failures outside the authority to take live actions.

**TRU-011 / Shadow flags.** Mix curated synthetic and ordinary evaluation tasks only in an isolated, evaluation-only queue. Disable production writes, operational tool credentials and user-facing answer publication. Bind flag labels and curator versions under restricted access. A poisoned flag must never become a live recommendation, paid knowledge claim or deployed procedure.

| Requirement | Proposed reference behavior |
| --- | --- |
| TRU-012 / Commit and reveal | Bind tenant, epoch, assignment/task, evaluator identity, rubric, verdict digest and fresh secret salt in a canonical domain-separated commitment. Accept one commitment per scoped assignment; pin deadlines and reveal validation. |
| TRU-013 / Mechanism profile | Specify signal space, pairing/randomness, prior assumptions, scoring/abstention, effort costs, collusion model and reward caps. A no-reveal event is not proof of a false verdict. Admit mechanisms only after calibration and adversarial simulation. |
| TRU-014 / Domain norms | Version the acceptance rubric, qualified reviewers, conflict rules, evidence standard and appeal. Separate empirical criteria from professional judgment or preferences; retain disagreement across domains. |

Stochastically Dominant Peer Prediction studies truthful equilibrium under a truth-telling peer and specified signal/task assumptions. Its enforced-agreement result includes a binary, self-predicting-signal setting; it does not make arbitrary open-ended reports strictly honest against all coalitions. Commit-reveal hides a verdict until opening but does not create those assumptions. \[[184](references.md#ref-184)\]

The verifier's dilemma and It Takes Two motivate paying for costly inspection and analyzing verification games. Their results depend on the modeled costs, information and adversaries. WWAA must establish its own incentive margins and failure handling. Ambiguous or compromised flags are voided with an auditable reason. \[[185](references.md#ref-185), [186](references.md#ref-186)\]

Reserve a named audit budget before assignment. Qualified evaluation, appeals and bounty payments consume separate reservations within it. The consultation and compute tariff percentages already have recipients; there is no universal uncommitted 2% pool. WWAP-DISPUTE adds scoped evidence, panel/reveal and appeal records; an overturn alone is not misconduct.

<a id="page-245"></a>

## Plurality support / a bounded ranking feature

<sub>[PDF page 245](wwaa-master-specification-v5.6.1.pdf#page=258) · section key `consensus_plurality`</sub>

The proposed formula is an arithmetic mean multiplied by an entropy bonus, not a harmonic mean or a probability of truth.

**TRU-015 / Comparable support.** Use a frozen observer/domain/epoch cohort G and calibrated support tau[g,j] in [0,1] for the same task population, predicate and evidence scale. Do not average uncalibrated graph masses from different candidate universes or incompatible professional standards.

**TRU-016 / NORMALIZED ENTROPY AND EXPLICIT EDGE CASES**

```
from math import log
def plurality(tau, eta):             # fixed cohort's support vector
    assert 0 <= eta <= 1 and all(0 <= t <= 1 for t in tau)
    M = len(tau)
    if M == 0: return {"status": "INSUFFICIENT_COVERAGE"}
    S = sum(tau); A = S / M          # arithmetic mean
    H = 0                           # also covers one guild / zero sum
    if M > 1 and S > 0:
        shares = [t / S for t in tau if t > 0]
        H = -sum(p * log(p) for p in shares) / log(M)
    eta_eff = eta if M > 1 else 0
    Q = A * (1 + eta_eff * H)
    return {"Q": Q, "Q_unit": Q / (1 + eta_eff), "H": H}
# Q_unit is bounded [0,1] but is NOT a probability of truth.
```

| Same three-guild cohort; eta = 0.5 | A | H | Q / Q_unit |
| --- | --- | --- | --- |
| Support (0.12, 0.12, 0.12) | 0.12 | 1 | 0.18 / 0.12 |
| Support (0.36, 0, 0) | 0.12 | 0 | 0.12 / 0.08 |
| Support (0, 0, 0) | 0 | 0 | 0 / 0 |

**TRU-017 / Cohort integrity.** Fix guild admission and control clusters before seeing this provider's scores. Cap related membership and retain unresolved relationships. Splitting one institution into several guilds can manufacture entropy; cryptographic identities do not prevent that. Changing the cohort requires a new profile and recomputation.

For M = 1, H = 0 and Q = Q_unit = tau. Missing evidence contributes no admitted support and carries an explicit coverage flag, not an adverse verdict; do not silently drop that guild from the denominator. Report counts, effective exposure and uncertainty beside the index.

The optional index does not replace the budgeted EigenVouch transition T_ij = b_i P_ij + (1-b_i)s_j. Preserve absolute evidence budgets and seed fallback. A high plurality score cannot bypass rights, freshness, disclosure or spending gates.

<a id="page-246"></a>

## House equity / separate collateral from expected income

<sub>[PDF page 246](wwaa-master-specification-v5.6.1.pdf#page=259) · section key `consensus_collateral`</sub>

A recoverable commitment can back an agreed remedy. Future popularity and asset appreciation cannot guarantee honest conduct.

| Requirement | Financial boundary |
| --- | --- |
| TRU-018 / Opt-in commitment | Bind the pledging beneficiary, exact asset/amount, covered duties, proof/decision authority, liability cap, hold/release periods and appeal. Traffic growth does not authorize a new hold on someone's earnings. |
| TRU-019 / Recoverable value | Use available, enforceable collateral after prior reservations and conservative liquidity/valuation allowances. Keep customer/creator payables, restricted grants and unrelated assets outside the pledge. |
| TRU-020 / Exposure and funding | Cap concurrent covered work and aggregate claims against each pledge. Reserve audits, compensation and reporter rewards separately. A rolling hold, unvested KNC award and anticipated royalty stream are different rights. |

**ILLUSTRATIVE INCENTIVE ACCOUNTING / NO UNIVERSAL HONESTY THEOREM**

```
L_recoverable <= max(0, min(contract_cap,
    realizable_pledge - prior_reserved_claims))
E_attack_gain = p_success * V_external
              - p_enforced * L_recoverable - attack_cost
              - expected_lost_future_margin
# All quantities, probabilities and enforcement assumptions are explicit.
# Future margin is not cash available to compensate a victim.
```

The example 30-day revenue hold, 75%/180-day vesting and 10x-50x future-income ratios are proposed parameters, not measured security. Hold terms must fit the beneficiary agreement and settlement rail. A KNC claim needs its own grant terms and valuation; the Commons reference is not an upward-only floor. Outsiders may value an attack more than the participant's collateral or profit from loss elsewhere.

EigenLayer's unique-stake design is a useful precedent for allocating slashable exposure to explicit operator sets and duties. It does not establish WWAA's evidence rules, collateral recovery or a general theorem that knowledge publishers cannot profit from misconduct. \[[187](references.md#ref-187)\]

> **SERVICE REVENUE IS NOT AUTOMATIC COLLATERAL**
>
> Keep consented holds separate from settled earnings and third-party obligations. Code may post a bounded contractual hold; a score or flag result cannot silently confiscate funds, cancel a vested right or rewrite an external payment.

<a id="page-247"></a>

## Correction, review and scoped consequences

<sub>[PDF page 247](wwaa-master-specification-v5.6.1.pdf#page=260) · section key `consensus_remedies`</sub>

**Proposed v5.6.1 application** · [279a / Decide what a receipt can establish](21-cooperative-compute.md#page-279a)

Make accurate reporting and repair useful without equating every error, withdrawal or dissent with deception.

| Requirement | State and effect boundary |
| --- | --- |
| TRU-021 / Correction and intent | A signed withdrawal triggers dependency repair and evidence re-evaluation. Prompt correction may qualify for an adopted safe-harbor policy, but does not erase accepted refunds or prove innocence. An error or delay alone does not prove deception. |
| TRU-022 / Endorser accountability | Distinguish withdrawal of support for a claim from calibration of the endorser. Change b_i only under the observer's documented evaluation policy using attributable evidence. Monetary co-liability requires a separate capped pledge. |
| TRU-023 / Independent state machines | Keep observations/labels, evaluator rewards, misconduct cases, route policy and money effects separate. Record authority and revision for each effect; use stable idempotency keys and reconcile UNKNOWN external operations. |
| TRU-024 / Release gates | Implement the Appendix N fixtures before enabling rewards or penalties. Start with replay and shadow evaluation; require measured calibration, budget conservation and independent review before consequential use. |

An allegation can open a case and, when accepted terms allow, a scoped provisional hold with reason, cap and expiry. A reasoned decision states the applicable duty, evidence, remedy and appeal. The authority may release a hold, update a local route, supersede a label or authorize a funded compensation entry; none of those effects implies all the others.

Suspending stale evidence after a source withdrawal is different from penalizing a reporter for disclosing a defect. Preserve the original endorsement, its stated uncertainty and what evidence was available then. Repeated measurable miscalibration, fabricated evidence and a correctly disclosed mistake need not receive the same treatment.

### Implementation sequence

First ship typed observations, domain profiles, replayable projections and delayed-label repair. Add bounded diverse evaluations and shadow flags with explicit operator trust. Enable experimental peer-prediction rewards only after the chosen model's assumptions and budget hold in the pilot. Add collateral remedies only after the claim/appeal and settlement recovery paths pass.

A globally enforced ban, automatic loss of all royalties, truth by majority and unlimited safe harbor are outside this profile. Every observer can retain a justified dissenting view and its own permitted route choices.

[← Chapter 16 — Pricing and abuse controls](16-pricing-and-abuse-controls.md) · [Contents](README.md) · [Chapter 18 — Finance evaluation profile →](18-finance-evaluation-profile.md)
