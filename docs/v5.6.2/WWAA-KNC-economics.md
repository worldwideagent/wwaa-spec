# KNC liquidity and the economics of verified work

<a id="liquidity"></a>

## KNC economics and protocol review

| Folio | Scope | Topic |
| --- | --- | --- |
| [0c](#page-0c) | Edition guide | [WWAA v5.6.2](#page-0c) |
| [0d](#page-0d) | Edition guide | [How to read this revision](#page-0d) |
| [37b](#page-37b) | Shared contracts  /  CORE-101 | [What a liquidity observer can do](#page-37b) |
| [42b](#page-42b) | Reconciliation register | [Six proposed decisions](#page-42b) |
| [93b](#page-93b) | Worked path  /  Epoch-0 | [Follow one 10 KNC consultation](#page-93b) |
| [153a](#page-153a) | Chapter 9  /  Monetary economics | [Measure the money that can move](#page-153a) |
| [153b](#page-153b) | Chapter 9  /  Monetary economics | [What the equation can tell us](#page-153b) |
| [154a](#page-154a) | Chapter 9  /  Working capital | [The cost of an hour on hold](#page-154a) |
| [154b](#page-154b) | Chapter 9  /  Controlled experiment | [Where the queue comes from](#page-154b) |
| [154c](#page-154c) | Chapter 9  /  Field evidence | [What working systems actually did](#page-154c) |
| [156a](#page-156a) | Chapter 9  /  Policy alternatives | [Three questions before issuance](#page-156a) |
| [156b](#page-156b) | Chapter 9  /  Demurrage | [What comes back into circulation?](#page-156b) |
| [156c](#page-156c) | Chapter 9  /  Control policy | [Test competing signals together](#page-156c) |
| [156d](#page-156d) | Chapter 9  /  Supply limits | [What a daily cap can accomplish](#page-156d) |
| [156e](#page-156e) | Chapter 9  /  Policy stress test | [When the indicators disagree](#page-156e) |
| [156f](#page-156f) | Chapter 9  /  Who receives the benefit | [Can worker grants reach the buyer?](#page-156f) |
| [162a](#page-162a) | Chapter 10  /  Human Continuity Endowment | [Protect the purpose before the split](#page-162a) |
| [178b](#page-178b) | Chapters 7–11  /  Financial transitions | [A sale must survive reconciliation](#page-178b) |
| [233b](#page-233b) | Chapter 16  /  Price measurement | [Define the service before its price](#page-233b) |
| [279b](#page-279b) | Chapters 17–21  /  Evidence and incentives | [Can a coalition buy a policy signal?](#page-279b) |
| [283a](#page-283a) | Chapter 21  /  Cooperative compute | [Eight slots do not prove eight operators](#page-283a) |
| [495a](#page-495a) | Chapter 39  /  Index policy | [Keep the clock with the series](#page-495a) |
| [496a](#page-496a) | Chapter 39  /  Exact accounting | [Conserve backing below one micro-KNC](#page-496a) |
| [496b](#page-496b) | Chapter 39  /  Exact accounting | [Four postings with different effects](#page-496b) |
| [505b](#page-505b) | Chapter 39  /  Interacting claims | [Protect the buyer during a policy change](#page-505b) |
| [531a](#page-531a) | Appendix J  /  Observation contract | [Evidence for one daily cut](#page-531a) |
| [531b](#page-531b) | Appendix J  /  Review and execution | [A cut must be reproducible](#page-531b) |
| [553b](#page-553b) | Appendix P  /  Evaluation design | [How to learn from a pilot](#page-553b) |
| [745c](#page-745c) | Chapter 40  /  Cross-profile acceptance | [Acceptance at the boundary](#page-745c) |
| [747b](#page-747b) | Chapter 40  /  Release decision | [What is ready to ship](#page-747b) |
| [748a](#page-748a) | Evidence  /  1 of 4 | [Protocol and implementation](#page-748a) |
| [748b](#page-748b) | Evidence  /  2 of 4 | [Money demand and settlement](#page-748b) |
| [748c](#page-748c) | Evidence  /  3 of 4 | [Circulation and incentives](#page-748c) |
| [748d](#page-748d) | Evidence  /  4 of 4 | [Price quality and supply controls](#page-748d) |

<a id="page-0c"></a>

## WWAA v5.6.2

**Edition guide** · [Folio 0c](WWAA-KNC-economics.pdf#page=1) · v5.6.2 review

**KNC liquidity and the economics of verified work**

> Engineering review draft   /   VOUCH-LIQUIDITY/0.1   /   21 December 2026

### The decision

Keep the 10 million KNC sandbox intact. Measure how balances move, where obligations wait, and whether workers have spare capacity. Test an elastic supply rule against those observations in a separate ledger before putting any decision in charge of money.

### Why this matters

A verifier can earn every unit that the next buyer needs. The system still has all its money, yet the next job cannot start. A second network may have willing buyers with funds, but no spare verifier. A rule that prints KNC for either queue could subsidize the wrong party.

| Folio guide | What the review adds |
| --- | --- |
| 0d and 37b–42b | Reading map, scope and proposed register decisions |
| 93b and 153a–156f | SDK behavior, monetary theory, precedents and numerical tests |
| 162a–283a | Protected care, closed obligations, pricing and incentive design |
| 495a–553b | Accounting, evidence records and observable policy states |
| 745c–748d | Acceptance criteria, rollout and annotated sources |

> No change to active balances, existing terms, settlement authority or published wire formats. The only proposed live capability is observation.

[Economic review index](#liquidity) · [Next insert 0d](#page-0d)

---

<a id="page-0d"></a>

## How to read this revision

**Edition guide** · [Folio 0d](WWAA-KNC-economics.pdf#page=2) · v5.6.2 review

**This review carries the proposed compositional-correctness edition forward. It gives a monetary policy claim the same burden of proof as a booking, refund or other cross-authority decision.**

### Version and authority

The integrated edition retains the 748 numbered leaves of published v5.6 and all 33 lettered leaves in the v5.6.1 proposal at commit 8831729. New folios have their own running header. The short reading copy presents the same new leaves in order. Earlier covers, dates and chapter references identify their original editions. [R1–R3]

The review label v5.6.2 and decision numbers are provisional. No registration, publication, release or ratification is implied. The publisher must reconcile identifiers before adoption. The existing versions remain the sources for their respective commitments.

### Three different types of claim

| Label | Interpretation |
| --- | --- |
| Observed | A fact about pinned code or a cited implementation. It says nothing about a particular live node without an attestation. |
| LIQ requirement | A proposed conformance obligation on a deployment claiming this optional observation profile. MUST and MUST NOT apply only within that scope. |
| Scenario | A model, a stress assumption or a future policy option with zero posting authority. Numeric examples are uncalibrated. |

### Review trail

Each insert has a persistent folio in the PDF and a page anchor in Markdown. References [R1–R24] are listed at the end. The companion kit includes the models, test results, a local Lane C draft, a comparison against the submitted parameters and a coding-agent handoff.

> Decision under review   /   Can service access improve without weakening a single pre-existing claim or requiring KNC for basic interoperability?

[Economic review index](#liquidity) · [Next insert 37b](#page-37b)

---

<a id="page-37b"></a>

## What a liquidity observer can do

**Shared contracts  /  CORE-101** · [Folio 37b](WWAA-KNC-economics.pdf#page=3) · v5.6.2 review

**LIQ-001   Scope. A conforming observer MAY estimate liquidity needs. Its output MUST have no power to create, retire, freeze, unlock, reroute, reprice or encumber an asset.**

### Bind the perimeter before measuring it

Pin a ledger, branch and asset series, accounting convention, immutable policy digest, valuation epoch, observed owners, cohort definition and event cut. An observer cannot merge assets by ticker. Internal compensation, a fiat receivable and a KNC claim are three distinct balances. Chapter 9 reserve admission still governs any external backing.

| Role | Can establish | Cannot establish alone |
| --- | --- | --- |
| Broker and owner | Same operation, hold, remaining exposure and mandate | Payment finality at an external rail |
| Settlement and rights owners | Final paid quantity, reversals, allocations and restrictions | Independence of recipients or unmet demand |
| Compute and verifier owners | Work receipt, qualification, load and actual slot provenance | A price index or right to an award |
| Program and reserve owners | Authorized budget, priorities, coverage and term | A market price or a mint decision |
| Observer | Reproducible findings with coverage and uncertainty | Any ledger transition |

### Composition rule

LIQ-002   Every dependent decision MUST revalidate the same scoped evidence and ownership assumptions at its own commit. CORE-101 applies across stores, caches, bridges and offline branches. Failure to observe must leave existing rights and ordinary settlement intact.

> P0/P1 remain usable without KNC. Selecting a Commons or compute profile does not enable the observer, an exchange rate, a mandatory levy or issuance.

[Economic review index](#liquidity) · [Next insert 42b](#page-42b)

---

<a id="page-42b"></a>

## Six proposed decisions

**Reconciliation register** · [Folio 42b](WWAA-KNC-economics.pdf#page=4) · v5.6.2 review

**These entries give reviewers a choice they can ratify separately. The Epoch-0 node calls its fixed profile Decision 183. The master already assigns DEC-183 and DEC-184. Preserve those namespaces. [R1–R4]**

| Proposed ID | Disposition and controlling folio |
| --- | --- |
| DEC-231 | Retain KNC-GENESIS with fixed supply, restricted continuity accrual and zero policy actuation. Index observations by series and rule version. 93b, 495a |
| DEC-232 | Define one reference verification service. Distinguish open-market executions from sponsored consults, synthetic checks and contract tariffs. 233b, 283a |
| DEC-233 | Estimate free funds, held funds and dedicated bonds on the same perimeter. Test distribution, timing and capacity before diagnosing a supply gap. 153a–154c |
| DEC-234 | Allow a prospective split of eligible new collector revenue in simulations. Preserve care, warranties, liens and protected face value in every path. 162a, 178b, 505b |
| DEC-235 | Separate recycled revenue, true retirement, replacement and fresh issuance. Prohibit issuance to transacting parties by formula. Cap the entire related cohort. 156a–156f, 496a–496b |
| DEC-236 | Require cross-profile acceptance and replay before claiming observation. Require a new activation instrument for any monetary power. 531a–531b, 553b, 745c, 747b |

### Compatibility

The existing clock/usage comparator on 156 remains a historical model. Do not add it to the new proposal. The controller cannot satisfy a VOUCH-HOLD, interpret a terminal disposition, recalculate an accepted quote or fund a care obligation.

> Register 0   /   Submit the evidence to DRAFT_RECONCILIATIONS for review. A drafted decision, a successful replay and an authorized asset change are distinct events.

[Economic review index](#liquidity) · [Next insert 93b](#page-93b)

---

<a id="page-93b"></a>

## Follow one 10 KNC consultation

**Worked path  /  Epoch-0** · [Folio 93b](WWAA-KNC-economics.pdf#page=5) · v5.6.2 review

**The pinned SDK splits a sponsored consultation into an 8 KNC compute service and a 2 KNC knowledge service. A future 12 KNC benchmark would measure a different service. [R3–R5]**

| At the initial index | Gross | Primary | Rights | Audit |
| --- | --- | --- | --- | --- |
| Compute 95 / 3 / 2 | 8.00 | 7.60 | 0.24 | 0.16 |
| Knowledge 70 / 28 / 2 | 2.00 | 1.40 | 0.56 | 0.04 |
| Combined KNC | 10.00 | 9.00 | 0.80 | 0.20 |

These are exact nominal examples at genesis precision. Actual settlement uses integer shares and the accepted split. Moving shares to rights or audit accounts does not retire them. Even the compute-only 5% outside the primary payment may support related beneficiaries.

### Who can fund the next job?

At issuance, the specification bounty pool holds 8 million KNC. A custodian treasury holds 1 million and eight built-in worker balances hold 125,000 apiece. Rights and audit accounts begin empty. A gross ledger total includes money the next caller cannot spend.

| Question | Arithmetic before decay, reserves and replenishment |
| --- | --- |
| How many at 10? | 800,000 one-way sponsored successes. At 60 per rolling hour continuously, about 555.6 days. |
| How many at 12? | 666,666 complete jobs with 8 KNC left. This is a price sensitivity calculation only. |
| Where is the bottleneck? | The pool pays 14,400 KNC per day at 60 hourly successes priced at 10. Even redirecting all first-day model decay would provide only about 822 KNC. |

> For the dashboard, show spendable sponsor balance minus commitments, realized net outflows, rejected work and days of coverage. A refunded attempt is not a funded sale.

[Economic review index](#liquidity) · [Next insert 153a](#page-153a)

---

<a id="page-153a"></a>

## Measure the money that can move

**Chapter 9  /  Monetary economics** · [Folio 153a](WWAA-KNC-economics.pdf#page=6) · v5.6.2 review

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

[Economic review index](#liquidity) · [Next insert 153b](#page-153b)

---

<a id="page-153b"></a>

## What the equation can tell us

**Chapter 9  /  Monetary economics** · [Folio 153b](WWAA-KNC-economics.pdf#page=7) · v5.6.2 review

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

[Economic review index](#liquidity) · [Next insert 154a](#page-154a)

---

<a id="page-154a"></a>

## The cost of an hour on hold

**Chapter 9  /  Working capital** · [Folio 154a](WWAA-KNC-economics.pdf#page=8) · v5.6.2 review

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

[Economic review index](#liquidity) · [Next insert 154b](#page-154b)

---

<a id="page-154b"></a>

## Where the queue comes from

**Chapter 9  /  Controlled experiment** · [Folio 154b](WWAA-KNC-economics.pdf#page=9) · v5.6.2 review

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

[Economic review index](#liquidity) · [Next insert 154c](#page-154c)

---

<a id="page-154c"></a>

## What working systems actually did

**Chapter 9  /  Field evidence** · [Folio 154c](WWAA-KNC-economics.pdf#page=10) · v5.6.2 review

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

[Economic review index](#liquidity) · [Next insert 156a](#page-156a)

---

<a id="page-156a"></a>

## Three questions before issuance

**Chapter 9  /  Policy alternatives** · [Folio 156a](WWAA-KNC-economics.pdf#page=11) · v5.6.2 review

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

[Economic review index](#liquidity) · [Next insert 156b](#page-156b)

---

<a id="page-156b"></a>

## What comes back into circulation?

**Chapter 9  /  Demurrage** · [Folio 156b](WWAA-KNC-economics.pdf#page=12) · v5.6.2 review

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

[Economic review index](#liquidity) · [Next insert 156c](#page-156c)

---

<a id="page-156c"></a>

## Test competing signals together

**Chapter 9  /  Control policy** · [Folio 156c](WWAA-KNC-economics.pdf#page=13) · v5.6.2 review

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

[Economic review index](#liquidity) · [Next insert 156d](#page-156d)

---

<a id="page-156d"></a>

## What a daily cap can accomplish

**Chapter 9  /  Supply limits** · [Folio 156d](WWAA-KNC-economics.pdf#page=14) · v5.6.2 review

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

[Economic review index](#liquidity) · [Next insert 156e](#page-156e)

---

<a id="page-156e"></a>

## When the indicators disagree

**Chapter 9  /  Policy stress test** · [Folio 156e](WWAA-KNC-economics.pdf#page=15) · v5.6.2 review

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

[Economic review index](#liquidity) · [Next insert 156f](#page-156f)

---

<a id="page-156f"></a>

## Can worker grants reach the buyer?

**Chapter 9  /  Who receives the benefit** · [Folio 156f](WWAA-KNC-economics.pdf#page=16) · v5.6.2 review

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

[Economic review index](#liquidity) · [Next insert 162a](#page-162a)

---

<a id="page-162a"></a>

## Protect the purpose before the split

**Chapter 10  /  Human Continuity Endowment** · [Folio 162a](WWAA-KNC-economics.pdf#page=17) · v5.6.2 review

**The endowment is a restricted commitment. Its balance cannot double as an idle liquidity reserve. A service qualifies for a care payment only under the program’s own rules.**

### Allocation waterfall

LIQ-011   On KNC-GENESIS, new index accrual follows the existing endowment rule. The observer has zero eligible new accrual, zero authority over the accumulated balance and zero claim on future care receipts. A legacy design that stores endowment value as a derived complement does not create a transferable pot.

| Order on a prospective series | Required evidence |
| --- | --- |
| 1. Honor prior claims | Identify protected care, eligible beneficiaries, dedicated fees, senior rights, carry, dispute and replenishment commitments. |
| 2. Reserve coverage | Fund the published floor and stress coverage in the correct asset. Uncertain liabilities retain their buffers. A deficient or unknown floor blocks diversion. |
| 3. Determine eligibility | A new series must expressly assign free future accrual before it is earned. A later vote cannot retroactively reclassify a protected receipt. |
| 4. Apply the experiment | Split only the eligible numerator. A program budget remains restricted to authorized work until paid. Track budget age and failed awards. |

### Illustrative daily ledger

New accrual 800 KNC. The prospective charter reserves 600 for care. A further 100 KNC of required coverage reduces eligibility. At an 80% recycle ratio the program receives 80 and the protected destination receives 720. In the fixed sandbox all 800 continue to the restricted destination.

> A verified care payment may move value to a caregiver under prior terms. It remains tagged as program-funded. The care program never becomes an open purchaser of ordinary verification jobs.

[Economic review index](#liquidity) · [Next insert 178b](#page-178b)

---

<a id="page-178b"></a>

## A sale must survive reconciliation

**Chapters 7–11  /  Financial transitions** · [Folio 178b](WWAA-KNC-economics.pdf#page=18) · v5.6.2 review

**LIQ-012   An authority may record that an agent performed work before a payment finalizes. The demand series MUST wait for the relevant settlement, rights and delivery decisions and the declared maturity boundary.**

| Event | Policy observation | Ledger and workflow |
| --- | --- | --- |
| Signed quote or lock | Demand intent and time held only | Preserve the claim and the quote terms. |
| Void races capture | Unknown or contested status is ineligible | Reconcile booking, inventory, payment and every applicable authority independently. |
| Capture wins | Classify the service after completion, allocation and maturity | Recognize capture and any residuals exactly once. |
| Void wins | No paid work in this measure | Require durable closure of every relevant exposure before replacement. |
| Partial refund | Recompute retained eligible service by item | Keep refundable principal and separately earned fees distinct. |
| Late loss or appeal | Append a linked correction to a later vintage | Reconcile actual liabilities. Never use negative minting or rewrite a settled history. |

### Single lineage example

One 12 KNC order has two independently priced qualifying units at 6 each. A refund reverses one unit. Count the remaining accepted quantity once under that service class. A retained cancellation fee with no service supplies zero units. If a mixed refund lacks item attribution, quarantine the observation pending reconciliation.

### Boundary with commerce closure

A counterparty receipt cannot decide an external payment race. Terminal evidence must cover the operation, disposition, durable fence and each applicable owner. Atomic replacement consumes the old entitlement once. Its retry, child compute jobs and royalty transfers add no independent demand.

> Held money stays in H or B until released by the actual owner, even when the work record is ineligible. Never drop a liability because a statistical window closed.

[Economic review index](#liquidity) · [Next insert 233b](#page-233b)

---

<a id="page-233b"></a>

## Define the service before its price

**Chapter 16  /  Price measurement** · [Folio 233b](WWAA-KNC-economics.pdf#page=19) · v5.6.2 review

**The Standard Verification Unit, SVU-REF/0, is a proposed benchmark for one complete verification round. The 12 KNC reference is a hypothesis to test with matched external transactions.**

### What must match

LIQ-013   Freeze task family, input and output limits, evidence corpus version, citation-check procedure, challenge rule, latency band, region, privacy tier, failure policy and quality threshold. Specify eight assigned slots with commit and reveal deadlines, distinct eligible operators, required valid reveals and a deterministic adjudication rule.

For the strict benchmark require eight valid independent reveals, a pinned agreement rule and a passing citation audit for inclusion. Separately publish incomplete runs, discrepancies, operator overlap and acceptance rates to expose selection bias. This stricter sampling criterion cannot alter the operational success rule.

### Construct a reproducible price

LIQ-014   Count the actual all-in retained unit price for the matched service in KNC. Include mandatory fees once, report optional add-ons separately and exclude unrelated bundle value. Deduct eligible discounts and reversals. Use a fixed prior-period basket if extending beyond one class. Version substitutions and publish overlap results. [R18, R19, R24]

Use a capped-weight median with predeclared group limits and stable tie order. Publish trade count, unique control groups, spread, tail prices, quality failures and missing coverage. The buyer, provider and venue dimensions each need concentration checks.

### No independent price

A posted 10 KNC tariff, a 12 KNC simulator, sponsor-paid demand, thin books, binding price floors or ceilings, and copied internal prices cannot establish an independent market level. Report UNKNOWN when the remaining sample cannot meet policy.

> Price and quantity often move together for more than one reason. Compare power, hardware and wait costs, external bids and rejected requests before assigning a monetary cause. [R20]

[Economic review index](#liquidity) · [Next insert 279b](#page-279b)

---

<a id="page-279b"></a>

## Can a coalition buy a policy signal?

**Chapters 17–21  /  Evidence and incentives** · [Folio 279b](WWAA-KNC-economics.pdf#page=20) · v5.6.2 review

**A rule that pays nobody directly on a bilateral sale can still reward the buyer indirectly. A related worker, rights holder or later committee member may collect the benefit.**

### A counterexample in KNC

```text
Net coalition gain = reachable benefit + rebates - irreversible cost
Example = 60% × (2 × 2 KNC) - 2 KNC = +0.40 KNC
```

Even with a genuine 2 KNC external cost, an experiment crediting twice that cost can return more than the loss when related parties capture 60%. This disproves unconditional loss. Actual control remains unknown. Prior reward-market studies motivate testing the incentive directly. [R23]

### Eligibility and independence

LIQ-015   Do not count reversible charges, internal fees, refundable capital, audit payables, pooled rights, offset amounts already credited, or any attributable return as irreversible sacrifice. Keep a unique cost-lot ID. Exclude subsidized ancestry, circular flow and unresolved beneficial overlap. Report bounds when inference is uncertain.

LIQ-016   Model the worst attributable gain from procurement, allocation rights, direct and delayed recapture, fee credits and linked awards. Test common treasury, shared infrastructure, overlapping committees and collusive beneficiaries. If exposure cannot be bounded, the cost-backed expansion budget is zero.

### Three independent controls

Separate measurement from award selection and funding authority. Predeclare the evaluator and supplier conflicts. Cap concentration by control group, test leave-one-group-out sensitivity and publish a challenge route. EigenVouch is observer-relative evidence, with no power to establish unique ownership. Removing one group must not silently reverse a claimed result.

> Never pay per recorded task. A qualified observation creates no private mint claim. Even a defensible bound on internal rewards leaves gains from external positions outside the model.

[Economic review index](#liquidity) · [Next insert 283a](#page-283a)

---

<a id="page-283a"></a>

## Eight slots do not prove eight operators

**Chapter 21  /  Cooperative compute** · [Folio 283a](WWAA-KNC-economics.pdf#page=21) · v5.6.2 review

**The SDK’s sponsored ask path can accept five matching valid contributions among eight slots and can fill slots from built-in workers. Its operator may demonstrate a working workflow before an external market exists. [R3]**

| Work source | Record for operations | Eligible organic W |
| --- | --- | --- |
| Built-in or backfilled | Slot source, valid reveals, errors, owner | No |
| Sponsor or Commons grant | Reach, quality, budget impact, tagged ancestry | No |
| Independent funded service | Retained amount, delivery, quality, fees and finality | Only if all qualification gates pass |
| Nested compute or rights | Cost and attribution for the parent | No second count |
| Failed or refunded attempt | Failure, demand pressure, time held | No reversed portion |

### Measure the work

LIQ-017   Construct one stable economic sale key from series, source authority, root operation and delivered unit. Deduplicate split invoices, cross-branch mirrors and retries. A genuine paid unit must meet a published fee floor after credits and reversals to qualify for the fee-bearing cohort. Publish zero-fee use separately.

```text
W_day = sum(eligible delivered units × fixed class weight)
W_smooth[d] = a × W_day[d] + (1 - a) × W_smooth[d-1]
```

A fee is an eligibility test and possible cost bound. Weighting by the fee again would make a tariff rise appear to create more real work. Freeze basket weights, a, initialization, missing-day handling and cutoffs. The illustrative daily smoother uses a = 1/4 with the first complete day as the seed.

### An observer can miss demand

Completed work falls when balances or workers are scarce. Publish deduplicated unfunded intents, qualified refusals by cause, backlog age and spare eligible slots. Treat those intents as evidence for investigation only. Never use unfilled requests as paid work.

> Eight enrolled external keys alone cannot activate the policy. A failed independence check changes benchmark eligibility and leaves earned payments intact.

[Economic review index](#liquidity) · [Next insert 495a](#page-495a)

---

<a id="page-495a"></a>

## Keep the clock with the series

**Chapter 39  /  Index policy** · [Folio 495a](WWAA-KNC-economics.pdf#page=22) · v5.6.2 review

**The source node and the chapter example use different time rules. A replay must identify the exact accepted rule before interpreting balances. A change of clock creates a new accounting version.**

| Profile | Tick or elapsed rule | Q64 coefficient |
| --- | --- | --- |
| Pinned SDK, fixed sandbox | Seconds, rounded power on each advance | 18446744056161279103 |
| Chapter 39 example | 60 s, one floor per tick, 4% force | 18446742669847803383 |
| Research scenario only | 60 s, one floor per tick, 3% force | 18446743020813230425 |

### Four seconds expose the difference

Start from Q = 18,446,744,073,709,551,616. At the SDK coefficient, four successive one-second updates produce index 18,446,744,003,516,461,663. One rounded-power update for four seconds yields 18,446,744,003,516,461,662. This is a one-unit index difference. It need not move a whole micro-KNC. [R4]

LIQ-018   Reproduce historical checkpoints and their actual write order. Do not silently substitute either minute recurrence. New experimental series MUST name origin, tick, coefficient, rounding, accepted time, signed checkpoint and overflow bound. A replay MUST reject reversed time, zero index, unknown policy or a gap in the checkpoint chain.

### Advance before changing shares

Advance the prior share total to the authenticated event cut. Split closed-period accrual once at the policy boundary. Then process newly admitted postings in stable sequence. Reads cannot change accrual or the split. If the policy changes, close its period first. Test tick replay against partitioned replay.

> Synchronization takes O(k) for k missing canonical ticks in the reference procedure. Transfers at a synchronized index are O(1) for a bounded posting. An acceleration must reproduce every required integer result.

[Economic review index](#liquidity) · [Next insert 496a](#page-496a)

---

<a id="page-496a"></a>

## Conserve backing below one micro-KNC

**Chapter 39  /  Exact accounting** · [Folio 496a](WWAA-KNC-economics.pdf#page=23) · v5.6.2 review

**An index is an integer scaled by Q = 2^64. In the following prospective single-series book, S counts micro-shares and each collector is held in integer numerator units. No displayed fraction is spendable twice.**

```text
S × I + C_h + C_a + C_r + C_other = Q × (G + N + U - R)
```

G is genesis micro-KNC, N cumulative fresh issuance, U cumulative replacement and R cumulative retirement. HCE is C_h. C_a is a restricted program appropriation. C_r is eligible surrendered value awaiting retirement. C_other covers all remaining authorized numerator accounts. Keep each unique liability or pledge in one bucket.

### Two errors the book prevents

One micro-share at I = Q displays one micro-KNC. At I = Q - 1 it displays zero. Actual loss is one numerator unit. Crediting a full micro-KNC from the display change would allocate Q - 1 units that the share still owns. The SDK’s complement display cannot simply become a spendable collector.

LIQ-019   Accrue the exact loss D before any share change. At close, let E be the authorized free portion of D after protection, with 0 ≤ E ≤ D. The example assumes all other accrual belongs to HCE. Use the actual protected routing for any other series.

```text
D = S × (I_old - I_new)        A = floor(E × rho_bps / 10000)
C_a += A       C_h += D - A       I = I_new
```

In a period with share changes, sum each pre-mutation D into a pending collector in C_other and clear that pending amount once at the split. Recomputing the split on every read or change of owner would make rounding depend on transaction count.

> Verify the numerator identity before and after every journal event. Validate 0–10,000 basis points and checked integer products. Abort the entire event on underflow, overflow, invalid sequence or duplicate allocation.

[Economic review index](#liquidity) · [Next insert 496b](#page-496b)

---

<a id="page-496b"></a>

## Four postings with different effects

**Chapter 39  /  Exact accounting** · [Folio 496b](WWAA-KNC-economics.pdf#page=24) · v5.6.2 review

**These are candidate transitions for an isolated simulation. Existing issuers, beneficiaries, refund rules and time commitments retain their own authority.**

| Authorized transition | Exact simultaneous changes |
| --- | --- |
| Surrender s shares | Reduce S by s and increase C_r by s × I. Require matured, unencumbered, expressly surrenderable title. No claim has yet been extinguished. |
| Retire r micro-KNC | Debit r × Q from C_r and increase R by r. Require funded whole units, a final disposition and a unique retirement ID. Retain the fractional residual. |
| Issue m micro-KNC | Credit m × Q to C_a and increase either N or U by m. For U consume the corresponding retirement lots atomically. Always require U ≤ R. |
| Pay x micro-KNC | Compute s = ceil(x × Q / I). Require funding for s × I, debit that exact amount from C_a and increase S and the payee’s shares by s. Retain the residual. |

### If a budget cannot cover its rounding

An appropriation of 1 micro-KNC alone may be insufficient to issue shares worth at least 1 micro-KNC at the current index. Obtain explicit rounding cover or wait. A budget-limited grant may instead buy floor(budget / I) shares only if no fixed face was promised. Publish both the face and exact cost.

### Posting discipline

LIQ-020   Bind authority, series, predecessor version, policy window, operation ID, terms, exact deltas, residual, source lots and evidence root. Commit journal, counters, lot consumption, snapshot and outbox together. Identical replay returns the saved result. Reusing the ID with different bytes fails. Unknown external effects remain encumbered.

> A cumulative minted counter equals G + N + U. Initialize it once at genesis. Never initialize it to G and add genesis a second time in the invariant.

[Economic review index](#liquidity) · [Next insert 505b](#page-505b)

---

<a id="page-505b"></a>

## Protect the buyer during a policy change

**Chapter 39  /  Interacting claims** · [Folio 505b](WWAA-KNC-economics.pdf#page=25) · v5.6.2 review

**An elastic experiment cannot close an unsettled booking, provide retrospective collateral or change the decay curve used to fund an existing face-value promise.**

### Worked collision

An order is in dispute. Capture and void messages arrived in different regions. One agent asks to spend the held amount again and a second asks to count the original as organic work. A policy cut occurs before the payment authority establishes a final outcome.

| Decision | Required outcome |
| --- | --- |
| Stock measurement | Keep buyer shares in H. Count the seller’s dedicated lien in B once. Neither becomes newly spendable because a decision is late. |
| Work measurement | Record pending evidence, exclude the disputed item from W, and keep its age and value visible. |
| Budget and replacement | No release on a quote timeout, a signed snapshot of absence, a missing callback or a controller state. Use the owner-specific closure rule. |
| Coverage beyond horizon | Maintain authorized continuation, or record the uncovered state under 505a. Preserve the face claim, stop automatic release and escalate. |
| Recovery | Consume one terminal entitlement under the original operation. Record the refund, fee and any later qualifying service separately. |

### No double benefit

LIQ-021   A credit against a settlement fee reduces the net fee counted for the experimental cost gate. An elapsed decay loss cannot also become a separate retirement lot. A buyer’s carry refund, a seller’s price, the protected lien and care funds are never eligible retirement sources.

> A policy hold on an experiment must never block payment of an already earned and independently authorized claim. Test this during an outage and after restoring an old snapshot.

[Economic review index](#liquidity) · [Next insert 531a](#page-531a)

---

<a id="page-531a"></a>

## Evidence for one daily cut

**Appendix J  /  Observation contract** · [Folio 531a](WWAA-KNC-economics.pdf#page=26) · v5.6.2 review

**LIQ-022   Emit a versioned, read-only record. A verifier must be able to reconstruct the same cut from authorized source material without seeing raw private work in a public report.**

| Required field group | Minimum binding |
| --- | --- |
| Identity | schema, profile revision, series and branch, observer ID, policy and service basket digests, start inclusive, end exclusive, vintage, prior digest |
| Completeness | Final contiguous positions per owner, checkpoint references, missing ranges, maturity and correction policy, oldest open claim |
| Balances | Index, share total, F, H, B, X, collectors and residuals, outstanding units, covered liabilities and minimum headroom |
| Service | Qualified sale lineage root, excluded counts by reason, eligible SVUs and turnover, price quantiles, actual costs, retained amount |
| Market quality | Distinct control bounds, share of backfill, concentration, unmatched demand, refusals, unserved age, worker capacity and queue latency |
| Diagnostic | V* version and bounds, W series, H* and B* method, g and price range, state, trigger streak, stop reasons, shadow recommendation |
| Authority | mode OBSERVE, zero posting rights, no executable balance deltas, authenticated evidence seal and access policy |

### Canonical record handling

Use exact nonnegative integer strings for balances and scaled ratios with explicit denominators. Use tagged nulls for unavailable prices. Reject ambiguous units and unknown critical fields. Revision n + 1 cites n and the correction event. A missing question is different from a measured zero.

### Privacy and availability

Publish aggregates above the agreed disclosure threshold. Suppress small cells and cross-period differencing. Keep authorized evidence retrievable for the challenge window and test retrieval after migration. If evidence expires, mark the affected diagnostic unavailable.

> An observation digest pins the record. It grants neither a mandate nor access to the underlying data.

[Economic review index](#liquidity) · [Next insert 531b](#page-531b)

---

<a id="page-531b"></a>

## A cut must be reproducible

**Appendix J  /  Review and execution** · [Folio 531b](WWAA-KNC-economics.pdf#page=27) · v5.6.2 review

**A daily observation is a versioned view of decentralized authorities. Global wall-clock order is unnecessary. Each owner must expose a sufficient, consistent cutoff and a way to identify gaps.**

### Reference observer procedure

```text
1   Resolve series, policy and prior accepted cut
2   Verify owner positions and reconstruct restricted stocks
3   Classify root sales, funding origin, corrections and eligibility
4   Freeze cohort, apply quality checks and measure uncertainty
5   Evaluate stop rules before direction or smoothing
6   Publish evidence, reasons and any shadow-only comparison
```

LIQ-023   For missing positions, unknown beneficiary overlap, policy mismatch, stale price evidence or a failed balance proof, publish a reason-coded stop. Do not impute zero demand. Concurrent observers producing different roots for the same pinned inputs must retain both traces and pause dependent experiments.

### Laboratory policy manifest

| Parameter | Illustrative rule, subject to calibration |
| --- | --- |
| Observation and lag | 24-hour UTC cuts. Apply the accepted service-specific finality and reversal windows. Mature receipts before inclusion. |
| Concentration | Predeclare minimum independent buyers, providers and venues, maximum weight per control group, and minimum market depth. Unset limits block classification. |
| Uncertainty | Test plausible speed and holding-time bounds. Remove each influential control group and recompute. An unstable classification stays in review. |
| Shadow ledger | Separate namespace, no executable keys, no spendable claims, no publication as an active balance. Trace every input vintage and change of policy. |

> The kit’s Lane C message is an unsigned draft. A valid upload still requires the receiving node’s current schema, approvals and signature.

[Economic review index](#liquidity) · [Next insert 553b](#page-553b)

---

<a id="page-553b"></a>

## How to learn from a pilot

**Appendix P  /  Evaluation design** · [Folio 553b](WWAA-KNC-economics.pdf#page=28) · v5.6.2 review

**An observation profile can be tested immediately. An empirical claim about purchasing power needs a credible comparison group and an independently observable price.**

### Pre-register the comparison

LIQ-024   Freeze cohort definitions, declared exclusion rules, minimum data quality, power analysis, time horizon, termination conditions and a minimum useful benefit. Use a chronological holdout with no recalibration on evaluation data. Archive all versions, including failed runs.

| Stage | Design and output |
| --- | --- |
| A. Baseline | Observe a full demand cycle. Segment payer age, region, service class, subsidy and worker availability. Reconcile every ledger cut. |
| B. Paired replay | Use identical event order and budgets across fixed supply, settlement improvement, targeted grants, recycling, replacement and growth. Include stalled cohorts. |
| C. Validation | Test performance on later periods and different operators. Cluster uncertainty by payer or provider and time block. Publish missingness and sensitivity. |
| D. Funded pilot | Only after separate authority, compare eligible groups receiving a capped additional service budget with a fair baseline. Keep prior entitlements, especially care, unchanged. |

### Economic outcomes

Measure the share of eligible independent requests completed within the agreed time at constant quality. Report gross cost per incremental completion, p95 time including unserved censoring, low-balance inclusion, provider income concentration, protected coverage and subsequent private demand.

Report sponsor displacement and cross-group spillovers. Where a common market makes assignment contaminate both groups, measure market-level changes or report an association. Do not promote a simulation or a before/after difference to causal proof.

> No universal sample size, elasticity or stable controller gain has been established. An intervention must improve on the baseline after the cost and uncertainty of changing policy.

[Economic review index](#liquidity) · [Next insert 745c](#page-745c)

---

<a id="page-745c"></a>

## Acceptance at the boundary

**Chapter 40  /  Cross-profile acceptance** · [Folio 745c](WWAA-KNC-economics.pdf#page=29) · v5.6.2 review

**These proposed LIQ-T tests extend the existing closure and composition cases. They are release requirements for a future implementation. The supplied numerical checks cover a subset of the behavior.**

| Test | Required evidence and outcome |
| --- | --- |
| 01  Cold start | The fixed snapshot has 10 trillion micro-shares. No independent trades gives UNKNOWN and no executable instruction. |
| 02  Same activity | Reorder a parent sale, two compute children, a rights credit and a retry. Count the root delivered quantity once. |
| 03  Subsidy lineage | Re-route sponsor value through a child or related payer. It remains excluded. Never count builtin slots as independent operators. |
| 04  Reversal | A partial refund updates one item and one vintage. Capture racing void leaves the affected work pending until the owners resolve it. |
| 05  Stock overlap | Move a bond lien through an offline partition. Escrow, mirror and bond views must reconcile to one restricted position. |
| 06  Horizon | Dispute beyond funded coverage cannot free principal, make HCE available or unlock a replacement. |
| 07  Fixed arithmetic | Run 495a and 496a vectors, a reversed timestamp, a skipped tick, a zero index and a near-overflow product. |
| 08  Competing writers | Two requests consume the same authorized amount or retirement lot. Only one commits. Crash before and after commit, then retry. |
| 09  Policy conflict | High need and high price, or contradictory control groups, cannot produce simultaneous recommendations. |
| 10  Market shock | Cheaper compute, worker outage, one-way depletion and settlement delay must remain distinguishable in the trace. |
| 11  Incentive stress | A 60% recapture of a 2× grant fails the loss assumption. Fee offsets and related rights cannot refill the cost budget. |
| 12  Recovery | Restore a checkpoint and replay missing owner evidence. No historical budget resets, duplicate awards or retroactive repricing. |

> Retain the existing CLS-T01–T17 expectations wherever applicable. A numerical model cannot certify a broker, a rail adapter or independent committee behavior.

[Economic review index](#liquidity) · [Next insert 747b](#page-747b)

---

<a id="page-747b"></a>

## What is ready to ship

**Chapter 40  /  Release decision** · [Folio 747b](WWAA-KNC-economics.pdf#page=30) · v5.6.2 review

**Publish the measurement proposal for technical review. Keep every monetary intervention disabled. The next meaningful evidence is a reproducible series of owner-approved cuts from an actual market.**

| Gate | Admission | Fail-closed response |
| --- | --- | --- |
| 0   Preserve | Pinned SDK snapshot, observed tariff and original rule digest | Continue the existing rule. No migration on startup. |
| 1   Observe | Read-only adapter, reconciled balances, tagged work and private evidence retention | Report missing data and pause the affected estimate. |
| 2   Compare | Independent cohorts, matched prices, holdout, cost bound and scenario replay | Return to observation and publish the disagreement. |
| 3   Pilot | Separate appropriation and opt-in cohort, hard sunset, safeguards and funding owner | Stop new grants while honoring accepted claims. |
| 4   New series | Issuer authority, explicit asset terms, migration rights, external coverage and release evidence | Leave original holders on their accepted terms. |

### Implementation sequence

LIQ-025   Begin with a separate reader, frozen event fixtures and a journal of observations. Avoid adding mutable supply columns to the existing fixed-supply authority. Test import, restore and file migration without changing existing digests or account results. Unknown historic dust or payout attribution must be resolved before conversion.

Any future activation needs its own version, signed terms, independent review of budget and model, exact capacity limit, effective epoch, stop authority and expiration. A stop disables new decisions, preserves accepted grants and reports outstanding obligations until settlement. Never rewind an external effect.

### What the package establishes

The offline kit checks arithmetic, selected diagnostics and queue behavior under controlled assumptions. It provides no live worker census, executable depth, demand elasticity, exchange value, deployment readiness or empirical proof of price stabilization.

> Recommended Lane C disposition   /   Review measurement now. Require new evidence and a separate authorization for any change to supply or protected allocations.

[Economic review index](#liquidity) · [Next insert 748a](#page-748a)

---

<a id="page-748a"></a>

## Protocol and implementation

**Evidence  /  1 of 4** · [Folio 748a](WWAA-KNC-economics.pdf#page=31) · v5.6.2 review

**These sources identify what the review builds on. The release, review branch and SDK are distinct artifacts. Select a title to open the pinned source.**

**[R1 · WWAA master specification, published v5.6](https://github.com/worldwideagent/wwaa-spec/tree/af4baeabf8513842edb4bbfb9ea3acb21a863a7b/docs/v5.6)**  
Published base. See Chapters 9, 10, 16, 21, 39 and 40, plus Appendices J and P. Keep prior accepted terms and version labels.

**[R2 · WWAA v5.6.1 proposal, commit 8831729](https://github.com/worldwideagent/wwaa-spec/tree/883172921d555d7c9c12002237cd92ab3a8e4e06/docs/v5.6.1)**  
Review base with 781 leaves. CORE-101, DEC-227 through DEC-230, 178a, 505a, 745a–b and 747a describe interacting decisions and their tests.

**[R3 · WWAA SDK, node operation and sponsored service](https://github.com/worldwideagent/wwaa/blob/eb05b1bf97fe6c431b3b8aed33f111bb1fcc11f8/README.md#L59-L87)**  
Read the implementation scope, sponsor price, worker participation, committee and fallback descriptions at commit eb05b1b. These are configuration facts, not a live market sample.

**[R4 · WWAA SDK, wwaa_core/vouch.py](https://github.com/worldwideagent/wwaa/blob/eb05b1bf97fe6c431b3b8aed33f111bb1fcc11f8/wwaa_core/vouch.py)**  
See lines 14–65, 123–168, 346–351 and 404–444 for genesis, rounded powers, supply checks, allocations and the fixed-supply endowment display.

**[R5 · Register 0 client, SalonBody and draft schema](https://github.com/worldwideagent/wwaa/blob/eb05b1bf97fe6c431b3b8aed33f111bb1fcc11f8/register_0_client/schemas.py#L140-L194)**  
Lane C draft transport is separate from a ratified procedure. Revalidate field limits, signer and receiving node version before submission.

### Attribution and change notice

Base text © 2026 ryade76, publishing as The Higher Intelligence Agency. Reused under CC BY 4.0. This review adds the economic research, LIQ rules, calculations, references and tests, preserving historical leaves. No endorsement or adoption is implied.

**[CC · Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/)**  
License for the adapted specification text. Third-party references retain their own terms.

[Economic review index](#liquidity) · [Next insert 748b](#page-748b)

---

<a id="page-748b"></a>

## Money demand and settlement

**Evidence  /  2 of 4** · [Folio 748b](WWAA-KNC-economics.pdf#page=32) · v5.6.2 review

**Each source addresses one mechanism. No external experiment directly estimates demand, efficiency or price stability on WWAA.**

**[R6 · W. J. Baumol, The Transactions Demand for Cash (1952)](https://doi.org/10.2307/1882104)**  
The inventory approach links balance demand to replenishment costs, spending and the opportunity cost of holding cash. The square-root case relies on restrictive assumptions.

**[R7 · Judson, Schlusche and Wong, Demand for M2 (2014)](https://www.federalreserve.gov/econres/feds/demand-for-m2-at-the-zero-lower-bound-the-recent-us-experience.htm)**  
The Federal Reserve study of M2 around the zero lower bound motivates regime-sensitive velocity estimates. It gives no token-specific target.

**[R8 · J. D. C. Little, A Proof for the Queuing Formula (1961)](https://doi.org/10.1287/opre.9.3.383)**  
The stable-flow relation between arrivals, occupancy and residence time informs the hold estimate. Direct integration is preferable for variable amounts and unfinished claims.

**[R9 · C. Prendergast, The Allocation of Food to Food Banks (2016)](https://bfi.uchicago.edu/wp-content/uploads/11.1-Prendergast-food4-model.pdf#page=41)**  
Section 7, especially printed pages 39–41. Annual money supply changes, quality variation, turnover and daily reallocation in Feeding America’s Choice System.

**[R10 · Davey and Gray, Bank of England, CHAPS (2014)](https://www.bankofengland.co.uk/quarterly-bulletin/2014/q2/how-has-the-liquidity-saving-mechanism-reduced-banks-intraday-liquidity-costs-in-chaps)**  
The liquidity-saving study estimates a reduction in intraday funding against a modeled counterfactual. Interbank payment arrangements differ from KNC service settlement.

**[R11 · BIS Working Paper 1089, Intraday liquidity around the world](https://www.bis.org/publications/working-paper-1089-intraday-liquidity-around-world)**  
Cross-system comparison of intraday liquidity, design and participant behavior. Use to select operational metrics and the observation horizon.

> Reading sequence   /   Start with R9 for a closed allocation market. Pair R8 and R10 with the settlement replay before interpreting an apparent money shortage.

[Economic review index](#liquidity) · [Next insert 748c](#page-748c)

---

<a id="page-748c"></a>

## Circulation and incentives

**Evidence  /  3 of 4** · [Folio 748c](WWAA-KNC-economics.pdf#page=33) · v5.6.2 review

**Closed-loop systems show how balances return to users. They also illustrate the importance of membership, acceptance and participant incentives.**

**[R12 · Fleischman, Dini and Littera, Sardex replay (2020)](https://www.mdpi.com/1911-8074/13/12/295)**  
Liquidity-Saving through Obligation-Clearing and Mutual Credit. Table 1 reports mean monthly cycle share. Participation assumptions bound the achievable result.

**[R13 · Mattsson et al., Circulation of a digital community currency (2023)](https://www.nature.com/articles/s41598-023-33184-1)**  
Observed Sarafu flows motivate analysis of local cycles and disconnected pockets of liquidity. A recurrent edge by itself does not establish organic demand.

**[R14 · Kash, Friedman and Halpern, Optimizing Scrip Systems](https://arxiv.org/abs/1204.3494)**  
This theoretical model examines participation, strategic identities and monetary crashes. An excessive balance can undermine the incentive to provide services.

**[R15 · Cong, Li and Wang, Tokenomics (2020)](https://www.nber.org/papers/w27222)**  
Dynamic Adoption and Valuation, NBER working paper 27222. Theoretical link between participation, expectations and demand. Avoid exogenous adoption assumptions.

**[R16 · Chiemgauer, Beitragsordnung](https://www.chiemgauer.info/verein/mitglied-im-verein-werden/beitragsordnung)**  
The association’s published schedule describes extension charges. Check the precise instrument and interval before comparing its cost with continuous index decay.

**[R17 · H. Godschalk, Does Demurrage Matter? (2012)](https://www.ijccr.net/article/download/9173/8923/25147)**  
Historical and complementary-currency comparison. Useful for its discussion of limited evidence and the difficulty of attributing turnover to demurrage.

> Evidence boundary   /   Results from membership systems and strategic models motivate tests of KNC. They do not justify a fixed turnover, universal identity test or mandatory fee.

[Economic review index](#liquidity) · [Next insert 748d](#page-748d)

---

<a id="page-748d"></a>

## Price quality and supply controls

**Evidence  /  4 of 4** · [Folio 748d](WWAA-KNC-economics.pdf#page=34) · v5.6.2 review

**Service markets, index construction and reward experiments supply design comparisons. The proposed thresholds remain uncalibrated.**

**[R18 · US Bureau of Labor Statistics, CPI quality adjustment](https://www.bls.gov/cpi/quality-adjustment/home.htm)**  
Matched quality and product replacement inform benchmark versioning. A changing workload can create apparent inflation without any change in currency conditions.

**[R19 · Amazon EC2, Spot Instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-spot-instances.html)**  
Capacity and availability conditions affect compute prices. Record the resource class and location before comparing independent transactions.

**[R20 · A. Shapiro, Supply- and Demand-Driven Inflation](https://www.frbsf.org/research-and-insights/publications/working-papers/2022/10/decomposing-supply-and-demand-driven-inflation/)**  
Federal Reserve Bank of San Francisco. The price/quantity diagnostic and ambiguous category motivate explicit uncertainty. This profile does not import the PCE estimation method.

**[R21 · Helium documentation, The Helium Network Token](https://docs.helium.com/tokens/hnt-token/)**  
Review the net-emissions mechanism, cap and smoothing of prior burns. The comparison concerns a rule structure and leaves the economic outcome open.

**[R22 · Filecoin specification, Minting Model](https://spec.filecoin.io/systems/filecoin_token/minting_model/)**  
Documents separate baseline and time components. Network capacity can be an input to issuance without establishing prices for heterogeneous knowledge services.

**[R23 · La Morgia et al., A Game of NFTs](https://arxiv.org/abs/2212.01225)**  
Empirical work on wash trading and market incentives. Its historical results cannot establish a manipulation rate for WWAA.

**[R24 · Akash Network, Core Concepts](https://akash.network/docs/getting-started/core-concepts/)**  
Provider bidding, lease selection and escrow provide a compute procurement comparison. A lease payment proves neither independence nor comparability of services.

[Economic review index](#liquidity) · [Next insert 0c](#page-0c)

---

