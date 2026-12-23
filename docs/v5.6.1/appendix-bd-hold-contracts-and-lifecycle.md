# Appendix BD — Hold contracts and lifecycle

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix BC — Index and conservation contracts](appendix-bc-index-and-conservation-contracts.md) · [Contents](README.md) · [Appendix BE — Commons exemptions and fee credits →](appendix-be-commons-exemptions-and-fee-credits.md)

<a id="page-648"></a>

## VOUCH-HOLD/1.1 / typed contract records

<sub>[PDF page 648](wwaa-master-specification-v5.6.1.pdf#page=670) · section key `v55_hold_records`</sub>

**Proposed v5.6.1 application** · [505a / Preserve the claim through delay](39-conserved-decay-and-protected-commitments.md#page-505a)

The encoding below is an implementation contract outline; concrete codecs must apply the selected canonical envelope and numeric bounds.

| Record | Required typed fields |
| --- | --- |
| HoldIntent | profile; hold_id; operation_id; term_cid; asset_ref; buyer; seller; mandate_ref; principal_allocations[]; completion_predicate; outcome_allocation_digest; carry_sources[]; reserve_intent_digest. |
| Horizon | epoch_policy_digest; lock_epoch_index; financial_end_epoch; max_hold_epochs; min_terminal_index_num; delivery_end_epoch; notice/appeal/recovery maxima; bounded_close_rule; extension_policy_ref. |
| FundingLot | lot_id; owner; source_class; claim_beneficiary; unused_return_destination; fault_restitution_beneficiary; shares; entry_index_num; covered_refund_reference_num; remaining_reference_num; remaining_shares; disposition_cursor; restriction_digest. |
| ReservationACK | owner_book; reservation_id; owner_revision; asset_ref; exact_shares; coverage_kind; protected_claim_ids; priority; release_predicate; fence; expiry/admission bounds; signed_intent_digest. |
| HoldAdmission | intent_digest; exact_owner_ACK_refs[]; policy/index snapshot; buyer_lots[]; seller_lien_refs[]; fee/rounding/extension reserve_refs[]; budget_reservation_ref; admission_revision. |
| HoldDisposition | operation_id; transition_id; parent_revision; authoritative_epoch/index; predicate_or_case_ref; consumed_lots/reference; share_allocations[]; fee_credit_ref; rounding_owner; remaining_claims; successor_reserve_refs; owner_commit_receipts[]. |

Use canonical bounded unsigned integers for share counts, indices and exact numerators, with checked multiplication and explicit product width. JSON gateways use decimal strings for quantities that exceed safe interoperable numeric precision. A timestamp is not an epoch index: a thirty-day duration is 43,200 epochs in the selected sixty-second profile. The manifest separately binds genesis time and authoritative epoch derivation.

Terms and immutable intent are created first; owner ACKs bind that intent. Admission then references the actual ACKs, and execution/disposition records reference admission. Do not put future receipt hashes into the already signed intent or create a cyclic digest dependency. Mutable remaining-reference and reserve state is journaled through fenced revisions.

> **REMOVE THE AMBIGUOUS SAMPLE**
>
> Replace the submitted “b3-shake256” pseudo-CID with the selected canonical digest identifier. Do not encode 2,592,000 seconds as max_hold_epochs under a sixty-second profile. A raw quantity called “shares” is valid only with its exact asset, index policy, lock index and declared conversion rule.

<a id="page-649"></a>

## Admission, continuation and release contract

<sub>[PDF page 649](wwaa-master-specification-v5.6.1.pdf#page=671) · section key `v55_hold_transitions`</sub>

**Proposed v5.6.1 application** · [505a / Preserve the claim through delay](39-conserved-decay-and-protected-commitments.md#page-505a)

Owner-local atomicity and the existing border saga preserve one reservation history across retries and uncertain external effects.

| Transition | Precondition and committed result |
| --- | --- |
| QUOTE → PREPARED | Canonical terms, principal allocations, bounded financial horizon and index floor; calculate buyer funding, seller lien and all separate fee/carry/rounding reserves. No service effect. |
| PREPARED → ADMITTED | Mandate ceiling passes; each exact owner durably ACKs exclusive capacity with fences. Persist admission only after required ACKs are valid. Failed admission follows prepared-reserve recovery, not assumed release. |
| ADMITTED → ACTIVE | Authorize the pinned effect only within its reservation and authority. Same operation retries are idempotent. Capture uncertainty becomes UNKNOWN under the existing payment saga. |
| ACTIVE → EXTENDED | Before the old horizon, obtain named-payer authority and funded successor reservations; preserve original references and append new lots. Commit the successor without releasing predecessor protection early. |
| ACTIVE → DISPUTED | Record a timely case, retained claim slice and actually funded review/carry window. Freeze conflicting disposition; no unilateral deadline changes. |
| ACTIVE → TERMINAL | Check the pinned predicate or valid adjudication; compute share disposition at authoritative I; consume designated references once; commit owner-local transfers and receipts. |
| UNKNOWN → RECONCILED | Query/verify the original operation and finality evidence. Close or continue only after authoritative result; reserve stays consumed meanwhile. |
| Any → COVERAGE_BREACH | Funding/liveness assumption violated or I &lt; J: preserve claims, fence new conflicting effects, record secured/unsecured amounts, notify affected parties and invoke committed recovery. This is not successful settlement. |

At successful close, fund the promised P allocation and return unused backing to its accepted lot destinations. In the buyer-owned scalar example, seller breach returns B plus R_fault from the exclusive lien. For mixed or sponsored funding, apply the accepted per-lot claim, restitution and restricted-return rules instead of paying everything to the buyer. Record conversion excess and consume each immutable reference once.

The VOUCH owner reconciles payments and allocations; the Border owner authorizes usable collateral; WWAP-COMMERCE defines line-item price, fulfillment and cancellation; WWAP-DISPUTE decides covered fault and authorized extensions. None can manufacture another owner's acknowledgement, change pinned terms or spend another claimant's reserve.

<a id="page-650"></a>

## Hold conformance fixtures / HLD-T01–10

<sub>[PDF page 650](wwaa-master-specification-v5.6.1.pdf#page=672) · section key `v55_hold_fixtures`</sub>

**Proposed v5.6.1 application** · [505a / Preserve the claim through delay](39-conserved-decay-and-protected-commitments.md#page-505a)

Required release fixtures for a future implementation. Their inclusion is a test specification, not a claim that production code passed them.

| Fixture | Required observation |
| --- | --- |
| HLD-T01 / Terminal parity | At the same epoch, settle, voluntary cancel and proven seller breach conserve the same initial cohort shares and decay numerator. Successful P and applicable refund floors hold. |
| HLD-T02 / Early fault | Use an early epoch with loss below maturity carry. Transfer only ceil(actual covered loss / I) seller shares; retain or release the unused lien under its claims. |
| HLD-T03 / Shared bond | Race two admissions at the same owner revision for overlapping shares. At most one can reserve them; aggregate guarantees never exceed exclusively acknowledged capacity. |
| HLD-T04 / Renewal reference | Extend after accrued decay and add a lot. Keep the old exact reference plus the new lot entry value; no epoch reset erases loss or budgets. |
| HLD-T05 / Partial refund | Dispose one of several line slices, retry it, then close the remainder. Shares and reference slices are consumed once; closed slices receive no second restitution or fee credit. |
| HLD-T06 / Delay exhaustion | Attempt an unfunded appeal or unbounded extension; reject before acceptance. If an admitted liveness assumption later fails, retain claims and enter explicit coverage breach, never a false protected close. |
| HLD-T07 / Warranty runoff | Expire a new-offer window with an earlier timely warranty claim pending. Preserve its accepted reserve; optional renewal cannot erase old cover or reuse its shares. |
| HLD-T08 / All-in ceiling | Price fits but carry, fee, rounding or child/UNKNOWN exposure exceeds mandate. Admission fails without widening authority. A funded alternative requires valid consent. |
| HLD-T09 / Offline / UNKNOWN | Replay a partition allocation and delay an external capture result. Reject duplicate share use; keep original payment operation, horizon/fences and reserved liability. |
| HLD-T10 / Care / migration | Test restricted care carry, legacy claims and changed index bounds. Preserve benefits and liabilities; return unused or reimbursed sponsor value to its accepted restricted destination, not automatically to the buyer; require funded/consented migration. |

Run these together with the decay integer vectors, dust/rounding conservation fixtures, Commons source restrictions and fee-credit non-replay fixtures. Add implementation-specific crash boundaries only where they can change an authoritative reservation, payment or claimant result.

[← Appendix BC — Index and conservation contracts](appendix-bc-index-and-conservation-contracts.md) · [Contents](README.md) · [Appendix BE — Commons exemptions and fee credits →](appendix-be-commons-exemptions-and-fee-credits.md)
