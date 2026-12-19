# Chapter 37 — Mathematical models and verification

WWAA Master Specification v5.3, Engineering Draft 0.1 (public edition) · PDF pages 453–460 of 647

> Converted mechanically from the PDF, which is the authoritative text. Figures appear only in the [PDF](wwaa-master-specification-v5.3.pdf).
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. Text licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); the code boxes are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See [Licence](../../README.md#licence).

[← Chapter 36 — Post-quantum security and cryptographic continuity](36-post-quantum-security-and-cryptographic-continuity.md) · [Contents](README.md) · [Appendices A–G — Concrete contracts →](appendices-a-g-concrete-contracts.md)

<a id="page-453"></a>

## Model scope / count the work that actually remains

<sub>PDF page 453 · section key `pq_models_scope`</sub>

A reusable adapter can reduce repeated engineering. Its existence does not establish global discovery, verification or commercial scaling.

| Supplied expression | Qualified meaning in this specification |
|---|---|
| O(N²) to O(2N) | A fully connected pairwise integration plan has N(N-1)/2 relationships. A common interface can reduce adapter implementations to O(N) under compatible semantics. O(2N) is also O(N); neither expression measures every authorization, query, term negotiation or maintenance task. |
| A 120-byte discovery anchor | A size target for a particular binary encoding, if defined. Count identifier, suite tags, locator or commitment, framing and signatures separately. A complete capability manifest and post-quantum signature are additional bytes. |
| Polylogarithmic proof verification | A construction-specific bound with pinned security parameters, trace model and public-input size. Reading or binding variable public inputs adds work. Proving, witness collection, availability, network transfer and settlement remain separate costs. |
| Trillion-agent mesh | A research-scale workload target. Report active participants, concurrency, churn, tenant isolation, storage, adversarial traffic and failure domains before making a measured capacity claim. |

MOD-001: every complexity or performance claim MUST define its independent variables, counted operation, assumptions, workload and evidence status. MOD-002: a manifest or adapter MUST NOT be represented as removing actual rights, policy compatibility, integration testing or effect-time authorization.

MOD-003: proof-cost reports MUST separate setup, proving, public-input binding, verification, bytes, memory, hardware and batching delay; a succinct proof cannot make unavailable external facts or funds available. MOD-004: retain the tested implementation, parameter set, sample size, distribution and failure cases; extrapolations MUST remain labeled as extrapolations.

> **A USEFUL COMPARISON**
>
> For 100 participants, the complete undirected pair count is 4,950. A chosen two-adapter-per-participant design has 200 adapter instances. Those counts describe different implementation plans; they do not prove a 24.75-fold reduction in total onboarding time or operating cost.

The integration objective is credible when repeated common work is measured separately from domain-specific requirements. Existing ROUTE budgets, publisher admission, CLIENT authority checks and external settlement recovery remain necessary. The formulas below are bounded models under those owners. The profile does not replace any existing accepted tariff, warranty, care promise or royalty grant.

<a id="page-454"></a>

## Royalty algebra / conserve one admitted allocation pool

<sub>PDF page 454 · section key `pq_models_royalties`</sub>

The matrix expression is useful when edge direction, retained fractions, rights and funding are explicit.

**REAL-VALUED MODEL / r IS ACTUALLY FUNDED INFLOW IN ONE ASSET**

```text
W[i,j] = fraction of node j receipts forwarded to upstream i
W[i,j] >= 0;  sum_i W[i,j] <= 1
alpha[j] = 1 - sum_i W[i,j]
q = r + W q;  p = diag(alpha) q
For an n-node DAG: W^n = 0, rho(W) = 0
q = (I + W + ... + W^(n-1)) r = (I-W)^(-1) r
sum_j p[j] = sum_j r[j]  # under these column-budget rules
```

| Worked DAG: 100 units enter C | Gross q / retained p |
|---|---|
| C forwards 30% to B and 10% directly to A | q\_C = 100; alpha\_C = 0.60; p\_C = 60. |
| B forwards 20% of its receipts to A | q\_B = 30; alpha\_B = 0.80; p\_B = 24. |
| A is a leaf and retains its receipts | q\_A = 10 + 6 = 16; alpha\_A = 1; p\_A = 16. |
| Conserved retained allocation | 16 + 24 + 60 = 100. A receives two agreed paths within the same finite pool. |

MOD-005: each allocation MUST bind an admitted utilization event, accepted grants and royalty terms, one funded input pool, asset/exponent and immutable graph revision. An ancestry edge alone creates no entitlement. MOD-006: define the orientation and nonnegative column budgets; reject cycles, invalid weights and incomplete material terms before allocation.

MOD-007: production posting MUST use deterministic topological integer allocation, stable rounding/ties and conserved suspense, rather than floating-point matrix inversion. Bind the exact allocation policy because intermediate rounding can change beneficiary totals. MOD-008: preserve shared-ancestor consolidation and original-operation deduplication; the same gross payment cannot be injected again as r at every node.

For the real-valued model, 1ᵀ diag(alpha) = 1ᵀ(I-W), giving the displayed conservation identity. Invertibility or rho(W) \< 1 alone is insufficient: W = 0 and alpha = 2 pays twice the input. The master's 70/28/2 tariff remains one accepted example, not a universal new fee.

<a id="page-455"></a>

## Trust flow / a bounded local diagnostic

<sub>PDF page 455 · section key `pq_models_trust`</sub>

Max-flow/min-cut describes capacity in an admitted graph; it does not establish who is independent, truthful or authorized.

**STANDARD SINGLE-COMMODITY MODEL / OBSERVER-ADMITTED INPUTS**

```text
tau(o,t) = max feasible flow from observer root o to target t
         = min cut(S,T) sum_{x in S, y in T} B[x,y]
with o in S, t in T; 0 <= f[x,y] <= B[x,y]
and flow conservation at every intermediate node.
# Capacities share a declared unit, scope, window and snapshot.
# Graph support is not an authorization or a probability of truth.
```

For a standard single-commodity network, max-flow/min-cut supplies a graph-theoretic equality. \[[348](references.md#ref-348)\] WWAA's mapping from evidence, net cost and available cover into capacities requires separate qualification. A Commons transfer can be recaptured by a coalition; it is not automatically burned capital.

| Example / boundary | Required interpretation |
|---|---|
| Only 5 units cross the cut from trusted roots | A million internal Sybil edges cannot increase this single-query flow beyond 5. Buying or compromising that bridge changes the admitted graph and its risk. |
| Two targets each appear reachable with capacity 5 | Separate diagnostic queries may both display 5. They do not authorize two simultaneous 5-unit promises backed by one 5-unit collateral slice. |
| No path from the chosen roots | Return zero supported flow or insufficient evidence for that observer. This is not proof of dishonesty and need not prohibit unrelated open-access work. |

MOD-009: pin observer roots, edge admission, evidence freshness, capacity units and policy version; distinguish paid cost, quality evidence and available cover. MOD-010: shared budgets and collateral MUST be counted once. Use valid capacity gates or declare coupled constraints; arbitrary side constraints do not inherit the standard cut equality. Diagnostic flow is not a financial reservation.

MOD-011: record unknown recapture, subsidies, common control and poisoned-root assumptions; a score MUST NOT grant signing, issuer or asset authority. MOD-012: preserve scoped entry and appeal paths for participants with little capital or no established roots; neither badges nor funding establish universal merit.

These rules refine NET, EigenVouch and SPINE-ATTEST. They do not replace transport authentication, a counterparty's actual authority checks or required operating permissions. A funded attacker can still acquire trust edges; honest newcomers can lack them.

<a id="page-456"></a>

## Carrying costs / transfer value without inventing it

<sub>PDF page 456 · section key `pq_models_carrying`</sub>

Node maintenance and concentration policies remain explicit contracts over eligible resources, with funded destinations and bounded uncertainty.

**CONTINUOUS ILLUSTRATION / NOT A MONEY-MINTING OR POSTING RULE**

```text
db/dt = -lambda*b + eta*i(t)
# b: eligible unpledged maintenance-budget units
# lambda: rate per unit time; i: admitted funded inflow units/time
# eta: accepted dimensionless allocation fraction, 0 <= eta <= 1
# Constant i, lambda > 0: b(t)=b0*exp(-lambda*t)
#                         +(eta*i/lambda)*(1-exp(-lambda*t))
# lambda = 0: b(t)=b0+eta*i*t
```

| Discrete one-day scenario | Balanced outcome |
|---|---|
| Opening eligible maintenance budget: 1,000 | At an accepted 0.1% daily rate, transfer 1 unit to the named collector. Protected warranty and care cover are excluded. |
| Actually funded utilization inflow: 2 | An accepted 50% maintenance share transfers 1 unit into this budget; the other 1 unit has its own named beneficiary. |
| Closing allocation | Maintenance budget 1,000; collector 1; other beneficiary 1. Total 1,002 equals opening 1,000 plus external funded inflow 2. |

MOD-013: distinguish illustrative differential equations from the adopted discrete accrual rule, exact rates/units, monotonic cursor, fractional carry, caps and rounding. MOD-014: every inflow and charge MUST have an actual funded debit and accepted destination; pledged cover, customer escrow and restricted care reserves cannot be treated as idle maintenance budget.

MOD-015: an HHI-based policy MUST identify its market, population, share denominator, evidence and uncertainty. A sum of squared observed shares is not proof of beneficial ownership or collusion; missing and off-platform flows remain missing. MOD-016: Commons/HCE allocations MUST reference realized eligible receipts once, accepted program fractions and existing commitments; increasing automation or a positive carrying rate does not prove endowment solvency.

Freeze applicable policy before the charged interval and retain SYS recovery rules. Empty or failed workflows can lose a paid listing under accepted terms without deleting their historical evidence, earned claims or private archival data. The HCE shortfall path and protected-care duties remain controlling.

<a id="page-457"></a>

## Liability models / score, adjudicate and recover separately

<sub>PDF page 457 · section key `pq_models_liability`</sub>

The proposed superlinear expression can be evaluated as a bounded policy model. Its output is not a finding of fault or a power to collect funds.

**ILLUSTRATIVE FOOTPRINT SCORE / NO AUTOMATIC TREASURY SEIZURE**

```text
L_model = min(Omega_p,
  V_c + kappa*V_c*(Omega_p/Omega_median)^beta)
# V_c, Omega_p, Omega_median: one stated asset/unit and valuation basis
# V_c >= 0; Omega_p >= 0; Omega_median > 0; kappa >= 0; beta > 1
# Actual reviewed award A follows accepted duties, process and limits.
# Recoverable now <= min(A, usable cover allocated to this claim).
```

| Example input or failure | Outcome / required treatment |
|---|---|
| Omega\_p = 1,000; median = 500; V\_c = 100; kappa = 0.25; beta = 2 | L\_model = min(1,000, 100 + 25 x 4) = 200. These are hypothetical accepted model inputs. |
| Reviewed award 200; allocated usable cover 120 | Recover at most 120 now. The remaining 80 is an outstanding obligation if owed; the formula cannot mint it or seize unrelated property. |
| Zero median, unavailable valuation or changing cluster | Apply the prospectively defined floor/unsupported-input rule and review. Do not divide by zero or silently substitute an advantageous peer group. |
| Three physical observations agree | Preserve source independence, calibration, freshness and causal uncertainty. Correlated or colluding witnesses can agree on an incorrect claim. |

MOD-017: a model MUST pin the meaning of each variable, exposure horizon, population, valuation, arithmetic/overflow limits and rounding. If Omega denotes estimated footprint, it MUST NOT be presented as collectible collateral. MOD-018: use a qualified deterministic exponent rule; the reference scenario uses integer beta = 2, while fractional powers need separately specified evaluation.

MOD-019: liability, appeal and collateral disposition MUST use the existing scoped dispute authority, accepted limits and exclusive cover reservations. A score, sensor alert or missing reveal cannot itself liquidate a treasury. MOD-020: PoPE reports MUST separate observation, admissibility, execution outcome, causation and remedy; retain funded continuity and unresolved warranty claims during review.

This model supplements SYS/LAB/CARE risk assessment; it does not replace their actual authority or create universal penalties. A zero model value also does not prove absence of harm, legal liability or a surviving contractual claim.

<a id="page-458"></a>

## Six proof targets / state exactly what will be established

<sub>PDF page 458 · section key `pq_models_proofs`</sub>

These are selected mechanization targets within the full CORE contract set, not a claim that six formulas prove the whole ecosystem.

| Target / existing authority | Statement to formalize and retained premise |
|---|---|
| INV-AUTHORITY / CORE-01,04,45 | An admitted effect binds the expected principal, current mandate, audience, recipient, operation and scope. Signature soundness, key custody and the implementation's effect-time check are explicit assumptions/refinement obligations. |
| INV-POOL-CONSERVATION / CORE-07,08,20,21 | Authorized postings conserve each funded allocation per asset and preserve exclusive holds; no event, graph edge or model score invents another pool. Registry-authorized issuance is a distinct transition. |
| INV-ORIGINAL-OPERATION / CORE-04,09,48 | A scoped operation and canonical request have at most one admitted logical effect; retries and UNKNOWN effects preserve their original identity, encumbrances and permitted recovery. |
| INV-FORK-CONSERVATION / CORE-60,61; FRK | All descendant dispositions remain within accepted ancestor entitlement under one allocation history or disjoint plan. Eventual root exchange is not the assumed serialization mechanism. |
| INV-ATOM-01 / CORE-64; RLK-005-012 | One accepted right/capacity has nonconflicting current issuance under its actual authority and fence. This proves admitted registry effects, not a sensor's truth or physical possession. |
| INV-ENDOW-COVERAGE / HCE-004-018; RLK-013-024 | READY admission requires the declared exclusive program backing and funded service horizon. A shortage preserves liabilities and triggers SHORTFALL handling; it cannot become eligibility loss or fictional funds. |

MOD-021: pin the formal state, transition relation, invariants and threat assumptions before accepting an implementation proof. The supplied INV-ENDOW-SOLVENCY label MAY refer to the last bounded target only when its coverage scope is explicit; it MUST NOT imply perpetual actuarial solvency.

MOD-022: distinguish proved safety properties, conditional liveness, external evidence assumptions and empirical claims. MOD-023: claimed proofs MUST name their Lean/toolchain/import versions, theorem statements, axiom dependencies and checker results; unfinished or mismatched statements remain unproved. MOD-024: connect the model to actual encoders, verifiers, storage and effectful handlers through a documented refinement argument and executable boundary tests.

Lean checks a formal proposition under its definitions and assumptions; intended meaning and implementation correspondence still require review. Its official guidance describes axiom inspection, proof replay and stronger checks for unreviewed proof submissions. \[[349](references.md#ref-349)\]

<a id="page-459"></a>

## Verification pipeline / prove the model and test the boundary

<sub>PDF page 459 · section key `pq_models_qualification`</sub>

AI can propose tests, counterexamples and proofs. Accepted claims require reproducible artifacts tied to the deployed parameters and owners.

| Stage | Concrete deliverable / failure gate |
|---|---|
| 1\. Trusted specification | Freeze canonical bytes, state and transition definitions, exact public inputs, policy/suite versions and all six target statements. Review the meaning independently of generated proof scripts. |
| 2\. Model proof | Prove initialization and preservation for each supported transition. Enumerate assumptions about authorities, clock/finality, crypto and external assets. Separately state bounded liveness and service availability. |
| 3\. Proof acceptance | Build with pinned dependencies; inspect transitive axioms and unfinished proofs. Recheck proof terms and use a separately trusted statement comparison/checking workflow for unreviewed submissions. A passing build alone cannot certify intended meaning. |
| 4\. Implementation refinement | Map serialized inputs, integer bounds, signature/domain processing, database isolation, external calls and error states to the model. A proof over ideal integers does not validate overflow-prone machine code. |
| 5\. Differential and fault tests | Compare independent encoders/interpreters and model traces. Mutate proof transcripts, suites, branch IDs, parameters, policies and amounts; exercise crash/restore, duplicate messages, stale writers and withheld acknowledgements. |
| 6\. Measured qualification | Report proof generation/verification cost, false accept/reject cases, availability, throughput and tail latency for a named workload. Publish remaining risks and counterexamples; do not extrapolate an untested agent count. |

Run generated Rust, verifier inputs and Lean metaprograms in isolated builds without production keys, tenant data or deployment authority. Pin the reviewed theorem challenge and dependencies outside the candidate's control. AI-generated proofs may change notation or imported assumptions; compare the actual proposition and all referenced definitions. \[[349](references.md#ref-349)\]

Plonky3, a custom parallel DAG engine and a particular VM are candidate implementation dependencies, not new mandatory P1 infrastructure. Qualification must cover the selected arithmetic field, hash/transcript suite, verifier, recursion and any wrapper. The post-quantum profile separately controls which complete verification paths are acceptable.

> **REPORT STATUS PRECISELY**
>
> A schema sketch, a compiled placeholder, a bounded model theorem, a verified implementation refinement and a live fault test are different results. This master supplies proposed targets and fixtures; it does not claim a Lean proof, a verified Rust implementation or a deployed pure-STARK settlement network.

<a id="page-460"></a>

## Release plan / qualify a useful path before scaling it

<sub>PDF page 460 · section key `v53_release`</sub>

Build a bounded workflow first, then qualify the exact crypto and proof capabilities it actually needs.

| Stage | Concrete result and admission gate |
|---|---|
| V0 / scope and inventory | Confirm repository and product interfaces, preserve commercial/residency/privacy copy, inventory tenant data and every trusted crypto dependency. Record source status and exact schema/profile choices. |
| V1 / local workflow | Run one typed request through owner policy, permitted context, optional NLI/EBR evidence, reservations, service effects and durable recovery. Reconcile duplicate, denied and UNKNOWN outcomes. |
| V2 / interoperable border | Publish a minimal public manifest and authenticated private fields; qualify MCP/A2A adapters and accepted terms. No live client credentials or raw tenant records enter the research site. |
| V3 / PQ target | Implement interoperable canonical vectors, full required signatures, key establishment, active-policy recovery and status behavior. Measure complete wire sizes and service latency; disclose incomplete dependencies. |
| V4 / optional proof system | Pin circuit/program, relation, input provenance, verifier chain and security parameters. Establish witness availability, privacy and actual proving/verifying costs before relying on a compressed receipt. |
| V5 / economics and formal model | Run conservation and cover scenarios against the finite ledger; prove selected state properties with audited assumptions and connect the model to executable code. Preserve existing care and fork obligations. |
| V6 / publication and operations | Render desktop/mobile pages, test navigation, accessibility and repository build checks. Publish only with actual deployment authority and evidence-backed capability labels; retain rollback and incident ownership. |

Measure onboarding work, eligible automatic completions, escalation reasons, false acceptance/rejection, stale-policy rejects, settlement reconciliation, export leakage tests, full signature bytes, proof queue latency and restore behavior. Count failures and excluded cases alongside successful demonstrations.

The specification provides requirements and fixtures. It does not report live HIA execution, successful Lean proofs, measured trillion-agent capacity, completed site changes or a deployed PQ bridge.

[← Chapter 36 — Post-quantum security and cryptographic continuity](36-post-quantum-security-and-cryptographic-continuity.md) · [Contents](README.md) · [Appendices A–G — Concrete contracts →](appendices-a-g-concrete-contracts.md)
