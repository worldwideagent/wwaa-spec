# Chapter 29 — Voluntary adoption and transition

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Chapter 28 — WWAAA edge application](28-wwaaa-edge-application.md) · [Contents](README.md) · [Chapter 30 — Technical execution →](30-technical-execution.md)

<a id="page-351"></a>

## Voluntary migration / earn the right to coordinate

<sub>[PDF page 351](wwaa-master-specification-v5.6.1.pdf#page=367) · section key `migration_scope`</sub>

Start by offering a better funded service to willing participants; transfer only the rights they can and do consent to transfer.

| Entry path | What changes | What must be established |
| --- | --- | --- |
| M0 / evidence only | Record an inventory, source claim, task or material passport under access policy. | No title transfer, exclusive custody, automatic royalty or new financial pledge follows from registration. |
| M1 / useful service | Purchase labor, compute, maintenance, inspections or stewardship under ordinary scoped contracts. | Measurable benefit, accepted rights, finite money and recoverable service state. KNC is optional. |
| M2 / bounded custody | Enter a lease, management agreement or conservation arrangement for a defined right and term. | Authority of all required parties, prior burdens, jurisdiction, consent, performance duties, renewal and exit. |
| M3 / acquired common asset | A qualified participating institution purchases or receives specified rights and issues bounded use interests. | Actual conveyance/registration where required, settled financing, governance and continuity obligations. |
| M4 / interoperable federation | Compatible institutions exchange evidence, eligible services and funded obligations. | No universal trust, compulsory reserve or automatic authority over nonparticipants. |

Community land trusts supply a concrete precedent for separating land interests from improvements: the cited US rule describes long ground leases, transferred structural improvements and a formula-based repurchase option within a specific housing program. It does not make that structure universally applicable. \[[240](references.md#ref-240)\]

Voluntary conservation easements offer another entry route. NRCS describes voluntary programs combining technical/financial assistance with local landowners and organizations. WWAA could carry such an agreement's evidence and payments while the actual instrument retains its own authority. \[[241](references.md#ref-241)\]

The proposed Commons Reserve Trust is a role, not a presumed owner of the planet. Existing sovereign, community, Indigenous, tenant, lender and other relevant rights must be resolved for the actual proposed transaction. \[[242](references.md#ref-242)\]

<a id="page-352"></a>

## Why an existing holder would opt in

<sub>[PDF page 352](wwaa-master-specification-v5.6.1.pdf#page=368) · section key `migration_incentives`</sub>

Participation has to improve the holder's feasible choices after fees, evidence costs, collateral and retained obligations.

| Participant | Credible offer | Funding and limit |
| --- | --- | --- |
| Worker or small shop | Direct paid work, reusable evidence, lower customer-acquisition friction and separately licensed demonstrations. | Fund accepted milestones promptly. Ongoing royalties are optional; no forced unpaid labor while waiting for network adoption. |
| Property holder / cooperative | Reliable service procurement, transparent occupancy/use terms, repair history and optional liquidity from a sale of specified rights. | An actual buyer, lender or donor finances the right acquired. A graph valuation is not a buyout fund. |
| Steward / rights-bearing community | Multi-year paid stewardship, monitoring support and control over accepted releases/use. | Named purchasers, appropriated funds or endowed budgets cover accepted liabilities and monitoring costs. |
| Manufacturer / fleet | Qualified demand, licensed skills, compatible suppliers and priced, insurable service commitments. | Measure complete operating and capital cost. Openness is a commercial choice; outside-rail exit remains possible. |
| Public institution / donor | Auditable maintenance and conservation outcomes, scoped procurement and accountable use of funds. | Restricted capital cannot simultaneously pay a contractor, guarantee a buyout and back KNC redemption. |

### A testable participation condition

**PARTICIPATION SCENARIO / NOT A PROMISED RETURN**

```
For a stated horizon, common opening assets and valuation date:
NPV(join) = PV(funded service income + avoided coordination costs
               + proceeds for rights actually sold + terminal rights value)
          - PV(service costs + charges + evidence/transition costs
               + capital outlays + retained expected loss)
Compare with NPV(the best feasible outside option).
# Include collateral outflow/recovery timing; report liquidity separately.
# Do not duplicate capital cost in both discounting and explicit charges.
# No speculative KNC appreciation is required for the pilot case.
```

The first pilot should work with ordinary money and limited trusted counterparties. Introduce a KNC rate or asset instrument only after participants can inspect its costs, recovery and exit terms. Failure to attract voluntary users is evidence to revise the mechanism, not permission to coerce enrollment.

<a id="page-353"></a>

## Closing / legal effect, capacity and funds

<sub>[PDF page 353](wwaa-master-specification-v5.6.1.pdf#page=369) · section key `migration_closing`</sub>

**Proposed v5.6.1 application** · [391a / Keep authority current across a handoff](32-continuous-mesh-and-streets.md#page-391a)

A signed protocol message cannot turn uncertain external title or settlement into a completed transfer.

| Stage | Required durable record and authority |
| --- | --- |
| DILIGENCE | Identify the right offered, jurisdiction, claimants, existing leases/liens, source evidence, conflicts and required permissions. Keep disputed scope unavailable for unsupported promises. |
| CONDITIONAL_ACCEPTED | Bind exact instrument, valuation/price, grant/custody terms, warranties, funding, conditions, deadlines and the decision/review authority. |
| FUNDED / LEGAL_PENDING | Reserve the correct asset in the named escrow profile. Track document execution, recording and external confirmations separately. A bank timeout or registrar delay remains unknown. |
| ACTIVATABLE | Verify the contract's legal-effect evidence and realizable funding conditions. Bind old/new resource epochs, prior obligations and the closing manifest. |
| ACTIVE | Each owner commits its own fenced transition. Link the legal observation, resource authority, grants and monetary operation; reconcile any remaining external leg. |
| EXIT / DISPUTE / CLOSE | Preserve evidence, obligations, privacy and review. Release a hold only on discharge of its obligation, established absence of an external effect, or an authorized remedy; transfer never erases prior claims. |

Consent is a process with actual decision makers. A wallet signature must be linked to the relevant authority; it is not a substitute for the agreement or a complete register of affected rights. The UN declaration includes Indigenous land/resource rights, consent-related provisions and redress; the profile records the applicable process rather than asserting universal title from one deed. \[[242](references.md#ref-242)\]

> **A MULTIPARTY WORKFLOW**
>
> Closing uses durable intent and per-authority state. No local SQL transaction atomically commits a court, land registry, bank and physical handover. A simulator must exercise withheld consent, disputed title, expired funding and crash-after-recording before the adapter is enabled.

<a id="page-354"></a>

## Improvement compensation / name the buyer

<sub>[PDF page 354](wwaa-master-specification-v5.6.1.pdf#page=370) · section key `migration_improvements`</sub>

Recognize useful improvements separately from the underlying right, without turning a registry estimate into a guaranteed payout.

Record historical cost, current condition, service contribution and an agreed valuation method as different facts. Replacement cost, remaining economic service and a purchaser's willingness to pay can diverge. Fixtures, removable equipment, leases and secured claims follow the actual instrument. A public improvement record cannot guarantee 100% recovery of an installer's original expenditure.

| Illustrative closing item | USD | Treatment |
| --- | --- | --- |
| Historical construction invoice | 100,000 | Evidence of past cost; not the automatic transfer price. |
| Accepted improvement-transfer price | 72,000 | Funded buyer obligation, subject to the named closing conditions. |
| Discharge of identified secured claim | 12,000 | Paid from that 72,000 under the agreed priority. |
| Net outgoing holder payment | 60,000 | The remaining part of the same 72,000, not an extra award. |
| Separately accepted closing service | 1,000 | Additional earned fee; destination and duties disclosed. |
| Incoming custodian's refundable bond | 10,000 | Separate restricted liability; not seller income or Commons backing. |
| Total funded / allocated at closing | 83,000 | 12,000 + 60,000 + 1,000 + 10,000 = 83,000. |

If no incoming buyer commits 72,000, the protocol cannot pay that sum by declaring the improvement valuable. An optional guarantee needs its own capital, eligibility, cap, queue and shortfall policy. If a buyer accepts an assigned obligation instead of cash, disclose the new credit exposure and keep it distinct from settled funds.

Agreed future usage payments, a capitalized buyout and maintenance charges must be checked for overlapping entitlements. A compensated transfer can terminate or assign a prior stream only under its accepted terms. Existing earned wages or royalties are not extinguished by calling the next version a new epoch.

All amounts are invented whole-dollar scenario values; production postings use the asset registry's integer units. No tax, transferability or guaranteed-market-value conclusion is inferred.

<a id="page-355"></a>

## A practical path / one site, one useful contract

<sub>[PDF page 355](wwaa-master-specification-v5.6.1.pdf#page=371) · section key `migration_pilot`</sub>

Qualify the smallest voluntary loop before promising a planetary market.

| Pilot stage | Concrete evidence of progress |
| --- | --- |
| 1 / labor and equipment | One facility, a consenting contractor, identified component and accepted work order. Pay a milestone; record replacement and uncertainty without losing earned compensation. |
| 2 / stewardship | One rights-bearing local institution, a defined parcel/watershed and an independently funded service contract. Publish permitted baselines, coverage and correction history. |
| 3 / material recovery | One material, several traceable lots, declared mass/grade measurement and a funded recovery deposit. Demonstrate split/merge, partial recovery and unresolved loss. |
| 4 / voluntary custody transition | Use evidence-only or an actually executed limited agreement first. Demonstrate closing, disputed consent, compensation funding and exit; do not simulate a deed transfer as real. |
| 5 / competition and risk | Add a second provider/issuer/monitor. Measure total cost, observation disagreement, collateral access and concentration under alternative policies. |

Governance should remain polycentric: local rights holders, measurement bodies, service operators and funders can use interoperable records while retaining explicit responsibilities. Ostrom's research examines multiple institutional arrangements for common-pool resources; it supports testing institutional design, not assuming that a single global token replaces it. \[[243](references.md#ref-243)\]

A participating buyer may require reviewed lawful-origin and custody evidence before accepting off-take. Scope restrictions to the affected material and authority, permit challenges, and distinguish missing evidence from established wrongdoing. Nonparticipants and coerced physical control remain outside the protocol's direct enforcement.

> **STOP OR REVISE WHEN**
>
> The pilot fails if measurement cannot support its promised predicate, charges exceed funded benefits, claimants cannot meaningfully consent, required collateral excludes viable providers without a risk basis, or exit loses rights or liabilities. These outcomes falsify the deployment proposal; they are not solved by minting more units.

[← Chapter 28 — WWAAA edge application](28-wwaaa-edge-application.md) · [Contents](README.md) · [Chapter 30 — Technical execution →](30-technical-execution.md)
