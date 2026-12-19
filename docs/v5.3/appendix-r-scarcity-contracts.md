# Appendix R — Scarcity contracts

WWAA Master Specification v5.3, Engineering Draft 0.1 (public edition) · PDF pages 513–515 of 647

> Converted mechanically from the PDF, which is the authoritative text. Figures appear only in the [PDF](wwaa-master-specification-v5.3.pdf).
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. Text licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); the code boxes are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See [Licence](../../README.md#licence).

[← Appendix Q — Rights contracts](appendix-q-rights-contracts.md) · [Contents](README.md) · [Appendix S — Financial-research contracts →](appendix-s-financial-research-contracts.md)

<a id="page-513"></a>

## R.1 / Quote, allocation and edition bindings

<sub>PDF page 513 · section key `scarcity_wire`</sub>

Conditional extension of the core envelopes. These names identify contracts; ellipses below are schema placeholders, not usable hashes.

**CANONICAL BINDINGS / REQUIRED ONLY FOR THE FINITE PROFILE**

```text
// Fixed quote: copy unchanged into acceptance, answer and receipt.
scarcity_binding = {
  profile: "WWAP-SCARCITY/1.0", issuer_authority_id, pool_id,
  policy_digest, phase_id, target_revision_digest, license_digest,
  quantity: 1, reservation_id, reservation_digest, slot_indices: [2]
}
// Issued answer/receipt adds this result, without changing the quote.
scarcity_allocation = {
  allocation_id, allocation_digest, reservation_digest,
  beneficiary_commitment, edition_checkpoint_digest, proofs: [...]
}
accepted_contract = {kind: "FIXED_QUOTE", quote_digest, acceptance_digest}
// Or {kind: "AUCTION_AWARD", auction_terms_digest,
//     conditional_bid_digest, auction_award_digest}.
// Immutable allocation commit; no derived proof or receipt.
allocation_commit = {
  issuer_authority_id, pool_id, policy_digest, phase_id,
  allocation_id, reservation_digest, accepted_contract,
  slot_indices, beneficiary_commitment,
  license_digest, target_revision_digest, result_digest,
  funding_binding_digest, issuance_event_id
}
edition_proof = {
  profile: "WWAA-EDITION-BINARY-SHA256/1", max_slots: 5,
  tree_arity: 2, padded_width: 8, slot_index: 2,
  allocation_digest, sibling_hashes: [h0, h1, h2], map_root
}
```

The reservation digest covers issuing authority/fence, exact tenant/mesh/request scope, enrolled beneficiary, quantity/positions, policy, phase, lifetime and permitted funding identity. Core price remains {asset\_id, exponent, amount}; exponent is registry-pinned and amount is an integer string. Do not infer a money asset from the scarcity pool.

Leaf = SHA256(0x00 \|\| JCS(typed leaf)); node = SHA256(0x01 \|\| left \|\| right). Every leaf binds profile domain, issuer, pool, policy and index. Kind is EMPTY, ISSUED or PAD; ISSUED also binds allocation\_digest. EMPTY means unissued, not available. PAD is required at indices K through padded\_width - 1. Membership uses index bits and exactly log2(padded\_width) siblings; K = 1 has zero.

result\_digest excludes scarcity/proof/envelope metadata; funding\_binding\_digest names the earlier authorization, not a final receipt. An auction award binds the prior terms/bid and issued scarcity\_binding; neither terms, bid nor award contains a future grant/allocation/receipt digest. Verify checkpoint authority and map\_root; full audit checks padding/transitions. Blinding/opening needs scoped permission.

Crypto examples: legacy suites remain legacy; v5.3 PQ assurance follows Chapter 36.

<a id="page-514"></a>

## R.2 / Scoped records and finite slot constraints

<sub>PDF page 514 · section key `scarcity_schema`</sub>

This schema fragment states constraints for the online reference profile. Complete migrations still need permissions, state checks and recovery records.

**SCA-005 / SCA-016: CONSTRAINT SKETCH, NOT A COMPLETE MIGRATION**

```text
CREATE TABLE wwap_scarcity_pool (
  issuer text NOT NULL, pool text NOT NULL, cap integer NOT NULL,
  policy_digest bytea NOT NULL, status text NOT NULL,
  PRIMARY KEY (issuer, pool), UNIQUE (issuer, pool, cap),
  CHECK (cap > 0)
);
CREATE TABLE wwap_scarcity_slot (
  issuer text NOT NULL, pool text NOT NULL, cap integer NOT NULL,
  slot integer NOT NULL, state text NOT NULL, version bigint NOT NULL,
  owner_kind text, owner_id text,
  PRIMARY KEY (issuer, pool, slot),
  FOREIGN KEY (issuer, pool, cap)
    REFERENCES wwap_scarcity_pool (issuer, pool, cap),
  CHECK (slot >= 0 AND slot < cap)
);
-- hold: issuer,pool,hold_id,org,conflict_group,units,state,
-- request_digest,expires_at,version,funding_binding; units > 0.
-- PK (issuer,pool,hold_id); FK (issuer,pool) -> pool.
CREATE UNIQUE INDEX one_open_hold_per_org
ON wwap_scarcity_hold (issuer,pool,org)
WHERE state IN ('HELD','FUNDING_PENDING','UNKNOWN');
-- hold_slot: PK (issuer,pool,hold_id,slot); scoped FKs to hold/slot.
-- allocation: PK (issuer,pool,allocation_id).
-- allocation_slot: PK (issuer,pool,slot); scoped FKs to allocation/slot.
-- request: UNIQUE (tenant,mesh,namespace,request_id), digest pinned.
```

The pool cap is frozen after activation. Under the pool lock, count exactly cap child rows and validate initial state; bounds plus uniqueness then cover 0..cap-1. Deny direct slot insertion/deletion and cap mutation thereafter. OPEN has no finite pool/slot rows. Active-phase admission separately rejects positions beyond the cumulative phase cap.

Hold history and current slot ownership are different relations. The transaction assigns slot ownership/version and verifies hold\_slot count equals units; every writer uses the same pool lock. Per-organization held/issued unit limits and optional conflict-group exclusivity need locked counters/claims beyond the one-open-hold index.

An active conflict claim is scoped to issuer/pool/group and retains UNKNOWN and issued grants as required by policy. Historical canceled holds must not remain permanently unique. Never put now() in an active-index predicate; expiry is a reconciled transition. Auction, offline-delegation, immutable issuance-event and VOUCH operation records are additional required tables, not JSON lists.

<a id="page-515"></a>

## R.3 / Atomic admission and recovery fixtures

<sub>PDF page 515 · section key `scarcity_fixtures`</sub>

The transaction owns local capacity. Monetary effects and final disclosure are durable follow-on steps with their own authority.

**PROPOSED CONTROL FLOW / REUSE ORIGINAL IDENTITIES AND FENCES**

```text
retry_serialization_failure:
  begin SERIALIZABLE
  claim_request(scope, request_id, digest)     # reject changed body
  lock_pool_and_principal_counters_in_fixed_order()
  check_authority_fence_policy_phase_and_enrollment()
  slots = lock_available_slots(quantity)      # no SKIP LOCKED in v0
  require len(slots) == quantity              # otherwise rollback all
  require organization_and_conflict_limits_allow(quantity)
  price = sum_rounded_marginal_prices(authoritative_occupancy)
  persist_hold_slots_quote_and_outbox(price)  # exact set + counters
  commit                                    # then return the quote

accept_quote_and_commit_FUNDING_PENDING_before_dispatch()
stage_recoverable_result(); recover_or_capture_original_VOUCH_operation()
if UNKNOWN: retain_capacity_and_money_encumbrances()
if accepted_funding_condition_met:
  local_txn_commit_once(allocation, ISSUED, issuance_event, delivery_outbox)
# Disclosure uses the committed allocation; refund cannot reuse it.
```

| Fixture | Required outcome |
|---|---|
| Two buyers / one seat; batch asks 2 of 1 | At most one committed grant; a failed batch leaves zero new holds. |
| Capture reply lost; hold TTL passes | UNKNOWN stays occupied; replay queries the original charge and grant. |
| Policy phase 1 -> 25 -> OPEN | At most 1 then 25 cumulative protected grants; no automatic buyer unblinding. |
| K = 5 / index 5 / arity 5 | Reject out-of-range or nonbinary proof; valid index 2 uses three siblings. |
| \$2 option + \$8 exercise; \$10 tariff | \$7 publisher, \$2.80 creators, \$0.20 audit once; expiry follows separate option terms. |

Exact-integer price/auction conservation and binary inclusion/tamper fixtures pass. Signature/policy validation, SQL races, restore/fencing faults, missing-bid disputes and rail recovery remain implementation acceptance tests. Benchmarks must name machine, pool skew, contention, failure rate and monetary profile.

[← Appendix Q — Rights contracts](appendix-q-rights-contracts.md) · [Contents](README.md) · [Appendix S — Financial-research contracts →](appendix-s-financial-research-contracts.md)
