# Chapter 37 — Mathematical models and verification

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Chapter 36 — Post-quantum security and cryptographic continuity](36-post-quantum-security-and-cryptographic-continuity.md) · [Contents](README.md) · [Chapter 38 — Cryptanalytic resilience and v5.4 migration →](38-cryptanalytic-resilience-and-v5-4-migration.md)

<a id="page-468"></a>

## Model scope / count the work that actually remains

<sub>[PDF page 468](wwaa-master-specification-v5.6.1.pdf#page=486) · section key `pq_models_scope`</sub>

A reusable adapter can reduce repeated engineering. Its existence does not establish global discovery, verification or commercial scaling.

| Initial expression | Qualified meaning in this specification |
| --- | --- |
| O(N²) to O(2N) | A fully connected pairwise integration plan has N(N-1)/2 relationships. A common interface can reduce adapter implementations to O(N) under compatible semantics. O(2N) is also O(N); neither expression measures every authorization, query, term negotiation or maintenance task. |
| A 120-byte discovery anchor | A size target for a particular binary encoding, if defined. Count identifier, suite tags, locator or commitment, framing and signatures separately. A complete capability manifest and post-quantum signature are additional bytes. |
| Polylogarithmic proof verification | A construction-specific bound with pinned security parameters, trace model and public-input size. Reading or binding variable public inputs adds work. Proving, witness collection, availability, network transfer and settlement remain separate costs. |
| Trillion-agent mesh | A research-scale workload target. Report active participants, concurrency, churn, tenant isolation, storage, adversarial traffic and failure domains before making a measured capacity claim. |

**MOD-001:** every complexity or performance claim MUST define its independent variables, counted operation, assumptions, workload and evidence status. **MOD-002:** a manifest or adapter MUST NOT be represented as removing actual rights, policy compatibility, integration testing or effect-time authorization.

**MOD-003:** proof-cost reports MUST separate setup, proving, public-input binding, verification, bytes, memory, hardware and batching delay; a succinct proof cannot make unavailable external facts or funds available. **MOD-004:** retain the tested implementation, parameter set, sample size, distribution and failure cases; extrapolations MUST remain labeled as extrapolations.

> **A USEFUL COMPARISON**
>
> For 100 participants, the complete undirected pair count is 4,950. A chosen two-adapter-per-participant design has 200 adapter instances. Those counts describe different implementation plans; they do not prove a 24.75-fold reduction in total onboarding time or operating cost.

The integration objective is credible when repeated common work is measured separately from domain-specific requirements. Existing ROUTE budgets, publisher admission, CLIENT authority checks and external settlement recovery remain necessary. The formulas below are bounded models under those owners. The profile does not replace any existing accepted tariff, warranty, care promise or royalty grant.

<a id="page-469"></a>

## Royalty algebra / conserve one admitted allocation pool

<sub>[PDF page 469](wwaa-master-specification-v5.6.1.pdf#page=487) · section key `pq_models_royalties`</sub>

The matrix expression is useful when edge direction, retained fractions, rights and funding are explicit.

**REAL-VALUED MODEL / r IS ACTUALLY FUNDED INFLOW IN ONE ASSET**

```
W[i,j] = fraction of node j receipts forwarded to upstream i
W[i,j] >= 0;  sum_i W[i,j] <= 1
alpha[j] = 1 - sum_i W[i,j]
q = r + W q;  p = diag(alpha) q
For an n-node DAG: W^n = 0, rho(W) = 0
q = (I + W + ... + W^(n-1)) r = (I-W)^(-1) r
sum_j p[j] = sum_j r[j]  # under these column-budget rules
```

| Worked DAG: 100 units enter C | Gross q / retained p |
| --- | --- |
| C forwards 30% to B and 10% directly to A | q_C = 100; alpha_C = 0.60; p_C = 60. |
| B forwards 20% of its receipts to A | q_B = 30; alpha_B = 0.80; p_B = 24. |
| A is a leaf and retains its receipts | q_A = 10 + 6 = 16; alpha_A = 1; p_A = 16. |
| Conserved retained allocation | 16 + 24 + 60 = 100. A receives two agreed paths within the same finite pool. |

**MOD-005:** each allocation MUST bind an admitted utilization event, accepted grants and royalty terms, one funded input pool, asset/exponent and immutable graph revision. An ancestry edge alone creates no entitlement. **MOD-006:** define the orientation and nonnegative column budgets; reject cycles, invalid weights and incomplete material terms before allocation.

**MOD-007:** production posting MUST use deterministic topological integer allocation, stable rounding/ties and conserved suspense, rather than floating-point matrix inversion. Bind the exact allocation policy because intermediate rounding can change beneficiary totals. **MOD-008:** preserve shared-ancestor consolidation and original-operation deduplication; the same gross payment cannot be injected again as r at every node.

For the real-valued model, 1ᵀ diag(alpha) = 1ᵀ(I-W), giving the displayed conservation identity. Invertibility or rho(W) &lt; 1 alone is insufficient: W = 0 and alpha = 2 pays twice the input. The master’s 70/28/2 tariff remains one accepted example, not a universal new fee.

<a id="page-470"></a>

## Trust flow / a bounded local diagnostic

<sub>[PDF page 470](wwaa-master-specification-v5.6.1.pdf#page=488) · section key `pq_models_trust`</sub>

Max-flow/min-cut describes capacity in an admitted graph; it does not establish who is independent, truthful or authorized.

**STANDARD SINGLE-COMMODITY MODEL / OBSERVER-ADMITTED INPUTS**

```
tau(o,t) = max feasible flow from observer root o to target t
         = min cut(S,T) sum_{x in S, y in T} B[x,y]
with o in S, t in T; 0 <= f[x,y] <= B[x,y]
and flow conservation at every intermediate node.
# Capacities share a declared unit, scope, window and snapshot.
# Graph support is not an authorization or a probability of truth.
```

For a standard single-commodity network, max-flow/min-cut supplies a graph-theoretic equality. \[[348](references.md#ref-348)\] WWAA’s mapping from evidence, net cost and available cover into capacities requires separate qualification. A Commons transfer can be recaptured by a coalition; it is not automatically burned capital.

| Example / boundary | Required interpretation |
| --- | --- |
| Only 5 units cross the cut from trusted roots | A million internal Sybil edges cannot increase this single-query flow beyond 5. Buying or compromising that bridge changes the admitted graph and its risk. |
| Two targets each appear reachable with capacity 5 | Separate diagnostic queries may both display 5. They do not authorize two simultaneous 5-unit promises backed by one 5-unit collateral slice. |
| No path from the chosen roots | Return zero supported flow or insufficient evidence for that observer. This is not proof of dishonesty and need not prohibit unrelated open-access work. |

**MOD-009:** pin observer roots, edge admission, evidence freshness, capacity units and policy version; distinguish paid cost, quality evidence and available cover. **MOD-010:** shared budgets and collateral MUST be counted once. Use valid capacity gates or declare coupled constraints; arbitrary side constraints do not inherit the standard cut equality. Diagnostic flow is not a financial reservation.

**MOD-011:** record unknown recapture, subsidies, common control and poisoned-root assumptions; a score MUST NOT grant signing, issuer or asset authority. **MOD-012:** preserve scoped entry and appeal paths for participants with little capital or no established roots; neither badges nor funding establish universal merit.

These rules refine NET, EigenVouch and SPINE-ATTEST. They do not replace transport authentication, a counterparty’s actual authority checks or required operating permissions. A funded attacker can still acquire trust edges; honest newcomers can lack them.

<a id="page-471"></a>

## Carrying costs / transfer value without inventing it

<sub>[PDF page 471](wwaa-master-specification-v5.6.1.pdf#page=489) · section key `pq_models_carrying`</sub>

Node maintenance and concentration policies remain explicit contracts over eligible resources, with funded destinations and bounded uncertainty.

**CONTINUOUS ILLUSTRATION / NOT A MONEY-MINTING OR POSTING RULE**

```
db/dt = -lambda*b + eta*i(t)
# b: eligible unpledged maintenance-budget units
# lambda: rate per unit time; i: admitted funded inflow units/time
# eta: accepted dimensionless allocation fraction, 0 <= eta <= 1
# Constant i, lambda > 0: b(t)=b0*exp(-lambda*t)
#                         +(eta*i/lambda)*(1-exp(-lambda*t))
# lambda = 0: b(t)=b0+eta*i*t
```

| Discrete one-day scenario | Balanced outcome |
| --- | --- |
| Opening eligible maintenance budget: 1,000 | At an accepted 0.1% daily maintenance fee, transfer 1 to its collector. Warranty/care cover is outside this service budget; Chapter 39 separately governs any indexed private backing. |
| Actually funded utilization inflow: 2 | An accepted 50% maintenance share transfers 1 unit into this budget; the other 1 unit has its own named beneficiary. |
| Closing allocation | Maintenance budget 1,000; collector 1; other beneficiary 1. Total 1,002 equals opening 1,000 plus external funded inflow 2. |

**MOD-013:** distinguish illustrative differential equations from the adopted discrete accrual rule, exact rates/units, monotonic cursor, fractional carry, caps and rounding. **MOD-014:** every inflow and charge MUST have an actual funded debit and accepted destination; pledged cover, customer escrow and restricted care reserves cannot be treated as idle maintenance budget.

**MOD-015:** an HHI-based policy MUST identify its market, population, share denominator, evidence and uncertainty. A sum of squared observed shares is not proof of beneficial ownership or collusion; missing and off-platform flows remain missing. **MOD-016:** Commons/HCE allocations MUST reference realized eligible receipts once, accepted program fractions and existing commitments; increasing automation or a positive carrying rate does not prove endowment solvency.

This maintenance-budget illustration is not an exemption from the Chapter 39 asset index. Preserve fixed claim floors through funded carry. Paid listings can lapse without deleting historical evidence or earned claims; HCE continuity duties still govern.

<a id="page-472"></a>

## Liability models / score, adjudicate and recover separately

<sub>[PDF page 472](wwaa-master-specification-v5.6.1.pdf#page=490) · section key `pq_models_liability`</sub>

The proposed superlinear expression can be evaluated as a bounded policy model. Its output is not a finding of fault or a power to collect funds.

**ILLUSTRATIVE FOOTPRINT SCORE / NO AUTOMATIC TREASURY SEIZURE**

```
L_model = min(Omega_p,
  V_c + kappa*V_c*(Omega_p/Omega_median)^beta)
# V_c, Omega_p, Omega_median: one stated asset/unit and valuation basis
# V_c >= 0; Omega_p >= 0; Omega_median > 0; kappa >= 0; beta > 1
# Actual reviewed award A follows accepted duties, process and limits.
# Recoverable now <= min(A, usable cover allocated to this claim).
```

| Example input or failure | Outcome / required treatment |
| --- | --- |
| Omega_p = 1,000; median = 500; V_c = 100; kappa = 0.25; beta = 2 | L_model = min(1,000, 100 + 25 x 4) = 200. These are hypothetical accepted model inputs. |
| Reviewed award 200; allocated usable cover 120 | Recover at most 120 now. The remaining 80 is an outstanding obligation if owed; the formula cannot mint it or seize unrelated property. |
| Zero median, unavailable valuation or changing cluster | Apply the prospectively defined floor/unsupported-input rule and review. Do not divide by zero or silently substitute an advantageous peer group. |
| Three physical observations agree | Preserve source independence, calibration, freshness and causal uncertainty. Correlated or colluding witnesses can agree on an incorrect claim. |

**MOD-017:** a model MUST pin the meaning of each variable, exposure horizon, population, valuation, arithmetic/overflow limits and rounding. If Omega denotes estimated footprint, it MUST NOT be presented as collectible collateral. **MOD-018:** use a qualified deterministic exponent rule; the reference scenario uses integer beta = 2, while fractional powers need separately specified evaluation.

**MOD-019:** liability, appeal and collateral disposition MUST use the existing scoped dispute authority, accepted limits and exclusive cover reservations. A score, sensor alert or missing reveal cannot itself liquidate a treasury. **MOD-020:** PoPE reports MUST separate observation, admissibility, execution outcome, causation and remedy; retain funded continuity and unresolved warranty claims during review.

This model supplements SYS/LAB/CARE risk assessment; it does not replace their actual authority or create universal penalties. A zero model value also does not prove absence of harm, legal liability or a surviving contractual claim.

<a id="page-473"></a>

## Six proof targets / state exactly what will be established

<sub>[PDF page 473](wwaa-master-specification-v5.6.1.pdf#page=491) · section key `pq_models_proofs`</sub>

**Proposed v5.6.1 application** · [475a / What assurance survives composition?](37-mathematical-models-and-verification.md#page-475a)

These are selected mechanization targets within the full CORE contract set, not a claim that six formulas prove the whole ecosystem.

| Target / existing authority | Statement to formalize and retained premise |
| --- | --- |
| INV-AUTHORITY / CORE-01,04,45 | An admitted effect binds the expected principal, current mandate, audience, recipient, operation and scope. Signature soundness, key custody and the implementation’s effect-time check are explicit assumptions/refinement obligations. |
| INV-POOL-CONSERVATION / CORE-07,08,20,21 | Authorized postings conserve each funded allocation per asset and preserve exclusive holds; no event, graph edge or model score invents another pool. Registry-authorized issuance is a distinct transition. |
| INV-ORIGINAL-OPERATION / CORE-04,09,48 | A scoped operation and canonical request have at most one admitted logical effect; retries and UNKNOWN effects preserve their original identity, encumbrances and permitted recovery. |
| INV-FORK-CONSERVATION / CORE-60,61; FRK | All descendant dispositions remain within accepted ancestor entitlement under one allocation history or disjoint plan. Eventual root exchange is not the assumed serialization mechanism. |
| INV-ATOM-01 / CORE-64; RLK-005–012 | One accepted right/capacity has nonconflicting current issuance under its actual authority and fence. This proves admitted registry effects, not a sensor’s truth or physical possession. |
| INV-ENDOW-COVERAGE / HCE-004–018; RLK-013–024 | READY admission requires the declared exclusive program backing and funded service horizon. A shortage preserves liabilities and triggers SHORTFALL handling; it cannot become eligibility loss or fictional funds. |

**MOD-021:** pin the formal state, transition relation, invariants and threat assumptions before accepting an implementation proof. The proposed INV-ENDOW-SOLVENCY label MAY refer to the last bounded target only when its coverage scope is explicit; it MUST NOT imply perpetual actuarial solvency.

**MOD-022:** distinguish proved safety properties, conditional liveness, external evidence assumptions and empirical claims. **MOD-023:** claimed proofs MUST name their Lean/toolchain/import versions, theorem statements, axiom dependencies and checker results; unfinished or mismatched statements remain unproved. **MOD-024:** connect the model to actual encoders, verifiers, storage and effectful handlers through a documented refinement argument and executable boundary tests.

Lean checks a formal proposition under its definitions and assumptions; intended meaning and implementation correspondence still require review. Its official guidance describes axiom inspection, proof replay and stronger checks for unreviewed proof submissions. \[[349](references.md#ref-349)\]

<a id="page-474"></a>

## Verification pipeline / prove the model and test the boundary

<sub>[PDF page 474](wwaa-master-specification-v5.6.1.pdf#page=492) · section key `pq_models_qualification`</sub>

**Proposed v5.6.1 application** · [475a / What assurance survives composition?](37-mathematical-models-and-verification.md#page-475a)

AI can propose tests, counterexamples and proofs. Accepted claims require reproducible artifacts tied to the deployed parameters and owners.

| Stage | Concrete deliverable / failure gate |
| --- | --- |
| 1. Trusted specification | Freeze canonical bytes, state and transition definitions, exact public inputs, policy/suite versions and all six target statements. Review the meaning independently of generated proof scripts. |
| 2. Model proof | Prove initialization and preservation for each supported transition. Enumerate assumptions about authorities, clock/finality, crypto and external assets. Separately state bounded liveness and service availability. |
| 3. Proof acceptance | Build with pinned dependencies; inspect transitive axioms and unfinished proofs. Recheck proof terms and use a separately trusted statement comparison/checking workflow for unreviewed submissions. A passing build alone cannot certify intended meaning. |
| 4. Implementation refinement | Map serialized inputs, integer bounds, signature/domain processing, database isolation, external calls and error states to the model. A proof over ideal integers does not validate overflow-prone machine code. |
| 5. Differential and fault tests | Compare independent encoders/interpreters and model traces. Mutate proof transcripts, suites, branch IDs, parameters, policies and amounts; exercise crash/restore, duplicate messages, stale writers and withheld acknowledgements. |
| 6. Measured qualification | Report proof generation/verification cost, false accept/reject cases, availability, throughput and tail latency for a named workload. Publish remaining risks and counterexamples; do not extrapolate an untested agent count. |

Run generated Rust, verifier inputs and Lean metaprograms in isolated builds without production keys, tenant data or deployment authority. Pin the reviewed theorem challenge and dependencies outside the candidate’s control. AI-generated proofs may change notation or imported assumptions; compare the actual proposition and all referenced definitions. \[[349](references.md#ref-349)\]

Plonky3, a custom parallel DAG engine and a particular VM are candidate implementation dependencies, not new mandatory P1 infrastructure. Qualification must cover the selected arithmetic field, hash/transcript suite, verifier, recursion and any wrapper. The post-quantum profile separately controls which complete verification paths are acceptable.

> **REPORT STATUS PRECISELY**
>
> A schema sketch, a compiled placeholder, a bounded model theorem, a verified implementation refinement and a live fault test are different results. This master supplies proposed targets and fixtures; it does not claim a Lean proof, a verified Rust implementation or a deployed pure-STARK settlement network.

<a id="page-475"></a>

## Release plan / qualify a useful path before scaling it

<sub>[PDF page 475](wwaa-master-specification-v5.6.1.pdf#page=493) · section key `v53_release`</sub>

**Proposed v5.6.1 application** · [475a / What assurance survives composition?](37-mathematical-models-and-verification.md#page-475a)

Build a bounded workflow first, then qualify the exact crypto and proof capabilities it actually needs.

| Stage | Concrete result and admission gate |
| --- | --- |
| V0 / scope and inventory | Confirm repository and product interfaces, preserve commercial/residency/privacy copy, inventory tenant data and every trusted crypto dependency. Record source status and exact schema/profile choices. |
| V1 / local workflow | Run one typed request through owner policy, permitted context, optional NLI/EBR evidence, reservations, service effects and durable recovery. Reconcile duplicate, denied and UNKNOWN outcomes. |
| V2 / interoperable border | Publish a minimal public manifest and authenticated private fields; qualify MCP/A2A adapters and accepted terms. No live client credentials or raw tenant records enter the research site. |
| V3 / PQ target | Implement interoperable canonical vectors, full required signatures, key establishment, active-policy recovery and status behavior. Measure complete wire sizes and service latency; disclose incomplete dependencies. |
| V4 / optional proof system | Pin circuit/program, relation, input provenance, verifier chain and security parameters. Establish witness availability, privacy and actual proving/verifying costs before relying on a compressed receipt. |
| V5 / economics and formal model | Run conservation and cover scenarios against the finite ledger; prove selected state properties with audited assumptions and connect the model to executable code. Preserve existing care and fork obligations. |
| V6 / publication and operations | Render desktop/mobile pages, test navigation, accessibility and repository build checks. Publish only with actual deployment authority and evidence-backed capability labels; retain rollback and incident ownership. |

Measure onboarding work, eligible automatic completions, escalation reasons, false acceptance/rejection, stale-policy rejects, settlement reconciliation, export leakage tests, full signature bytes, proof queue latency and restore behavior. Count failures and excluded cases alongside successful demonstrations.

The specification provides requirements and fixtures. It does not report live HIA execution, successful Lean proofs, measured trillion-agent capacity, completed site changes or a deployed PQ bridge. Fresh crypto selection and key migration now follow Chapter 38 and Appendices AY–BB.

---

<a id="page-475a"></a>

## What assurance survives composition?

<sub>Proposed v5.6.1 · Chapters 36 to 38 · [Folio 475a](wwaa-master-specification-v5.6.1.pdf#page=494) · section key `v561_475a`</sub>

### CORE-101 applications / assurance and release

### 36 / Admission, Appendix AU

The verifier MUST preserve the accepted verification policy, exact bytes, purpose, issuer, version and trust context of each evidence item. Check current authority separately for a fresh action. A valid historical signature cannot supply present permission or establish finality at a different effect owner.

### 37 / Model to implementation, Appendices AW and AX

The reviewer MUST identify which abstract transitions correspond to durable writes, messages, observations and irreversible effects. Record the initial states, bounds, scheduler assumptions, excluded faults and counterexamples for missing guards. Explain how implementation tests exercise the same invariants. An unexplored schedule remains outside the demonstrated result.

### 38 / Version change, Appendices AY to BB

Before activation, the deployment owner MUST inventory affected capabilities, credentials, sessions, pending work and recovery dependencies. Retain the original verification context. Check the authorized cutover and active writer at each new effect. Rehearse interrupted migration and recovery under the accepted policy. Suppress new reliance if the dependency cannot meet it.

### Integrated evidence

Re-run the affected workflow when an adapter, policy, evidence rule, software version or failure boundary changes. An unchanged record shape cannot establish unchanged behavior. A passing model, local test, component qualification and observation of a deployed version each answer a different question.

> Apply the review gates on 553a and 558a to the exact claim. The optional profiles and earlier assurance decisions keep their own adoption and migration conditions.

Related folios · [454](36-post-quantum-security-and-cryptographic-continuity.md#page-454) · [465](36-post-quantum-security-and-cryptographic-continuity.md#page-465) · [466](36-post-quantum-security-and-cryptographic-continuity.md#page-466) · [473](37-mathematical-models-and-verification.md#page-473) · [474](37-mathematical-models-and-verification.md#page-474) · [475](37-mathematical-models-and-verification.md#page-475) · [484](38-cryptanalytic-resilience-and-v5-4-migration.md#page-484) · [490](38-cryptanalytic-resilience-and-v5-4-migration.md#page-490) · [492](38-cryptanalytic-resilience-and-v5-4-migration.md#page-492) · [558a](appendix-p-implementation-audit.md#page-558a) · [631](appendix-au-cryptographic-profiles-and-fixtures.md#page-631) · [637](appendix-aw-models-and-proof-obligations.md#page-637) · [639](appendix-ax-integrated-v5-3-assurance.md#page-639) · [640](appendix-ay-cryptanalytic-evidence-and-response.md#page-640) · [641](appendix-az-confidential-channel-contracts.md#page-641) · [643](appendix-ba-signing-and-device-continuity.md#page-643) · [645](appendix-bb-integrated-resilience.md#page-645)

[← Chapter 36 — Post-quantum security and cryptographic continuity](36-post-quantum-security-and-cryptographic-continuity.md) · [Contents](README.md) · [Chapter 38 — Cryptanalytic resilience and v5.4 migration →](38-cryptanalytic-resilience-and-v5-4-migration.md)
