# How a receiver decides what to accept

A sender can use the reference SDK, build its own client, or send the wire record directly. The receiver's decision must be the same. This is an application of [CORE-09 and proposed CORE-101](../docs/v5.6.2/wwaa-master-specification-v5.6.2.md#page-37a) to a selected peer implementation. It adds no message field, new identity system or global deny list. Profile versions and previously accepted obligations stay in force.

[Proposed CORE-102](../docs/proposals/temporal-standing/README.md) distinguishes PRESERVED, DEFEATED and UNRESOLVED at each consequential boundary. Apply that decision before enabling any new effect, including through retries. Recovery of a previous result does not authorize disclosure or certify that the result is still current. See the [local receiver experiments](STANDING.md).

For a queued or delegated action, see the [downstream evidence study](DOWNSTREAM.md). A receipt can establish local acceptance without establishing completion at the next owner. Even a negative disposition for this attempt cannot retire an earlier instruction that escaped.

## Before accepting an action

1. Select the local profile, permitted message types, receiver, domain and effect from trusted configuration. Parse a single record using the negotiated rules. Reject unsupported critical semantics. Preserve the original approved status and remedy paths for an older operation.
2. Get current authority from the appropriate source. Verify the exact payload, purpose, signer, key membership, audience, epoch, validity and applicable writer fence. Missing or stale required evidence means wait and refresh. A signature attests to particular bytes under a key. It does not attest to every action that key holder has taken.
3. Enforce resource and use constraints where the effect is admitted. A peer may record an unpromoted Episode. Promotion, disclosure, a booking, a payout and its reversal each require their own authority. Receiving a correctly signed observation cannot make the observer a payment owner.
4. Remember the nonce only after the relevant freshness and scope checks. Enforce effect identity at the durable owner as well. A consumed nonce cannot prove that the handler committed. On lost acknowledgement, query the original operation. Keep exposure until sufficient owner evidence arrives. Do not turn an unavailable dependency into a new operation.
5. Bind receipts to the specific event, accepted terms and permitted view. Separate a statement's authenticity, completeness of a presented history, current authorization and the actual external outcome. Preserve contradictions and suspend only dependent automation. Keep safe status, appeal and recovery paths available.

[The WWAA evidence lifecycle](../docs/v5.6.2/wwaa-master-specification-v5.6.2.md#page-601) and [commerce closure](../docs/v5.6.2/wwaa-master-specification-v5.6.2.md#page-735a) specify distinct uses of evidence. Related engineering references include [HTTP Message Signatures §7.2](https://www.rfc-editor.org/rfc/rfc9421.html#section-7.2) and the [Agent Receipts draft §7](https://github.com/agent-receipts/obsigna/blob/ebe907259b19de0be688311a2e95cb77e1f23ae8/spec/v0.7.0/spec.md#L460-L714). Neither is a WWAA runtime dependency.

## Direct checks

The [peer fixtures](https://github.com/worldwideagent/wwaa-poc/blob/eb8b146298f9525a88e5c25ba90430d67b755183/tests/protocol/node/test_r2_memory_border_owner_housekeeping.py) use disposable delegate keys and a receiver-side status fixture. They reach the [peer listener](https://github.com/worldwideagent/wwaa-poc/blob/eb8b146298f9525a88e5c25ba90430d67b755183/protocol/wwaa_services/agent_node/runtime/border_intake.py) without asking the public SDK for permission.

| Presented to a fresh receiver | Required observation |
| --- | --- |
| Valid signature from another execution domain | Refuse before admission |
| Superseded writer under the same key | Refuse the old fence |
| Live writer required but absent in the signed message | Refuse the missing fence |
| Authenticated discovery request on an unrelated channel | Refuse the channel and type combination |
| Corrected message using the same operation and unused nonce | Confirm the discovery operation once |
| Duplicate of an admitted message | Refuse replay and retain the original result |

In the [earlier receiver review](FINDINGS.md), all four negative cases reached admission before the repair and were refused afterwards. The [standalone peer check](CHECKS.md) requires every named case. The combined gate also checks the sender separately. A sender pass cannot compensate for any missing receiver case.

## Limits of the claim

This simulated peer trusts its local status service to supply the correct account view for a verified checkpoint. It has no separate per-account inclusion proof. The tests cover signed discovery admission at that snapshot. They do not prove remote ledger behavior, global key custody, resistance to a dishonest checkpoint authority, or universal revocation at every replica.

A locally signed checkpoint cannot prove that a remote processor will refuse a late capture. Only an authority able to exclude that action can supply finality. If that authority remains silent indefinitely, dependent automation must also wait indefinitely unless an authorized alternative resolves the exposure. A successful refund cannot erase a past charge. An attestation that an agent complied on a previous request grants no future permission.

For an operator, keep automatic replacement disabled wherever current writer fencing, independent effect closure or final remote admission cannot be established. This leaves observation and authorized recovery available. The starter SDK's helper functions are optional and carry no network privilege.
