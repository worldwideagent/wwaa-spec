# Chapter 8 — Multilateral obligation clearing

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Chapter 7 — Value and royalty clearing](07-value-and-royalty-clearing.md) · [Contents](README.md) · [Chapter 9 — Commons research profile →](09-commons-research-profile.md)

<a id="page-144"></a>

## VOUCH-CLEAR / settle accepted obligations

<sub>[PDF page 144](wwaa-master-specification-v5.6.1.pdf#page=155) · section key `clear_scope`</sub>

Clear a consensual circulation of existing debts, then settle any residual through an explicitly selected funding arrangement.

VOUCH-CLEAR/1.0 is a proposed extension of VOUCH. It neither creates a currency nor supplies spending authority. Stage 1 extinguishes selected same-asset trade obligations while preserving each participant's nominal net position. Optional Stage 2 reorganizes residual payment instructions under a separate accepted agreement. Neither stage establishes useful work, ownership or independent demand. \[[167](references.md#ref-167)\]

| Precedent | Verified evidence and retained limit |
| --- | --- |
| AJPES / ePobot | Slovenia operates mandatory and voluntary multilateral set-off rounds under defined rules. This is an institutional service with enrollment, reports and fees, not a universal permissionless settlement rule. \[[171](references.md#ref-171)\] |
| TETRIS / Sardex research | The 2020 primary study simulates obligation-clearing using Sardex transaction data; the 2021 paper develops the mathematics. The integration studied is not evidence that every Sardex transaction runs this proposed protocol. \[[173](references.md#ref-173), [174](references.md#ref-174)\] |
| Sardex account unit | The operator describes an internal credit unit with nominal euro parity that cannot be converted into ordinary currency. A common price reference does not make credits cash. \[[175](references.md#ref-175)\] |

AJPES reports EUR 57.85 million set off during 2025: 2.4% of submitted obligations and 14.2% of considered obligations. Eligibility and the denominator matter. These observations do not establish a 70% clearing ratio for a new compute mesh. \[[172](references.md#ref-172)\]

> **FIRST RELEASE**
>
> Begin inside one governed clearing book with enrolled participants and constrained posting mandates. Cross-organization preparation, a decision registry and external residual funding are additional profiles. An untrusted optimizer can propose a circulation; it cannot authorize contracts or finality.

<a id="page-145"></a>

## Eligible claims / asset, owner and consent

<sub>[PDF page 145](wwaa-master-specification-v5.6.1.pdf#page=156) · section key `clear_eligibility`</sub>

A graph edge represents an outstanding beneficiary-owned obligation, not an arbitrary receipt value or a publisher's entire revenue pool.

| Requirement | Admission rule |
| --- | --- |
| CLR-001 / one asset | Every batch pins pool, issuer/book, exact asset registry identity and exponent. USD, each network-specific USDC, KNC and each co-op quota remain separate. A numeraire is a valuation convention; conversion needs its own accepted transaction. |
| CLR-002 / one live claim | Bind source obligation and allocation slice, debtor, creditor, immutable terms, maturity, open version and unsettled amount. Exclude duplicate, discharged, disputed, assigned-without-authority and already reserved claims. |
| CLR-003 / every affected owner | Obtain each debtor's and creditor/beneficiary's consent or a verifiable prior mandate for the exact set-off and any later novation. A publisher cannot pledge creators' 28% or model owners' 3% by signing for itself. |
| CLR-004 / bounded credit | Approve credit exposure before supplying deferred-payment service; reserve outstanding obligations and pending work against finite limits. Reputation and a proposed revenue holdback are inputs, not collateral or automatic authority. |

First allocate the accepted service tariff to its actual owners. Submit only consenting, matured, deferrable slices. Unknown claimants and restricted provenance suspense are excluded by default. A sale already discharged through prepaid VOUCH cannot be imported again as trade debt; a remaining payable must retain its actual debtor and backing.

Changing a credit limit governs new exposure. It cannot silently cancel or accelerate accepted debt. Preserve legal entity/mandate mappings, assignment and insolvency restrictions, fee evidence and the agreed default process. Equal nominal net balances do not imply unchanged counterparty risk, priority or tax treatment.

The clearing book may contain accounts for several legal members under one narrowly authorized authority. Separate organizational databases retain their own tenant boundaries; a common pool label does not confer cross-tenant write access.

<a id="page-146"></a>

## Circulation / verify feasibility and optimality

<sub>[PDF page 146](wwaa-master-specification-v5.6.1.pdf#page=157) · section key `clear_math`</sub>

The mathematical contract is exact integer flow over the frozen eligible graph; deterministic encoding does not by itself make an optimum unique.

**CLR-005 / REFERENCE MAXIMUM-GROSS CIRCULATION**

```
d_e = eligible open principal units on debtor -> creditor edge e
b_v = sum(incoming d_e) - sum(outgoing d_e)
maximize sum(c_e)
subject to: c_e integers; 0 <= c_e <= d_e
            sum(incoming c_e) = sum(outgoing c_e), for every v
r_e = d_e - c_e;  b(r) = b(d);  sum_v(b_v) = 0
```

Unit arc cost -1 converts this objective to minimum-cost circulation. Integer capacities admit an integral network-flow optimum. Keep additional eligibility restrictions in the frozen input/capacities; arbitrary all-or-nothing or coupled constraints require a different optimization profile. The research and cost-scaling precedents support the formulation, not the proposed 150 ms performance claim. \[[174](references.md#ref-174), [176](references.md#ref-176)\]

| CLR-006 / assurance | Required verification |
| --- | --- |
| FEASIBLE | Check every capacity, integer bound and participant conservation equation. Confirm the complete input digest, accepted scope and consent set. |
| OPTIMAL | For the -1-cost profile, check solver-provided integer potentials on every positive-capacity residual arc: cost + potential(tail) - potential(head) &gt;= 0. This certifies no improving negative-cost cycle. |
| Canonical choice | Reference fixtures first maximize gross volume, then lexicographically maximize the edge-flow vector in a fixed age/ID order. Exact staged optimization is required; floating epsilon priorities or merely distinct weights do not guarantee uniqueness. |

An exact optimum has an acyclic positive residual: any remaining directed cycle could increase gross cancellation. The converse is false; a greedy cancellation can leave a DAG yet clear less than the optimum. A timed-out feasible solution must not be labeled optimal or assumed acyclic.

Production may accept any verified optimum bound to one signed proposal. A canonical-vector profile adds a separate proof/recomputation obligation and cost. Feasibility or a Merkle root alone establishes neither optimality nor canonical selection.

<a id="page-147"></a>

## Four-node audit / three different volumes

<sub>[PDF page 147](wwaa-master-specification-v5.6.1.pdf#page=158) · section key `clear_example`</sub>

The example principal circulation is correct. Cash funding, gross transfer legs and service fees need separate totals.

| Eligible claim | Principal USD | Set off USD | Residual USD |
| --- | --- | --- | --- |
| B -&gt; A | 12.000000 | 10.000000 | 2.000000 |
| C -&gt; B | 15.000000 | 10.000000 | 5.000000 |
| D -&gt; C | 10.000000 | 10.000000 | 0.000000 |
| A -&gt; D | 11.000000 | 10.000000 | 1.000000 |
| Total | 48.000000 | 40.000000 | 8.000000 |

These are already eligible owner-level principal claims, after allocation and consent. Real worker, creator and model-owner splits can produce a different graph. In fiat:USD at exponent 6, all displayed values map to exact integer units. Net positions are A +1, B +3, C -5 and D +1; removing the circulation leaves them unchanged.

| Metric / settlement arrangement | Principal-only result |
| --- | --- |
| Gross obligations extinguished | $40 / $48 = 83.33%; this is debt-face volume, not cash received. |
| Residual payments along original edges | $8 of payment value; C's $5 can fund the succeeding transfers under the assumed timing. |
| Funded hub | C funds $5; the hub pays A $1, B $3 and D $1. New principal funding is $5; hub boundary transfer value is $10 across four legs. |
| Accepted direct net-payment mandate | C pays A/B/D directly: $5 across three legs. All affected parties must accept how the original claims are discharged. |

The 89.58% figure compares $5 net principal funding with $48 gross invoice principal. It is not an all-in bank-transfer saving. If $48 is the 98% service principal, a per-obligation half-up fee reconstruction gives 244898, 306122, 204082 and 224490 micro-USD: $0.979592 total fee and $48.979592 service gross.

If those fees need fresh funding, combined net principal-plus-fee funding is $5.979592, before rail/FX costs. If fees were funded earlier, this batch does not charge them again. Appendix M.4 supplies exact vectors; the checks are arithmetic evidence, not a deployed settlement test.

<a id="page-148"></a>

## Prepare, decide and recover / expiry is limited

<sub>[PDF page 148](wwaa-master-specification-v5.6.1.pdf#page=159) · section key `clear_commit`</sub>

**Proposed v5.6.1 application** · [178a / Keep obligations distinct from postings](11-utilization-and-systemic-economics.md#page-178a)

A proposal lease can expire before preparation. An uncertain prepared decision remains an obligation to reconcile.

| State / requirement | Durable transition and recovery |
| --- | --- |
| OFFERED / CLR-007 | Freeze exact obligation versions, membership, objective, asset, result and terms under a proposal digest. A short offer TTL can bound willingness to start preparation. Changed edges require a new proposal. |
| PREPARED / CLR-008 | Each authority atomically reserves its named open claims, records the proposal and durable prepare vote, then publishes that vote through an outbox. Prepared reservations do not auto-expire at ten seconds. |
| DECIDED / CLR-009 | The agreed registry records one COMMIT or ABORT under its decision rules. COMMIT requires every affected authority's prepared consent/mandate; ABORT follows the authorized abort path. A registry quorum cannot substitute for an absent owner's consent. |
| APPLIED / CLR-010 | Each book idempotently applies the valid decision and records its local journal transaction. COMMIT consumes the agreed slices; ABORT releases them. Duplicate messages return the existing result. |
| IN_DOUBT | An unavailable registry, lost reply or missing commit observation blocks release and a competing settlement. Recover the same proposal and decision identity; do not infer ABORT from elapsed time. |

The optimizer may be untrusted; the decision service needs an explicit consistency, authentication and availability model. One governed authoritative book can commit locally. Federated participants otherwise rely on the agreed durable decision while local application proceeds asynchronously. Their private databases do not become one atomic database.

Use short SQL transactions plus application reservation records. Calling PostgreSQL PREPARE TRANSACTION is a different deployment choice requiring a real transaction manager; it can retain locks and block progress. Ordinary two-phase commit has failure-dependent blocking behavior. \[[177](references.md#ref-177), [178](references.md#ref-178)\]

> **NO SILENT RE-SOLVE**
>
> Before any prepare vote, a new snapshot may omit unavailable members. After preparation, resolve the old proposal through its authorized decision path before reusing those claims. A later business correction uses new linked adjustments; it cannot erase an effective set-off. IBC outboxes preserve this original-obligation fence across branches; a relayed packet cannot re-admit a prepared or discharged claim.

<a id="page-149"></a>

## Residual settlement / name the funding risk

<sub>[PDF page 149](wwaa-master-specification-v5.6.1.pdf#page=160) · section key `clear_residual`</sub>

A net position is a settlement instruction target. It is not evidence that the cash exists or that every creditor accepted a new debtor.

**CLR-011 / PRINCIPAL FUNDING TARGET, SEPARATE FROM RAIL FEES**

```
L = sum(max(-b_v, 0)) = sum(max(b_v, 0))
# L is the selected cash profile's net debtor funding target.
# Cycle cancellation preserves b and therefore preserves L.
# Compute b directly; Stage 1 does not itself reduce this net sum.
```

| Optional residual profile | CLR-012 / settlement contract |
| --- | --- |
| Original-claim payment | Retain residual edges and pay their actual creditors under existing terms. Sequence and available liquidity affect completion. |
| Direct net-payment mandate | All affected parties accept the replacement instructions, discharge conditions and partial/default allocation. Individual bank or chain transfers remain separate effects. |
| Prefunded clearing hub | Net debtors provide the accepted asset. Bind confirmed funding, segregated liabilities and each creditor's mandate before replacing claims with hub payables. Custody, reversal and operator-default risks are explicit. |

A hub receiving $5 and making payouts is a custody/payment arrangement; calling the solver non-custodial does not remove that role. The first hub profile waits for all required funding under its stated finality policy before the residual discharge decision. Unfunded, disputed or unknown transfers stay reserved. A shortfall follows the agreed abort/default/refund policy; it cannot mint a creditor balance backed by assumed receipts.

Stage 1 and Stage 2 have separate decision IDs. A committed cycle remains discharged if residual funding later fails. Residual claims close only under their accepted discharge condition, with original-to-replacement allocation links. A partial payout cannot clear unrelated claims or trigger another full debit.

CLR-015: different payment rails can deliver the same accepted asset only through verified bindings. BTC, KNC or another network asset requires a separately funded conversion quote, provider operation and recovery path. Preserve source/destination liabilities, spread, rounding and uncertainty; no cross-rail atomicity is implied. Chapter 34 applies the same distinction to branch-native instruments and their redemption or FX mappings.

<a id="page-150"></a>

## Fee funding and reputation / preserve scarcity

<sub>[PDF page 150](wwaa-master-specification-v5.6.1.pdf#page=161) · section key `clear_fees_trust`</sub>

A fee can impose a cost under defined assumptions; circular clearing does not establish either fraud or independent economic demand.

| CLR-013 / fee rule | Required treatment |
| --- | --- |
| Accepted base and tariff | For an explicitly agreed 2% fee, F = rounded 0.02G and eligible principal P = G - F. Given P, F is approximately P/49, not 0.02P. Store the accepted original G, F and beneficiary allocations. |
| One funded fee event | Replace audit_fee_settled=true with verifiable fee allocation, payer/sponsor, exact asset, operation, maturity and reversal exposure. A clearing admission fee, if any, is separately quoted. |
| No reuse of the 2% | Knowledge 70/28/2, Commons 70/28/1/1 and compute 95/3/2 have different fee destinations. Netting cannot spend an already allocated reserve/buyback amount again as an audit budget. |
| Asset-specific cost | USD/USDC require accepted funding/finality evidence. KNC destruction is a token event, not audit cash. Finite FinOps quota is a governed noncash resource cost. Neither establishes universal external purchasing power. |

Check fee eligibility before admission and collect each amount once. Chapter 39 permits an assigned realized-decay receipt against only an explicitly offsettable Commons levy. Preserve other allocations and fund any remainder/carry. A later reversal uses its accepted recovery rule, not unrelated settled money.

### CLR-014 / evidence stays scoped

Closed cycles can be legitimate trade. Related actors can also arrange chains that cross an epoch boundary and look acyclic. A maximum circulation and its decomposition are not unique provenance facts; they cannot identify the true funder or defeat Sybils. Retain allocation-level deduplication across epochs, related-party checks, independent outcomes, finite caps and the observer's funding policy.

The familiar C/0.02 = 50C recycling bound assumes an unrecovered 2% cost and full recycling of the remainder. Rebates, sponsor grants, coalition-controlled recipients or endogenous token values change it. Keep set-off face volume, fee spend, external funding and useful-service evidence as separate metrics. NET adds amount-level origin and recapture uncertainty; no universal external-hop fee follows.

<a id="page-151"></a>

## Posting and records / retire the claim once

<sub>[PDF page 151](wwaa-master-specification-v5.6.1.pdf#page=162) · section key `clear_accounting`</sub>

The existing ledger remains monetary authority. Clearing adds obligation, consent, decision and reconciliation state.

| Required record | Binding and invariant |
| --- | --- |
| Obligation / source slice | Issuer/book, pool, asset, debtor, creditor, owner mandate, terms, maturity, original and open units, source allocation and version. Source-book reservation is shared across every pool. |
| Batch / snapshot / entry | Epoch and proposal digest, ordered complete input, solver/profile, each d/c/r quantity and chosen verification level. Immutable entries survive decision and replay. |
| Reservation / participant vote | Exact book/claim/version, amount, fencing generation, participant/mandate, prepared digest and state. One unresolved reservation per obligation in the first profile. |
| Decision / local effect | Unique registry decision with authority evidence, all required vote bindings, effective terms, local journal transaction and idempotent application status. |
| Fee / rail / adjustment | Original service fee allocation; separately authorized funding, conversion or payout operation; deduplicated provider observations and linked compensating entries. |

For a participant extinguishing $10 payable and $10 receivable, its accounting entry is debit trade payable $10 and credit trade receivable $10. This reduces both balances without moving cash or creating revenue. The actual chart of accounts and source-book authority must already represent those claims; the optimizer cannot manufacture them.

**CLR-010 / EACH DISJOINT AMOUNT IS IN THE SAME REGISTERED ASSET**

```
original claim = open + cycle-discharged + cash-discharged
                 + otherwise-validly-discharged
# Adjustments are separate linked events with an authorized basis.
# Reserved units are a subset of open, not an additional balance.
# COMMIT updates open units, journal, effect key and outbox together.
```

CLR-016: debt graphs reveal relationships, prices and stress. Authorize solver, verifier and auditor access; bound payloads, retention and graph size. A Merkle root supports selected binding checks, not hidden-graph feasibility or optimality by itself. A private proof profile needs its own defined predicate and implementation.

A system-of-record claim cannot be reserved independently by two pools or through another payment path. Lock the common source-book reservation authority; partner mirrors and cached balances do not supply an additional spendable entitlement.

<a id="page-152"></a>

## Implementation scope and limits

<sub>[PDF page 152](wwaa-master-specification-v5.6.1.pdf#page=163) · section key `clear_execution`</sub>

Decompose the engine by authority, then qualify each boundary before adding federation or external funding.

| CLR-017 / module | Inputs, output and forbidden authority |
| --- | --- |
| Eligibility adapter | Reads authoritative claim versions, owner mandates and fee evidence; emits an immutable eligible snapshot. Cannot create a debt from a receipt counter. |
| Pure integer solver | Takes a frozen graph and profile; returns d/c/r, objective, potentials and bounded diagnostics. Has no signing, posting or payout credentials. |
| Independent verifier | Checks complete bindings, exact equations, policy and declared optimality. Rejects overflow and unknown evidence; does not repair the proposal silently. |
| Prepare / decision coordinator | Obtains scoped votes and persists one authorized decision. Status/recovery uses the same keys. It cannot alter a signed proposal or override missing beneficiary consent. |
| Book and rail adapters | Apply a valid decision once; maintain source reservations and append outbox/inbox events. Rail effects and conversions reconcile independently. |

### CLR-018 / release evidence

C0 implements one governed book and cycle-only clearing on synthetic obligations. C1 adds real enrolled claims and reconciliation under actual contracts. C2 adds a tested federated decision service and partition recovery. C3 enables one residual funding/rail profile. None requires KNC, a custom chain, a GPU or every compute research mechanism.

Benchmark eligibility, graph construction, solver, verifier, signature collection, decision durability and rail completion separately. Record vertices/edges, largest strongly connected component, capacity bit width, hardware, solver revision, cold/warm runs, p50/p95/p99, memory, failed participants and locked-value age. Verify the 50,000-node/250,000-edge workload before quoting any latency.

> **DONE MEANS EVIDENCE**
>
> Appendix M maps exact fixtures to CLR requirements. A zero-cycle workload legitimately clears zero. Completion gates require correct balances, scope, recoverability and measured costs; they do not require manufacturing a 70% set-off ratio or claiming universal Sybil resistance.

[← Chapter 7 — Value and royalty clearing](07-value-and-royalty-clearing.md) · [Contents](README.md) · [Chapter 9 — Commons research profile →](09-commons-research-profile.md)
