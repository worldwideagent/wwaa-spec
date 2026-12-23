---

# Chapter 39 — Conserved decay and protected commitments

[← Chapter 38 — Cryptanalytic resilience and v5.4 migration](38-cryptanalytic-resilience-and-v5-4-migration.md#page-476) · [Contents](README.md#contents) · [Appendices A–G — Concrete contracts →](appendices-a-g-concrete-contracts.md#page-514)

<a id="page-493"></a>

## Protected commerce / one conserved funding path

<sub>[PDF page 493](../wwaa-master-specification-v5.6.3.pdf#page=563) · section key `v55_protected_path`</sub>

**Proposed v5.6.1 application** · [505a / Preserve the claim through delay](#page-505a)

Preserve the claim in face units; carry its backing through the same private-share index.

<a id="figure-37"></a>

**[View figure in the PDF](../wwaa-master-specification-v5.6.3.pdf#page=563)** · Figure 37. Buyer, seller and public programme authorities reserve distinct resources. Index loss reaches Commons once; settlement and fault decisions only allocate the remaining private value.

**Text in the figure**

- Buyer / permitted carry sponsor
- B shares: protected price + carry Accepted all-in mandate ceiling
- Seller / exclusive cover owner
- S shares: bounded restitution lien No overlapping Border/SLA pledge
- VOUCH / one adopted private-share index
- Exact private value = shares x I(e) / Q Fixed beneficiary claims retain separately funded backing and horizons
- Remaining private value
- Accepted delivery / cancel / fault rule Price, refund, surplus and lien release Preserved funding lots and claims
- Commons accrual / exact once
- Index loss conserved to public value Eligible receipt may offset one fee No private redemption of accrued loss
- Public-purpose capital keeps its own authority before any private payout; a fee credit is not a cash return.

| Object | Meaning that must survive every transition |
| --- | --- |
| P / protected face entitlement | The specified beneficiary amount, separate from any gross basket allocation or permitted Commons fee. Fixed units are not the number of shares. |
| B / backing share pool | Exclusive shares supporting P and carry through the terminal index bound. The scalar example is buyer-owned; mixed funding preserves each lot’s claim beneficiary and restricted return destination. |
| S / seller carry lien | Separately acknowledged shares for the accepted restitution exposure, with priority and no overlapping cover. |
| Public capital / fee credit | Exempt capital has public-purpose restrictions. A credit is an unspent receipt allocation against one fee; neither object is a private free balance. |

Adopted profile: VOUCH-COMMONS-DECAY/1.0 with VOUCH-HOLD/1.1. Reference epochs are 60 seconds; rate, origin, asset identity and complete funding assumptions remain pinned in the accepted policy.

<a id="page-494"></a>

## Conservation / remove the private state exemption

<sub>[PDF page 494](../wwaa-master-specification-v5.6.3.pdf#page=564) · section key `v55_index_scope`</sub>

A hold changes who may spend the backing; it does not suspend the adopted asset index.

VOUCH-COMMONS-DECAY/1.0 is an optional asset profile under WWAA-ECONOMICS/1.1. A fixed seller price, refund or warranty ceiling remains a protected liability. Its private backing shares still decay; explicit carry funding preserves the accepted face amount.

**CONDITIONAL NO-SHELTER LEMMA / ORIGINAL DERIVATION**

```
For one asset/domain and a closed private coalition:
  Q = 2^64;  V(e) = S * I(e) / Q
  V(e0) - V(e1) = S * (I(e0) - I(e1)) / Q
Private transfers and lock/release labels preserve total shares S.
The same S left idle has exactly the same indexed loss.
```

| Condition | Why it belongs in the claim |
| --- | --- |
| Same economic exposure | Compare the same funded shares over the same interval. Count an existing seller bond once; a lien does not create additional capital. |
| Closed admitted book | Exclude new external funding, subsidy returns, off-ledger assets and unsupported par claims. With dated flows, apply the identity on each constant-share interval. |
| Uniform private treatment | Wallet, escrow, dispute, warranty, border and pending-refund balances use the same asset index. No freely reachable private exemption or free legacy round-trip remains. |

**IDX-001:** adoption MUST name the asset, issuer/authoritative ledger domain and policy version; it creates no charge on other assets. **IDX-002:** every private redeemable balance in that selected domain MUST retain indexed backing through all lifecycle states.

**IDX-003:** a no-shelter claim MUST state its funding, interval and flow assumptions. **IDX-004:** any exempt-program payout or legacy conversion MUST retain its own funding and authorization; a Commons label cannot make a reversible private claim exempt.

A lower-cost path is exploitable by a coalition only if it can actually enter that path. This arithmetic lemma does not establish universal Sybil resistance, care-program integrity, external reserve solvency or a market equilibrium. \[[373](references.md#ref-373)\]

<a id="page-495"></a>

## One clock / one canonical rounding sequence

<sub>[PDF page 495](../wwaa-master-specification-v5.6.3.pdf#page=565) · section key `v55_index_policy`</sub>

The proposed default uses 60-second economic epochs. Accounting ticks do not dictate block intervals or service latency.

**ILLUSTRATIVE PINNED SCHEDULE / NO RUNTIME FLOATING POINT**

```
Q = 18446744073709551616           # 2^64
a = 18446742669847803383           # example coefficient
I[0] = Q
I[e+1] = (I[e] * a) // Q          # checked wide product
e = (accepted_time_s - origin_s) // 60
# Advance from an authenticated index/policy checkpoint.
# Exactly one specified floor per canonical economic epoch.
```

| Field or operation | Required interpretation |
| --- | --- |
| Rate convention | This coefficient approximates continuous annual force 0.04 over a fixed 365-day year. Its effective annual loss is about 3.921056%; it is not a 4% effective annual-loss schedule. |
| Checkpoint and skipped epochs | Replay the adopted recurrence or use a proven-equivalent skip/checkpoint procedure. One final floor on a rounded power is not the same rule. |
| Global advancement cost | Account transfer bookkeeping is O(1) after index synchronization. Replaying k missing epochs is O(k) in the reference procedure; bounded batches do not change the arithmetic. |

**IDX-005:** pin tick length, origin, time authority and distinct second/epoch types. **IDX-006:** pin the integer coefficient, scale, recurrence, rounding direction and schedule digest; percentages and local math libraries MUST NOT redefine them.

**IDX-007:** every replay chunk MUST produce the canonical sequence; an alternative fast path requires equivalence vectors and analysis. **IDX-008:** synchronize index/accrual and the affected transfer atomically, including the aggregate share total at any issuance or conversion boundary.

At 43,200 example epochs, canonical I = 18386196828133723619. Rounding Q\*(a/Q)^43200 only once gives 18386196828133745180. Q64.64 does not by itself eliminate evaluation-order disagreement. \[[373](references.md#ref-373)\]

<a id="page-495a"></a>

## Keep the clock with the series

**Chapter 39  /  Index policy** · [Folio 495a](../wwaa-master-specification-v5.6.3.pdf#page=566) · v5.6.2 review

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

[Economic review index](README.md#liquidity) · [Next insert 496a](#page-496a)

---

<a id="page-496"></a>

## Collect decay / preserve the fractional backing

<sub>[PDF page 496](../wwaa-master-specification-v5.6.3.pdf#page=567) · section key `v55_index_book`</sub>

**Proposed v5.6.1 application** · [505a / Preserve the claim through delay](#page-505a)

Update one authoritative index and collector accumulator without rewriting every private account.

**EXACT NUMERATOR BOOK / FRACTIONS ARE NOT SPENDABLE TWICE**

```
S = authoritative total private shares
C_num = aggregate exempt/collector allocation numerator
D_num = S * (I_old - I_new)
C_num += D_num;  I = I_new
# Closed book: S*I + C_num = M_num
# Explicit issuance/retirement/conversion adds balanced entries.
# Whole collector atoms, residual = divmod(C_num, Q)
```

| Event | Balanced effect |
| --- | --- |
| Private transfer or hold | Move or encumber integer shares at the current index. S and C_num are unchanged. |
| Actual surrender to Commons | Remove s private shares and credit exactly s\*I to the admitted collector. Retain the accepted restriction and liability class. |
| Authorized program payment | Debit the actual funded numerator and create/transfer the corresponding private shares at the current index. The program and recipient still require admission. |
| Balance view or split/merge | Display floor(s\*I/Q) if required, while retaining the share-owned fraction. Reading or reorganizing an account does not collect dust. |

**IDX-009:** global decay accrual MUST equal the exact loss of indexed private backing, with an auditable residual. **IDX-010:** display-floor fractions MUST NOT be credited to Commons while the same shares still own them.

**IDX-011:** any conversion rounding MUST debit/credit the actual backing once under accepted terms; protected face amounts retain their floors. **IDX-012:** collected allocation units MUST remain distinct from external reserves, enforceable redemption liabilities and funds already committed to another purpose.

The sum of individual displayed floors can differ from the floor of the aggregate. Neither display convention changes the conservation identity. No new external cash arrives merely because the index falls. \[[373](references.md#ref-373)\]

<a id="page-496a"></a>

## Conserve backing below one micro-KNC

**Chapter 39  /  Exact accounting** · [Folio 496a](../wwaa-master-specification-v5.6.3.pdf#page=568) · v5.6.2 review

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

[Economic review index](README.md#liquidity) · [Next insert 496b](#page-496b)

---

<a id="page-496b"></a>

## Four postings with different effects

**Chapter 39  /  Exact accounting** · [Folio 496b](../wwaa-master-specification-v5.6.3.pdf#page=569) · v5.6.2 review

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

[Economic review index](README.md#liquidity) · [Next insert 505b](#page-505b)

---

<a id="page-497"></a>

## Fund the promise / keep an exact refund reference

<sub>[PDF page 497](../wwaa-master-specification-v5.6.3.pdf#page=570) · section key `v55_index_funding`</sub>

The principal is a contractual floor. Decaying backing and separately reserved carry must fund it through the accepted financial horizon.

**EXACT SHARE MODEL / CEILING DIVISION WITH CHECKED BOUNDS**

```
P = face amount in atomic units; Q = 2^64
I0 = lock index; J > 0 = guaranteed terminal index lower bound
B = ceildiv(P*Q, J)                 # buyer backing shares
R_ref = B*I0                        # exact original value
C0_num = R_ref - P*Q
S_user = ceildiv(C0_num, J)          # sufficient carry lien
S_min = ceildiv(max(R_ref-B*J,0), J) # exact minimum loss cover
fault_shares(I) = ceildiv(max(R_ref-B*I,0), I)
```

For I &gt;= J, buyer backing retains at least P and the reserved lien can restore the buyer's accepted reference value when seller fault is established. Transfer only the required restitution shares and release the unused lien under its actual conditions. Upward rounding transfers less than one extra live share; it does not create value.

| Mutation | Preserved requirement |
| --- | --- |
| Add funds or renew | Retain earlier funding lots and their reference value. Add delta_shares\*I_at_addition; do not reset R_ref to current live value. Recheck the remaining principal and lien against the new J. |
| Partial delivery or release | Apply the authorized disposition to the named principal, backing and reference lots. Remaining obligations keep separately sufficient funding. |
| Use an existing border bond | Reserve only unencumbered eligible shares. The lien consumes exclusive capacity even if the underlying bond was already decaying. |

**IDX-013:** funded floors MUST use the actual guaranteed J, including financial tails. **IDX-014:** restitution MUST preserve exact reference numerators across funding, renewal and authorized partial dispositions.

**IDX-015:** settlement/restoration share rounding MUST preserve the promised minimum and be charged to actual funding. **IDX-016:** every lien MUST reserve exclusive available backing; an existing bond or a nominal ceiling is not an unlimited funding source.

HOLD contracts govern fault, permissions, deadlines and unwind. The equations do not adjudicate a breach or fund an unbounded dispute automatically. \[[373](references.md#ref-373)\]

<a id="page-498"></a>

## Worked carry / distinguish display values from wire funding

<sub>[PDF page 498](../wwaa-master-specification-v5.6.3.pdf#page=571) · section key `v55_index_example`</sub>

P = 1,000 KNC; 30-day horizon; continuous annual force 0.04 over 365 days. Fees and external subsidies are omitted here.

**IDEAL REAL-NUMBER ILLUSTRATION / KNC VALUES**

```
Ideal model: r30 = 0.996717727240435390
B0 = 1003.293081551436; C0 = 3.293081551436
S0 = 3.303925937540; total0 = 1006.597007488976
Day15: B = 1001.645187454837; S = 3.298499287892
Combined decay: day15 = 1.653320746247
                day30 = 3.303925937540
```

| Disposition | Private distribution, rounded to six decimals | Commons decay |
| --- | --- | --- |
| Settle, day30 | Seller price 1,000; lien 3.293082 released to seller. | 3.303926 |
| Seller breach, day30 | Buyer 1,003.293082; seller lien exhausted in this ideal model. | 3.303926 |
| Settle early, day15 | Seller price 1,000 and lien 3.298499; buyer unused carry 1.645187. | 1.653321 |
| Buyer cancellation, day15 | Buyer 1,001.645187; seller lien 3.298499 released. | 1.653321 |
| Other private lifecycle | Apply the same index while funds remain private; admitted extra funding has its own dated contribution. | Same backing/interval rule |

**IDX-017:** examples MUST disclose the rate convention, duration, capital base and omitted charges. A true 4% effective annual loss gives 30-day carry about 3.360868 KNC instead. **IDX-018:** displays MUST NOT be copied into exact share funding; use the adopted integer schedule and ceiling calculations.

> **CORRECTING THE INITIAL WIRE EXAMPLE**
>
> With exponent 6 and I0=Q, the initial buyer shares 1003293100 and lien 3303900 leave a 26-atom shortfall on a full initial-value refund at day30. Appendix BC gives sufficient integer funding: B=1003293082 and conservative lien=3303927. Keep the exact reference, index and residual; four-decimal rounding is not a guarantee.

An existing seller bond already pays its base index cost, but reserving this portion reduces available collateral. The example proves no claim about zero opportunity cost or free seller liquidity. \[[373](references.md#ref-373)\]

<a id="page-499"></a>

## Bound the index / protect the accepted future floor

<sub>[PDF page 499](../wwaa-master-specification-v5.6.3.pdf#page=572) · section key `v55_index_bounds`</sub>

Fixed-point determinism still needs bounds, schedule commitments and a precision horizon.

| Boundary | Required handling |
| --- | --- |
| Integer representation | Q64.64 raw 1.0 is 2^64, not an unsigned 64-bit value. Pin widths and aggregate caps; use checked wide products for shares, indices and collector numerators. Wire integers need lossless encoding. |
| Positive index range | Publish a validated positive range and early precision guard. A new commitment must fit within the supported horizon. Zero-index division, silent clamping and rounding to an immortal minimum are invalid. |
| Continuation or scale change | Specify and qualify an exact value-preserving transition with all fractions, references and liabilities retained before it is needed. Resetting I to 1 without a corresponding exact transformation creates value. |
| Rate or schedule amendment | A pinned J remains a guarantee for accepted commitments. A change that could lower actual I below J requires prior funded cover or an accepted separate-series transition. No unfunded automatic top-up. |
| Clock and cut-off | Derive admitted epochs under the asset's time policy. A local timestamp cannot backdate a transfer, reset the index or release a protected hold. |

**IDX-019:** implementations MUST bound all integers/products and reject unsupported precision before admission. **IDX-020:** rescaling/continuation MUST conserve all backing and references; no implementation may freeze decay or erase residuals at a precision limit.

**IDX-021:** accepted rate bounds MUST preserve every funded terminal J; prospective policy change alone cannot remove that promise. **IDX-022:** final economic effects MUST use the admitted epoch and policy, including monotonic recovery and replay checks.

The reference program uses arbitrary-precision Python to check the algebra. That does not certify a Rust/SQL/VM representation, maximum supply, overflow behavior, indefinite lifetime or cross-language implementation. Each selected deployment supplies those gates. \[[373](references.md#ref-373)\]

<a id="page-500"></a>

## Offline arithmetic / retain the actual spend authority

<sub>[PDF page 500](../wwaa-master-specification-v5.6.3.pdf#page=573) · section key `v55_index_operations`</sub>

A deterministic local balance calculation does not establish finality, current time or exclusive capacity.

| Operational choice | V5.5 contract |
| --- | --- |
| Default economic tick | Use 60 seconds with an explicit origin and admitted clock. A 1-second variant is a different pinned schedule, not a client preference applied to the same asset. |
| Duration units | Thirty days is 43,200 minute epochs; fourteen days is 20,160. The stated 2,592,000 and 1,209,600 values are seconds. Round the absolute financial deadline conservatively; an off-boundary start can add an epoch. |
| Partition certificate | Carry asset/domain, policy digest, index checkpoint, permitted epoch interval, allocated shares, nominal floors and funded maximum reconciliation horizon. Keep the existing allocation/nullifier owner. |
| Reconnection | Reconcile actual authority, index and original operations before conflicting effects. No local timeout, stale clock or separate branch creates new shares or releases unresolved encumbrances. |
| Different economic policies | The uniform index is base currency carry. Storage fees, concentration overlays, scoped rebates and prospective attestation-offer decay retain their separate adopted owners and bases. |

**IDX-023:** offline admission MUST remain within its actual pre-funded allocation and guaranteed financial horizon; deterministic index computation MUST NOT be treated as proof of spend exclusivity or finality. **IDX-024:** additional charges or offsets MUST remain separately attributed, funded and versioned; they MUST NOT silently change a selected account's base index.

> **MIGRATION CANNOT LEAVE AN EXEMPT BACK DOOR**
>
> If an accessible legacy private path in the same fungible asset pauses decay, the uniform-index property is false. Convert accepted liabilities with funded protection or retain a clearly separate legacy series and qualified conversion. External KNC backing follows its asset index even when internal enterprise credits have another policy.

A bounded reference implementation can use a single SQL owner and authenticated index checkpoints. This does not require a new blockchain or impose a global clock on every WWAA asset. Off-ledger fiat exits remain external market transactions. \[[373](references.md#ref-373)\]

<a id="page-501"></a>

## A protected claim, funded by decaying shares

<sub>[PDF page 501](../wwaa-master-specification-v5.6.3.pdf#page=574) · section key `v55_hold_scope`</sub>

**Proposed v5.6.1 application** · [505a / Preserve the claim through delay](#page-505a)

VOUCH-HOLD/1.1 closes private hold exemptions within an opted-in decay asset while retaining explicit payment and refund rights.

A face-value claim is an obligation against reserved backing. It is not a second, exempt private balance. A buyer hold, seller lien, dispute reserve, border bond and warranty pledge use the same adopted asset index as unlocked private shares. The separate VOUCH-COMMONS-DECAY/1.0 rules govern index accounting, public pools and fee credit. This section governs who must fund a promise and how that promise closes.

**HLD-001 — Selected profile.** Admission MUST bind the asset identity, issuer or settlement domain, exponent, decay-profile version, index-policy digest and selected VOUCH-HOLD version. These rules apply only to that adopted asset. An existing non-decaying instrument or contract MUST NOT be relabelled or repriced without its authorized migration path.

**HLD-002 — Claim/backing separation.** Every protected claim MUST identify its payee, amount, terminal predicate, priority and reserved backing. The nominal claim MUST NOT be spendable independently of that backing. Reserved private shares continue decaying; a separately funded junior allowance absorbs the promised carry. The coverage record MUST distinguish the principal floor from additional fault restitution.

**HLD-003 — Price semantics.** P MUST denote the protected beneficiary entitlement, or the sum of compatible protected allocations explicitly identified by payee. The quote MUST declare gross basket G and each fee separately. Concurrent seller, upstream, infrastructure and care entitlements MUST be funded once each. A 70/28/2 gross pool cannot also promise its full amount to the seller. Mutually exclusive terminal payees may share backing; simultaneous claims may not.

**HLD-004 — Authority and limits.** Buyer, seller, sponsor and collateral owner MUST separately authorize their own maximum exposure and release rules. A coverage cap limits available secured funds; it does not erase an underlying debt. Index decay MUST NOT be silently charged against another claimant, a customer principal floor, or restricted public care capital.

> **THE PROTECTION PROMISE**
>
> During the admitted financial horizon and under its explicit index, funding and settlement assumptions, reserved backing supports the promised amount. This is a conditional solvency construction, not a guarantee of asset purchasing power, truthful delivery, infinite availability or recovery from unlimited delay.

<a id="page-502"></a>

## Size backing against the financial horizon

<sub>[PDF page 502](../wwaa-master-specification-v5.6.3.pdf#page=575) · section key `v55_hold_sizing`</sub>

Compute the required shares before admission; retain exact funding references rather than display-rounded balances.

For the scalar example, the buyer owns the entire funding lot. Let Q = 2^64, P be protected integer asset atoms, I0 the lock index and J &gt; 0 the guaranteed minimum index through the financial horizon E. A share has exact live-value numerator I(e), with denominator Q. The decay chapter defines the canonical recurrence and rounding ledger. Mixed or sponsored funding additionally requires lot-specific beneficiary and return allocations.

**EXACT NUMERATORS / B AND S ARE INTEGER SHARES**

```
B       = ceil_div(P * Q, J)
R_ref   = B * I0
C0_num  = R_ref - P * Q
S_user  = ceil_div(C0_num, J)
S_min   = ceil_div(max(R_ref - B * J, 0), J)
R_fault = ceil_div(max(R_ref - B * I(e), 0), I(e))
```

**HLD-005 — Principal backing.** Buyer shares B MUST satisfy B × J &gt;= P × Q. The quote MUST bind a positive J, the schedule or permitted worst-case bound that establishes it, and the final financial epoch E. An unbounded horizon or a zero index bound MUST be rejected before acceptance.

**HLD-006 — Seller restitution reserve.** Reserved seller shares MUST cover the chosen immutable refund reference at E. S_min is the minimum for this simple, unchanged lot. S_user preserves the original conservative carry-lien construction. Extra fees, partial claims, mixed ownership or changing lots require their own coverage calculation; they MUST NOT be assumed to fit this scalar formula.

**HLD-007 — Exact reference and rounding.** R_ref MUST preserve the exact initial funding numerator B × I0. It MUST NOT be replaced by its floor-displayed atom amount. The selected conversion rule MUST name the owner and maximum charge of each upward share rounding allowance; an amount smaller than one live share is not permission to mint or confiscate value.

**HLD-008 — Coverage check.** Before every admitted change, the owner MUST recheck outstanding protected claims, the minimum future index, reserved shares and refund reference. A lower future index requires funded repair or a valid consented replacement before the new risk is accepted. A signature on an insufficient reserve does not make it solvent.

<a id="page-503"></a>

## Close every outcome in the same share space

<sub>[PDF page 503](../wwaa-master-specification-v5.6.3.pdf#page=576) · section key `v55_hold_lifecycle`</sub>

**Proposed v5.6.1 application** · [505a / Preserve the claim through delay](#page-505a)

Terminal transfers change ownership; they never restore a previous index or refund Commons decay.

| Outcome | Disposition at authoritative index I |
| --- | --- |
| SETTLED / SETTLED_EARLY | Deliver the pinned principal allocation; return unused backing to accepted lot destinations and release only the seller lien no longer securing a claim. |
| CANCELLED_BUYER / mutual | Return live backing to accepted lot destinations, subject to pinned cancellation allocations; release the free lien. There is no automatic seller-fault carry restitution. |
| REFUNDED_BREACH | Return covered backing plus actual fault restitution to each accepted beneficiary. Release only the remainder free of valid obligations. |
| DISPUTED / WARRANTY_HOLD | Keep all relevant backing encumbered under an admitted funded horizon; no private decay exemption is created. |
| PAYMENT_UNKNOWN | Retain the original operation and backing until authoritative reconciliation; a timeout is not a failed payment. |

**HLD-009 — One conserved disposition.** A terminal transition MUST allocate existing shares exactly once and retain a replay-safe disposition record. Success protects the agreed P allocation at its contractual payment point. Cancellation protects the applicable principal floor but does not restore all elapsed buyer carry unless a separately funded term promises that result.

**HLD-010 — Fault restitution.** On established seller breach, the buyer-owned scalar example returns its backing plus R_fault to reach R_ref, with only the declared rounding excess. Mixed funding MUST allocate covered loss and restitution per lot to its accepted beneficiary or restricted return destination. Sponsor funds MUST NOT become an automatic buyer windfall. Early breach MUST NOT award a whole maturity lien when actual covered loss is smaller.

**HLD-011 — Allocation precedence.** Pinned cancellation charges, fees and other simultaneous protected allocations MUST have compatible funding. No outcome may preserve one floor by shaving another. Releasing a lien is an unlocking operation, not new income, a royalty payment or proof that other border coverage became available.

**HLD-012 — Partial completion.** Each line, milestone or refund slice MUST consume a disjoint allocation of shares and refund-reference numerator. The journal MUST preserve each lot’s remaining reference, beneficiary and return restrictions. A later refund or renewal MUST NOT reimburse an already disposed slice, reuse its backing or transfer a sponsor’s claim to the buyer.

For the simple buyer/seller construction without added funds or external fees, every terminal allocation sums to (B + S) × I(e). Seller fault transfers remain inside that sum. Colluding keys cannot undo the cohort's elapsed decay by choosing a different outcome.

<a id="page-504"></a>

## Reserve the full exposure before effects

<sub>[PDF page 504](../wwaa-master-specification-v5.6.3.pdf#page=577) · section key `v55_hold_admission`</sub>

**Proposed v5.6.1 application** · [505a / Preserve the claim through delay](#page-505a)

The Broker can present one clean spending ceiling while the ledger preserves separate owners, restrictions and liabilities.

The buyer-facing quote should show maximum authorized debit, service price, expected carry, maximum rounding allowance, fees and any approved continuation budget. An early close returns the applicable unused backing under the pinned rule. A buyer can approve this all-in ceiling once; the Broker must not hide additional authority in a carry calculation.

**HLD-013 — All-in Mandate admission.** The Broker MUST reserve P plus required buyer carry, separately owed fees or protected allocations, conversion rounding, and any accepted extension funding within the Mandate's asset and epoch limits. In-flight and UNKNOWN exposure counts once across child agents and gateways. Refund-based budget restoration follows the predeclared mandate rule; it is not inferred from a pending refund.

**HLD-014 — Exclusive seller lien.** A seller carry lien MUST encumber specific eligible shares in the authoritative collateral book or an exclusive delegated allowance. The owner ACK MUST name amount, purpose, priority, fence and release predicate. Existing liens, accepted warranties and SLA claims retain their protection. Two contracts MUST NOT both treat the same shares as free coverage.

**HLD-015 — Real capacity and consent.** Moving an existing border bond into a lien does not create capital or eliminate opportunity cost. The seller MUST separately authorize the reservation and keep aggregate coverage within available capacity. Insufficiency requires additional eligible funding, reduced prospective scope, an accepted funded guarantor, or rejection before service acceptance.

**HLD-016 — Admission across owners.** Local state changes MUST be atomic in each owner's authority. Cross-owner admission MUST follow the existing border intent/ACK/admission saga, with unique operation and reservation identifiers, fences and recovery. No effect may rely on an unsigned quote, a future ACK, an indexer's stale free balance or assumed global atomicity.

| Budget or reserve | Allowed use |
| --- | --- |
| Buyer envelope | Only the accepted price/carry/fee/extension allocations, within the principal's signed maximum. |
| Seller carry lien | Only covered breach restitution and explicit successor reservations; not an unbounded cross-contract insurance pool. |
| Other protected allocations | Their named liabilities; never silently borrowed to keep this hold solvent. |
| Publicly sponsored carry | Only an expressly authorized program allowance; preserve source restrictions and return path. |

This extends CLI-007 and BDR-008/009/015. Auto-reservation is an implementation convenience inside existing authority, not a new permission to spend.

The broker reserves the complete all-in amount before exposing a usable authorization. A replacement cannot reuse unresolved funds or relieve any original seller lien. See CLS-013–018.

<a id="page-505"></a>

## Fund delay before admitting it

<sub>[PDF page 505](../wwaa-master-specification-v5.6.3.pdf#page=578) · section key `v55_hold_horizons`</sub>

**Proposed v5.6.1 application** · [505a / Preserve the claim through delay](#page-505a)

A delivery deadline, a dispute deadline and a guaranteed financial horizon are different boundaries.

**HLD-017 — Complete horizon.** E MUST cover all admitted service, notice, challenge, appeal, disposition and settlement-recovery intervals relevant to the protected claim. A quote that funds thirty days of delivery but permits an additional unbounded dispute is underfunded. Every extension path MUST identify a finite new E and actual committed payer before that path starts.

**HLD-018 — Funded extension.** An extension MUST preserve prior funding lots and covered-loss history. Added buyer funding records its actual entry index; retired slices are disposed exactly once. New buyer and seller reservations MUST satisfy the updated floor and immutable-reference obligations before the prior horizon is crossed.

**RENEWAL / NO RESET OF ACCRUED LOSS**

```
R_ref_new = R_ref_old + delta_B * I_add
            - disposed_reference_num
B_new * J_new >= P_remaining * Q
S_new * J_new >= max(R_ref_new - B_new * J_new, 0)
```

**HLD-019 — Dispute carry.** WWAP-DISPUTE MUST name the precommitted carry payer, reserve, maximum extension, review costs and final reimbursement rule. A loser-pays receivable is not initial funding. One appeal bond MUST NOT simultaneously back adjudication, carry, confidentiality penalties and claimant compensation beyond its conserved allocations. A good-faith timely claim MUST NOT be released merely because another party refuses to renew.

**HLD-020 — Bounded close and failure.** Terms MUST define an accepted bounded close or funded continuation path. They MUST NOT cure exhaustion by freezing decay, shaving protected principal, erasing a timely claim, declaring UNKNOWN failed, or seizing unrelated funds. If admitted liveness or committed funding fails, retain claims and encumbrances, fence conflicting effects, declare the coverage breach and invoke actual guarantees and recovery procedures.

> **FINITE RESERVES HAVE A FINITE GUARANTEE**
>
> No finite carry buffer can promise a constant private face value through arbitrary delay while backing decays toward zero. Once I(e) falls below the admitted J, the old solvency proof no longer applies. A recorded debt survives that event; the protocol must not describe the unfunded portion as secured.

A deadline for funding recovery and a deadline for accepting a quote serve different purposes. Neither supplies a terminal receipt for a purchase that may already have committed.

---

<a id="page-505a"></a>

## Preserve the claim through delay

<sub>Proposed v5.6.1 · Chapter 39 / Funding · [Folio 505a](../wwaa-master-specification-v5.6.3.pdf#page=579) · section key `v561_505a`</sub>

### CORE-101 application / Appendices BC to BF

When indexed funding is adopted, the funding owner MUST maintain the accepted protected face, exact backing lots, remaining horizon, carry and any separately pledged restitution. Track private shares and public accrual under the accepted index and rounding rule. A release cannot manufacture principal or consume a lien that secures another duty.

### Before an uncertain effect can outlive cover

Identify who monitors the horizon during an outage. Test both scheduled monitoring and a late receipt with no intervening poll. Admit a continuation only with authorized additional cover and preserved ownership, prior losses and return destinations. Otherwise record COVERAGE_BREACH, retain the protected obligation and suspend dependent automatic release until authorized repair.

### On a terminal disposition

Reconcile the actual charge, surviving fee, released lots, restitution and independent exposure as separate events. Allocate under the applicable terminal index. Apply an eligible prior credit only once to its permitted fee. A refund cannot recreate a consumed credit. Late compensation cannot erase the original transaction or an intervening breach.

### Recovery test

Crash between a remote reversal and local accounting. Replay the receipt with reordered credit notices, then resume from a stale snapshot. Compare protected claims, exclusive lien usage, principal allocation, conserved residual, fee credit and pending remedy against the uninterrupted execution. Check the breach path again after restart.

> The fixed-unit calculation on 743a isolates authority and refund policy. It does not exercise indexed cover, backing ownership or financial continuation.

Related folios · [493](#page-493) · [496](#page-496) · [501](#page-501) · [503](#page-503) · [504](#page-504) · [505](#page-505) · [507](#page-507) · [510](#page-510) · [511](#page-511) · [646](appendix-bc-index-and-conservation-contracts.md#page-646) · [648](appendix-bd-hold-contracts-and-lifecycle.md#page-648) · [649](appendix-bd-hold-contracts-and-lifecycle.md#page-649) · [650](appendix-bd-hold-contracts-and-lifecycle.md#page-650) · [651](appendix-be-commons-exemptions-and-fee-credits.md#page-651) · [653](appendix-bf-integrated-decay-fixtures.md#page-653) · [735a](40-commerce-closure-and-replacement.md#page-735a)

<a id="page-505b"></a>

## Protect the buyer during a policy change

**Chapter 39  /  Interacting claims** · [Folio 505b](../wwaa-master-specification-v5.6.3.pdf#page=580) · v5.6.2 review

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

[Economic review index](README.md#liquidity) · [Next insert 531a](appendix-j-commons-and-interoperability-contracts.md#page-531a)

---

<a id="page-506"></a>

## Preserve warranties and care commitments

<sub>[PDF page 506](../wwaa-master-specification-v5.6.3.pdf#page=581) · section key `v55_hold_warranty`</sub>

Renewal can change future offers; it cannot erase protection already sold, earned or accepted.

**HLD-021 — Warranty duration.** A warranty MUST fund its accepted claim ceiling through the covered incident window, notice period and claim runoff, or name an admitted committed guarantee and its risks. A five-year promise is not fully secured by a thirty-day buffer whose renewal is optional. Rolling offers may stop taking new exposure while preserving all already accepted cover.

**HLD-022 — Warranty accounting.** A post-sale W pledge MUST be a separately authorized allocation unless the price explicitly included retained security. Its share backing, carry sponsor, accrued claims, release fence and terminal index bound MUST remain visible in the reservation book. A self-claimed warranty or an unclaimed release transfers decayed shares; neither restores past index value.

**HLD-023 — Two kinds of decline.** Currency-index decay MUST be distinguished from the prospective decline of an attestation or warranty offer limit. BND-016 may lower capacity offered to new reliance; it does not reduce an existing coverage reservation. Renewals MUST preserve original observations, incident and notice windows, timely claims and prior reference lots. Neither renewal nor asset migration may manufacture a fresh liability history.

**HLD-024 — Protected care.** Adoption MUST preserve funded care obligations and beneficiary rights. A private care-provider payment in a decay asset MUST fund the protected payment plus a separately authorized carry source; it MUST NOT silently subtract carry from the care entitlement or restricted corpus. Unused public-source allowances return under the same program restrictions. Missing carry or migration difficulty MUST trigger existing continuity or alternate-procurement paths, not beneficiary ineligibility.

| Promise | Required separation |
| --- | --- |
| Service price already paid | Completed allocation. It cannot simultaneously be the free collateral for a later warranty promise. |
| Accepted warranty or vouch | Existing encumbrance retained through valid release; declining new-offer limits do not extinguish it. |
| Program care funds | Restricted source and protected benefits; any permitted carrying support is an explicit additional allowance. |
| Private care settlement | Funded nominal provider entitlement with its accepted horizon, claim rules and asset risks. |

These rules preserve LAB-014–016, BND-011–020 and HCE-010/015/017. Share conservation does not prove care delivery, remove eligibility appeals or guarantee constant real purchasing power.

<a id="page-507"></a>

## Keep recovery within the admitted guarantee

<sub>[PDF page 507](../wwaa-master-specification-v5.6.3.pdf#page=582) · section key `v55_hold_recovery`</sub>

**Proposed v5.6.1 application** · [505a / Preserve the claim through delay](#page-505a)

Exact arithmetic is necessary; it does not supply remote authority, finality or an infinite reserve.

**HLD-025 — Partition scope.** Offline authority MUST bind exclusive shares or allowances, asset/index policy, known encumbrances, horizon, owners and fences. The selected profile uses sixty-second asset epochs, not a consensus-finality clock. If the authoritative epoch is unavailable, use only an admitted conservative index bound or defer the effect. Local arithmetic cannot reuse remote collateral, create funds or establish exclusive physical capacity.

**HLD-026 — External payout and UNKNOWN.** VOUCH MUST pin asset, conversion, fees, settlement point and finality when a protected KNC claim is paid on another rail. A local credit satisfies the promise only if the contract accepted that credit as final payment. Uncertain capture, refund or payout retains its original operation, reserve and reconciliation path. Recovery carry MUST be funded within its admitted horizon; no timeout authorizes a duplicate payment or premature release.

**HLD-027 — Index-policy change.** Existing guarantees MUST retain their pinned schedule or admitted lower bound. A proposed rate or policy change that makes J invalid requires funded top-up or an authorized replacement before it affects accepted exposure. Freeze new admissions when safe coverage cannot be established; do not silently reduce old claims or declare their funding solvent.

**HLD-028 — Legacy migration.** Adoption MUST identify eligible new contracts and the treatment of existing liabilities. Existing obligations need funded conversion or a separate legacy asset series until authorized migration; a freely fungible exempt balance MUST NOT remain a return path within the same new indexed asset. New carry, liens and fees require existing authority checks. Essential-care continuity and accrued claims survive migration. Disclose excluded legacy instruments rather than claiming the whole economy is shelter-free.

> **PROOF BOUNDARY**
>
> Within the homogeneous opted-in private-share cohort, unchanged aggregate shares have the same elapsed decay regardless of hold labels or buyer/seller ownership. Public grants, exempt-budget misuse, subsidized fees, collateral fraud, off-ledger exits and external-asset returns require their own controls. This construction neither closes capital accounts nor creates universal Sybil detection.

The initial implementation should expose rejected admission, insufficient lien capacity, funded extension, disputed close and coverage-breach states explicitly. Operational dashboards must distinguish a funded entitlement, a pending authoritative payment, an unsecured debt and a released reserve. Combining these into one green “protected” status would conceal the very boundary this revision makes testable.

If closure outlasts funded recovery, record COVERAGE_BREACH and retain the outstanding claim. An unavailable owner cannot turn uncertainty into a cancellation, a loss allocation or a funded extension.

<a id="page-508"></a>

## Exempt pools / protect purpose without creating redemption

<sub>[PDF page 508](../wwaa-master-specification-v5.6.3.pdf#page=583) · section key `v55_commons_boundary`</sub>

Exemption belongs to an admitted public-purpose account class, never to an ordinary key or a self-declared label.

| Position | Treatment under the selected decay profile |
| --- | --- |
| Private balance or refundable contribution | Underlying private shares remain indexed, including encumbered shares. Fixed beneficiary rights require the separately funded carry contract. |
| Irrevocable public-purpose contribution | After authoritative acceptance, the contributor has no principal-redemption, reversion or self-directed withdrawal right. Pending or conditional returns stay separately funded private claims. |
| Admitted exempt program capital | Maintain purpose restrictions, actual custody, separate budgets and existing liabilities. HCE, CARE and ecology names alone do not admit an account. |
| Authorized public disbursement | The pool may pay an earned provider, procure an approved service or grant permitted support. Released private value enters the ordinary indexed-share class at the authoritative payout epoch. |

**CMS-001:** an exemption MUST bind the exact asset, pool, admitted authority, purpose policy and permitted disbursements. The economic instrument must actually authorize this treatment; no client, contributor or SPINE label can grant it.

**CMS-002:** depositor withdrawal, refundable principal, transferable redemption claims and retained private control MUST NOT use the exempt class. A promised private return requires its own indexed backing and funded protection; delaying that return does not change its nature.

**CMS-003:** every public-to-private release MUST debit the exact Commons numerator and credit the corresponding private shares under the canonical conversion and rounding rules. Funding needed to deliver a fixed amount comes from its authorized rounding/carry allowance, not a hidden beneficiary haircut.

**CMS-004:** program awards MUST have a finite budget, independent conflict review, source and purpose records, and the actual eligibility/service decision. Formal non-redemption alone cannot exclude concealed control, collusive grants or later cost recapture.

The exemption bars a depositor redemption facility while permitting authorized public spending. It does not make a pool unable to pay caregivers. NET-009–012 and HCE authority, privacy and recovery requirements remain controlling.

<a id="page-509"></a>

## Care funding / preserve the benefit across custody boundaries

<sub>[PDF page 509](../wwaa-master-specification-v5.6.3.pdf#page=584) · section key `v55_care_payouts`</sub>

Public care capital, provider receivables and privately delivered money are different ledger states.

| Boundary | Required funded treatment |
| --- | --- |
| Unallocated admitted care pool | May remain in its authorized exempt public-purpose class. A program budget or support status is not a private transferable balance. |
| Care authorization and reserved purpose budget | Preserve exclusive per-order allocations and existing recipient/service commitments. No unearned budget becomes provider revenue. |
| Fixed private payout held before completion | Use the private hold profile when custody or an admitted private claim crosses that boundary. Fund its carry and release tail from a separate permitted sponsor/operating allowance. |
| Earned care payment or cash grant delivered | Deliver the accepted face amount first. Ordinary private shares then follow the asset policy; a recipient identity or care-origin label does not create a personal exemption. |
| Unfunded new carry or uncertain payout | Retain original operations, existing commitments and actual continuity owners. Seek authorized funding or an accepted alternative; do not relabel a funding failure as recipient ineligibility. |

**CMS-005:** care eligibility, protected service quantities and earned provider claims MUST remain distinct from currency decay. Participation, wages, proof of productive contribution or consent to a new profile cannot silently become conditions for preserving existing essential support.

**CMS-006:** care carry, fees, conversion costs and rounding allowances MUST name their separately authorized funding source. They MUST NOT reduce committed care principal, an agreed provider price or restricted grants without the actual permitted appropriation and required consent.

**CMS-007:** any promised depositor refund MUST remain outside the exemption. A separately adjudicated program remedy retains its own authority, funded allocation and original-operation history; it is not an automatic redemption right or an excuse to erase an existing claim.

**CMS-008:** Commons balances, private claims, reserve assets and program appropriations MUST reconcile separately. Collecting KNC decay does not create external cash, independent backing or guaranteed care purchasing power. Exempt-to-private issuance must follow the instrument’s actual supply and liability treatment.

Existing HCE-004–018 already separate these owners and liabilities. The new profile adds carrying-cost funding at the relevant custody boundary; it supplies no permanent solvency or fraud-impossibility guarantee.

<a id="page-510"></a>

## Quote incidence / protect the price and fund every fee

<sub>[PDF page 510](../wwaa-master-specification-v5.6.3.pdf#page=585) · section key `v55_fee_contract`</sub>

**Proposed v5.6.1 application** · [505a / Preserve the claim through delay](#page-505a)

The net amount promised to a beneficiary and the gross amount allocated by a tariff cannot share an unstated meaning of P.

| Quote component | Contract meaning |
| --- | --- |
| Protected entitlement vector | Record seller, upstream creator and any other fixed beneficiary amounts separately. A scalar P may sum compatible same-asset obligations; it does not erase their owners or priorities. |
| Gross split example | In a 1,000-unit 70/28/2 tariff, the allocations are 700, 280 and 20. This is not a promise that the seller alone receives 1,000. The offsettable portion of the final 20 must be declared. |
| Protected and offsettable fees | F_protected is the non-offsettable Commons-directed fee; F_offset is the explicitly eligible Commons charge. Other protected beneficiaries remain separately funded and are excluded from the Commons-outflow formula. |
| Carry and maximum debit | Reserve protected amounts, their required carry, separately due fees and fee-carry, rounding allowances, and any authorized extension budget without overlapping holds. Count the seller’s lien against its own capacity. |

**CMS-009:** a quote MUST pin each fee base, beneficiary, payer/sponsor, asset, condition, refund rule and credit policy to accepted terms. A 2% fee on gross G is not a 2% fee on net P; CLR-013’s existing distinction remains intact.

**CMS-010:** Broker admission MAY calculate and reserve carry automatically within an already approved all-in ceiling. The approval and receipt MUST expose the price, maximum locked amount, nonrefundable charges, release conditions and renewal limit. Changed horizon, rate policy or unavailable funding requires valid renewed authority.

**CMS-011:** a fee due later MUST be funded for its own payment horizon, included in an appropriate protected allocation or explicitly earned and collected upfront. Expected future credits cannot fund an unconditional obligation. Commit the maximum presently required reserve; apply only qualified credits and release only known unused capacity.

**CMS-012:** a credit MUST reduce only the accepted offsettable Commons component. It MUST NOT shave seller or refund principal, divert upstream royalties, reduce earned infrastructure/audit fees, or reuse committed care funds. In a fixed-gross quote, the tariff must say whether the released fee allocation refunds the payer or follows another accepted allocation.

This retains one all-in approval while preserving a readable cost breakdown. An automatic calculation does not expand a mandate, change a tax/fee base or make a hypothetical rebate available money.

<a id="page-511"></a>

## One carry charge / consume the credit once

<sub>[PDF page 511](../wwaa-master-specification-v5.6.3.pdf#page=586) · section key `v55_fee_conservation`</sub>

**Proposed v5.6.1 application** · [505a / Preserve the claim through delay](#page-505a)

A credit recognizes an eligible prior Commons allocation. It is not new cash, a principal refund or a transferable balance.

**ONE ASSET / ONE COMPATIBLE COMMONS ALLOCATION / ALL AMOUNTS NONNEGATIVE**

```
Q = 2**64  # denominator fixed by the selected index profile
D_num = exact elapsed private decay numerator in scope
E_num = qualified, unconsumed credit numerator; 0 <= E_num <= D_num
# F_protected: non-offsettable Commons-directed fees only.
c_units = min(F_offset_units, E_num // Q)
additional_fee_units = F_protected_units + F_offset_units - c_units
Commons_outflow_num = D_num + Q * additional_fee_units
# Atomically consume c_units*Q; retain fractional eligibility exactly.
# Commons_outflow_num >= D_num. No refund of unused decay credit.
```

| Invented units: D / eligible E | F_offset / F_protected | Credit / extra fee / total Commons |
| --- | --- | --- |
| 3 / 3 | 20 / 0 | 3 / 17 / 20 |
| 3 / 3 | 8 / 12 | 3 / 17 / 20; protected 12 remains funded |
| 3 / 3 | 0 / 0 | 0 / 0 / 3; zero-fee private deal still carries |
| 25 / 25 | 20 / 0 | 20 / 0 / 25; excess 5 is not private cash |
| 3 / 1 | 20 / 0 | 1 / 19 / 22; only the qualified 1 offsets |

**CMS-013:** credit MUST follow the bounded equation above using finalized attributable accrual, exact asset units and the canonical rounding remainder. With full eligibility and no residual, total Commons outflow is F_protected + max(D, F_offset); this equality is not valid for an arbitrary partially eligible fee.

**CMS-014:** eligibility MUST identify disjoint underlying share-position intervals and compatible Commons purpose allocations. Only the explicitly pledged seller-lien slice may qualify when accepted; the entire Border bond, pre-lock intervals and already committed/spent allocations cannot be silently borrowed.

**CMS-015:** consumption MUST be atomic with the original settlement and protected by unique, overlap-aware allocation state. Credits are nontransferable, same-operation and noncash; they cannot be reused across partial settlements, aliases, renewals or another asset. Cancellation or expiry does not return already accrued decay.

**CMS-016:** receipts MUST report actual decay, additional fee, credit consumption, subsidy and correction separately. Never report the waived gross fee as a second paid cost, burn, backing asset or independent-demand event. Preserve NET cost and source limitations.

If the fee beneficiary cannot accept the prior accrual for the same purpose, credit is unavailable. Any alternative reimbursement needs its own funded authority and falls outside this no-refund credit rule.

<a id="page-512"></a>

## The shelter boundary / a conservation result with stated limits

<sub>[PDF page 512](../wwaa-master-specification-v5.6.3.pdf#page=587) · section key `v55_shelter_scope`</sub>

Uniform private indexing removes a state-label exemption. It does not prove ownership, prevent every subsidy fraud or impose capital controls.

| Path or claim | What the corrected result establishes |
| --- | --- |
| Closed private lifecycle | For the same opted-in asset, indexed shares, authoritative elapsed epochs and fully accounted capital flows, changing keys or hold states cannot pause underlying decay. Include every actual private return and committed credit. |
| Public benefit or grant | An authorized public transfer is new external funding to the private group. Preserve its source and restrictions; do not call that funded inflow evidence that indexing failed or the demand was independent. |
| Concealed control or recovery | A donor-controlled award, private redemption wrapper or off-ledger rebate may recover economic cost. Permission checks, conflict review and source evidence constrain these paths without establishing universal Sybil impossibility. |
| External exit or alternate instrument | A holder can accept an actual fiat/asset quote or use another issuer’s instrument. Its reserves, liquidity, costs and liabilities stay explicit; no global wallet control or compulsory participation follows. |

**CMS-017:** a no-shelter claim MUST specify the capital boundary, asset/profile, matched time intervals, external inflows/outflows and rounding convention. Apply the result to admitted indexed value; a lifecycle is not freely synthesizable merely because its state name exists.

**CMS-018:** subsidy-origin records MUST conserve actual amounts and retain unknown control/recapture as unknown. A care grant may fund valuable service without proving independent demand. Do not use historical support as permanent taint on a recipient or every descendant balance.

**CMS-019:** exit, redemption and alternate-asset paths MUST preserve actual quotes, prior rights, funded holds and UNKNOWN recovery. Internal wrappers cannot advertise this profile’s conservation while hiding an exempt privately redeemable claim. No KNC demand or anti-monopoly equilibrium is established.

**CMS-020:** fee-coverage horizons MUST be computed from the accepted base, eligible positions, rate convention and actual index. In the ideal two-pool example, q=exp(-0.04t) gives total decay/P = q^-2 - q^-1. For F_offset=0.02P, full coverage lasts about 177.26 days in a 365-day year; buyer-pool-only eligibility gives 180.70 days. Neither is an exact six-month rule.

The crossover is original illustrative arithmetic, before integer-index rounding, and uses a fee on P. A 70/28/2 gross tariff has its own base. Earlier funded contracts and the separate maintenance-budget model retain their meanings until an authorized, fully funded transition.

<a id="page-513"></a>

## Implementation / qualify the monetary boundary

<sub>[PDF page 513](../wwaa-master-specification-v5.6.3.pdf#page=588) · section key `v55_release`</sub>

Close the accounting path before claiming that a protected hold preserves its promised amount.

| Stage / owner | Required evidence |
| --- | --- |
| Asset authority / policy | Pin typed asset, issuer, exact coefficient and recurrence, authoritative epoch, collector ownership, precision guard and adopted schedule. Identify preserved prior terms and migration funder. |
| VOUCH / accounting | Reproduce the integer vectors and closed-capital conservation checks; bind aggregate/private/Commons state, exact residues, single-use operations and conversion directions in one serializable owner. |
| Broker / BORDER / COMMERCE | Reserve the all-in buyer ceiling, exclusive seller cover, payment fees and bounded continuation before accepting work. Recheck current authority and funding at dispatch. |
| DISPUTE / LABOR / ATTEST | Test fault allocation, early close, extensions, claims and runoff with preserved lots. Do not erase a claim at timeout or assume an unfunded renewal is guaranteed. |
| Commons / HCE | Verify exemption ownership, no depositor redemption, authorized disbursement, separately funded private carry and one-time levy credit; preserve essential-care decisions and existing restrictions. |
| Partitions / external rails | Use exclusive authoritative allocations and actual external finality. UNKNOWN outcomes retain their original operation and holds. Reconcile rather than backdate a second release. |

> **REFERENCE MODEL IS NOT PRODUCTION QUALIFICATION**
>
> The reference model checks deterministic arithmetic and selected accounting properties. Production still needs concurrent transactions, crash/restore, branch allocation, signer and policy custody, adverse timing, external-rail and operational recovery tests.

Start with one adopted asset and one bounded procurement workflow. Activate only the funded profile actually implemented; existing non-demurrage rails remain usable. Portfolio-wide adoption, rates and subsidy adequacy are separate decisions.

[← Chapter 38 — Cryptanalytic resilience and v5.4 migration](38-cryptanalytic-resilience-and-v5-4-migration.md#page-476) · [Contents](README.md#contents) · [Appendices A–G — Concrete contracts →](appendices-a-g-concrete-contracts.md#page-514)

