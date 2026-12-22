# Appendix BC — Index and conservation contracts

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix BB — Integrated resilience](appendix-bb-integrated-resilience.md) · [Contents](README.md) · [Appendix BD — Hold contracts and lifecycle →](appendix-bd-hold-contracts-and-lifecycle.md)

<a id="page-646"></a>

## Appendix BC.1 / index record and exact vectors

<sub>[PDF page 646](wwaa-master-specification-v5.6.1.pdf#page=668) · section key `v55_index_records`</sub>

**Proposed v5.6.1 application** · [505a / Preserve the claim through delay](39-conserved-decay-and-protected-commitments.md#page-505a)

Illustrative field contract. Resolve canonical encodings, bounds and issuer authority before implementation.

**RECORD SKETCH / NOT A COMPLETE SIGNED WIRE SPECIFICATION**

```
AssetDecayPolicy / IndexCheckpoint:
  asset_id, issuer_id, authoritative_ledger_domain
  profile="VOUCH-COMMONS-DECAY/1.0", policy_digest
  epoch_origin_unix_s, tick_seconds=60, clock_policy_id
  coefficient_num, coefficient_scale=2^64, recurrence_id
  last_epoch, index_raw, total_private_shares
  commons_allocation_num, residual_policy_id
  min_supported_index, max_supported_epoch, integer_bounds
  predecessor_checkpoint, authenticated_authority_context
# Shares, atomic units, seconds, epochs and numerator units differ.
# Encode large integers losslessly; no JSON Number coercion.
```

| Reference quantity | Exact value |
| --- | --- |
| Q / alpha_num | 18446744073709551616 / 18446742669847803383 |
| I at epoch 21,600 / 43,200 | 18416445568497552058 / 18386196828133723619 |
| P atoms / asset exponent | 1000000000 / 6 |
| Buyer shares / conservative seller lien | 1003293082 / 3303927 |
| Exact minimum lien / R_ref numerator | 3303926 / 18507490714577291213654720512 |
| Day30 Commons whole atoms / fraction | 3303925 / 17386086114155768173 over Q |
| Unix second 1797206400 / economic epoch | 29953440 at tick60 and origin0; never send seconds as epoch counts. |

The vector uses I0=Q at a declared example lock origin and conservative lien funding. At day30, seller-fault restoration transfers 3303926 lien shares; one unused share remains. The buyer receives at least the exact original reference, with a bounded fractional excess.

The v5.5 accounting review reports intermediate numerators and 15 arithmetic-model checks. They address arithmetic only. Ledger implementation, production parsing and formal verification require separate evidence. \[[373](references.md#ref-373)\]

<a id="page-647"></a>

## Appendix BC.2 / decisive index and conservation fixtures

<sub>[PDF page 647](wwaa-master-specification-v5.6.1.pdf#page=669) · section key `v55_index_fixtures`</sub>

The implementation must demonstrate the same admitted semantics across lifecycle, arithmetic and time boundaries.

| Fixture | Required result |
| --- | --- |
| IDX-T01 / private state permutations | Move identical backing through wallets, holds, disputes, warranties and bonds. Total shares and elapsed base decay match the idle comparator. |
| IDX-T02 / split, merge and read | Split into many small accounts, query balances and merge them. No read creates collector revenue or destroys still-owned fractional backing. |
| IDX-T03 / checkpoint and skip | Different replay chunk boundaries produce the canonical index. A one-floor power shortcut with a different result is rejected. |
| IDX-T04 / global collection | Epoch advancement and actual private/exempt conversions conserve S\*I+C_num exactly, including residuals and changes to S. |
| IDX-T05 / protected floor | Ceiling-funded shares meet P through guaranteed J. Exact reference restitution fits the exclusive lien and returns unused backing. |
| IDX-T06 / renewed funding lots | Extend with new funding at another index. Preserve prior loss/reference; no reset, double allocation or hidden source funds the extension. |
| IDX-T07 / schedule acceleration | A proposed rate change would breach an accepted J. Refuse it for that obligation absent prior funded protection or an authorized equivalent transition. |
| IDX-T08 / bounds and precision | Maximum values, near-zero index, exhausted precision and scale changes fail safely or follow a qualified exact continuation; no clamp creates a shelter. |
| IDX-T09 / offline epoch authority | Stale clocks, seconds-as-epochs, expired certificates and conflicting allocations cannot increase spendable value or erase unresolved holds. |
| IDX-T10 / legacy or coupon return | A private legacy exemption or reused/refundable decay credit fails the claimed scope. Program payments retain separate authority and source attribution. |

These are proposed release fixtures. The accompanying Python arithmetic model exercises a subset of the equations and boundary examples; it does not execute live multi-node recovery, concurrency, adjudication or production currency operations. \[[373](references.md#ref-373)\]

[← Appendix BB — Integrated resilience](appendix-bb-integrated-resilience.md) · [Contents](README.md) · [Appendix BD — Hold contracts and lifecycle →](appendix-bd-hold-contracts-and-lifecycle.md)
