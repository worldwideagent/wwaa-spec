# Chapter 19 — Multiple ledgers and compartments

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Chapter 18 — Finance evaluation profile](18-finance-evaluation-profile.md) · [Contents](README.md) · [Chapter 20 — Routing and discovery →](20-routing-and-discovery.md)

<a id="page-255"></a>

## VOUCH-MULTI and proof eligibility

<sub>[PDF page 255](wwaa-master-specification-v5.6.1.pdf#page=268) · section key `weigh`</sub>

The v3.1 update extends rail choice into reputation, pricing and checkpoint verification. It needs an explicit trust policy at each boundary.

The third source identifies four useful threat cases: cheaply fabricated ledger activity, extraction split across rails, conflicting publisher commitments on different chains, and legitimate internal views or partitions mistaken for fraud. The reference design addresses them with proof eligibility, shared service accounting, comparable checkpoints and authorized branches. \[[36](references.md#ref-36)\]

| Dimension in WWAP-WEIGH | Required assessment |
| --- | --- |
| Consensus / ordering | What event is verified, at what depth or finality, using which client, checkpoint and fork assumptions? |
| Asset and funding | Is the exact asset accepted, transferable and credibly funded? Who assigns its value? |
| Issuer / independence | Who controls the ledger, verifier and beneficiary; does the observer accept that authority? |
| Reversal / availability | What can be reversed or withheld, and what happens when verification data is unavailable? |
| Scope | Is the proof valid for internal quotas, external payment, timestamping, reputation, or only anti-spam? |

Use a versioned registry of accepted rail, asset, verifier and finality profiles. Unknown private chains and arbitrary minted credits are ineligible for external paid-consumption weight by default. An internal budget authority can still be trusted inside its own domain. Anchoring its root externally does not transform its credits into independently funded cash. WWAP-ENCLAVE preserves that local discretion; border conversion and paid-consumption eligibility need their own accepted funding evidence.

The proposed scalar cost-of-forgery weights are research hypotheses. PoW chainwork measures expected hashing work, not directly joules or dollars; energy prices, hardware efficiency, attacker capability and confirmation assumptions matter. PoS and rollup evidence also have protocol-specific checkpoints, availability and trust assumptions. Do not publish universal 0.95 or 0.75 security scores as measured facts. \[[37](references.md#ref-37), [38](references.md#ref-38), [40](references.md#ref-40), [41](references.md#ref-41)\]

> **NORMALIZATION TRAP**
>
> Multiplying all outgoing edges by a small positive rail weight, then normalizing that row, cancels the discount. Use hard eligibility, funded-value caps and an explicit propagation budget; a tiny nonzero scalar cannot make unlimited fabricated volume safe.

<a id="page-256"></a>

## Verifier profiles and evidence assessment

<sub>[PDF page 256](wwaa-master-specification-v5.6.1.pdf#page=269) · section key `verifier_profiles`</sub>

Use a verified implementation for a named network; avoid treating an arbitrary RPC response as consensus evidence.

| Profile | Verification contract | Remaining assumptions |
| --- | --- | --- |
| PoW header / inclusion | Pin network rules; validate header linkage, target rules and accumulated work; verify the transaction and commitment inclusion. | Peer isolation, data availability and majority-work assumptions; SPV is not full transaction validation. |
| NiPoPoW extension | Pin the supported chain construction, proof version, security parameters and verifier vectors. | Not a universal drop-in proof for every PoW chain. |
| PoS light client | Use a maintained network-specific client; validate bootstrap/checkpoint freshness, committee updates and required finality. | Trusted checkpoint and protocol-specific security conditions. |
| L2 / validium | Verify the required L1 or sequencer state and exact asset contract; disclose data availability and withdrawal conditions. | Sequencer, bridge, contract, issuer and availability risks are distinct. |
| Internal quorum | Verify enrolled signer set, threshold, epoch and authority to issue the recorded credits. | Common administrative control may remain; mTLS authenticates membership, not honesty. |
| Fiat provider | Authenticate provider observations and reconcile amount, currency, intent and reversals. | Provider trust, receivable risk and dispute exposure. |

The first deployment can use full-node or trusted-provider adapters under explicit policies; it need not implement every light client. A verifier result should be ACCEPTED, REJECTED or UNKNOWN with policy digest, proof age, finality evidence, funding assessment and limitations. UNKNOWN is never converted into a successful proof by a generic fallback.

Primary antecedents: Bitcoin verification and work \[[37](references.md#ref-37), [38](references.md#ref-38), [49](references.md#ref-49)\], NiPoPoWs \[[39](references.md#ref-39)\], Ethereum checkpoint/light-client assumptions \[[40](references.md#ref-40), [41](references.md#ref-41)\], and the selected settlement provider references. A production profile must pin source versions and review the complete verifier path.

<a id="page-257"></a>

## Colored OmniRoots and authorized views

<sub>[PDF page 257](wwaa-master-specification-v5.6.1.pdf#page=270) · section key `omniroot`</sub>

**Proposed v5.6.1 application** · [279a / Decide what a receipt can establish](21-cooperative-compute.md#page-279a)

Commit to multiple visibility compartments while giving each verifier only the opening it is allowed to inspect.

<a id="figure-16"></a>

**[View figure in the PDF](wwaa-master-specification-v5.6.1.pdf#page=270)** · Figure 16. A Colored OmniRoot is a compartment commitment. Multiple anchors attest to the same finalized checkpoint; disconnected branches use separately authorized identities.

Define a versioned Merkle-of-Merkles encoding. Each compartment leaf commits to an opaque label, schema, revision root and independent random blinding material. The top-level digest binds the layout and authorized branch. A public verifier receives the public opening; a restricted verifier receives its permitted opening. Policy keys certify which views and branches are legitimate.

For the reference profile, specify one reviewed hash suite and exact domain-separated serialization. Keep a circuit-friendly alternative such as Poseidon2 in a separately named future proof profile. Do not silently mix hash constructions or treat an informal concatenation formula as a complete standard.

Blinding can hide low-entropy contents, but path structure, compartment counts and timing can leak metadata. A publisher can also commit clean and poisoned views under one OmniRoot. Cross-view semantic consistency requires a permitted transformation or invariant and a validator; membership alone cannot establish it. Preserve salts and historical openings securely.

A commitment does not enforce access control by itself. Gateway authorization and key distribution still decide who can retrieve the private compartment. The Invariants layer defines those rules; a dedicated commitment builder creates and signs checkpoints. Export predicates and historical execution proofs require their own permissions and qualification.

> Crypto scope: legacy remains legacy; Chapters 36/38 govern selected assurance and migration.

<a id="page-258"></a>

## Anchoring and portable conflict evidence

<sub>[PDF page 258](wwaa-master-specification-v5.6.1.pdf#page=271) · section key `anchors`</sub>

Portable detection is achievable. Simultaneous punishment on every ledger is a separate enforcement system.

**COMPARABILITY AND ANCHOR RECORDS**

```
checkpoint_identity = (issuer, log_namespace, branch_id, sequence)
# Validate epoch, schema, hash suite and keys under the
# authorized branch schedule; rotation cannot reset identity.
conflict = two_authorized_final_statements_same_identity
           with_different_omniroots
anchor = (checkpoint_digest, rail_profile, transaction_ref,
          verification_evidence, observed_finality)
```

A checkpoint may be witnessed internally and anchored on multiple external rails. Verify every anchor against the same signed checkpoint digest. Do not count repeated anchoring as additional paid consumption, and do not add supposed security weights as if failures were independent.

External anchoring provides evidence that a commitment existed and was included in a selected history under that rail's assumptions. It can expose an attempt to replace a previously anchored history. It cannot prove that committed facts were correct, that no private fork existed, or that every relevant event was included.

An outbound diode can export approved commitments. Without an authorized return/import path, the enclave cannot know whether external inclusion was confirmed. A fully disconnected enclave queues checkpoints and reports delay. A 32-byte hash does not automatically eliminate metadata or disclosure concerns.

| Portable proof property | Engineering consequence |
| --- | --- |
| Two signatures are only part of the evidence | Include both statements, roots, identifiers, key authorization and encoding. The complete proof is not generically 128 bytes. |
| Local verification may avoid a bridge | Verify the publisher's signed conflict under the accepted key policy. Chain inclusion is additional evidence where required. |
| Each bond is separate | Enforcement needs an authorized contract or custodian, identity mapping, evidence submission, finality and dispute rules. |
| One incident may affect several bonds | A shared maximum needs preallocated per-rail caps or a coordinating authority. Independent contracts cannot enforce it during a partition from the proof alone. |

<a id="page-259"></a>

## Partitioned operation and reconciliation

<sub>[PDF page 259](wwaa-master-specification-v5.6.1.pdf#page=272) · section key `partitions`</sub>

**Proposed v5.6.1 application** · [279a / Decide what a receipt can establish](21-cooperative-compute.md#page-279a)

An enclave can remain useful offline only within the authority and spending rights delegated before disconnection.

Issue an authorized branch certificate containing tenant, parent checkpoint, branch ID, allowed operations, validity interval, budget allocation and signing keys. A publisher cannot evade conflict detection by inventing a new branch name after signing incompatible checkpoints. Branch creation itself is an accountable governance event.

| During a partition | After connectivity returns |
| --- | --- |
| Append local Episodes and permitted branch revisions. | Verify branch ancestry and ingest immutable events without rewriting local history. |
| Promote only within delegated scope and local invariants. | Compare competing heads and require explicit adjudication of semantic conflicts. |
| Spend preallocated disjoint quota or escrow only. | Require authenticated final reconciliation or confirmed return before reallocating unused rights. Expiry alone does not establish non-use. |
| Mark external evidence/anchors stale or unavailable. | Revalidate source status, revoked credentials and delayed checkpoints before broad publication. |
| Return branch-aware results with freshness limits. | Publish a merge decision referencing all relevant parents and retained evidence. |

Vector clocks can expose concurrency and ancestry; they do not decide whether two scientific conclusions or policy changes are compatible. A known divergent dependency can produce BRANCH_DIVERGENCE_UNMERGED with HTTP 409 on operations that require a unified view. Exact-ID history reads may remain available.

A partition must not spend the same shared credit or single-user allowance in two places. Use prepartitioned finite allowances, an escrow allocation, or require online coordination for that operation. A local hardware counter does not remove the need to prevent state rollback, cloning and concurrent use across devices. WWAP-PARTITION supplies certificate fencing and conditional-claim recovery; a copied signed ceiling is insufficient.

> **BOUNDED AUTONOMY**
>
> Offline availability, global uniqueness and unconstrained shared spending cannot all be assumed at once. Declare which operations continue, which use reserved rights and which stop until reconciliation. FORK-GUARD separately governs accepted ancestor allocation for permanent execution-domain splits; an offline branch certificate does not create that authority.

<a id="page-260"></a>

## Pricing across payment rails

<sub>[PDF page 260](wwaa-master-specification-v5.6.1.pdf#page=273) · section key `crossrail_pricing`</sub>

The publisher can aggregate its own service usage even when the payment networks cannot see one another.

Separate service identity from payment address. A single publisher-side account, signed organization membership or an accepted sponsor grant can spend through SQL credits, fiat or different chains while using one usage ledger. Bind each consumption allocation to the service account and consult ID; a rail switch does not create a fresh allowance.

Publisher-wide semantic telemetry can detect a sudden broad extraction pattern without requiring a public wallet link. Keep global pressure separate from attribution: popular research, coordinated legitimate projects or attacker-generated traffic can also increase that signal. A global surge must not let one adversary price every ordinary user out of the service.

| Source v3.1 proposal | Reference implementation |
| --- | --- |
| Price divided by consensus weight W | Reject unsupported profiles or add a bounded, disclosed risk cost / reserve. Avoid division by zero and unbounded quotes. |
| Hashcash work added to price | Express money and computational work as separate requirements with independent limits; they have different units. |
| Privacy rail implies bulk attacker | Classify enrollment evidence and requested rights separately from the payment asset. Privacy alone does not establish harmful intent. |
| Global Merkle cold-leaf surge | Use calibrated semantic coverage with per-principal caps, exclusions and protected ordinary allowances. |

A request-bound proof-of-work challenge can raise the cost of repeated anonymous requests. Bind it to origin, request digest, expiry and a nonce, verify cheaply, and limit the required work. Specialized hardware and unequal client capability make it an anti-abuse cost signal, not proof of humanity or guaranteed attacker energy expenditure. Hashcash is a precedent for this limited purpose. \[[42](references.md#ref-42)\]

Reputation eligibility and merchant acceptance may differ. A merchant can accept a risky asset under a priced contract while the observer declines to treat it as independent evidence for EigenVouch.

<a id="page-261"></a>

## Usage passports and private quota proofs

<sub>[PDF page 261](wwaa-master-specification-v5.6.1.pdf#page=274) · section key `passports`</sub>

A privacy-preserving allowance requires a trusted issuance and anti-reuse design, not only a zero-knowledge counter.

| Deployment scope | Implementable starting point | Hard problem retained |
| --- | --- | --- |
| One publisher, many rails | One private server-side usage account with separate payment methods. | Enrollment and related-account policy. |
| A consortium allowance | Shared or federated quota issuer with signed grants and online spent-state checks. | Issuer trust, availability and privacy across members. |
| Unlinkable eligible requests | Blind or privacy-preserving tokens with a scoped nullifier / spent-token service. | Issuance limits and preventing multiple allowances for one entitlement. |
| Offline enclaves / multiple devices | Preallocated disjoint token sets or spend rights; reconcile later. | Loss, rollback, revocation delay and inability to coordinate live shared limits. |

A future ZK passport can prove that an issuer-approved committed counter is below a threshold and that the request consumes a valid allowance. Bind the proof to publisher or consortium scope, policy epoch, request digest, expiry and an anti-replay nullifier. The verifier must know that the counter state is current and has not been forked.

A device enclave can protect a key and some state under a particular hardware threat model. It does not by itself establish one global human, resolve synced-device concurrency or tell every publisher that the same allowance was spent elsewhere. State reset, backup restore, lost devices and parallel requests belong in the protocol.

Privacy Pass provides an architectural precedent for privacy-preserving authorization tokens. It does not supply one-person-one-account enrollment or this proposed rolling all-rail usage counter. Start with a publisher-local quota; add federation only when the pilot demonstrates a need. \[[35](references.md#ref-35)\]

> **V3.1 DELIVERY BOUNDARY**
>
> Implement the proof-policy registry, authorized compartment roots, multi-anchor records and shared cross-rail usage now. Treat generalized ZK volume passports, NiPoPoW integrations and automated multi-bond enforcement as separately specified assurance projects. \[[39](references.md#ref-39)\]

> Crypto scope: legacy remains legacy; Chapters 36/38 govern selected assurance and migration.

[← Chapter 18 — Finance evaluation profile](18-finance-evaluation-profile.md) · [Contents](README.md) · [Chapter 20 — Routing and discovery →](20-routing-and-discovery.md)
