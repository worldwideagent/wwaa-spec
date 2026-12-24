# Chapter 9 — Commons research profile

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Chapter 8 — Multilateral obligation clearing](08-multilateral-obligation-clearing.md) · [Contents](README.md) · [Chapter 10 — Human Continuity Endowment →](10-human-continuity-endowment.md)

<a id="page-153"></a>

## Reserve accounting before monetary policy

<sub>[PDF page 153](wwaa-master-specification-v5.6.1.pdf#page=164) · section key `commons_balance`</sub>

A reserve can support only the claims to which its actual assets are available. Custody balances and economic surplus are different quantities.

<a id="figure-13"></a>

**[View figure in the PDF](wwaa-master-specification-v5.6.1.pdf#page=164)** · Figure 13. Separate contractual liabilities, restricted funding and residual reserve capital. Transfers require both a permitted purpose and balanced entries.

| Economic compartment | Treatment |
| --- | --- |
| Service payables / security | Preserve worker/creator/RFK face liabilities and warranty, circularity, custody or remediation restrictions. Do not reuse their backing. Underlying private shares continue indexing; fixed protected claims require separately funded carry. |
| Restricted grants / HCE | Use accepted program purposes; preserve unspent restrictions, care commitments and earned liabilities. HCE assets are disjoint from KNC reserve R. |
| Operating / endowment capital | Recognize actual settled contributions and net income, costs and losses. A pledge or unsold illiquid equity allocation is not cash. |
| KNC backing and unit claims | Identify actual residual backing and all entitled claims. Indexed share value and fixed contractual obligations are distinct; count each liability once under its accepted instrument. |

Define R as the net reference-currency value of assets actually available to the specified KNC claim, after senior liabilities and restrictions. Define N as unlocked external units, locked/vesting external units and irrevocably awarded unminted units entitled to the same backing, with no overlap. Issuer-held unallocated units and possible future emissions need separate disclosure. Do not count one redemption as both a unit claim and a senior cash liability.

Coverage R/N retains instrument definitions, valuation and priority. Index transfers conserve exact value but create no independent R. Public-purpose capital, private redeemable claims and fixed senior promises remain distinct; see Chapter 39 for exemptions and conversions.

<a id="page-154"></a>

## What raises or lowers backing per unit?

<sub>[PDF page 154](wwaa-master-specification-v5.6.1.pdf#page=165) · section key `commons_math`</sub>

The intended endowment effect is real arithmetic under stated assumptions; it is not an irreversible floor.

| Event | Updated coverage reference | Condition / implication |
| --- | --- | --- |
| Donation D; new claims M | (R + D) / (N + M) | Higher than R/N only when D &gt; (R/N)M, before costs and valuation changes. A restricted contribution may not enter R. |
| Unbacked issuance M | R / (N + M) | Dilutes existing per-unit backing. Vesting delays transferability, not the existence of a committed claim. |
| Reserve-funded buyback C at price P | (R - C) / (N - C/P) | Raises remaining backing only if P &lt; R/N; buying above that reference reduces it, ignoring execution costs. |
| Fresh fee-funded buyback C | R / (N - C/P) | Can raise backing if that new fee budget was never counted in R and units are actually retired. Do not also add C to the reserve. |
| Batch redemption of fraction r; exit fee f | (R/N) \* [1-(1-f)r] / (1-r) | For 0 &lt; r &lt; 1, no losses/costs and a retained fee, the remaining ratio rises. Available liquid assets and executable terms are separate requirements. |

A $5 million reserve with 100 million equal unit claims has a $0.05 reference. Adding $5 million without new claims raises it to $0.10. In a separate example starting from the original $5 million / 100 million balance, issuing 50 million claims without new backing reduces it to $0.03333. Losses and expenses can reverse gains. These are hypothetical balance-sheet examples, not asset prices.

A market can trade below the reference because of redemption friction, fees, limited access, uncertainty, losses or a different view of the holder's rights. An assumed utility premium need not be positive. A market-maker can deploy only its allocated capital; it cannot create unlimited demand or assure every currency corridor.

Commons Stack bonding curves and Olympus market operations are mechanism precedents with explicit assumptions. Olympus currently documents historical RBS as disabled and replaced by newer facilities; its old walls had finite capacities. Any adopted curve needs its actual marginal-price and integral buy/sell rules. A pro rata reserve window is not automatically an Augmented Bonding Curve. \[[117](references.md#ref-117), [118](references.md#ref-118)\]

<a id="page-155"></a>

## Redemption, conversion and external liquidity

<sub>[PDF page 155](wwaa-master-specification-v5.6.1.pdf#page=166) · section key `commons_redemption`</sub>

**Proposed v5.6.1 application** · [178a / Keep obligations distinct from postings](11-utilization-and-systemic-economics.md#page-178a)

Make the exit contract precise enough to recover a failed payout and fair enough to survive simultaneous demand.

| Channel | Required promise | Limits retained |
| --- | --- | --- |
| Direct reserve window | Accepted amount, reference snapshot, fee, eligible units, payment asset, rate, deadline and queue priority. | Available reserves by currency, banking hours, legal eligibility, liquidity limits, reversals and costs. |
| External exchange / market maker | A separately accepted executable quote from an actual counterparty. | Listings and depth are not assumed. Market price can be above or below reserve reference. |
| Internal marketplace spend | Merchant accepts a quoted service or good and the selected asset at disclosed terms. | Acceptance is voluntary; conversion, network, custody and operating costs may remain. |

Retain the VOUCH treasury saga: receive asset A, record the obligation, obtain a bounded conversion quote, execute conversion and pay asset B. KNC adds an instrument-specific inventory and redemption policy; it does not make conversion atomic across banks or chains. Each corridor names the responsible operator and provider, supported asset identity, finality policy and recovery process.

**PROPOSED REDEMPTION OPERATION / REALIZABLE CAPACITY IS CHECKED AT ACCEPTANCE**

```
REQUESTED -> QUOTED -> ACCEPTED_AND_RESERVED
  -> CONVERSION_PENDING -> PAYOUT_PENDING -> SETTLED
  -> REJECTED / EXPIRED (before irrevocable commitment)

UNKNOWN is an observation requiring reconciliation, not a new order.
Reserve eligible units and the associated cash budget together.
Retire units exactly once under the chosen delivery-versus-payment rule.
If burn precedes payout, preserve the corresponding cash entitlement.
```

At irrevocable commitment, replace the economic unit claim with one fixed cash payable atomically. Pending payout remains a senior liability; later payment reduces assets and that liability together, without deducting net backing again. Cancellation needs an authorized compensating transition and cannot undo an irreversible paid effect.

Define batch or sequential pricing, costs, haircuts, delays and queue treatment before acceptance. A circuit breaker follows disclosed terms; it is not unconditional on-demand liquidity.

Liquid capacity over a stated horizon equals gross eligible realizable assets less senior cash outflows over that horizon. The asset input excludes ineligible/encumbered positions but is measured before those senior outflows, so the same obligation is not subtracted twice.

A 1.5% exit fee is a source parameter, not a universal market cost. It increases remaining backing only to the extent actually retained after costs and adjustments. The finite pool and UNKNOWN-payout controls in Appendix E remain mandatory.

<a id="page-156"></a>

## Issuance scenario / separate budgets from earnings

<sub>[PDF page 156](wwaa-master-specification-v5.6.1.pdf#page=167) · section key `commons_supply`</sub>

The prior clock/usage and tail expressions are preserved for comparison; they are not adopted v5.2 rules for new royalty accrual.

**PRIOR SCENARIO / NOT THE NEW UTILIZATION PAYOUT POLICY**

```
require target_t > 0
u_t = max(0, min(1, qualified_usage_t / target_t))
bootstrap_mint_t = 0.30 * cap_t + 0.70 * cap_t * u_t
cap_t = cap_0 / 2**floor((year_index - 1) / 4)

Choice A: fixed_tail_t = k units per year
Choice B: proportional_tail_t = 0.008 * defined_supply_t
If adopted: mint_t = max(bootstrap_mint_t, selected_tail_t)
The selected tail is a floor, not an automatic second mint budget.
```

The retained clock component issues without service use; it is a historical scenario, not authority for a new earned award. Separate budget authorization from eligible use and entitlement. Net refunds, exclude self-dealing and bound recycled subsidies. Child compute, CLEAR cycles and related-party churn add no second external sale.

| Precedent | Mechanism worth testing | Limit retained |
| --- | --- | --- |
| Filecoin | Time-based and baseline minting; defined reward vesting. \[[114](references.md#ref-114)\] | Storage-capacity incentives do not validate a knowledge-demand score or its resistance to fabricated use. |
| Monero | A nominal 0.6 XMR/block tail, subject to penalties, provides ongoing issuance. \[[116](references.md#ref-116)\] | A fixed nominal tail has a declining percentage as supply grows. A 0.8% annual rule is proportional inflation, not that same mechanism. |
| Ethereum / BME systems | Fees or service demand can retire native units under a specified protocol. \[[119](references.md#ref-119), [120](references.md#ref-120), [121](references.md#ref-121)\] | Stable service quotes and burns do not guarantee price appreciation, positive real yield or reserve liquidity. |

The prior 1.5% idle-balance candidate is not activated here. Chapter 39 adds an optional common-index profile with funded fixed claims; SYS service/custody charges retain their own bases. Exact index transfers and accepted issuer retirement have different liability effects. Neither creates reserve capital or proves an open economy.

Stable-unit prices reduce invoice volatility but do not eliminate a holder's incentive to save an appreciating asset. The Bitcoin and Gresham's-law analogies are motivational; no monetary equilibrium or anti-hoarding outcome is proved by combining these mechanisms.

<a id="page-157"></a>

## Creator matching and operator service rewards

<sub>[PDF page 157](wwaa-master-specification-v5.6.1.pdf#page=168) · section key `commons_rewards`</sub>

Cash earnings, token grants and issuer obligations remain separate even when the interface shows them together.

| Epoch allocation candidate | Purpose | Required guard |
| --- | --- | --- |
| 35% creator matching | Supplement eligible attributed contributions with a finite grant program. | Bind grant to funding/issuance policy, source identity, qualifying event, historical beneficiary rules and lifetime caps. |
| 45% operator program | Support qualified routing, caching, availability and useful service coverage. | Separate provider identities and related parties; cap rewards, retain evaluation evidence and contest decisions. |
| 20% audits / RFKs | Support qualified evaluation, infrastructure and requested expertise. | Finite awards bind delivered eligible work; no biological privilege or automatic cash from token units. |

These retained percentages divide one creator/operator program pool; they do not earn it. Its awards require eligible contribution/service events. Human continuity has a separate beneficiary policy and budget: a recipient need not provide productive labor. Cash and KNC awards keep distinct backing; no budget alone proves delivery.

The prior 25%/75% release over 180 days and 90-day acceleration remain illustrative timing terms for an already earned award. Time releases an existing claim; it does not earn another royalty. Preserve accepted award, funding, vesting and dispute terms, and count committed equal reserve claims from award. \[[115](references.md#ref-115)\]

Useful routing is not the same as a heartbeat or a cheap self-purchase. Combine task-specific service observations, independent samples, withdrawal distribution, failure-domain coverage and bounded counterparty evidence. EigenVouch cannot by itself prove that buyers are independent. Scarce-region or public-good availability can instead receive a disclosed procurement subsidy when immediate revenue is low.

> **WHO EARNS THE PUBLISHER SHARE?**
>
> The service publisher receives the agreed publisher allocation. A router or cache operator earns only its separately agreed delivery fee or grant unless it also supplies the publisher service. All participants cannot independently claim the same 70%.

<a id="page-158"></a>

## Commercial fees and a broader marketplace

<sub>[PDF page 158](wwaa-master-specification-v5.6.1.pdf#page=169) · section key `commons_commerce`</sub>

Reuse payment contracts while adding the fulfillment and dispute contracts required by the actual service or good.

Knowledge 70/28/2, Commons 70/28/1/1 and compute 95/3/2 are different accepted tariffs. Chapter 39 distinguishes gross distributable G from protected beneficiary P; its credit can satisfy only an expressly offsettable Commons component. It cannot spend creator, audit, reserve or restricted-care allocations twice or silently reduce a beneficiary.

**FEE CONSERVATION / EXPENSES AND BENEFICIARIES MUST BE FUNDED EXPLICITLY**

```
G = accepted distributable value for this tariff
publisher = 0.70 * G
creators  = 0.28 * G
protocol  = 0.02 * G

audit + operations + reserve_inflow + buyback_budget <= protocol
buyback_units = executed_buyback_budget / executed_average_price
# Round each asset using deterministic integer rules.
# Unspent allocations remain in their declared accounts.
```

| Product type | Additional fulfillment contract |
| --- | --- |
| Knowledge consultation | Result revision, evidence scope, disclosure/rights, acceptance and later correction status. |
| Compute / API service | Metered units, availability, service limits, completion evidence and disputed usage. |
| Research / labor / stewardship | Accepted milestones or measured service units, source/data rights, operational state, warranties, partial awards and review. |
| Physical goods | Order, inventory, shipment, partial delivery, returns, taxes and charge/dispute responsibilities. |

The payment saga is reusable; the claim that broader commerce needs zero new state machines is not. An order may be partially fulfilled while a payment is authorized, captured, refunded or disputed. Keep those state machines linked by durable IDs. A signed payment receipt proves the declared payment fact, not successful delivery or satisfaction.

KNC does not eliminate FX, evidence or coordination costs. Carrying charges, custody fees and severance/recovery instruments are distinct accepted policies. New labor and stewardship receipts cannot reuse the same knowledge 2% fee or restricted liability. The old scenario's zero-cost assumptions remain labeled. Care and coordinator fees have their own accepted allocation policy, never an automatic 70/28/2 charge on a person.

<a id="page-159"></a>

## Institutional choices and the legal perimeter

<sub>[PDF page 159](wwaa-master-specification-v5.6.1.pdf#page=170) · section key `commons_legal`</sub>

Select the actual holder rights and operating activities before choosing a legal label or claiming an exemption.

| Design choice | Consequence to resolve |
| --- | --- |
| Purpose trust / operating entity | Delaware §3556 purpose trusts and Chapter 38 statutory trusts are distinct forms. Define fiduciaries, enforcer rights, appointments, conflicts and winding-up. \[[108](references.md#ref-108)\] |
| International structure | A Guernsey vehicle is a possible holding/operating option. Confirm duration, local administration, tax, reporting and activity-specific licensing; no universal tax neutrality is assumed. \[[109](references.md#ref-109), [110](references.md#ref-110)\] |
| Nature of KNC rights | Distinguish a pro rata beneficial claim, a contractual variable redemption right and a discretionary utility asset. They cannot be described interchangeably. |
| Payment and asset regulation | A floating quote does not create a general safe harbor. Assess issuance, redemption, marketing, custody, exchange and payment activity under applicable regimes. \[[111](references.md#ref-111), [113](references.md#ref-113)\] |
| Reserve disclosures | Publish asset scope, liabilities, restrictions, valuation, liquidity and independent assurance. Cryptographic inclusion proofs do not establish the full legal/economic position. |

The GENIUS Act is not limited to tokens pegged at exactly $1, and its framework includes approved nonbank issuers and eligible reserve categories beyond Treasuries. The OCC announced a final implementation rule on 21 October 2026 with an effective date of 18 January 2027. Classification of the proposed KNC instrument is unresolved; denying a fixed peg does not decide the other applicable questions. \[[111](references.md#ref-111), [112](references.md#ref-112)\]

A governing instrument should bind reserve use, permitted leverage, related-party transactions, policy amendment, redemption priority, emergency powers, transparency and wind-down distribution. Separate mission governance from signing keys and custody execution. Stakeholder seats are recruitment categories, not appointments already accepted by named institutions.

This section specifies issues and candidate structures for design review. It does not establish a trust, make an asset offering, certify a tax treatment or authorize financial services. The architecture can operate in existing funded assets while those optional instrument questions are resolved.

<a id="page-160"></a>

## Commons implementation and release evidence

<sub>[PDF page 160](wwaa-master-specification-v5.6.1.pdf#page=171) · section key `commons_gates`</sub>

The research profile needs economic, institutional and software evidence before it can make operational promises.

| Work package | Required artifact / observable result |
| --- | --- |
| Rights and scope | Adopted instrument, beneficiary priority, asset registry, permitted uses, custody contracts and jurisdiction-specific review. |
| Reserve and supply records | Reconciled positions, encumbrances, senior liabilities, issued/locked/awarded units, valuation snapshots and signed policy versions. |
| Issuance and rewards | Deterministic epoch calculation; capped qualification; anti-replay/related-party rules; grant decisions; vesting and disputes. |
| Treasury and redemption | Inventory reservations, finite liquidity by horizon/currency, quote expiry, delivery-versus-payment rules and UNKNOWN recovery. |
| Stress and transparency | No-donation and low-demand cases; reserve losses, depegs, delayed corridors, concentrated redemptions, oracle faults and custody outage. |
| Ecosystem bridge | Pinned NANDA/catalog and x402/provider profiles; ownership/endpoint changes, unsupported fields, late responses and withdrawal races. |
| Operations and governance | Cash budget for audits/operations, independent review, incident limits, restore drills, parameter change control and orderly wind-down. |

The minimum deployable Commons pilot is a documented funding agreement, segregated grant/service accounts and a bounded contributor program. A publicly transferable native asset is a separate release decision. It needs demonstrated incremental utility and actual liquidity arrangements; an attractive five-year simulation supplies neither.

Preserve the existing Lean Core: one transactional authority, an outbox, explicit asset identities and replaceable adapters. Additional custody or valuation services may be required by the selected financial profile, but SPINE, routing and a funded consultation do not require custom blockchain infrastructure or KNC.

> **EVIDENCE STANDARD**
>
> Label every number as an observed result, a contractual limit, an illustrative input or a model output. Publish model equations and scenario sensitivity alongside the attractive case, with no implied donor, listing, return or redemption guarantee.

[← Chapter 8 — Multilateral obligation clearing](08-multilateral-obligation-clearing.md) · [Contents](README.md) · [Chapter 10 — Human Continuity Endowment →](10-human-continuity-endowment.md)
