---

# Chapter 9 — Commons research profile

[← Chapter 8 — Multilateral obligation clearing](08-multilateral-obligation-clearing.md#page-144) · [Contents](README.md#contents) · [Chapter 10 — Human Continuity Endowment →](10-human-continuity-endowment.md#page-161)

<a id="page-153"></a>

## Reserve accounting before monetary policy

<sub>[PDF page 153](../wwaa-master-specification-v5.6.3.pdf#page=189) · section key `commons_balance`</sub>

A reserve can support only the claims to which its actual assets are available. Custody balances and economic surplus are different quantities.

<a id="figure-13"></a>

**[View figure in the PDF](../wwaa-master-specification-v5.6.3.pdf#page=189)** · Figure 13. Separate contractual liabilities, restricted funding and residual reserve capital. Transfers require both a permitted purpose and balanced entries.

| Economic compartment | Treatment |
| --- | --- |
| Service payables / security | Preserve worker/creator/RFK face liabilities and warranty, circularity, custody or remediation restrictions. Do not reuse their backing. Underlying private shares continue indexing; fixed protected claims require separately funded carry. |
| Restricted grants / HCE | Use accepted program purposes; preserve unspent restrictions, care commitments and earned liabilities. HCE assets are disjoint from KNC reserve R. |
| Operating / endowment capital | Recognize actual settled contributions and net income, costs and losses. A pledge or unsold illiquid equity allocation is not cash. |
| KNC backing and unit claims | Identify actual residual backing and all entitled claims. Indexed share value and fixed contractual obligations are distinct; count each liability once under its accepted instrument. |

Define R as the net reference-currency value of assets actually available to the specified KNC claim, after senior liabilities and restrictions. Define N as unlocked external units, locked/vesting external units and irrevocably awarded unminted units entitled to the same backing, with no overlap. Issuer-held unallocated units and possible future emissions need separate disclosure. Do not count one redemption as both a unit claim and a senior cash liability.

Coverage R/N retains instrument definitions, valuation and priority. Index transfers conserve exact value but create no independent R. Public-purpose capital, private redeemable claims and fixed senior promises remain distinct; see Chapter 39 for exemptions and conversions.

<a id="page-153a"></a>

## Measure the money that can move

**Chapter 9  /  Monetary economics** · [Folio 153a](../wwaa-master-specification-v5.6.3.pdf#page=190) · v5.6.2 review

**A fixed stock does not mechanically imply falling service prices. A one-way transfer into a restricted pool reduces indexed balances. Whether prices fall depends on behavior, price flexibility, service mix and capacity.**

### A reconciled balance sheet

LIQ-003   Partition balances once by beneficial availability. Value them at the same cut, before any display rounding. Report stocks in KNC and flows in KNC per observation day. Match the same currency, cohort and interval on both sides.

| Symbol | Disjoint category |
| --- | --- |
| F | Immediately spendable operating balances of covered participants. Separate payer and provider cohorts. Identify idle, unreachable and restricted balances outside F. |
| H | Active operating holds including buyer carry, disputed residuals and committed offline allocations. Exclude the same shares from F. |
| B | Dedicated bonds, warranty cover and stake. Classify an encumbered slice of a border bond here once. Memo-tag the covered risk. |
| X | All other indexed balances, including unused treasuries and ring-fenced sponsor accounts outside the observed market. |
| C | Unindexed public allocations and residual numerators translated to KNC for presentation. Record restricted subdivisions. |

```text
Operating stock M = F + H + B
Whole ledger at cut = F + H + B + X + C
```

An offline certificate is a restriction of parent value. A cross-branch representation needs a pinned backing record. Eliminate matched internal legs before aggregating. Unknown ownership goes into a disclosed unknown subcategory of X and blocks a reliable estimate if material.

> An increase in equally entitled claims can dilute backing. With unchanged eligible reserves R, a 10% rise in equal-ranking claims N cuts R/N by 9.09%. KNC alone establishes no redemption promise.

[Economic review index](README.md#liquidity) · [Next insert 153b](#page-153b)

---

<a id="page-153b"></a>

## What the equation can tell us

**Chapter 9  /  Monetary economics** · [Folio 153b](../wwaa-master-specification-v5.6.3.pdf#page=191) · v5.6.2 review

**Counting transactions answers a different question from sizing a safe balance. The quantity equation is an accounting identity once the perimeter and the definition of turnover have been fixed.**

### One consistent target

```text
W = smoothed SVUs per day     P* = reference KNC per SVU
V* = free-balance turns per day in a prior reference period
F* = P* × W / V*             M* = F* + H* + B*
g = M* / (F + H + B)         free gap = F* - F
```

LIQ-004   Estimate V\* from prior qualified turnover divided by average free balances in that same cohort. Freeze the calibration version out of sample. A velocity measured on F + H already includes lock time. Adding H again would double count it. Using current spending to infer both V\* and W makes the test circular.

### Worked test

Assume 1,000 equivalent sales a day at 12, a reference four turns a day, 1,000 KNC of expected holds and 500 of bonds. Required free float is 3,000 and total operating stock is 4,500. With observed F of 2,500, H of 1,000 and B of 500, g is 1.125. The 500 gap warrants investigation, with no authorization to issue.

### Limits from economic theory

Baumol’s inventory model gives average balances of sqrt(bT / 2i) under uniform payments, fixed replenishment cost b, total period spending T and positive carrying cost i. One firm spending 100 times as much could need ten times the balance. A hundred identical independent firms could need 100 times as much. These are contrasting assumptions. US M2 data also show shifts in money demand. [R6, R7]

> LIQ-005   Missing, zero or incompatible denominators return UNKNOWN. Report confidence ranges for V*, H* and B*. A change in forecast alone cannot authorize a transfer.

[Economic review index](README.md#liquidity) · [Next insert 154a](#page-154a)

---

<a id="page-154"></a>

## What raises or lowers backing per unit?

<sub>[PDF page 154](../wwaa-master-specification-v5.6.3.pdf#page=192) · section key `commons_math`</sub>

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

<a id="page-154a"></a>

## The cost of an hour on hold

**Chapter 9  /  Working capital** · [Folio 154a](../wwaa-master-specification-v5.6.3.pdf#page=193) · v5.6.2 review

**At 500,000 jobs per hour and 12 KNC per job, the network attempts to fund 6 million KNC per hour. A one-hour lock ties up 6 million on average before dedicated collateral or free balances.**

| Mean funded time | 10 min | 60 min | 120 min |
| --- | --- | --- | --- |
| Mean held KNC | 1 million | 6 million | 12 million |

### Estimate exposure from actual receipts

Little’s law links the average number in a stable system to arrivals and time spent. With varying face amounts, average exposure is arrival rate multiplied by the average of amount times duration. An average amount multiplied by average duration can be wrong when large jobs take longer. [R8]

```text
H_mean = sum over jobs of KNC × overlap hours / observed hours
Peak need for payer i = max over t of cumulative net debits_i(t)
```

Use the area under the outstanding-balance curve when a claim changes during a dispute. Include carry, partial release, late settlements and open obligations at both edges. For the peak replay count the lock as a debit and count only usable releases or receipts as credits. Never debit the same principal again at capture.

### Which changes are worth testing?

At 120 minutes even the entire 10 million stock cannot prefund 12 million of concurrent holds. At ten minutes the gross average falls to 1 million. Shorten actual finality, divide accepted work into independently final tranches or recruit additional working capital. A shorter quote TTL cannot end an unresolved payment.

> 50 to 500,000 jobs per hour is a 10,000-fold scale range. Keep the separate 100-fold growth stress case explicit. Neither implies the same multiple of money.

[Economic review index](README.md#liquidity) · [Next insert 154b](#page-154b)

---

<a id="page-154b"></a>

## Where the queue comes from

**Chapter 9  /  Controlled experiment** · [Folio 154b](../wwaa-master-specification-v5.6.3.pdf#page=194) · v5.6.2 review

**A 60-minute replay offers ten jobs per minute at 12 KNC. Only a funded job with capacity can enter. All admitted jobs later settle. Changing the bottleneck changes which remedy works.**

| Flow and capacity | KNC | Lock | Admitted of 600 | Waiting at close |
| --- | --- | --- | --- | --- |
| Balanced, 10/min | 120 | 1 min | 600 | 0 |
| Balanced, 10/min | 1,200 | 10 min | 600 | 0 |
| Balanced, 10/min | 1,200 | 20 min | 300 | 300 |
| Balanced, 10/min | 2,400 | 20 min | 600 | 0 |
| Balanced, 6/min | 1,200 | 10 min | 360 | 240 |
| Balanced, 6/min | 2,400 | 10 min | 360 | 240 |
| One-way, 10/min | 1,200 | 10 min | 100 | 500 |
| One-way, 10/min | 1,200 | 1 min | 100 | 500 |
| One-way, 10/min | 7,200 | 10 min | 600 | 0 |

### Three diagnoses

Doubling cash restores throughput in the 20-minute balanced case. Under a six-job capacity ceiling, 2,400 KNC buys no additional admissions. In the one-way case providers keep the proceeds. Faster finality alone leaves the buyer empty.

### Method and limits

The reciprocal case assumes perfectly timed two-way demand, split equally at the start. It measures a favorable reuse bound. The one-way case holds worker receipts outside the payer’s budget. The cases exclude fees, decay, defaults, correlation shocks and netting. Waiting jobs stay visible. For the 10-minute balanced case 510 settle by minute 60 and 600 after drain.

> Reproduce with settlement_lab.py. Two additional 10 KNC scenarios test a dedicated sponsor. Funding 300 admits 30 of 60 and funding 600 admits all 60. No reciprocal test work qualifies as organic volume.

[Economic review index](README.md#liquidity) · [Next insert 154c](#page-154c)

---

<a id="page-154c"></a>

## What working systems actually did

**Chapter 9  /  Field evidence** · [Folio 154c](../wwaa-master-specification-v5.6.3.pdf#page=195) · v5.6.2 review

**The strongest precedents change the distribution or timing of purchasing power. Each has a boundary that matters when transferring the design to an open network.**

### Feeding America’s Choice System   [R9]

Food banks bid for donated food with internal shares. Spent shares return nightly under a needs-based formula. The administrator also adjusted supply annually in proportion to pounds donated. The study explains why changes in food quality and turnover still moved prices. For WWAA, fund access through explicit allocation and keep a separate quality-adjusted service measure. A closed group of food banks offers much stronger admission controls than pseudonymous operators.

### CHAPS and nine payment systems   [R10, R11]

The Bank of England estimated that its liquidity-saving mechanism reduced participating banks’ intraday funding requirement by about 20%, or £4 billion. A BIS cross-country study finds substantial differences across payment systems and participants. WWAA can replay eligible offsetting instructions and compare intraday peaks. A booked stay or disputed capture cannot be netted away to improve the statistic.

### Sardex and Sarafu   [R12, R13]

A retrospective Sardex study identified cycles averaging 23.1% of monthly transaction value in its full-participation analysis. This was a modeled clearing opportunity. Research on Sarafu documents local circulation structures. Test how receipts return to the particular payers that need them, especially across disconnected regions.

### First intervention

LIQ-006   Before recommending a larger stock, compare the same intent trace under current settlement, faster authorized finality, admitted offsetting, targeted sponsor funding and additional capacity. Record newly served users, wait times, uncompensated risk and the remaining distribution gap.

> No percentage above is a parameter for KNC. Counterfactual savings depend on permissions, topology, settlement priority, participation and finality.

[Economic review index](README.md#liquidity) · [Next insert 156a](#page-156a)

---

<a id="page-155"></a>

## Redemption, conversion and external liquidity

<sub>[PDF page 155](../wwaa-master-specification-v5.6.3.pdf#page=196) · section key `commons_redemption`</sub>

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

<sub>[PDF page 156](../wwaa-master-specification-v5.6.3.pdf#page=197) · section key `commons_supply`</sub>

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

<a id="page-156a"></a>

## Three questions before issuance

**Chapter 9  /  Policy alternatives** · [Folio 156a](../wwaa-master-specification-v5.6.3.pdf#page=198) · v5.6.2 review

**Is purchasing power in the wrong hands, unavailable at the wrong time, or insufficient across the whole eligible market? A policy experiment must answer all three independently.**

| Alternative | Test first | What can go wrong |
| --- | --- | --- |
| Fixed nominal stock | Measure user access, accepted service volume, queue age and circulation | A restricted sink and one-way trades can strand purchasing power. |
| Reallocate funds | Replenish a sponsor from a separately appropriated budget | A sponsor subsidy masks willingness to pay. Revenue may already be pledged. |
| Recycle eligible accrual | Compare delayed, immediate and absent authorized disbursement | A budget sitting in a pool cannot serve buyers. Full diversion can displace care. |
| Replace retirements | Use only finalized, previously unused retirement lots | A treasury transfer misclassified as a burn creates unbacked issuance. |
| Fresh issuance | Measure the remaining shortage after all prior alternatives | Dilution, subsidy capture, self-reinforcing volumes and delayed overshoot. |

### How theory changes the objective

In scrip models, excessive balances can reduce willingness to provide service. Token-adoption models also let demand move with expected network use. Neither result identifies an optimal KNC stock. Examine workers’ willingness to accept compensation, costs and exit rates alongside payer success. [R14, R15]

### What to optimize

LIQ-007   Rank scenarios by additional independently requested, successfully completed services at constant quality and comparable all-in cost. Report median and tail wait, low-balance payer access, provider margins, concentration and any coverage shortfall separately. Any impairment of protected claims disqualifies a scenario.

> The reference price is a diagnostic. One verification job becoming cheaper because better software halves its cost is a benefit a rigid price target could erase.

[Economic review index](README.md#liquidity) · [Next insert 156b](#page-156b)

---

<a id="page-156b"></a>

## What comes back into circulation?

**Chapter 9  /  Demurrage** · [Folio 156b](../wwaa-master-specification-v5.6.3.pdf#page=199) · v5.6.2 review

**Demurrage changes who can spend an existing unit. Retirement extinguishes a claim. Recycling assigns eligible value to a program. Only an actual payment or usable transfer changes the recipient’s balance.**

### One year, same initial 10 million

The model uses a continuous annual force of 3% implemented as minute ticks. It tracks indexed value, protected accrual and pending program value. It assumes all new flows are hypothetically eligible. In actual Epoch-0 no such flow is available to this profile.

| Share recycled | Payment lag | Indexed KNC | Protected | Pending |
| --- | --- | --- | --- | --- |
| 0% | Any | 9,704,455 | 295,545 | 0 |
| 80% | Same day | 9,940,182 | 59,818 | 0 |
| 80% | 30 days | 9,920,720 | 59,706 | 19,574 |
| 100% | Same day | 10,000,000 | 0 | 0 |
| 100% | 30 days | 9,975,404 | 0 | 24,596 |
| 100% | 365 days | 9,704,455 | 0 | 295,545 |

Figures rounded to whole KNC. The 365-day delay pays the first accrual on day 366. Immediate full recycling is an upper bound on the indexed stock in this example. It says nothing about how much reaches funded callers. The no-return case removes 2.95545% from indexed balances in year one.

### Demurrage in practice

Chiemgauer’s published rules use a periodic extension charge. Historical comparisons have limited ability to identify a causal change in velocity. Acceptance, fees, alternatives and membership also change. Continuous compounding at an annual force of 3% differs from a contractual loss of exactly 3% over a year. [R16, R17]

> LIQ-008   Report appropriation, obligation, disbursement, recipient availability and subsequent use as separate measures. A replenished treasury is not evidence of demand.

[Economic review index](README.md#liquidity) · [Next insert 156c](#page-156c)

---

<a id="page-156c"></a>

## Test competing signals together

**Chapter 9  /  Control policy** · [Folio 156c](../wwaa-master-specification-v5.6.3.pdf#page=200) · v5.6.2 review

**The submitted three bands make useful stress cases. A single price move cannot identify a change in money demand. A hardware shortage can raise the same observed price as excess purchasing power.**

| Submitted regime | Hypothesis to compare in a shadow book |
| --- | --- |
| Tight | Operating need above 105% of observed stock or price below 90% of reference. Recycle 90–100% of eligible accrual and test a daily increase up to 5 basis points. |
| Middle | Stock ratio 95–105%. Test 80–100% recycling with zero net issuance. A retirement offsets only a specifically authorized replacement. |
| Loose | Need below 95% or price above 110%. Test zero recycling. Retirement of half a 2% fee would require a new, unpledged charge and explicit authority. |

### Corrected decision order

LIQ-009   First reject stale, invalid, censored or thin data as UNKNOWN. Route binding worker constraints to CAPACITY_REVIEW. Require g above 1.05, price below 0.90 × P\*, and corroborated payer rationing with available service for TIGHT_REVIEW. Require g below 0.95, price above 1.10 × P\*, and independently evidenced idle spendable float for LOOSE_REVIEW.

IN_BAND requires both inclusive bands and no contradictory evidence. Otherwise emit MIXED. Apply the strict tests to the full uncertainty range. A blocked experiment logs its reason. Price 14 at P\* = 12 and g = 1.10 would trigger both original branches. This profile records MIXED unless a more specific stop applies. [R18–R20]

### Persistence and limits

Illustrative laboratory settings require three consecutive valid non-overlapping daily cuts in the same direction and seven days of cooldown after a simulated action. Gaps reset the streak. A failed control, protected deficit or a parameter revision stops the experiment immediately.

> A diagnostic state has no signing authority. The numeric bands, dwell times, caps and release path all require evidence before adoption.

[Economic review index](README.md#liquidity) · [Next insert 156d](#page-156d)

---

<a id="page-156d"></a>

## What a daily cap can accomplish

**Chapter 9  /  Supply limits** · [Folio 156d](../wwaa-master-specification-v5.6.3.pdf#page=201) · v5.6.2 review

**A five-basis-point daily increase sounds small. It can be too large in a quiet year and too slow in a congestion event.**

| Daily cap at opening | Annualized at cap | Time to 100× |
| --- | --- | --- |
| 5,000 KNC | 20.016% | 25.24 years |

Assumes daily compounding on outstanding supply, no retirements and 365 days. At 6 million KNC per hour, the opening daily allowance covers three seconds of one-way gross flow.

### Separate two policy experiments

LIQ-010   A replacement is limited by finalized, unspent, eligible retirement credits. The same retired unit MUST NOT support another replacement or a fresh-growth allowance. Replacing at most one unit per unit retired cannot increase outstanding supply above its starting point absent other issuance.

Fresh issuance is a distinct authority. Model the lesser of a positive forecast shortfall after funded interventions, a daily gross limit, remaining rolling and lifetime budgets, a verified cost limit and the amount allowed by coverage tests. Deduct all already committed tranches before calculating a new one. Any missing or negative headroom means zero.

```text
m_test = max(0, min(gap, daily, rolling, lifetime, cost, cover))
```

Use one prior finalized supply snapshot per series for the daily cap. Count replacement and fresh authorizations together against the gross cap. No unused allowance rolls over by default. No repeated grant when the same value moves through an affiliate, bridge, shard or delayed settlement.

### Two implementation precedents

Helium documents capped re-emission linked to prior burns. Filecoin’s specification distinguishes time-based rewards from a network baseline. These provide examples of accounting and pacing. Their parameters do not establish equilibrium for an open verification economy. [R21, R22]

> A releasable policy must publish the funding source, maximum dilution, residual beneficiary, term, independent veto, unwind procedure and the cheapest tested alternative.

[Economic review index](README.md#liquidity) · [Next insert 156e](#page-156e)

---

<a id="page-156e"></a>

## When the indicators disagree

**Chapter 9  /  Policy stress test** · [Folio 156e](../wwaa-master-specification-v5.6.3.pdf#page=202) · v5.6.2 review

**Two independent triggers can fire in opposite directions. Consider an expanding order book during a power shortage. Demand for balances rises and the remaining providers also raise prices.**

### Test every combination near the thresholds

The grid steps g and P/P\* independently from 80% to 120% in one-percentage-point increments. Apply the original outside-band OR rules separately. Give an in-band reading only when neither intervention fires. This convention favors the original proposal by avoiding an additional conflict with its stock-only middle band.

| Original response | Grid points | Interpretation |
| --- | --- | --- |
| Expand only | 575 | One trigger or two aligned triggers |
| Contract only | 575 | One trigger or two aligned triggers |
| Both | 300 | High stock need with high price, or low need with low price |
| Neither | 231 | Both indicators inside their bands including endpoints |
| Total | 1,681 | 41 values on each axis |

### The review rule makes uncertainty visible

Of the 1,681 pairs, 300 have incompatible directions. This counts logical combinations, not observed frequencies or a 17.8% real-world failure probability. The diagnostic evaluates five evidence contexts per pair. Missing evidence produces UNKNOWN. Binding capacity produces CAPACITY_REVIEW. In the other three contexts conflicting pairs produce MIXED.

### Timing also changes the outcome

The laboratory sequence starts a fresh three-day streak after seven complete cooldown days. Thirteen consecutive valid readings flag reviews on days 3 and 13. Two valid days, a missing day and three valid days produce the first flag on day 6. Alternating directions never qualify. There is no accumulated entitlement to an action.

> Run policy_lab.py for the complete grid, time traces and allocation cases. The grid checks decision logic. It cannot demonstrate stability under strategic behavior or feedback delays.

[Economic review index](README.md#liquidity) · [Next insert 156f](#page-156f)

---

<a id="page-156f"></a>

## Can worker grants reach the buyer?

**Chapter 9  /  Who receives the benefit** · [Folio 156f](../wwaa-master-specification-v5.6.3.pdf#page=203) · v5.6.2 review

**The proposed channel pays for public verification work. That can recruit supply, but the immediate beneficiary is a worker. A principal who cannot fund the next lease may receive nothing.**

### A 30-day incidence test

Assume an already funded Commons program spends 5,000 KNC at each day’s end. Of the 150,000 total, recipients transfer fraction f back to the constrained payer cohort after a fixed delay. This is a tracing assumption, with no forced return, new credit, decay, compounding or additional fee.

| Return fraction | Delay | Payers received | In transit | Recipients retain |
| --- | --- | --- | --- | --- |
| 0% | 0 days | 0 | 0 | 150,000 |
| 20% | 0 days | 30,000 | 0 | 120,000 |
| 20% | 7 days | 23,000 | 7,000 | 120,000 |
| 20% | 30 days | 0 | 30,000 | 120,000 |
| 100% | 0 days | 150,000 | 0 | 0 |

Under a seven-day lag and 20% return, only 23,000 reaches the intended payer cohort in the first month. That could pay for 1,916 whole 12 KNC rounds with 8 left, assuming no other restrictions. An observable program payment by itself cannot establish the return fraction.

### Match the intervention to the failure

If a qualified payer lacks access, test a capped sponsor voucher funded by an admitted budget. If providers need capital, compare equipment leases, minimum commitments and public procurement. If a payment queue is slow, compare safe liquidity-saving rules. Measure each objective on its own terms.

### Prevent feedback from manufactured demand

Track privately funded follow-on use separately and with a lag. A participant may later earn on independent work. Exclude the funded operation and all linked returns from its renewal evidence. Follow the obligation lineage rather than permanently marking fungible units or workers.

> A grant to workers should be judged first by additional eligible capacity. A buyer program should be judged by additional access. Both carry opportunity costs.

[Economic review index](README.md#liquidity) · [Next insert 162a](10-human-continuity-endowment.md#page-162a)

---

<a id="page-157"></a>

## Creator matching and operator service rewards

<sub>[PDF page 157](../wwaa-master-specification-v5.6.3.pdf#page=204) · section key `commons_rewards`</sub>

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

<sub>[PDF page 158](../wwaa-master-specification-v5.6.3.pdf#page=205) · section key `commons_commerce`</sub>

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

<sub>[PDF page 159](../wwaa-master-specification-v5.6.3.pdf#page=206) · section key `commons_legal`</sub>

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

<sub>[PDF page 160](../wwaa-master-specification-v5.6.3.pdf#page=207) · section key `commons_gates`</sub>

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

[← Chapter 8 — Multilateral obligation clearing](08-multilateral-obligation-clearing.md#page-144) · [Contents](README.md#contents) · [Chapter 10 — Human Continuity Endowment →](10-human-continuity-endowment.md#page-161)

