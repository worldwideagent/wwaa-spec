---

# Chapter 34 — Fork conservation and inter-branch continuity

[← Chapter 33 — Scoped attestations and community policy](33-scoped-attestations-and-community-policy.md#page-400) · [Contents](README.md#contents) · [Chapter 35 — From a bounded workflow to the mesh →](35-from-a-bounded-workflow-to-the-mesh.md#page-443)

<a id="page-420"></a>

## Fork profiles / fit them to the existing owners

<sub>[PDF page 420](../wwaa-master-specification-v5.6.3.pdf#page=484) · section key `fork_ecosystem_scope`</sub>

A branch transition is an explicit change of execution and reliance context, with one authority per resource and durable evidence across the change.

| Existing owner / profile | Added responsibility | Boundary that survives |
| --- | --- | --- |
| SPINE / FORK-GUARD | Ancestor checkpoints, source revisions, branch descriptors and allocation/handover evidence. | Immutable historical branches do not independently mint principal or promote competing current State. |
| WWAP / signature and IBC profiles | Canonical branch context, peer/client negotiation, packet formats, rights/import references and status. | Proof acceptance does not authorize use, money movement or constitutional validity. |
| VOUCH / FORK-GUARD and IBC | Ancestor entitlements, encumbrances, allocation receipts, source obligations, settlement and recovery. | Per-asset conservation, original operations, actual reserves and CLEAR fences. |
| Commerce / REALITY-LOCK | Asset/right handover, continuing care/service plans and scoped dispute processes. | Actual title/custody, recipient preferences, provider duties and review authority. |
| WWAAA / STREETS | Authorized anchor preferences, ClaimAndSpend orchestration, private migration and recovery display. | No new universal key; no silent disclosure, changed liability or unfunded fee. |
| ROUTE / EigenVouch / domain services | Peer discovery, locally scoped appraisal and reuse of permitted historical evidence. | No global branch reputation, automatic validator privileges or fabricated execution quality. |

> **FOUR DIFFERENT KINDS OF BRANCH**
>
> A SPINE evidence branch records history; a partition certificate delegates bounded offline work; a sovereign enclave sets local policy; a ledger fork changes execution/asset context. They may reference one another, but their permissions, conservation rules and finality are not interchangeable.

The three proposed 0.1 profiles and WWAA-SIG-v2 require explicit capability negotiation. They are optional additions to P1, not a requirement for a native KNC asset, a single public consensus chain, custom circuits or a constitutional amendment.

<a id="page-421"></a>

## FORK-GUARD / preserve claims across a branch transition

<sub>[PDF page 421](../wwaa-master-specification-v5.6.3.pdf#page=485) · section key `fork_guard_scope`</sub>

An interoperable split changes the execution domain; it cannot silently duplicate accepted assets or extinguish the duties already attached to them.

WWAA-FORK-GUARD/0.1 is an optional protocol profile under the existing owners. It defines authenticated branch domains, conserved allocation of an agreed ancestor entitlement, and recovery of user-facing claim operations. WWAP carries branch and transition records; VOUCH owns money and reservations; service authorities retain their obligations. A SPINE evidence branch, an offline partition certificate and a new asset-ledger domain are different objects. \[[319](references.md#ref-319)\]

| Boundary | Required interpretation |
| --- | --- |
| Accepted ancestor | A named authority and finality profile identify the precise snapshot and asset obligations being migrated. A root copied from a public archive does not grant control of the represented funds. |
| Participating branch | A branch descriptor and negotiated protocol profiles establish the domain a counterparty accepts. Compatibility is scoped to the actual asset, service and verification policy. |
| Conserved principal | An existing asset entitlement is allocated once under a shared authority or a frozen disjoint plan. A different issuer or a new speculative branch asset has a different asset_id. |
| Surviving duties | Escrows, prepared operations, wages, royalties, warranty claims, care funding and rights keep their accepted terms and actual authorities through migration. |

**FRK-001:** implementations MUST distinguish evidence branching, partitioned execution and ledger/asset migration; this optional profile MUST NOT impose a global blockchain, native KNC asset or new identity gate on the Lean Core. **FRK-002:** an accepted fork manifest MUST bind the ancestor checkpoint, authority/finality policy, participating branch descriptors, asset registry and supported migration contracts.

**FRK-003:** conservation claims MUST name the exact asset, entitlement set, authoritative books and admitted descendants. They MUST NOT claim to stop arbitrary outsiders from copying state or issuing unrelated assets. **FRK-004:** branch admission or rejection MUST NOT erase protected payables, accepted claims, evidence rights or recovery paths; a protocol compatibility decision is not an authority to confiscate unrelated resources.

> **WHAT IS CONSERVED**
>
> The proposed invariant concerns a recognized asset claim, not its market price, purchasing power, token ticker or every byte-copy of a ledger. A source snapshot and a foreign representation are not automatically two independently spendable instances of the same principal.

A hard fork alone cannot guarantee new spendable value. The protocol can define what participating authorities recognize; it cannot compel non-participants or make two branch currencies economically identical.

<a id="page-422"></a>

## WWAA-SIG-v2 / bind the expected execution domain

<sub>[PDF page 422](../wwaa-master-specification-v5.6.3.pdf#page=486) · section key `fork_signature_domains`</sub>

Domain separation rejects a signature in the wrong context only when the verifier checks the context it actually intended to accept.

| Signed binding | Proposed meaning |
| --- | --- |
| Branch identity | Digest a canonical descriptor containing genesis_id, parent_branch_id, fork checkpoint, a prior fork_event_id, unique descriptor nonce and rule/profile digest. A protocol-policy change is one input; identical policy text alone is not a unique branch name. |
| Execution context | Bind signature-profile/version, genesis_id, branch_id, fork transition/epoch reference, authority, purpose/tx_scope, audience and supported algorithm identifiers. Compare these with locally authenticated expected values. |
| Actual action | Bind canonical payload bytes or their exact digest, original operation, nonce/sequence, resources, assets, beneficiary, accepted terms and validity/fence rules. A protected context cannot compensate for an unsigned recipient or amount. |
| Historical evidence | An old source signature can remain verifiable in its original domain. Cross-branch import wraps that evidence in a separately authorized destination operation; it does not reinterpret the old signature as destination spending authority. |

**FRK-005:** derive branch IDs and execution_domain_digest from versioned, unambiguous canonical preimages with a collision-resistant pinned hash and unique creation inputs. Signatures/acceptances over that descriptor follow its digest; they cannot be included in their own preimage. **FRK-006:** every supported signed mandate, financial lock, vote or PoPE effect MUST bind its expected domain, purpose, authority, actual payload and replay identity.

**FRK-007:** verification MUST compare authenticated expected context, not merely accept the caller’s stated context. Reject unknown critical profiles and purpose, branch, audience or algorithm substitution. **FRK-008:** retain original-domain evidence and explicit upgrade/legacy verification rules; new executable permissions require the appropriate current-domain authority.

**FRK-009:** qualify canonicalization and signature vectors independently across implementations. Earlier SHA-256/Ed25519 envelopes remain legacy verification only for a v5.3 PQ admission. Chapter 36 governs the selected fresh target and explicit migration. Other hashes, prehash modes and proof systems need exact negotiated vectors.

RFC 8785 defines a canonical JSON representation and JWS defines a secured envelope; neither defines the WWAA branch policy. Keep bounded monetary integers as canonical decimal strings, and specify every encoding and domain label. Raw concatenation of variable-length fields is not the proposed preimage format. \[[13](references.md#ref-13), [14](references.md#ref-14)\]

> Crypto scope: legacy remains legacy; Chapters 36/38 govern selected assurance and migration.

<a id="page-423"></a>

## Ancestor snapshot / separate principal from encumbrances

<sub>[PDF page 423](../wwaa-master-specification-v5.6.3.pdf#page=487) · section key `fork_ancestor_snapshot`</sub>

The AncestorVaultTree is a commitment to an authorized migration inventory, not a second bank account created by hashing the first.

| Snapshot class | Treatment at the transition |
| --- | --- |
| Free eligible principal | Record an owner-authorized per-asset entitlement and the quantity actually available for branch allocation. Custodial, account and beneficiary authority can differ. |
| Escrow, warranty and pledged cover | Retain the original reservation owner, beneficiary, claim horizon and priorities. A branch copy cannot spend or pledge the same collateral again. |
| Prepared or UNKNOWN operation | Keep the original operation, durable decision and uncertain effect encumbered. Migration does not imply ABORT, a refund or permission to retry under a new ID. |
| Royalties, wages and care resources | Preserve payable ownership, earmarks, restricted funds and accepted service liabilities. A general principal key cannot redirect assets controlled by another right or program authority. |
| Evidence and physical records | Copy only authorized observations/commitments and preserve lineage. Physical custody, resource rights and support decisions need their own handover plans and do not become monetary principal. |

**FRK-010:** snapshot construction MUST reconcile the selected authority journal and accepted finality, verify completeness for its declared scope, and publish typed entitlement/encumbrance classes. A Merkle inclusion proof alone MUST NOT establish available balance or authority to move it.

**FRK-011:** freeze only the rights governed by the accepted migration plan, with a precise admission boundary and treatment of in-flight operations. **FRK-012:** encumbered, prepared, disputed and unknown quantities MUST remain protected until their real owners authorize a disposition under existing terms; snapshot duplication cannot multiply reservations or release them.

**FRK-013:** attach obligations, grants and protected program restrictions to their actual owners and agreed successor plans; migration MUST NOT strip upstream rights or strand an already accepted claim. **FRK-014:** bind prior physical_handover_plan_digest and continuity_allocation_plan_digest where applicable, preserving separate resource, service, eligibility and money decisions.

> **DECLARED COMPLETENESS**
>
> A proof that one account leaf exists says nothing about omitted pending withdrawals, a shared guarantee pool, an unpaid creator obligation or a private encumbrance. The authoritative reconciliation and accepted scope must establish which quantities are actually free.

A practical baseline can use an ACID VOUCH book with a signed checkpoint and explicit allocation service. Distributed finality, private completeness proofs and inter-branch validation are additional qualified deployments; the snapshot label does not supply them.

<a id="page-424"></a>

## Principal allocation / one serialized entitlement budget

<sub>[PDF page 424](../wwaa-master-specification-v5.6.3.pdf#page=488) · section key `fork_principal_allocator`</sub>

**Proposed v5.6.1 application** · [438a / Carry authority across a change of domain](#page-438a)

Exchanging finalized nullifier roots after both branches have paid is detection after the fact, not prevention of the conflicting payments.

> **THE SIMULTANEOUS-CLAIM COUNTEREXAMPLE**
>
> A 100-unit ancestor entitlement is visible on A and B. While isolated, both accept a claim for all 100 against their current empty spent set. Each local proof can be valid. Later nullifier-root exchange discovers 200 units of accepted claims against 100 units of funding; it cannot undo an already delivered service.

| Qualified allocation mode | Conservation boundary |
| --- | --- |
| Shared ancestor allocator | One accepted linearizable allocation authority/finalizer durably consumes the per-asset budget and issues destination-specific certificates. It can be replicated under a qualified consistency model; unavailable finalization leaves the claim pending. |
| Frozen disjoint allocation | Before independent execution, the real owner commits non-overlapping destination quantities/rights whose sum stays within the ancestor entitlement. Each destination enforces its own allocation once; resizing requires an authorized reconciled transfer. |
| Nullifier / certificate index | Supports deduplication under the chosen owner and authenticated namespace. An arbitrary slice_index, new key, new branch or fresh proof cannot create another allowance. Cross-branch observations do not replace the allocator. |

**FRK-015:** the profile MUST identify a qualified serialization or preallocation authority covering all competing claims on each entitlement. **FRK-016:** that owner MUST atomically enforce per-asset bounds, original-operation/body binding, destination scope and monotonic allocation state; a nullifier alone is insufficient.

**FRK-017:** for each eligible ancestor entitlement P, maintain disjoint buckets U + R + C = P: U is unallocated, R is reserved without final disposition, and C is net committed disposition, including separately authorized retirement or charges. Count original principal once, not every later transfer. Use the same asset/exponent and bounded integer units. Only a confirmed authorized release or return can restore availability; existing carrying terms remain explicit.

**FRK-018:** descendant forks MUST inherit the unspent allocation or subgrant actually owned, never recreate the full ancestor P. **FRK-019:** if required finalization, spent-state knowledge or exclusion of competing claims is unavailable, return PENDING/UNAVAILABLE or use already disjoint rights; MUST NOT expose speculative principal as final spendable funds.

Example: from P=100, issue A=70 and B=30 once. A later child of A may receive at most the rights transferred out of A's 70; the lineage budget is not 100+70+30. The partition/consistency trade-off follows the scoped model behind the existing RES profile. \[[314](references.md#ref-314)\]

<a id="page-425"></a>

## ClaimAndSpend / one user intent, recoverable stages

<sub>[PDF page 425](../wwaa-master-specification-v5.6.3.pdf#page=489) · section key `fork_claim_and_spend`</sub>

**Proposed v5.6.1 application** · [438a / Carry authority across a change of domain](#page-438a)

A wallet can hide mechanical complexity while retaining the distinct source allocation, destination credit and final payment states.

| Stage | Durable result / recovery |
| --- | --- |
| Authorize intent | The holder or properly scoped delegate selects destination, beneficiary, asset and maximum all-in cost under a current mandate. Bind the original operation and accepted migration policy. |
| Reserve and allocate | The ancestor owner serializes the actual budget, commits the disposition and emits one destination-bound allocation certificate. A lost response is recovered from the same operation journal. |
| Activate at destination | IBC authenticates the accepted source proof/certificate. The destination owner consumes that certificate once and durably records the credit under its defined asset representation; it emits an activation receipt. |
| Pay the merchant or care service | The destination applies the authorized payment and its own reserve/settlement rules. A successful allocation does not prove that this payment happened or that the service was delivered. |
| Retry, cancel or redirect | Resume the original stages. Return or redirect principal only after authenticated destination non-use/cancellation fencing or a confirmed return under the transfer profile; a timeout is not proof of non-use. |

**FRK-020:** ClaimAndSpend MUST bind one immutable intent to linked allocation, activation and spend operations. A single UI action MUST NOT be advertised as cross-authority atomicity. A same-book atomic transaction is permitted only when the actual owner can perform the complete effect under its tested authority model.

**FRK-021:** destination activation MUST enforce certificate-consumption uniqueness, payload/destination equality and original-operation guards in the same durable transition as credit. The IBC inbox has separate transport deduplication; a new channel or relayer cannot reactivate the entitlement.

**FRK-022:** preserve UNKNOWN/PENDING outcomes and original identities across crashes, key changes and client migration; neither an absent acknowledgement nor a local expiry releases source encumbrance. **FRK-023:** a reversal/return MUST bind actual authority and confirmed effect state; append compensating history without deleting an effective allocation or payment.

**FRK-024:** fees, sponsor subsidies, destination asset representations, conversion and merchant settlement MUST remain explicit and funded. One asset's source principal cannot be renamed into a different branch's native money without its accepted transfer/conversion contract.

The ordinary cross-owner path is a recoverable workflow with durable acknowledgements. A stronger atomic-commit profile needs its own participants, decision authority and failure assumptions; distributed transaction commit does not arise from bundling proofs in one request. \[[178](references.md#ref-178)\]

<a id="page-426"></a>

## Default anchors / assisted migration without silent control

<sub>[PDF page 426](../wwaa-master-specification-v5.6.3.pdf#page=490) · section key `fork_anchor_access`</sub>

Continuity can reduce the burden on a participant without giving the dispatcher ownership of that participant's assets or branch choice.

| Policy element | Required limit |
| --- | --- |
| DefaultAnchorPolicy | An authorized holder policy can specify preferred/allowed destination domains, selection conditions, fallback, disclosures and all-in limits. A care dispatcher or guild can recommend a route; recommendation is not signing authority. |
| Assisted or guardian use | Use the existing scoped support/guardian decision and conflict/recovery rules. A branch preference cannot silently change the recipient's eligibility, provider choice, disclosure permissions or program-funding priority. |
| 180-epoch transition example | Pin the epoch authority, start/end checkpoints and wall-clock interpretation, including stalls and cadence changes. This is an offered migration-service window, not a universal timeout on ownership. |
| Late and passive accounts | Preserve the underlying claim and an accessible recovery path. Ongoing witness/status/archive service has actual retention, succession and funding obligations; permanent free instant clearing is not assumed. |
| Quote or routing change | An existing mandate may authorize bounded automatic routing. A new branch, recipient, asset, fee or disclosure outside it requires the applicable approval; do not infer consent from a terminal hint or care enrollment. |

**FRK-025:** a default anchor MUST derive from holder or properly scoped delegated authority and be inspectable, replaceable and recoverable. Care/guild quorum preference alone MUST NOT move principal or expand disclosure.

**FRK-026:** migration windows MUST specify their clock/epoch semantics and service commitments. The illustrative 180-epoch sunset MUST NOT itself confiscate unallocated principal, erase an accepted claim or cancel enduring support.

**FRK-027:** promised fee-free or long-lived assisted claiming MUST identify the funded sponsor, available service capacity, retention/succession plan and shortfall behavior; do not shift hidden charges or unfunded obligations to recipients or providers.

**FRK-028:** release MUST exercise replay, allocation races, nested branches, ambiguous acknowledgements, delegated consent, late claims and protected-care recovery using the FRK fixtures. Keep source claim, destination payment, actual service and support eligibility separately visible even when the client presents one action.

The user-facing goal is continuity with bounded authorization. It does not require manual key splitting on every transaction, a compulsory biological credential, an automatic choice by a dispatcher, or a guarantee that any disconnected branch can spend a shared balance. \[[319](references.md#ref-319)\]

<a id="page-427"></a>

## Conservation / one ancestor budget across descendants

<sub>[PDF page 427](../wwaa-master-specification-v5.6.3.pdf#page=491) · section key `fork_allocation_picture`</sub>

Illustration in one registered asset: 10,000 units comprise 2,000 protected units and 8,000 eligible free units.

<a id="figure-33"></a>

**[View figure in the PDF](../wwaa-master-specification-v5.6.3.pdf#page=491)** · Figure 33. An accepted allocation authority or frozen disjoint plan assigns the free entitlement once. Historical records may exist on both branches; the protected 2,000-unit reserve remains owned and encumbered once. A missing acknowledgement leaves the dependent action pending.

**Text in the figure**

- Accepted ancestor snapshot / 10,000 units
- One asset registry, entitlement owner and snapshot context
- Protected / 2,000 units
- Existing reserve and obligations Retain their owner and terms
- Allocate eligible free principal / 8,000
- One accepted allocation history or disjoint plan Original operation and owner fence
- Branch A / 5,600 free units
- 70% of the free entitlement Activate only with a qualified owner receipt
- Branch B / 2,400 free units
- 30% of the free entitlement Descendants cannot reset this budget

| Event | Required result |
| --- | --- |
| Accepted 70/30 split of the free entitlement | Branch A receives 5,600 and Branch B 2,400. Together with the separately protected 2,000, the accounted ancestor principal is 10,000. |
| Both branches ask for the full 8,000 | The authority cannot finalize both. Root exchange after two independent local acceptances would be too late to establish conservation. |
| Branch B forks again or invents a new slice index | Its descendants inherit only the remaining assigned 2,400 under the accepted authority and original operation history. Another label supplies no new ancestor budget. |
| A destination credit or spend times out | Retain source allocation, owner fences and UNKNOWN operation state. Prove non-effect or reconcile the original operation before reallocation. |

This is accounting under accepted asset authority. It does not prohibit an unrelated system from copying a database or selling a different token. The reserve is not counted both as a guarantor's free balance and a second branch's spendable claim.

<a id="page-428"></a>

## WWAA-IBC / authenticate the other branch and its scope

<sub>[PDF page 428](../wwaa-master-specification-v5.6.3.pdf#page=492) · section key `fork_ibc_scope`</sub>

WWAA-IBC/0.1 is an optional exchange profile under WWAP and VOUCH. Its proposed name does not claim compatibility with another IBC implementation.

The official ICS client model separates a trusted consensus state, an update-validity predicate and misbehaviour handling. It can represent different consensus systems, including a single signing process; a light client does not necessarily execute the remote state machine. WWAA adopts that separation as a design precedent and must qualify each actual adapter. \[[320](references.md#ref-320)\]

| Required binding | What the receiver must know |
| --- | --- |
| Source client and checkpoint | Authenticated source domain and authority, client type/version, trusted checkpoint, height/epoch and finality policy. A network address or a self-declared branch ID is not a trust root. |
| Update and fault model | Permitted key/validator transitions, trust or expiry window where applicable, rollback/equivocation rules and the evidence needed to advance the client. Different source systems can require different models. |
| Destination and application | The accepted peer/channel epoch, destination service, payload type, rights and resource owner. A valid remote message can still be inadmissible for this local action. |
| Failure and recovery | Typed stale, unsupported, disputed, frozen and unavailable states. Recovery uses an accepted authority and explicit successor binding; resetting a client cannot erase packet or obligation history. |

**IBC-001:** each enabled peer MUST have a pinned client, source-domain and finality profile with authenticated initial state. **IBC-002:** updates MUST verify expected authority, predecessor/checkpoint continuity and the profile's time/fault conditions before admitting a commitment root.

**IBC-003:** a changed client, verifier, source rule set or finality model MUST be negotiated as an explicit versioned transition; an unrecognized required rule cannot be silently dropped. **IBC-004:** verified equivocation or expired trust MUST produce the declared scoped suspension/recovery state, preserving original messages, claims and pending resource holds.

> **FINALITY IS A SEPARATE CLAIM**
>
> Two state transitions can each satisfy their arithmetic rules while belonging to competing histories. A transition proof alone does not choose the canonical history. The selected source authority/finality model and FORK-GUARD allocation owner remain necessary.

<a id="page-429"></a>

## Transition validity / prove the selected relation

<sub>[PDF page 429](../wwaa-master-specification-v5.6.3.pdf#page=493) · section key `fork_ibc_proofs`</sub>

A proof can establish compliance with a precisely encoded protocol rule set over committed inputs. It does not establish lawfulness or every fact outside that relation.

| Proof component | Required qualification |
| --- | --- |
| Public statement | Source domain, accepted prior checkpoint/root, resulting root, exact execution/rule-set digest, verifier/program version, message/obligation commitments and the checkpoint interval. Bind every input used by the claimed guarantee. |
| Executed relation | Recompute the declared transition rules, accepted royalty allocations, inherited hold/claim transitions and resource constraints from sufficient authenticated inputs. A proof of one outbox leaf cannot certify every epoch transition. |
| External observations | Sensor events, issuer assertions, prices and actuarial inputs retain their evidence classes and authorities. Proving that a rule consumed an assertion does not prove the assertion is true. |
| Soundness and operation | Pin cryptographic assumptions, setup if any, verifier implementation, resource limits and recursive composition. Test invalid witnesses, verifier upgrades, omitted inputs and failure recovery. |

**IBC-005:** an advertised transition-validity proof MUST specify its complete statement, relation, witness scope and verification procedure. **IBC-006:** acceptance MUST bind that relation to the authenticated source checkpoint and selected finality policy; a valid proof against an unrelated or obsolete rule set MUST fail.

**IBC-007:** proof success MUST NOT be represented as physical truth, available bytes, future liquidity, guaranteed endowment solvency or universal peer acceptance. **IBC-008:** unsupported proofs MUST remain unsupported; a separately selected signed/light-client mode must disclose its actual trust assumptions and requires renewed consent when it changes the accepted guarantee.

The original STARK work formalizes computational integrity through a relation between a public statement and a witness. It supplies cryptographic precedent, not a completed WWAA epoch verifier. A succinct proof can still require costly proving, complete inputs and an available archive. \[[323](references.md#ref-323)\]

P1 does not require a custom circuit or ZK-STARK. Start with a declared authenticated source and the existing signed-record path. Add a validity-proof profile only after its exact implementation, independent vectors, cost and failure model are qualified. The proof covers only protocol transition validity. \[[319](references.md#ref-319)\]

<a id="page-430"></a>

## Packet delivery / one message, one authorized effect

<sub>[PDF page 430](../wwaa-master-specification-v5.6.3.pdf#page=494) · section key `fork_ibc_packets`</sub>

**Proposed v5.6.1 application** · [438a / Carry authority across a change of domain](#page-438a)

Relaying an authenticated commitment is different from executing its payload or settling its money.

| Stage | Durable state and decision |
| --- | --- |
| Source acceptance | Record one accepted operation, its payload, source obligation/resource binding and outbox commitment in the owning local transaction. Relayers can copy this packet; they cannot create another entitlement. |
| Destination admission | Verify the source client/root, inclusion and expected domains/service/channel epoch. Check the exact payload digest, rights, deadline and original operation before committing a receive record. |
| Application effect | The actual local service or VOUCH owner applies its authorized transition and emits its own outcome. A transport receipt can acknowledge bytes without claiming payment or delivery. |
| Acknowledgement / timeout | Return a proof-bound typed outcome. Release or refund only when the selected protocol proves non-execution or authorizes a compensating remedy; a missing ACK or local timer is insufficient. |

**IBC-009:** packets MUST bind source/destination domain digests, source authority, destination service, channel ID/epoch, sequence, payload digest and original_operation_id. Required deadlines, ordering and application profile MUST be explicit. Payloads MUST retain disclosure/compartment rules; a commitment grants no right to export private DAG or care data.

**IBC-010:** receive processing MUST enforce unique packet consumption and application idempotency with its local effect or durable recoverable dispatch. A retry returns the recorded outcome; the same identity with different bytes conflicts. Cross-channel aliases cannot consume an allocation certificate or source obligation twice.

**IBC-011:** transport, application and financial acknowledgements MUST retain distinct meanings. **IBC-012:** timeout, close, upgrade and retry MUST preserve IN_DOUBT/UNKNOWN effects until authoritative non-execution, completion or a valid remedy is established. A reorg or compromised client enters the accepted recovery path; it does not rewrite a completed external payment.

ICS channel semantics distinguish packet commitments, receive/acknowledgement handling and timeout proofs over independent state machines. That precedent motivates these requirements; WWAA must pin an actual protocol version, application mapping and conformance vectors before claiming interoperability. \[[321](references.md#ref-321)\]

For an ANCESTOR_ALLOCATION payload, the certificate comes from FORK-GUARD's accepted allocator. Packet authentication never substitutes for that owner's atomic source budget or destination_activation_receipt. The certificate remains bound to its specified branch, beneficiary and asset.

<a id="page-431"></a>

## Royalty outbox / preserve the payable across the border

<sub>[PDF page 431](../wwaa-master-specification-v5.6.3.pdf#page=495) · section key `fork_ibc_royalty_outbox`</sub>

**Proposed v5.6.1 application** · [438a / Carry authority across a change of domain](#page-438a)

A branch transition changes the route to a beneficiary; it does not erase accepted upstream terms or manufacture spendable destination currency.

| Source-to-destination record | Conservation boundary |
| --- | --- |
| Accepted use and allocation | Bind the actual service/use receipt, immutable SPINE-BOM revision, royalty_policy_digest, terms, beneficiaries and typed asset. Preserve the publisher's accepted percentages, caps, exemptions and rights. |
| Source payable and outbox | In one owning local transaction, record the earned obligation, reserve its required funds and append the packet commitment. The outbox is a delivery record for that obligation, not another balance. |
| Destination receipt | Record a claim, pending settlement or qualified backed representation with its exact status. Native local funds become spendable only when the actual asset owner has made the accepted funded transition. |
| Payout and adjustment | Retain source obligation, packet, beneficiary, rail operation and destination journal links. Partial payout, reversal, fee or remedy is a new authorized event; it cannot trigger another full debit. |

**IBC-013:** inherited and imported dependencies MUST retain their accepted commercial and rights terms; branch membership alone cannot remove an upstream payable or impose a new universal royalty percentage. **IBC-014:** each royalty outbox entry MUST bind one admitted obligation slice and actual source reservation/settlement authority, with local atomicity and original-operation recovery.

**IBC-015:** a destination MUST NOT credit unbacked native money merely from a header or membership proof. Any voucher, receivable, custody claim or converted asset MUST have its own registry identity, backing/redemption conditions and accounting. **IBC-016:** dispatch, acknowledgement, maturity, settlement and payout MUST remain separately recoverable, with finite fees and no double posting across routes.

> **PARTITION DOES NOT EXTINGUISH THE DEBT**
>
> A disconnected or suspended recipient branch can leave a valid royalty payable pending under its terms. Keep the beneficiary's claim and funded recovery path. Redirecting funds, changing the asset or using another payout destination requires actual authority; the relay cannot choose on the creator's behalf.

This is a rail-agnostic VOUCH extension. The sketch's B-to-A outbox can be implemented over an accepted ledger/bridge arrangement; neither a native KNC asset nor a global public blockchain is required for ordinary P1 exchange.

<a id="page-432"></a>

## Foreign BOM stubs / import evidence and the actual rights

<sub>[PDF page 432](../wwaa-master-specification-v5.6.3.pdf#page=496) · section key `fork_ibc_foreign_bom`</sub>

A shared ancestor commitment preserves an as-of reference. It does not guarantee that every branch possesses all private source bytes or identical current grants.

| Imported binding | Required meaning |
| --- | --- |
| Origin identity and revision | Use an origin-domain-qualified object/revision identity, checkpoint and commitment path. Preserve lineage when a branch imports or mirrors it; a local alias must not create a new author or erase the source. |
| Rights and scarcity | Bind the accepted grant, intended use, scope, permitted derivatives/disclosure and source-rights closure. A limited edition, license seat or capacity reservation retains its actual issuing authority and consumed quota. |
| Royalty terms | Reference the exact accepted royalty/usage policy and beneficiary authority. Importing a proof does not create a license, require the knowledge template's allocation for every use, or authorize a new fee. |
| Current usability | Resolve permitted bytes or qualified confidential execution, status/as-of policy, retractions, delivery support and archival recovery. Old registration membership is not fresh status or availability. |

**IBC-017:** a ForeignBOMStub MUST bind its source domain, immutable revision, evidence/checkpoint scope and accepted import mapping. **IBC-018:** activation MUST verify required rights, source closure, scarcity/capacity authority and disclosure constraints independently of inclusion proof success.

**IBC-019:** importing or re-exporting a stub MUST preserve source obligations and original lineage without duplicating issuance rights, reservations or utilization charges. **IBC-020:** status/retraction propagation MUST name exact claims/revisions, trusted authority, as-of state and recovery cursors; unsupported or stale checks cannot be reported as current validity.

Pre-fork evidence can retain its original checkpoint and permitted disclosure. Post-fork work adds a new source-domain-qualified revision. Both remain subject to the applicable grant, accepted-use and accounting checks. An attribution repair, a factual retraction and a license termination remain distinct events with their existing SPINE/ORIGIN/RIGHTS semantics.

> **LIMIT OF THE ENFORCEMENT CLAIM**
>
> A compliant importer can be required to honor accepted rights and royalties. Registration cannot prevent an outside actor from copying accessible bytes, prove inventorship, or force an uncooperative branch to participate. Enforce the boundary the implementation actually controls.

<a id="page-433"></a>

## Clearing corridors / asset identity before netting

<sub>[PDF page 433](../wwaa-master-specification-v5.6.3.pdf#page=497) · section key `fork_ibc_netting`</sub>

Two branches using the name KNC do not automatically issue the same redeemable asset.

| Corridor case | Permitted settlement treatment |
| --- | --- |
| Same accepted asset | Verify asset ID/exponent, issuer/instrument and source-book ownership. Eligible matured reciprocal obligations may be netted under accepted set-off terms, mandates and CLEAR decision/reservation fences. |
| Qualified remote representation | Record the actual backing claim, custody, denomination trace, bridge path and redemption limits. A represented source asset is not necessarily the destination branch's native money. |
| Different branch instruments | Treat KNC-A and KNC-B as different assets unless the registry establishes otherwise. Accept a funded conversion quote with rate, fee, slippage, expiry and destination amount; do not subtract nominal token counts. |
| Illiquid or failed corridor | Keep the original obligation open or use an authorized partial/default/alternate-rail remedy. AMMs and market makers are optional liquidity providers with finite reserves and their own loss/finality assumptions. |

**IBC-021:** bilateral netting MUST be restricted to qualified compatible obligations of the same accepted asset and preserve creditor consent and actual discharge conditions. **IBC-022:** the shared source-book reservation MUST prevent the same claim entering two bridge batches, another CLEAR pool or a direct payout; PREPARED/IN_DOUBT state cannot expire into reuse.

**IBC-023:** conversion MUST bind two typed assets, a funded quote, maximum source debit, minimum accepted destination receipt, fee allocation, expiry and original provider operation. **IBC-024:** netting, conversion and payout MUST have distinct recovery states; unavailable liquidity or an UNKNOWN effect cannot be cured by minting the assumed destination proceeds.

Example: B owes A 100 USD while A owes B 60 USD under compatible matured terms. An accepted set-off can discharge 60 in each direction, leaving B owing A 40 USD. If the amounts are instead 100 KNC-B and 60 KNC-A, no 40-token residual follows without an accepted conversion and settlement arrangement.

ICS20 is a precedent for denomination tracing and escrow/burn/mint handling of source assets and their remote representations. Its fault and redemption model is specific to that application; a WWAA adapter must not relabel an arbitrary foreign instrument as local native money. \[[322](references.md#ref-322)\]

<a id="page-434"></a>

## Portable history / current authority and bounded repair

<sub>[PDF page 434](../wwaa-master-specification-v5.6.3.pdf#page=498) · section key `fork_ibc_history_status`</sub>

A source checkpoint can help preserve usable evidence while the receiver retains its own appraisal, access and effect authority.

| Cross-branch object | What carries; what must still be checked |
| --- | --- |
| PER and ZK-PER | Carry authorized issuer/holder bindings, original domain, epoch and measurement scope, proof profile, status policy and surviving rights. An accepted historical proof is evidence for a new decision, not automatic merit, validator weight, collateral relief or funded cover. |
| SPINE-ORIGIN correction | Carry the signed scoped observation/review outcome and exact affected references. Preserve attribution, factual withdrawal and license changes as distinct operations; apply the receiver's existing authorization and revalidation rules. |
| Status and control channels | Authenticate issuer scope and sequence/cursor, use bounded replay and priority budgets, and report missing peers/stale snapshots. Priority scheduling cannot create simultaneous delivery through a partition. |
| Suspension and recovery | Pause new exposure for the affected peer/client/application when its declared checks fail. Retain evidence, pending obligations, permitted withdrawal/remedy paths, care continuity and an explicit recovery or appeal route. |

**IBC-025:** portable history MUST retain its source/evidence class, metric population, original authority and proof/status limitations. Verification on another branch MUST NOT silently upgrade an issuer assertion into independently observed fact or an operational entitlement.

**IBC-026:** correction/revocation messages MUST come from the authority actually permitted for that object and bind scope, causal identity and current status generation. A shared genesis constant is not a universal signing, revocation or publication key.

**IBC-027:** synchronization MUST support authorized replay, expiry/freshness checks and explicit coverage gaps without promising instant global propagation. Unknown or withheld evidence remains unknown. **IBC-028:** quarantine MUST be scoped to actual receiver authority and the demonstrated fault; it MUST NOT erase earned payables, protected funds, existing support decisions or pending claims, or assert universal delisting.

> **CONTINUITY IS AN APPLICATION OBLIGATION**
>
> A transported custody decision still needs the REALITY-LOCK owner's accepted right, fence and handover. A Continuity outbox still needs actual HCE funds and service authorization. A ledger proof cannot replace a physical handoff, an eligibility decision or a funded care plan.

Adopt the profile prospectively and preserve earlier accepted terms. Recovery from client faults can require a newly authenticated checkpoint and authority decision; it is not an invisible reset of trusted history. These protocol operations introduce no constitutional amendment or ratification mechanism.

<a id="page-435"></a>

## Inter-branch royalties / evidence before spendable credit

<sub>[PDF page 435](../wwaa-master-specification-v5.6.3.pdf#page=499) · section key `fork_royalty_picture`</sub>

Source use, packet acceptance, destination receivable and actual settlement are distinct durable events.

<a id="figure-34"></a>

**[View figure in the PDF](../wwaa-master-specification-v5.6.3.pdf#page=499)** · Figure 34. The source records an admitted obligation/outbox; the destination verifies a supported packet. Qualified settlement supplies spendable value. Close the original obligation only to the extent actual settlement or authorized discharge/remedy satisfies it; a transport ACK alone is insufficient.

**Text in the figure**

- Source / admitted licensed use
- Grant and royalty terms Durable obligation + funded reserve Local outbox under original operation
- Destination / verified packet
- Pinned client and finality model Channel, sequence and replay guard Record evidence and receivable
- Qualified settlement
- Same-asset transfer or accepted FX Actual liquidity and owner acknowledgements UNKNOWN remains pending
- Reconcile / close original claim
- Actual destination credit or confirmed remedy No second mint, charge or CLEAR admission Retain source and destination receipts
- Packet first; checkpoint/proof envelope later. Verification and settlement have separate failure states.

| Condition | Permitted clearing behavior |
| --- | --- |
| Same asset, compatible matured obligations | With accepted offset authority, 50 units owed A→B and 20 owed B→A may produce a 30-unit residual. Lock each original obligation once through the existing CLEAR lifecycle. |
| Different branch-native instruments | 50 KNC_A and 20 KNC_B are not automatically 30 of anything. Obtain accepted conversion/redemption terms and available funds; preserve both original amounts and the resulting asset. |
| Proof valid, destination liquidity unavailable | Keep the payable/receivable pending under its actual terms. The client cannot show an unfunded local balance as settled money. |
| Source correction, dispute or stale import status | Use the scoped status/remedy path and surviving rights. Do not erase a paid historical event, silently strip royalties or treat every old signature as current permission. |

A cross-branch import still needs the actual source grant, lineage and usage policy. This path governs accepted compliant execution; it cannot make unauthorized copying outside the participating systems cryptographically impossible.

<a id="page-436"></a>

## REALITY-LOCK / identify the right that must stay singular

<sub>[PDF page 436](../wwaa-master-specification-v5.6.3.pdf#page=500) · section key `fork_reality_scope`</sub>

A branch can copy a record. It cannot thereby create another parcel, machine, exclusive lease or funded care entitlement.

| Binding | Required meaning |
| --- | --- |
| Canonical physical asset | An authority-scoped asset identity and alias/merge history. A parcel, installed component, material batch and equipment capacity are different objects. |
| Specific right or allocation | Bind use, exclusion, custody, quantity, time interval, conditions and actual grantor authority. Land access, subsurface rights and water allocation can overlap without being the same claim. |
| Spatial representation | Retain geographic reference system, exact permitted geometry or survey evidence, precision/error and relevant vertical extent. H3 cells may accelerate lookup; they do not replace the right boundary. |
| Evidence and state | Separate observations, current admitted custody, installation epoch, pending transfers and liabilities. A key heartbeat, sensor stream or three signatures does not establish independent physical truth. |

**RLK-001:** an enabled WWAA-REALITY-LOCK/0.1 profile MUST identify the actual resource, right scope, authority and conservation unit before declaring exclusivity. **RLK-002:** it MUST resolve aliases and overlapping claims under a declared scope/geometry policy; different cell resolutions or branch-local IDs cannot create a second entitlement.

**RLK-003:** admitted title, tenure, consent, restrictions and encumbrances MUST retain their existing authority and review process. Registration or bridge inclusion cannot supply missing rights. **RLK-004:** physical observations, issuer statements and authority decisions MUST retain their evidence basis, freshness, uncertainty and challenge path; no factory identity or personhood credential is universally required.

H3 is a hierarchical geospatial index with exact logical containment and approximate geometric containment across its hierarchy. Use an explicitly qualified boundary/overlap check for exclusive rights, including mixed-resolution queries and geometry uncertainty. The proposed authority rule follows from the contract model; H3 does not adjudicate tenure. \[[324](references.md#ref-324)\]

This profile composes ECOLOGY, LABOR, COMMERCE, LOGISTICS, RIGHTS and VOUCH under the existing owners. It preserves legitimate overlapping rights and existing tenure safeguards rather than declaring every physical object exclusive in every sense. \[[253](references.md#ref-253)\] \[[319](references.md#ref-319)\]

<a id="page-437"></a>

## Exclusive claims / one accepted current authority

<sub>[PDF page 437](../wwaa-master-specification-v5.6.3.pdf#page=501) · section key `fork_reality_states`</sub>

The state names describe a scoped claim under an agreed resource authority; they are not proofs that all branches observe one physical reality.

| State | Permitted interpretation and effects |
| --- | --- |
| ATOM_LOCAL_ACTIVE | The accepted authority recognizes this branch as the current issuer for the specified right/capacity and epoch. New effects require its current fence, remaining capacity and ordinary rights/funding checks. |
| ATOM_FOREIGN_MIRROR | A verified reference to another branch's scoped claim. It can support a permitted purchase or query; it cannot issue a duplicate exclusive lease, permit or capacity allocation. |
| ATOM_CONTESTED_FREEZE | A scoped conflict or unresolved handover. Pause affected new dispositions and preserve evidence; the label does not decide guilt, cancel all existing services or seize funds. |
| PENDING / UNKNOWN | Authority, freshness, receipt or external effect is not established. Do not promote an unconfirmed mirror or local observation into active issuance. |

**RLK-005:** all participating representations of one exclusive right MUST use one accepted current allocation authority or a qualified authority-transition protocol with intersecting, authenticated decisions. Independent branch registries plus eventual gossip do not enforce mutual exclusion.

**RLK-006:** mutations MUST atomically enforce the right's capacity, epoch and monotonic fence at its actual owner; an old owner or copied certificate cannot issue competing rights. **RLK-007:** a partitioned actor MUST remain pending unless an accepted, non-overlapping delegation supplies the exact usable scope and ceiling.

**RLK-008:** a mirror MUST bind the source authority, right, epoch, fence, status and permitted use. Missing or stale bridge evidence cannot silently grant local issuance authority. A provisional conflicting promise remains a dispute or breach under accepted terms, not a second valid exclusive right.

> **LIVENESS IS A FALLIBLE INPUT**
>
> Custodian statements, calibrated sensors and independently assessed field/off-take evidence can support a decision. A mandatory 3-of-3 rule can stall during an outage; the three sources can also collude or share a failure domain. A selected quorum needs explicit independence, freshness, unavailable-source and review policies.

The enforceable invariant concerns accepted rights and effects within the participating authority model. It cannot prevent a nonparticipating actor from copying data, claiming ownership or physically occupying a site.

<a id="page-438"></a>

## Handover / fence the old issuer before enabling the new one

<sub>[PDF page 438](../wwaa-master-specification-v5.6.3.pdf#page=502) · section key `fork_reality_handover`</sub>

**Proposed v5.6.1 application** · [438a / Carry authority across a change of domain](#page-438a)

Transfer the scoped authority through durable owner decisions while preserving prior capacity reservations, warranties and claims.

| Stage | Required evidence and recovery |
| --- | --- |
| Accepted handover intent | Pin source/destination domains, canonical right, prior epoch/fence, target scope, required consent, liabilities and transition policy. Obtain actual grantor and affected-party authority. |
| Source preparation | Stop conflicting new issuance under a fenced intent. Preserve existing leases, allocated capacity, earned payables, installation warranties and unresolved effects. The old right does not become free capacity. |
| Destination activation | Verify the accepted source decision and every required authority acknowledgement. Bind the new fence and the inherited or separately discharged obligations before enabling new issuance. |
| Reconciliation or dispute | A timeout leaves the original operation pending. Reconcile source/destination decisions and external handover evidence; only an authorized safe recovery can restore or transfer issuance. |

**RLK-009:** handover records MUST use the original operation identity and acyclic prior-intent/acknowledgement bindings. State transfer, physical possession, legal effect and monetary settlement remain distinct; no local transaction commits them all.

**RLK-010:** supersession MUST preserve earlier accepted capacity, labor/warranty duties, royalties, payables and scoped claims until their actual discharge or authorized reassignment. **RLK-011:** containment MUST target the disputed new dispositions and actual safety concern; loss of telemetry or branch connectivity alone cannot extinguish tenure or support eligibility.

**RLK-012:** affected essential services MUST use the declared, funded continuity/alternative-provider process where needed. A provider change or issuer freeze cannot silently release care reserves, void earned claims or substitute a new grantor without authority.

> **ONE CAPACITY, RETAINED OBLIGATIONS**
>
> If the accepted allocation is 100 m³ for a stated interval and 60 m³ is already committed, migration does not create 100 m³ on each branch or erase the 60 m³ commitment. At most 40 m³ remains available under that allocation, subject to current physical condition and the accepted unit/measurement rules.

MIGRATION closing, PARTITION recovery and installation epochs remain controlling. Client convenience cannot bypass required source fencing, external recording or handover conditions; a delayed acknowledgement is not proof that no effect occurred.

---

<a id="page-438a"></a>

## Carry authority across a change of domain

<sub>Proposed v5.6.1 · Chapters 33 to 35 · [Folio 438a](../wwaa-master-specification-v5.6.3.pdf#page=503) · section key `v561_438a`</sub>

### CORE-101 applications / attestations, forks and workflows

### 33 / Attestation to local privilege, Appendices AM to AP

The relying owner MUST verify scope, current status, privacy constraints, uniqueness and any required funded cover. Consume an exclusive right with its admission decision. A valid attestation cannot create a new privilege outside the accepted policy. After contradictory use, suspend the affected admission and route the evidence to review.

### 34 / Branch allocation, Appendices AQ to AT

The allocator MUST bind the parent snapshot, branch, slice, remaining rights and writer epoch. Reconcile debits, prepared transfers and residual rights before admitting either branch's spend. A copied history is insufficient. A cross-branch royalty requires one authorized use and one economic event even when several relays deliver it.

### 34 / Physical continuity

If a machine, key or branch moves, identify the actual custodian and reconcile outstanding obligations with the receiving authority. Fence stale delegates at the effect. Preserve protected continuity claims and restrict only contested or overlapping rights while standing is uncertain.

### 35 / Workflow handoff, Appendix AV

The workflow owner MUST identify the responsible actor and accepted evidence at each transition from discovery through service, billing and repair. An observed public endpoint, advertised capability or local SDK test establishes only what that observation exercised. Bind deployment evidence to the running version before claiming integrated recovery.

Related folios · [403](33-scoped-attestations-and-community-policy.md#page-403) · [407](33-scoped-attestations-and-community-policy.md#page-407) · [414](33-scoped-attestations-and-community-policy.md#page-414) · [416](33-scoped-attestations-and-community-policy.md#page-416) · [424](#page-424) · [425](#page-425) · [430](#page-430) · [431](#page-431) · [438](#page-438) · [440](#page-440) · [446](35-from-a-bounded-workflow-to-the-mesh.md#page-446) · [447](35-from-a-bounded-workflow-to-the-mesh.md#page-447) · [617](appendix-am-scoped-attestation-contracts.md#page-617) · [619](appendix-an-attestation-privacy-and-admission.md#page-619) · [621](appendix-ao-attestation-warranty-and-fees.md#page-621) · [623](appendix-ap-attestation-integration.md#page-623) · [624](appendix-aq-fork-conservation-contracts.md#page-624) · [626](appendix-ar-inter-branch-exchange.md#page-626) · [628](appendix-as-physical-and-care-continuity.md#page-628) · [630](appendix-at-fork-integration.md#page-630) · [634](appendix-av-workflow-contracts-and-website-brief.md#page-634)


---


<a id="page-438b"></a>

[Folio 438b](../wwaa-master-specification-v5.6.3.pdf#page=504) · [Insert index](README.md#review-index)

# WWAP-RECONCILE/0.1-draft

Candidate sidecars and ten amendments for comment, extracted from [the 23 December study](../../../research/partition-reconciliation/WWAA-Reconciliation.md). No stable IDs assigned. [Corrections](../../../research/partition-reconciliation/CORRECTIONS.md) lists where this text now differs from the study.

<a id="438b-proposed-records-and-state-transitions"></a>

## Proposed records and state transitions

Use existing AJ offline certificates, AK case records and AR packet, proof, royalty and receipt formats. Carry these six optional sidecars by digest in a negotiated application profile. Do not change an accepted packet or add self-referential hashes. The proposed label WWAP-RECONCILE/0.1-draft has no registered authority.

| Sidecar | Contents and state transitions |
| --- | --- |
| DecisionCut | Document and complete view per source, actual read set, dependency root, owner ranges, status, terms, grants, mandate, time bounds and notice. Missing → reconstructed → verified for the historical question. |
| RepairNotice | Issuer and scope, target, replacement, reason, valid/observed/recorded times, prior status and barrier. Received → gap or verified → review scheduled. |
| Impact | Exact unit, old and proposed BOM, rule version, scope, evidence and two allocation vectors. Pending → excluded, unresolved or review. No debit. |
| Finding | Common issue, accepted forum, evidence, population scope, exceptions and appeal. Alleged → heard → recognized locally, appealed, inconclusive or refused. |
| MemberDisposition | Finding, original obligation, unit, beneficiary, exact amount, version, rights to notice and appeal, local mandate and recovery group. Proposed → locally recognized or rejected → independently checked. |
| ObligationView | Source checkpoint, funding, asset, exponent, face, mutually exclusive positions, allocation and case references. A dated non-transferable statement. Refresh from the owner before relying. |

<a id="438b-receiver-contract"></a>

### Receiver contract

Bind domain, owner, epoch, sequence, predecessor, operation, policy, purpose, retention and issuer proof. References resolve to permitted canonical objects. One multi-document decision binds a closed set of DecisionCut records via its read-set root. Check envelope scope, authenticated issuers, status chain, missing ranges, grant applicability and exact sum equations before any interpretation.

**Machine-readable proposal.** [wire/records.schema.json](../../../research/partition-reconciliation/wire/records.schema.json) and [wire/examples.json](../../../research/partition-reconciliation/wire/examples.json) define six synthetic structural sketches. The validator accepts all six, rejects 21 malformed cases and exhibits two structurally valid but financially inconsistent records. Passing the schema is never acceptance: a receiver also checks that the five parts add up to the face amount and that nothing is open in a view with status SETTLED. The examples use symbolic references. Production encoding, key history and issuer verification require the underlying WWAP profiles. None of the six payloads is executable.

<a id="438b-proposed-normative-amendments"></a>

## Proposed normative amendments

These are candidate requirements for an optional composition profile. Capitalized MUST, SHOULD and MAY have BCP 14 meaning only if adopted. Existing profile owners retain their current responsibilities. REC numbers below are local proposal labels.

| Clause | Class | Part with a different class |
| --- | --- | --- |
| REC-01 | Profile, for histories that rejoin | An import gives no admission, payment or privilege: invariant |
| REC-02 | Profile | Missing evidence is no proof of absence: invariant |

<a id="page-438c"></a>

[Folio 438c](../wwaa-master-specification-v5.6.3.pdf#page=505) · [Insert index](README.md#review-index)

| Clause | Class | Part with a different class |
| --- | --- | --- |
| REC-03 | Profile | Which support is essential: agreement |
| REC-04 | Invariant at each effect owner | Which predicates are compulsory: agreement |
| REC-05 | Profile, for allocations to several beneficiaries | A recomputed difference is no authority to spend: invariant |
| REC-06 | Invariant within one order | A recovery group across orders: only where the parties agreed on it |
| REC-07 | Profile, for a recognized forum | An unrecognized ruling moves nothing: invariant. The right to file (DSP-005), notice and defenses are judged by the forum, not by a program |
| REC-08 | Agreement, for the operator of a program | Reviewed by people. No program can decide whether a path is affordable |
| REC-09 | Profile | A view is never money: invariant |
| REC-10 | Profile, for recovery | A restored copy does not write before its authority is established: invariant |

An invariant binds everybody who claims this optional profile, whatever the parties agreed. It is no duty for an implementation that does not claim the profile. In the [proposals for every implementation](00-shared-contracts.md#page-39b) the word reaches further. An agreement clause binds only parties that accepted it. The programs in [this research folder](../../../research/partition-reconciliation/README.md) are reference and bind nobody.

<a id="438b-replication-admission-and-authority"></a>

### Replication, admission and authority

**REC-01 • RES-015 and IBC.** A receiver MUST verify domain, disclosure, authority, identity, predecessor and applicable coverage before it treats a history as complete up to a point, for example by advancing a contiguous cursor or a verified set of heads. It MUST retain permitted contradictory evidence as distinct records. The same identity with different content MUST enter conflict review. An import MUST NOT confer local admission, payment or new privilege.

**REC-02 • Decision evidence.** A relying implementation MUST bind the exact decision inputs, owner positions, temporal bounds and known gaps. If it decided on a derived, rendered or masked view of these inputs, it MUST also bind that view and the profile that produced it. It MUST distinguish receipt, visibility, consultation and enforceable notice. It MAY use a CRDT or another replayable representation. Missing evidence MUST NOT be interpreted as proof of absence.

**REC-03 • Repair.** A qualified withdrawal MUST block new automatic actions that depend on the withdrawn item at the responsible authority, without waiting until its dependents have been found. It MUST NOT by itself withhold an amount that was already earned under the accepted terms, or change the state of an instruction already sent. The admission owner MUST recheck essential dependencies, their expected versions or heads, support policy and freshness through commit. A repair MUST preserve witnesses on the exact revisions attested. An alternative support path SHOULD receive expedited review under a new admission decision.

**REC-04 • Scope.** This applies [CORE-102](00-shared-contracts.md#page-37d) after branches meet again. Each effect owner MUST evaluate the accepted action, revision, purpose, territory where applicable, delegation chain, expiry, revocation and permitted uncertainty. It MUST keep an earlier earned obligation distinct from permission to act again. A missing compulsory predicate MUST withhold the dependent action and SHOULD identify the evidence needed to resume.


<a id="page-438d"></a>

[Folio 438d](../wwaa-master-specification-v5.6.3.pdf#page=506) · [Insert index](README.md#review-index)

<a id="438b-use-money-and-remedy"></a>

### Use, money and remedy

**REC-05 • Attribution.** Each utilization MUST bind its original operation, delivered unit, terms and asset. If its amount is divided among several beneficiaries, it MUST also bind the graph and every field that [UNC-09](00-shared-contracts.md#page-39b) requires for the allocation. A correction MUST preserve the original receipt and prior vector. A recomputed difference MUST NOT constitute spending authority.

**REC-06 • Exclusive recovery.** Within one order, or within a recovery group that the accepted terms name, the owner MUST serialize all competing routes and remedy draws against one authoritative slice or disjoint enforceable subrights. It MUST reject a reused identity with changed bytes. An ambiguous external result MUST remain reserved until authoritative execution or enforced non-use has been established. For one order these are the duties of CORE-04, CORE-09 and UNC-08. The recovery group extends them to several orders.

<a id="438b-recognition-exit-and-rollout"></a>

## Recognition, exit and rollout

**REC-07 • RECOGNITION.** A common finding MUST bind the forum, precise issue, evidence scope, exceptions and status. Each applied remedy MUST also bind the member's right to file, accepted terms, notice, defenses, recognition, appeal status, enforceable limits and recovery group. An unrecognized ruling MUST remain non-executable in that domain.

**REC-08 • ACCESS.** An adopting program MUST disclose review funding, conflict policy, affordable challenge path, accessible human escalation and care continuity. It SHOULD amortize common evidence, preserve private member exceptions and support assisted filing. An overturned ruling alone MUST NOT trigger forfeiture.

**REC-09 • PORTABILITY.** An obligation view MUST identify its as-of status, source authority, reference, funding, outstanding amount, conversion terms if any and verification limits. It MUST NOT function as an assignment, bearer asset, settlement receipt or new supply. An authorized custodian MAY provide privacy-scoped exports to a replacement operator.

**REC-10 • RECOVERY.** Restored writers MUST establish current authority by the recovery procedure that the accepted terms name, for example against a continuity witness, or remain read-only. A writer whose own record is intact and that the terms name as the only writer needs no second witness. Implementations MUST retain conflicting external effects, expose shortfalls and preserve protected services. Conformance reports MUST identify fault assumptions, untested boundaries and evidence per supported composition.


<a id="page-438e"></a>

[Folio 438e](../wwaa-master-specification-v5.6.3.pdf#page=507) · [Insert index](README.md#review-index)

<a id="438b-build-sequence-and-exit-gates"></a>

### Build sequence and exit gates

| Phase / owner | Deliver only after review | Required demonstration |
| --- | --- | --- |
| 0 • Specification | Agree on status vocabulary, fixtures, authority matrix, amendment IDs and exclusions. | Another team reproduces wire refusals and the rounding disagreement. |
| 1 • SDK and SPINE | Read-only cut importer, witness retention and dependency work queue. | Two stores, alternate support path, restore, retraction during commit, and [EC-01 and EC-04](../../../research/partition-reconciliation/challenges/README.md) in both orders. |
| 2 • WWAP and IBC | Negotiate optional sidecars, sparse checkpoint exchange, checkpoint continuity and scoped replay. | Two independently administered peers survive link loss, gaps, key rotation and asymmetric recognition. |
| 3 • VOUCH and DSP | Shadow obligations, recognized exceptions, per-loss caps and all-route reservation. | Competing source owners, simulated and real sandbox rail finality, no double discharge or care diversion. |
| 4 • OpenStay | Exercise booking, inventory, payment and author royalty as separate owners. | Lose an ACK, change a license, replay a withdrawal and migrate the client mid-dispute. Qualify the exact deployed combination only. |

---

<a id="page-439"></a>

## Care continuity / allocate assets and duties separately

<sub>[PDF page 439](../wwaa-master-specification-v5.6.3.pdf#page=508) · section key `fork_continuity_obligations`</sub>

Branch choice must preserve the distinction between a person's support decision, an institution's obligations and the funds actually available to perform them.

| Object at the checkpoint | Treatment in the continuity plan |
| --- | --- |
| Eligibility and service plan | Preserve private decision history, preferences, actual representative authority, provider transitions and accessible appeal. A ledger anchor is not ownership of a person or automatic consent to migrate. |
| Restricted assets and reserves | Identify the actual asset, custody, restrictions, existing liens/claims and permitted transfer authority. Assign every allocated unit once; HCE assets are not also free ancestor principal or KNC backing. |
| Accepted service and earned payables | Map each obligation to its accountable owner, beneficiary/payee and funding reservation. A parent promise and its destination continuation cannot both draw the same reserve independently. |
| Future support and modeled need | Retain service horizons, changing needs, cost/currency basis, capacity and uncertainty. Enduring eligibility does not imply an unlimited already-funded lifetime promise. |

**RLK-013:** the fork continuity plan MUST inventory actual assets, accepted obligations, future service needs and unresolved exposures under the existing HCE compartments. **RLK-014:** allocate or novate each funded duty only with the required authority and durable owner acknowledgements; fork membership cannot erase claims or double-count backing.

**RLK-015:** beneficiary decisions, supported choice, actual guardian mandates, privacy and appeal MUST survive the technical migration. A dispatcher can recommend an anchor; it cannot acquire custody of funds or change representation merely by supplying that recommendation.

**RLK-016:** the plan MUST identify a funded service horizon, bridge resources, substitute-provider authority and shortfall response before enabling the dependent transition. A funding gap stays a funding gap; record unmet need and escalation rather than relabeling the person ineligible.

Use cohort aggregates only where they preserve material differences in need and cost. Keep person-level records within authorized CARE/ELIGIBILITY custody; cross-branch accounting may carry bounded commitments instead of diagnoses or public recipient rosters. Existing HCE-004–018 and ELG-011–013 apply.

<a id="page-440"></a>

## Cost sharing / the example formula is a policy scenario

<sub>[PDF page 440](../wwaa-master-specification-v5.6.3.pdf#page=509) · section key `fork_continuity_allocation`</sub>

**Proposed v5.6.1 application** · [438a / Carry authority across a change of domain](#page-438a)

A capital-share adjustment can be negotiated, but an arithmetic result is not an actuarial reserve certification.

**ILLUSTRATIVE NONNEGATIVE (ALPHA - BETA) x L RULE**

```
d = max(0, alpha_bps - beta_bps)  # accepted shares, 0..10_000
transfer_units = ceil_div(d * L_units, 10_000)
# L_units: bounded nonnegative integer, one identified asset/exponent.
# Pin the valuation date, model, cohort, horizon and rounding policy.
# Use checked wide arithmetic; never silently mix assets or obligations.
```

| Illustrative input | Value / interpretation |
| --- | --- |
| Modeled reserve measure L | 10,000,000 units of one stated asset, under a selected scenario and horizon. It is not automatically liquid cash or the complete liability value. |
| Departing capital share alpha | 60%, measured under the accepted scope and uncertainty policy; uncertain control clustering cannot establish exact beneficial ownership. |
| Departing recipient share beta | 20% by the stated headcount definition. This is a policy statistic, not a measure of care intensity or financial liability. |
| Selected policy adjustment | max(0, 0.60 - 0.20) x 10,000,000 = 4,000,000 units. Existing restrictions, funding and transfer authority still govern. |

**RLK-017:** any such charge MUST arise from explicit prospectively accepted program/transfer terms with a defined base, payer, asset, recipient and limits. The formula creates no universal power to collect from a departing branch. **RLK-018:** publish the model's intended purpose, assumptions, cohort treatment, scenarios and review authority; preserve uncertainty in alpha, beta and L.

**RLK-019:** headcount MUST NOT be represented as equivalent to need-weighted obligations. If 20% of recipients account for 45% of modeled care cost, the difference is material; any liability-weighted alternative is a separately accepted policy, not an unnoticed redefinition of beta.

**RLK-020:** reconcile the scenario to actual protected claims, assigned assets and liquidity, with no duplicate adjustment for obligations already transferred. A zero formula result does not discharge a residual obligation or demonstrate solvency.

Model service mix, inflation, duration, mortality/transition assumptions where relevant, currency and supply constraints. ASOP 56 provides a precedent for purpose, assumptions, validation and model-risk controls; OECD care analysis distinguishes needs and affordability. Neither certifies this invented allocation rule. \[[289](references.md#ref-289), [290](references.md#ref-290)\]

<a id="page-441"></a>

## Future inflows / fund the transition before relying on them

<sub>[PDF page 441](../wwaa-master-specification-v5.6.3.pdf#page=510) · section key `fork_continuity_streams`</sub>

An accepted share of later demurrage is a contingent receivable. It does not equal a deposit of currently available reserve assets.

| Illustrative comparison | Result and limitation |
| --- | --- |
| Immediate transfer | A 4,000,000-unit eligible settled deposit supplies assets now, subject to custody, restrictions and existing claims. A receipt with an UNKNOWN rail result does not. |
| Future-flow offer | 40% of assumed 500,000 units of annual demurrage yields 200,000 per year. Twenty years totals 4,000,000 nominal units only if those receipts actually occur. |
| Timing illustration | At an invented 5% annual discount and year-end payment timing, those 20 payments have a modeled present value of about 2,492,442 units before default and other risks. This is an illustrative valuation assumption. |
| Stress / local service gap | If annual receipts fall to 100,000, the same share yields 40,000. Against a selected 600,000-unit annual transition need, the shortfall is 560,000, not zero. |

**RLK-021:** record projected receipts, enforceable receivables, guaranteed amounts and settled eligible cash separately. A consensus rule or inclusion proof cannot guarantee future economic activity, purchasing power, liquidity or continued participation.

**RLK-022:** admission relying on future streams MUST have a bounded funded bridge, actual qualified guarantee or explicit accepted risk allocation, plus stress/runway and shortfall gates. Preserve existing funded care, protected reserves and earned payables; do not fund new promises by silently reusing them.

**RLK-023:** cross-branch care transfers MUST bind source obligation, exact asset, original operation, reservation and destination settlement evidence. A royalty/endowment outbox entry is not destination cash; apply IBC recovery, FX consent and actual funding-owner checks.

**RLK-024:** a failed bridge or nonparticipating branch MAY trigger scoped suspension of new unsupported exposure under accepted policy, but MUST NOT erase surviving claims, eligibility, review or funded continuity duties. A programmed stream is not externally enforceable forever by cryptography alone.

> **KEEP THE TRANSITION SOLVENT FOR ITS DECLARED HORIZON**
>
> Use actual asset-liability and cash planning with named accountable authorities. Preserve the existing HCE shortfall process and recipient choice. A future policy change or disputed reserve estimate needs prospective terms and review; it cannot confiscate unrelated funds or cancel care by changing a ledger label.

All numbers are scenarios, not forecasts, recommended funding rates or universal parameters. Additional capital may be required even when the simple adjustment has been paid. The protocol records and bounds the commitments; implementation and institutional qualification remain separate.

<a id="page-442"></a>

## Fork release / qualify one boundary at a time

<sub>[PDF page 442](../wwaa-master-specification-v5.6.3.pdf#page=511) · section key `fork_release`</sub>

Begin with a small accepted allocation and same-asset channel before adding private proofs, conversion or physical program migration.

| Gate | Required evidence |
| --- | --- |
| F0 / authority and terms | Freeze source/branch identity, asset registry, actual allocator/registry/program authority, conserved scope, inherited claims and accepted migration terms. No constitutional ratification is inferred. |
| F1 / signed context | Independent encoders agree on canonical domain bytes, expected branch/purpose, origin evidence and destination action. Exercise legacy signatures, replay, aliases and descriptor changes. |
| F2 / ancestor allocation | Concurrent and nested claims cannot exceed eligible principal. Preserve protected holds and late claims; demonstrate allocator outage, restored state, duplicate request and destination UNKNOWN recovery. |
| F3 / bridge and royalty channel | Qualify client initialization/finality, updates, packet ordering/replay, acknowledgement, timeout and data access. Prove exact same-asset settlement and no duplicate CLEAR admission. |
| F4 / optional proof or conversion | Pin circuit/verifier/relation and actual cost/availability. For FX or credit, bind quote, ownership, collateral, fees/slippage and shortfall. A proof is not liquidity. |
| F5 / physical and care transition | Demonstrate exclusive-right fencing, handover/mirror/conflict states, continued safe service, consent/representation and funded care allocation with stress and shortfall recovery. |
| F6 / independent exit and fault drills | Change clients/relays and restore after crash while allocation, royalty, warranty or care claims remain pending. Report scoped outcomes and unresolved assumptions; do not certify absent services. |

The 180-epoch window is an illustrative migration policy. An actual profile must define the epoch clock, wall-clock bounds, subsidy budget, supported legacy verification and durable late-claim path. Permanent retention or free execution requires a stated funding and availability model.

FRK/IBC/RLK and the cross-profile FK fixtures are proposed implementation gates. The document's arithmetic and layout checks do not exercise consensus, a live bridge, physical control or actuarial adequacy.

[← Chapter 33 — Scoped attestations and community policy](33-scoped-attestations-and-community-policy.md#page-400) · [Contents](README.md#contents) · [Chapter 35 — From a bounded workflow to the mesh →](35-from-a-bounded-workflow-to-the-mesh.md#page-443)

