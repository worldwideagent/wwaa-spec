# Chapter 15 — Economic models and examples

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Chapter 14 — Portable execution evidence](14-portable-execution-evidence.md) · [Contents](README.md) · [Chapter 16 — Pricing and abuse controls →](16-pricing-and-abuse-controls.md)

<a id="page-220"></a>

## Economic precedents / mechanisms to borrow

<sub>[PDF page 220](wwaa-master-specification-v5.6.1.pdf#page=232) · section key `model_precedents`</sub>

Borrow explicit mechanisms while retaining their assumptions; the following five-year scenario is an earlier comparative model.

| Precedent | Evidence and useful pattern | What the example does not establish |
| --- | --- | --- |
| PayPal | The 2002 S-1 describes funded payment invitations and qualified incentives; it reported 15.4 million accounts at 31 March 2002. \[[122](references.md#ref-122)\] | A WWAAA claim can begin with funded value, but historical account totals do not establish a creator conversion rate or a subsidy budget. |
| Let's Encrypt | Its 2025 annual letter reports serving 762 million websites and some days with over 10 million certificates issued. Automation can make infrastructure adoption easy. \[[123](references.md#ref-123)\] | Certificates, renewals, domains and people are different populations. The reported 95% HTTPS figure is a regional figure, not a global WWAA adoption coefficient. |
| Brave / BAT | The July 2026 BAT roadmap describes proposed reward and revenue-linked ecosystem developments. A useful application can introduce optional economic participation. \[[124](references.md#ref-124)\] | A roadmap is not a shipped feature list. Browser usage does not predict publisher claims, contributor revenue or token price. |
| Akash | The project's 2025 review reports 3.14 million deployments, 126,025 new leases and $3.15 million in compute spend. Distinguish workload activity from revenue. \[[125](references.md#ref-125)\] | Deployments, active leases, providers and spend are not interchangeable. Proposed payment migrations do not demonstrate every design is already operating. |
| x402 measurement | Original transaction analysis distinguishes headline settlement activity from screened commercial usage and uncertain agent attribution. \[[126](references.md#ref-126)\] | A valid payment is not proof of independent demand. Seventeen million payments averaging $0.01 total $170,000, before screening. |
| Publisher economics | Cloudflare's crawl-to-referral research illustrates the gap between content acquisition and referred visitors. \[[127](references.md#ref-127)\] | A crawl/referral ratio does not measure paid demand or prove that a particular tariff will preserve revenue. |

For WWAAA, measure eligible funded claims, successful claim conversion, retained active publishers, useful paid consultations, contributor net income and fully allocated service cost. Do not substitute account counts, certificate issuance, token transfers or unclaimed suspense balances. \[[84](references.md#ref-84)\]

<a id="page-221"></a>

## Model transition / remove timer-created earnings

<sub>[PDF page 221](wwaa-master-specification-v5.6.1.pdf#page=233) · section key `model_utilization_transition`</sub>

**Proposed v5.6.1 application** · [233a / Bound evidence, budgets and price](16-pricing-and-abuse-controls.md#page-233a)

Keep the prior five-year model reproducible while making its policy status explicit under the revised constitution.

The earlier scenario mixes a 30% clock component with a 70% usage component. Its arithmetic remains useful as a historical comparison. This edition does not adopt that expression as a rule for new utilization royalties or automatically earned awards. Supply authorization, an unallocated program budget and an earned beneficiary claim are separate states.

**POLICY COMPARISON / CLAIM UNITS ARE NOT AUTOMATIC CASH**

```
# Illustrative one-epoch unit budget; exact rational arithmetic.
cap = 1000
legacy_candidate(u) = cap * (3/10 + 7/10 * u)
new_usage_ceiling(u) = floor(cap * u)   # 0 <= u <= 1
earned_awards <= new_usage_ceiling(u)
# Each award still needs eligible events, accepted entitlement,
# an authorized funded/issuance budget and deterministic rounding.
# No automatic fixed or proportional tail earns a royalty.
```

| Qualified usage / target | Prior candidate units | New usage ceiling |
| --- | --- | --- |
| 0 / no eligible use | 300 | 0 |
| 2/5 / 40% | 580 | 400 |
| 1 / full target | 1,000 | 1,000 |

At 40% usage, at least 600 units of the 1,000-unit cap cannot be earned; the remaining 400 are only a ceiling requiring admitted events. Unallocated budgets are not worker or creator liabilities. If units enter an unallocated treasury, apply the instrument's supply and external-claim definitions. Any new equal reserve claim changes N; no allocation formula creates R.

A purchased availability or conservation service can earn without a retail consultation, but only under its own measured service contract and finite budget. Time defines its observation interval, not a reward for identity, a heartbeat or unused ownership alone. Previously earned/vested awards remain governed by their accepted terms.

Recompute the five-year capital, supply, payout and redemption model before adopting a replacement policy. The old plots are not silently relabeled as outputs of this new ceiling. See SYS and Appendix V.

<a id="page-222"></a>

## Five-year scenario / explicit inputs

<sub>[PDF page 222](wwaa-master-specification-v5.6.1.pdf#page=234) · section key `model_inputs`</sub>

Historical scenario inputs remain reproducible. Current utilization, carrying and stewardship policies require a separately recomputed adoption model.

Start with $5 million of eligible reserve capital and 100 million equal unit claims: $0.05 per unit. The source assumes three initial pilot nodes. Subsequent donations, commerce, market prices and node counts are scenario inputs. No donor commitment, adoption forecast or market-clearing price is inferred. \[[84](references.md#ref-84)\]

| Input | 2027 | 2028 | 2029 | 2030 | 2031 |
| --- | --- | --- | --- | --- | --- |
| Active nodes | 3,500 | 28,000 | 160,000 | 650,000 | 2,200,000 |
| Eligible knowledge G ($M) | 12 | 65 | 280 | 950 | 2,600 |
| Donations D ($M) | 15 | 45 | 110 | 200 | 300 |
| Issuance cap (M units) | 50 | 50 | 50 | 50 | 25 |
| Usage target ($M) | 15 | 65 | 280 | 950 | 2,600 |
| Market price ($/unit) | .20 | .50 | 1.15 | 2.20 | 4.00 |
| Redemptions X (M units) | 10 | 12 | 15 | 12 | 10 |

### Parameters that make the table reproducible

G is eligible settled volume under the illustrated knowledge/Commons tariff. Exclude compute receipts and linked child-job volume. Issuance is 30% clock-driven plus 70% usage-driven; this scenario uses G as qualified usage. Cash allocation is 70% publisher, 28% creator, 1% reserve and 1% buyback. Yield is 4% of opening reserve; redemption retains a 1.5% exit fee.

The redemption vector is inferred from the source's combined burn/exit column; it has no separate entry. The first usage target is inferable from the 43 million issuance. Later targets are explicitly set equal to the stated annual commerce to reproduce full issuance; other targets at or below those volumes also reproduce the baseline and change downside results.

> **MODEL BOUNDARY**
>
> All requested redemptions are assumed eligible and executable. The baseline excludes operations/audit cash costs, taxes, market impact, losses, defaults and grant restrictions. It does not simulate demurrage, detailed vesting, matching allocation, market-price formation or the eventual tail regime. This is a comparison baseline, not the adopted new payout policy; see model_utilization_transition. New labor, carrying and ecological mechanisms require recomputation.

<a id="page-223"></a>

## Annual order / preserve every dollar and unit

<sub>[PDF page 223](wwaa-master-specification-v5.6.1.pdf#page=235) · section key `model_equations`</sub>

A unit grant changes claims; an earned fee changes capital; a payout changes both assets and the claim being retired.

**ANNUAL ILLUSTRATION / REAL-TIME LEDGER USES INTEGER UNITS AND RESERVED CLAIMS**

```
# G: eligible knowledge/Commons volume; excludes compute receipts
# Inputs: G, D, target, cap, P_market, X; initial R=5M, N=100M
u = max(0, min(1, G / target))        # target > 0
M = cap * (0.30 + 0.70*u)
publisher = 0.70*G; creator = 0.28*G
reserve_fee = 0.01*G; buyback_cash = 0.01*G
B = buyback_cash / P_market         # assumed executable price

N_pre = N + M - B
R_pre = R + D + reserve_fee + 0.04*R
NAV_pre = R_pre / N_pre
payout = 0.985 * X * NAV_pre
N_next = N_pre - X
R_next = R_pre - payout
NAV_next = R_next / N_next
# B and X are retired; the buyback budget never enters R.
# Extend R_pre with explicit losses and expenses for stress cases.
```

| 2027 reconstruction | Value |
| --- | --- |
| Gross issuance | 50M x (0.30 + 0.70 x 12/15) = 43.00M units |
| Fee-funded burn | ($12M x 1%) / $0.20 = 0.60M units |
| Pre-redemption position | N = 142.40M units; R = $20.32M; reference = $0.142697 |
| Redemption | 10.00M units; cash payout = $1.405562M |
| Closing position | N = 132.40M units; R = $18.914438M; reference = $0.142858 |

The 2% commercial pool is fully allocated here: 1% reserve plus 1% buyback. It cannot also pay operations or auditors. The 20% token allocation for audit/RFK programs is a unit grant, not additional cash. Actual tariffs must fund all committed expenses or identify a separate grant/operating budget.

The model was recalculated with high-precision decimal arithmetic and conservation identities. Values below are rounded only for display. The source's final $675.40M reserve becomes $675.394600M from the explicit inputs; this is approximately a $5,400 display-level difference, not a new funding source.

CLEAR is a discharge method, not another sale or new reserve cash. Qualify each original knowledge purchase once; recognize reserve/buyback income only under the accepted fee terms and actual funding. A closed-loop principal cancellation cannot mint cash backing.

<a id="page-224"></a>

## Scenario example / commerce and capital flows

<sub>[PDF page 224](wwaa-master-specification-v5.6.1.pdf#page=236) · section key `model_cashflows`</sub>

Keep gross service revenue, beneficiary allocations and reserve financing visible as different flows.

| Year | Gross G<br>($M) | Publisher<br>70% ($M) | Creators<br>28% ($M) | New capital D<br>($M) |
| --- | --- | --- | --- | --- |
| 2027 | 12.00 | 8.40 | 3.36 | 15.00 |
| 2028 | 65.00 | 45.50 | 18.20 | 45.00 |
| 2029 | 280.00 | 196.00 | 78.40 | 110.00 |
| 2030 | 950.00 | 665.00 | 266.00 | 200.00 |
| 2031 | 2,600.00 | 1,820.00 | 728.00 | 300.00 |
| Total | 3,907.00 | 2,734.90 | 1,093.96 | 670.00 |

| Year | Reserve fee<br>1% G ($M) | Buyback budget<br>1% G ($M) | Assumed yield<br>($M) | Redemption cash<br>($M) |
| --- | --- | --- | --- | --- |
| 2027 | 0.12 | 0.12 | 0.20 | 1.41 |
| 2028 | 0.65 | 0.65 | 0.76 | 4.26 |
| 2029 | 2.80 | 2.80 | 2.44 | 12.02 |
| 2030 | 9.50 | 9.50 | 6.57 | 18.18 |
| 2031 | 26.00 | 26.00 | 14.49 | 27.27 |

Across five years, $39.07 million is assigned to reserve inflows from commerce and another $39.07 million to external buybacks. The assumed $670 million of donations is more than seventeen times the commercial reserve allocation. Investment yield and redemption timing further affect the closing reserve.

The $1.094 billion creator figure is a conditional allocation from $3.907 billion in assumed paid services. It is not a prediction of creator income, proof of eligible historical rights, or a promise that every payable has been claimed and withdrawn. A platform's gross volume cannot be added to its reserve when most of that value belongs to its publishers and contributors.

Each row assumes the accepted tariff has earned the allocations and sufficient eligible assets back the liabilities. Refunds, chargebacks, claim disputes and payout timing must be represented in a deployed ledger. The seed $5M is additional to the five annual donations shown.

<a id="page-225"></a>

## Scenario example / supply and reserve reference

<sub>[PDF page 225](wwaa-master-specification-v5.6.1.pdf#page=237) · section key `model_stocks`</sub>

Outstanding unit claims include committed locked awards. They are not the same quantity as freely circulating or immediately redeemable units.

| Year | Mint M<br>(M units) | Buyback B<br>(M units) | Redeem X<br>(M units) | Closing N<br>(M units) |
| --- | --- | --- | --- | --- |
| 2027 | 43.00 | 0.60 | 10.00 | 132.40 |
| 2028 | 50.00 | 1.30 | 12.00 | 169.10 |
| 2029 | 50.00 | 2.43 | 15.00 | 201.67 |
| 2030 | 50.00 | 4.32 | 12.00 | 235.35 |
| 2031 | 25.00 | 6.50 | 10.00 | 243.85 |

| Year | Closing reserve<br>($M) | Reference R/N<br>($/unit) | Assumed market<br>($/unit) |
| --- | --- | --- | --- |
| 2027 | 18.91 | 0.142858 | 0.20 |
| 2028 | 61.06 | 0.361074 | 0.50 |
| 2029 | 164.28 | 0.814605 | 1.15 |
| 2030 | 362.17 | 1.538889 | 2.20 |
| 2031 | 675.39 | 2.769747 | 4.00 |

The initial $0.05 reference becomes $2.769747 under this scenario, a 55.4-fold ratio. That result is driven by the stipulated capital inflows, issuance, market-price-dependent burns and redemptions. The $4.00 market quote is an input and the model does not derive a premium, actual traded depth or a realizable sale price.

Gross new issuance totals 218 million units: 76.3 million creator units, 98.1 million operator units and 43.6 million audit/RFK units under the 35/45/20 split. The source does not specify the allocation or vesting of the initial 100 million units. Any live model must show that distribution and each holder class's redemption eligibility.

> **READ THE TWO VALUATIONS SEPARATELY**
>
> R/N measures the defined net backing of a unit claim at a valuation time. Market price measures what a counterparty is willing and able to pay. A redemption quote uses the adopted window terms and fees. None of these quantities can be silently substituted for another.

<a id="page-226"></a>

## Sensitivity / what funds the outcome?

<sub>[PDF page 226](wwaa-master-specification-v5.6.1.pdf#page=238) · section key `model_sensitivity`</sub>

Changing donations or demand materially changes the same arithmetic. These cases isolate assumptions rather than model market equilibrium.

<a id="figure-14"></a>

**[View figure in the PDF](wwaa-master-specification-v5.6.1.pdf#page=238)** · Figure 14. Same initial $5M / 100M-unit position. Each line is conditional on the stated scenario; the right panel expands the two lower paths.

| Scenario | 2031 reserve<br>($M) | 2031 R/N<br>($/unit) |
| --- | --- | --- |
| Assumed donations and commerce | 675.39 | 2.769747 |
| No later donations; same commerce | 41.82 | 0.171492 |
| No later donations; 20% of commerce | 11.04 | 0.081415 |
| No later donations; same commerce; $1M/year costs | 37.22 | 0.152627 |
| No commerce/donations/yield; clock issuance continues | 3.01 | 0.027700 |

The low-demand case keeps the explicit usage targets, so issuance falls with usage while the 30% clock component remains. All cases retain the original unit-redemption schedule and market-price path to isolate inputs. They assume eligibility and liquidity, not an equilibrium response by buyers, donors, holders or exchanges.

The zero-activity case falls below the initial $0.05 reference despite retained exit fees. This is a direct counterexample to a universal upward-only backing rule. Other scenarios can be worse if expenses, losses, restrictions or liabilities reduce available assets.

<a id="page-227"></a>

## Worked example / a creator claims funded value

<sub>[PDF page 227](wwaa-master-specification-v5.6.1.pdf#page=239) · section key `model_creator`</sub>

A cash allocation and a separately awarded KNC match create different rights, timing and valuation exposure.

Assume 250,000 completed, paid consultations at $0.04 each: $10,000 gross. If this one source is entitled to the entire 28% creator allocation, its funded cash claim is $2,800. Multiple eligible sources would share that pool. A mention or citation without a qualifying funded event does not create the $2,800. \[[84](references.md#ref-84)\]

Assume a separate award of 12,000 KNC units. That grant quantity is a scenario input; the source does not derive it from the epoch budget and the creator's qualifying events. A production match needs a defined allocation rule, event timing, caps and evidence. Historical domain, DOI or ORCID evidence must support the beneficiary decision and payout mandate.

| Value of $2,800 cash + 12,000-unit award | 2029 example | 2031 example |
| --- | --- | --- |
| Gross cash + reference mark | $12,575.27 | $36,036.96 |
| Cash + full redemption after 1.5% fee | $12,428.64 | $35,538.41 |
| Cash + assumed market mark | $16,600.00 | $50,800.00 |
| Cash + redemption of only 25% initially unlocked | $5,207.16 | $10,984.60 |

Each column is an independent claim/valuation example at that year's reference. It does not imply a 2029 award remains 75% locked until 2031. The initial-unlock row uses 3,000 eligible units; the remaining 9,000 remain committed claims but are unavailable until their vesting conditions are met. Cash and units are assumed unspent in all valuation rows.

### An allocation rule changes the grant materially

As a separate illustrative rule, distribute each year's creator issuance pro rata to that year's attributed gross commerce. A $10,000 contribution entirely in 2027 would receive about 12,542 units; entirely in 2028, about 2,692; entirely in 2029, 625. The same cumulative attributed value therefore does not uniquely imply a 12,000-unit grant.

Marks are not realized returns. Redemption examples assume accepted eligibility, available reserve liquidity, the specified fee and no other cost. No automatic claim time, universal five-year expiry, tax treatment or identity-only royalty entitlement is assumed.

<a id="page-228"></a>

## Worked example / operator economics

<sub>[PDF page 228](wwaa-master-specification-v5.6.1.pdf#page=240) · section key `model_operator`</sub>

Evaluate useful service margins and reward concentration before treating average node revenue as an adoption engine.

| Illustrative equal-share quantity | 2027 | 2031 |
| --- | --- | --- |
| All counted nodes | 3,500 | 2,200,000 |
| Publisher cash pool | $8.40M | $1,820.00M |
| Publisher cash per counted node | $2,400.00 | $827.27 |
| Operator KNC pool | 19.35M units | 11.25M units |
| KNC units per counted node | 5,528.57 | 5.1136 |
| Cash + reference-marked new units | $3,189.80 | $841.44 |
| Cash + market-marked new units | $3,505.71 | $847.73 |

This average assumes every counted node shares publisher revenue and operator rewards equally. A pure router does not receive the publisher's 70% by default. Real contribution, traffic and expenses will be uneven, and some nodes may receive public-good grants rather than commercial revenue.

The example $240 annual hosting cost is a cost assumption, not a complete operating budget. Inference, retrieval, storage, bandwidth, support, capital, payment costs and governance work must be included before describing the result as profit. A node holding half its 2027 award would have a $7,656 reference mark in 2031, or about $7,542 after the illustrative exit fee if eligible and liquid.

In 2031, publisher cash is 97.59% of publisher cash plus the operator emission marked at the assumed $4 market price. Using the reserve reference instead gives 98.32%. Both are aggregate valuation ratios. Neither proves that services are profitable or that every operator can convert grants at those prices.

> **GROWTH AND UNIT ECONOMICS**
>
> From 2027 to 2031, commerce rises about 217-fold while node count rises about 629-fold. Cash revenue per equal-share node consequently falls. The implied annual growth rates are approximately 284% for commerce and 401% for nodes across four intervals; these are ambitious inputs, not validated conservative forecasts.

<a id="page-229"></a>

## Stress example / a 60% redemption batch

<sub>[PDF page 229](wwaa-master-specification-v5.6.1.pdf#page=241) · section key `model_run`</sub>

Balance-sheet solvency, accepted quote obligations and cash available today must be tested separately.

Take the closing 2029 baseline: R = $164.277581 million and N = 201.665217 million units. Apply an additional simultaneous redemption request for 60% of those units, after that year's ordinary modeled exits. For one batch priced at the initial reference, with a 1.5% retained fee and no costs or loss:

**FRICTIONLESS SINGLE-BATCH IDENTITY / NOT AN EXECUTION GUARANTEE**

```
requested_units = 0.60 * N              = 120.999130M
cash_required   = 0.985 * 0.60 * R      = $97.088050M
remaining_R     = (1 - 0.985*0.60) * R = $67.189531M
remaining_N     = 0.40 * N              = 80.666087M
new_reference   = old_reference * 1.0225 = $0.832934
# A retained fee raises the remaining ratio by 2.25% in this case.
```

| Stress assumption | Immediate result | Economic implication |
| --- | --- | --- |
| 100% realizable, no loss | $97.088M requested and paid. | The identity holds if all units are eligible and transactions execute as assumed. |
| Only 55% realizable now | $90.353M capacity; $6.735M unmet. | A positive net reserve does not fund the whole cash request today. |
| Only 20% realizable now | $32.856M capacity; $64.233M unmet. | Under the illustrative partial-fill rule, unfilled units remain outstanding and are not burned. |
| 15% asset loss before quotes | Reprice to $0.692415; payout $82.525M; closing reference $0.707994. | The post-redemption reference is 13.09% below the original pre-loss value despite the fee. |

The loss case reprices before accepting the new batch; it does not erase older accepted fixed-cash obligations. A production policy must specify batching, price time, queue treatment, partial fills, costs and loss allocation. Realizing assets can produce further losses, and liquidity can vary by currency and payout corridor.

These examples do not establish immunity to runs or comparison with a specific failed monetary system. They show the conditions required for the proposed redemption algebra and where a treasury operation must defer, limit or reject an unaccepted request.

<a id="page-230"></a>

## What the examples teach us to test

<sub>[PDF page 230](wwaa-master-specification-v5.6.1.pdf#page=242) · section key `model_experiments`</sub>

The next evidence should link contributor incentives to independent useful demand, sustainable delivery and enforceable liquidity.

| Experiment | Observable result |
| --- | --- |
| Paid usefulness | Compare accepted answer quality, willingness to pay, repeat use and correction cost with a useful local-only baseline. |
| Creator onboarding | Measure eligible funded invitations, claim completion, dispute rate, payout completion and retained publishing activity. |
| Operator distribution | Publish revenue/cost percentiles by publisher, router and grant-supported node; expose concentration and inactive capacity. |
| Reward abuse | Simulate related buyers/publishers/creators recycling cash; compare grant value with independently funded contribution and delivery cost. |
| Treasury execution | Measure executable spreads, depth, payout delays, asset liquidity horizons and recovery after uncertain capture or payout. |
| Policy sensitivity | Sweep donation restrictions, usage targets, issuance, reserve loss, costs, vesting/unlock and exit demand jointly. |

### Two counterintuitive model results

Keeping the full donation path while reducing commerce to 20% raises the modeled 2031 reference to $4.4794, because usage-linked issuance falls while donated capital remains high. The assumed $4 market price then sits below the model's net redemption quote. That flags an unresolved market/eligibility interaction, not a reason to suppress commerce or a proved arbitrage strategy.

In the low-demand, no-donation case, changing every assumed market price to one quarter produces a $0.08658 final reference; doubling those prices produces $0.08062. With a fixed dollar buyback budget, a higher buyback price retires fewer units. A higher exogenous market mark therefore need not improve reserve backing per unit.

> **REWARD COLLUSION EXAMPLE**
>
> A buyer, publisher and creator controlled by one coalition can recapture 98% of a nominal consultation payment under 70/28/2. If a hypothetical $1,000 circular purchase earns 30 units redeemable at $1 less 1.5%, its $29.55 grant exceeds the $20 protocol leakage before other costs. Authentic receipts and vesting do not establish independent demand.

The collusion example illustrates a condition to test; it does not claim that the proposed matching schedule necessarily awards 30 units. Keep finite budgets, related-party exclusions, contribution caps and independent review, while reporting their residual measurement limits.

[← Chapter 14 — Portable execution evidence](14-portable-execution-evidence.md) · [Contents](README.md) · [Chapter 16 — Pricing and abuse controls →](16-pricing-and-abuse-controls.md)
