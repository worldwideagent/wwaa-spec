# Chapter 36 — Post-quantum security and cryptographic continuity

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Chapter 35 — From a bounded workflow to the mesh](35-from-a-bounded-workflow-to-the-mesh.md) · [Contents](README.md) · [Chapter 37 — Mathematical models and verification →](37-mathematical-models-and-verification.md)

<a id="page-454"></a>

## Post-quantum scope / qualify the complete trust path

<sub>[PDF page 454](wwaa-master-specification-v5.6.1.pdf#page=472) · section key `pq_crypto_scope`</sub>

**Proposed v5.6.1 application** · [475a / What assurance survives composition?](37-mathematical-models-and-verification.md#page-475a)

WWAA-CRYPTO-PQ/0.2 is the proposed v5.4 target; Chapter 38 changes fresh selections while preserving the earlier /0.1 admission and migration history.

This chapter defines general crypto, authorization and migration boundaries. The earlier EF PQAI rationale remains source context. Chapter 38 adds the November 2026 lattice-research assessment and the selected v5.4 response; neither source certifies deployed WWAA protection or immunity to future cryptanalysis. \[[331](references.md#ref-331)\] \[[332](references.md#ref-332)\]

| Assurance surface | What the selected profile must include |
| --- | --- |
| Actions and identity | Mandates, account policies, operational keys, recovery, software-update authority and status issuers. A PQ transaction signed through a classical bypass does not close this path. |
| Transport and privacy | Key establishment, endpoint authentication, certificates, private archives, credential presentations and disclosure channels. Inventory BBS, Privacy Pass and other inherited dependencies explicitly. |
| Consensus and proofs | Votes, checkpoints, polynomial commitments, Fiat-Shamir transcripts, recursive verifiers, bridge finality and all outer wrappers or trusted attestations. |
| Resources and external rails | Custody, funds, physical authority and third-party settlement retain their actual assurance. A classical external rail cannot become PQ by adding a local receipt. |

**CRY-001:** a PQ assurance claim MUST name its protected objects, adversary model, accepted suites and complete relied-upon dependency path. **CRY-002:** a selected no-ECC profile MUST reject elliptic-curve-dependent authorization, recovery, finality, confidentiality or proof shortcuts within that scope; unsupported capabilities remain unsupported.

**CRY-003:** peers MUST negotiate the exact suite and required capabilities under authenticated policy, fail closed on unsupported critical components, and disclose legacy or mixed-assurance crossings. A new profile does not retrospectively upgrade v5.2 evidence or require every P1 node to run a blockchain or STARK prover.

> **ONE SCOPE, NO HIDDEN EXCEPTION**
>
> A hash-based inner proof with a BN254 wrapper is not a no-ECC path. A hash signature also does not remove a transport KEM assumption. Inspect what protects each effect or secret, including runtime delivery, historical ciphertext and bootstrap authority.

<a id="page-455"></a>

## Post-quantum assurance / inspect the complete trusted path

<sub>[PDF page 455](wwaa-master-specification-v5.6.1.pdf#page=473) · section key `v53_crypto_figure`</sub>

One post-quantum signature cannot upgrade a path whose other necessary decisions still depend on excluded cryptography.

<a id="figure-36"></a>

**[View figure in the PDF](wwaa-master-specification-v5.6.1.pdf#page=473)** · Figure 36. The selected assurance closes over account policy, authenticated session, application receipt, optional proof verification and actual settlement/finality. Independent precommitted recovery remains scoped to its owner; it is not a global intervention key.

**Text in the figure**

- Account policy / active epoch + independent recovery
- Stable anchor; exact suite and payload; every required signature Owner-visible recovery policy and replay fence
- Authenticated session
- KEM or qualified PSK KDF + authenticated encryption Certificates + nonce state
- Optional proof path
- Pinned relation and inputs Transcript + commitment Recursion + full verifier
- Relied-on peer state
- Credential/status evidence Validator and bridge trust Freshness + finality model
- Authorized effect / preserved rights and actual resources
- Admitted operation; durable holds; real settlement or explicit UNKNOWN Assurance follows every dependency that the chosen path relies on

| Advertised capability | Evidence required |
| --- | --- |
| PQ account authorization | Exact SLH/ML profile, canonical payload, active policy epoch, full component verification, replay handling and independent recovery. |
| Confidential authenticated transport | Qualified key establishment, peer authentication, KDF, key confirmation, authenticated encryption, nonce/restart rules and certificate/delegation chains. |
| PQ proof or bridge | Pinned relation, parameters, transcript and full verifier/wrapper/trust path, plus original-operation and finality assumptions. |
| End-to-end economic effect | Actual admitted rights, owner acknowledgements, funds/capacity and settlement resources. Cryptographic strength supplies no missing authority or liquidity. |

A limited-assurance external rail can still be described accurately under its own profile. It cannot be silently included inside a stronger end-to-end claim. None of these requirements forces P1 to deploy a custom ledger or proof aggregator.

<a id="page-456"></a>

## Hash profiles / exact functions and typed commitments

<sub>[PDF page 456](wwaa-master-specification-v5.6.1.pdf#page=474) · section key `pq_crypto_hashes`</sub>

Use conservative, explicitly identified constructions. Output length, algorithm name and transcript domain are part of the contract.

| Proposed use | Qualified selection and retained limit |
| --- | --- |
| Compatibility hash | Keccak-256 may be selected for declared compatibility objects. It is not byte-compatible with SHA3-256; their padding differs. No parser may accept the two names interchangeably. |
| New collision-critical roots | Candidate default: SHAKE256 with 512 output bits; a separately identified 384-bit output profile may be evaluated. Pin the exact byte count and domain. A 512-bit output is not 512-bit security. |
| Structured transcripts | Specify absorption order, length encoding, field conversion, domain tags, challenge extraction and rejection sampling. Keccak-duplex is a design component, not a complete Fiat-Shamir protocol. |
| Keyed authentication | Use an independently specified construction such as KMAC under its selected parameters, or another qualified MAC. Bare SHAKE(key \|\| message) is not the proposed channel protocol. |

**CRY-004:** every digest MUST bind algorithm/version, output length, canonical encoding and object purpose; Merkle leaves/nodes and distinct transcript roles MUST be domain-separated. **CRY-005:** clients MUST enforce the expected suite and bounded lengths before allocating or verifying attacker-controlled objects.

**CRY-006:** new hash commitments MUST preserve links to exact original bytes and old commitment identities during migration; rehashing MUST NOT reinterpret pinned terms or forge earlier provenance. **CRY-007:** implementations MUST preserve each standardized signature/KEM's specified internal primitives and API modes; replacing internal SHAKE or prehash functions creates a different scheme requiring qualification.

FIPS 202 bounds SHAKE security by both output length and construction capacity; SP 800-185 separately defines structured and keyed derivatives. The EF's comparison of attacks on reduced rounds informs its preference but is not a normalized cross-function probability of failure or a demonstrated full-round break. \[[336](references.md#ref-336)\] \[[337](references.md#ref-337)\] \[[332](references.md#ref-332)\]

Pin all capacity/rate, padding, tree-shape and truncation rules. Changing a hash does not repair a leaked witness, an unauthorized source, stale status or a missing archive. Preserve agility through explicit future suites; a cryptographic monoculture also concentrates common-mode risk. Chapter 38 separately analyzes quantum collision/preimage budgets and exact KEM internals.

<a id="page-457"></a>

## Stateless signatures / fresh v5.4 selection and prior suites

<sub>[PDF page 457](wwaa-master-specification-v5.6.1.pdf#page=475) · section key `pq_crypto_signatures`</sub>

Fresh selected authority uses SLH-DSA; accepted earlier envelopes keep their exact signing policy until authorized cutover.

| Candidate / policy | Role | Bytes before framing |
| --- | --- | --- |
| v5.4 / SLH-DSA-SHAKE-256s | Default candidate for root, recovery, border and amortized session authentication. | Public key 64; signature 29,792. |
| v5.4 option / SHAKE-256f | Measured latency/size alternative under an explicit suite. | Public key 64; signature 49,856. |
| Earlier /0.1 / SLH-256s AND ML-DSA-87 | Existing conjunctive admissions retain both required components. | Combined keys 2,656; signatures 34,419. |
| Earlier /0.1 / ML-DSA-65 | Earlier bounded-session candidate; excluded from fresh /0.2 authority. | Public key 1,952; signature 3,309. |

FIPS 204/205 define the component algorithms and sizes; module validation is separate. Chapter 38 specifies successor suite names, stateful-signer limits and acceptance gates. The older AND size is the sum of its two components. \[[334](references.md#ref-334)\] \[[335](references.md#ref-335)\]

**CRY-008:** cloneable agent runtimes MUST NOT hold stateful XMSS/LMS signing authority in this profile. An optional isolated stateful signer is a separate declared profile with durable, nonduplicable signing-state controls; it cannot be silently substituted.

**CRY-009:** each admitted stateless suite MUST pin parameter set, standard revision/errata, context and pure/prehash mode. **CRY-010:** signing keys MUST be scoped to authority/purpose with protected generation, custody, rotation and failure handling; a cryptographic key does not prove a device's physical honesty.

**CRY-011:** manifests and receivers MUST bound key/signature bytes, verification work and queued requests. Session and batch sizing MUST include actual framing, certificates, proofs and retransmissions rather than claim a universal compression factor.

Stateful schemes can be secure when one-time signing state is managed correctly; rollback or duplicate use can defeat that premise. The ban here concerns cloneable agent authority, not a claim that every correctly managed stateful deployment necessarily fails. \[[338](references.md#ref-338)\]

<a id="page-458"></a>

## Conjunctive authorization / bind both keys to one action

<sub>[PDF page 458](wwaa-master-specification-v5.6.1.pdf#page=476) · section key `pq_crypto_composite`</sub>

This /0.1 conjunctive envelope remains fully enforced for accepted uses. The fresh /0.2 pure-SLH suite is a separately authorized policy, not partial acceptance of this envelope.

**EARLIER /0.1 CONTRACT / BOTH REQUIRED COMPONENTS STILL VERIFY**

```
M = EncodeCanonical({protocol_id, profile_version, suite_id,
  execution_domain_digest, account_id, policy_epoch, authority_id,
  purpose, audience, operation_id, nonce, validity_and_fence,
  keyset_commitment, payload_digest})
accept = CurrentPolicyAllows(M)
      AND Verify_SLH(pk_slh, M, ctx, sig_slh)
      AND Verify_ML(pk_ml, M, ctx, sig_ml)
# Payload digest is typed; keyset binds BOTH algorithms and public keys.
# Missing, duplicated, swapped or unsupported components reject.
```

**CRY-012:** both components MUST authenticate the same canonical action and context, including the committed keyset, suite, policy epoch and original operation. Component ordering, exact lengths, encoding and public-key validation MUST be unambiguous.

**CRY-013:** verification MUST require every mandated component and the current authority policy; fallback to one signature, algorithm substitution or an unapproved alternate leaf MUST fail. Partial verification cannot authorize a lower-risk version of the same transaction implicitly.

**CRY-014:** the profile MUST document its unforgeability/composition assumptions, key generation and shared failure domains. A shared hash, stolen recovery secret, parser bug or malicious policy update can defeat the system without two independent mathematical breakthroughs.

| Operational issue | Required treatment |
| --- | --- |
| Availability and custody | Both required signers must be available. Bound retries and use the separately authorized recovery path; do not convert an AND policy into OR during an outage. |
| Performance | Benchmark the 34,419-byte signature pair and verification cost on actual border hardware. Advertise limits and apply cheap authenticated admission before expensive work. |
| Standardization claim | RFC 10073, published as a Proposed Standard in November 2026, combines ML-DSA with traditional algorithms for X.509/PKIX. It does not standardize this SLH-DSA + ML-DSA pair. |

Use separate purpose-bound keys and independently controlled custody where required. Different algorithm names do not by themselves establish independent implementation or compromise risks. \[[339](references.md#ref-339)\] Chapter 38 defines prospective cutover; no transition silently changes AND to OR or drops a required signature.

<a id="page-459"></a>

## Private sessions / signatures do not create a shared secret

<sub>[PDF page 459](wwaa-master-specification-v5.6.1.pdf#page=477) · section key `pq_crypto_sessions`</sub>

Session authentication, confidential key establishment and encrypted record protection are separate dependencies.

| Stage | Proposed complete contract |
| --- | --- |
| Authenticate endpoints | Bind both identities, authorized keys, roles, negotiated suite/capabilities and transcript. Scope the handshake to the intended tenant, branch and channel. |
| Establish secret material | For the selected /0.2 target, use a qualified Chapter 38 KEM profile or independently provisioned high-entropy PSK. The earlier /0.1 ML-KEM option remains explicit history; a signature supplies no shared secret. |
| Derive and confirm keys | Use a specified KDF over secret material and the authenticated transcript; derive directional encryption/MAC, confirmation and export keys with different labels. Reject failed decapsulation/confirmation. |
| Protect records | Pin a reviewed AEAD or a fully specified duplex channel construction, counters, associated context, limits, rekey and replay rules. HTTPS transport and application encryption require separate inventories. |

The /0.1 table allowed qualified ML-KEM, which adds its module-lattice assumption to confidentiality. The /0.2 selection changes that admission explicitly. Qualify the entire authenticated session, including recipient-key and code delivery; do not retrofit a ban into earlier history. \[[333](references.md#ref-333)\]

**CRY-015:** a confidential session MUST have authenticated key establishment, KDF, confirmation and record protection with pinned parameters. **CRY-016:** no-ECC assurance MUST inventory TLS/QUIC, endpoint certificate chains, identity providers, proxies, HSM paths and recovery channels; a classical required dependency invalidates an end-to-end no-ECC claim.

**CRY-017:** implementations MUST prevent downgrade, cross-tenant transcript substitution and unknown-key-share acceptance, and declare forward-secrecy and compromise-recovery properties actually provided. Static KEM keys plus later compromise need explicit treatment; a ratchet name is not a proof.

**CRY-018:** a Keccak-duplex channel remains unqualified until its exact authenticated-encryption construction, nonce/state discipline, test vectors and analysis are given. An existing reviewed AEAD may be selected explicitly; the profile MUST NOT advertise a pure-Keccak transport it has not implemented.

<a id="page-460"></a>

## Swarm channels / cloning and attribution remain separate risks

<sub>[PDF page 460](wwaa-master-specification-v5.6.1.pdf#page=478) · section key `pq_crypto_channels`</sub>

Stateless signatures remove one-time-signature index management; they do not remove ordinary execution, session or money state.

| Risk after snapshot or fork | Required boundary |
| --- | --- |
| Reused channel key and nonce | A restored worker cannot continue an old directional counter independently. Obtain a new authorized session/incarnation or use a qualified nonoverlapping lease with receiver enforcement. |
| Duplicated business authority | A new session does not create new spend, capacity or mandate budgets. Preserve existing original-operation IDs, owner reservations and fence checks. |
| Shared MAC attribution | Both MAC-key holders can generate a valid MAC. A receipt carrying only that MAC cannot establish which holder authored it to a third party. |
| Batch proof over MACs | Proving that a MAC verified does not identify its creator. Transferable authorship needs independently authenticated contributor inputs or a qualified signed checkpoint/authorization relation. |

**CRY-019:** restored or cloned workers MUST re-establish fresh session authority or consume a specifically delegated nonoverlapping state allocation; receivers MUST enforce channel incarnation, epoch and monotonic replay bounds. New cryptographic state cannot reset VOUCH or mandate limits.

**CRY-020:** exported task, PoPE, royalty and PER evidence MUST distinguish peer-authenticated channel traffic from independently verifiable authorship. An enclosing STARK MUST bind the actual source-authentication relation required by the claimed attribution.

**CRY-021:** channels MUST define record/rekey limits, anti-replay storage, crash recovery, deletion of superseded secrets and termination on unresolved state rollback. Traffic accounting and rate limits MUST cover failed handshakes and invalid proofs as well as successful messages.

> **MEASURE THE COMPLETE PATH**
>
> The fresh SLH-DSA-SHAKE-256s signature is 29,792 bytes before framing. Amortize qualified authentication over bounded sessions where appropriate. Include key distribution, transcript/proof bytes, batching delay, archive retention and recovery traffic in measured cost; Chapter 38 supplies the successor contracts.

Tenant isolation and CLIENT's epistemic/execution separation remain controlling. An LLM does not acquire signing authority because its output passed a model verifier; deterministic mandate and effect-time checks still own authorization.

<a id="page-461"></a>

## Proof-path closure / inspect every layer through acceptance

<sub>[PDF page 461](wwaa-master-specification-v5.6.1.pdf#page=479) · section key `pq_crypto_proofs`</sub>

A hash-based commitment component does not certify a complete post-quantum zero-knowledge argument.

| Layer | Required qualification |
| --- | --- |
| Statement and trace | Pin public inputs, private witness relation, exact program/verifier, source authority and finality, integer/resource bounds and model versions where a learned gate is proved. |
| IOP and commitment | Specify field, extension degree, code rate, query counts, grinding, commitment hashes and soundness budget. FRI and WHIR are components whose selected instantiation must be analyzed. |
| Fiat-Shamir and recursion | Bind the full transcript and recursive statement. Establish the applicable classical/quantum random-oracle analysis and cumulative composition losses; security does not follow from the word STARK. |
| Final verifier and host | Inventory outer proofs, precompiles, verifier upgrades, checkpoint/vote signatures, bridge clients and runtime/compiler assumptions. Enforce bounds before costly verification. |

**CRY-022:** the selected no-ECC proof path MUST exclude elliptic-curve commitments and wrappers, including KZG or Groth16/BN254/BLS12-381 components, wherever acceptance relies on them. The same closure applies to recursive aggregation and bridge finality.

**CRY-023:** each proof profile MUST publish its exact relation, security assumptions, parameters, versioned implementation and full end-to-end verifier dependency graph. **CRY-024:** a claimed PQ soundness level MUST account for the actual Fiat-Shamir/quantum analysis, multi-proof composition and recursion rather than infer strength from hash output size.

**CRY-025:** zero knowledge, data availability, finality, source truth and funded settlement MUST remain separately qualified. A transparent proof can reveal its public inputs and need not be zero knowledge; proving inference execution does not prove that a model's answer is true.

FRI and WHIR research supplies proximity-testing and commitment precedents; Fiat-Shamir research establishes conditional reductions for specified models. None is an off-the-shelf proof that a chosen WWAA verifier is quantum sound, private or inexpensive. Retain IBC-005–008 and the exact source owner. \[[345](references.md#ref-345)\] \[[346](references.md#ref-346)\] \[[347](references.md#ref-347)\] \[[323](references.md#ref-323)\]

<a id="page-462"></a>

## Policy-root accounts / stable identity, changing authority

<sub>[PDF page 462](wwaa-master-specification-v5.6.1.pdf#page=480) · section key `pq_crypto_identity`</sub>

Commit authorization policy without treating an address commitment as permanent secrecy or a globally privileged identity.

| Object | Proposed binding |
| --- | --- |
| Stable account anchor | A self-certifying initial descriptor/root, namespace and creation domain identify the account. Later active policy roots are versioned state; changing a policy does not silently change every historical account identity. |
| Active policy root | Bind current policy epoch, allowed purposes, keys/thresholds, recovery leaf commitment, suite policy, authority and predecessor transition. Verifiers obtain an authenticated current head. |
| Leaf execution | Prove membership of the precise authorized leaf and validate its complete predicate against the current state, original operation and expected action. A Merkle path alone grants no permission. |
| Key disclosure | Hash commitments can reduce exposure of unrevealed keys. Reused keys, prior spends, manifests, certificates or peer logs may already reveal them; PQ signature security remains necessary. |

**CRY-026:** identifiers and policy updates MUST distinguish stable account identity from the mutable active authorization root. Root changes MUST use authenticated predecessor binding, monotonic epoch and compare-and-swap/fencing at the actual authority.

**CRY-027:** policy leaves MUST bind algorithm/keyset, allowed action, audience, domain and validity/recovery conditions. Unknown critical predicates, stale roots and alternate-leaf downgrade MUST fail. **CRY-028:** clients MUST NOT describe committed keys or ZK presentation as universal anonymity or protection after public exposure; disclose actual linkage and metadata limits.

Draft BIP-360 proposes Pay-to-Merkle-Root and distinguishes long-exposure protection from short-exposure attacks requiring PQ signatures. Draft EIP-8141 provides a frame-transaction account-abstraction precedent, not this DID method or policy-tree wire format. WWAA must define and test its own account resolution and transition rules. \[[343](references.md#ref-343)\] \[[341](references.md#ref-341)\]

This remains substrate-agnostic: an ordinary agent, organization or person can hold the same cryptographic account type. No constitutional key, official human credential or global name registrar is introduced.

<a id="page-463"></a>

## Sealed ordering / constrain disclosure without promising invulnerability

<sub>[PDF page 463](wwaa-master-specification-v5.6.1.pdf#page=481) · section key `pq_crypto_ordering`</sub>

An optional ordering profile can hide a transaction before an accepted scheduling decision; it cannot supply missing signature security or settlement finality.

| Bounded mechanism | Required contract |
| --- | --- |
| Submission ticket | Bind ciphertext commitment, sender/ticket authority, resource limits, ordering domain/epoch, fee policy and original operation. Authenticate the ticket under the selected assurance profile. |
| Order commitment | Specify what fixes the order, who can reorganize it, the finality threshold and rejection/replacement rules. Scheduling commitment is not automatically irrevocable ledger finality. |
| Disclosure and execution | Bind keys/plaintext to the committed ticket. Define decryptor authority, premature release, withholding, invalid decryption, retries and cancellation/refund handling. |
| Residual exposure | Metadata, precommitted conditional strategies, key-publisher trust, plaintext after release and censorship remain explicit. A public key revealed once can remain exposed indefinitely. |

Draft EIP-8184 LUCID is an inclusion/scheduling design and does not mandate one universal encryption scheme. It explicitly discusses unmet construction requirements and uses a ChaCha20-Poly1305 data-encryption mechanism. It is a useful research precedent, not evidence that a pure-Keccak, fully PQ encrypted mempool is already available. \[[342](references.md#ref-342)\]

**CRY-029:** a sealed-ordering profile MUST specify its actual encryption, ticket authentication, order/finality, decryption and availability assumptions, including every key-publisher dependency. **CRY-030:** missing or invalid release MUST follow bounded liveness, fee and original-operation recovery rules; no hidden retry may double-execute an order.

**CRY-031:** ordering privacy MUST NOT be advertised as eliminating key sniping, MEV, front-running or censorship generally. A compromised signing scheme remains compromised after reveal; authorized execution and asset-owner checks remain required.

P1 can use ordinary authenticated execution without a public mempool. Selecting this research extension requires a real deployment need and measured latency/availability. Application signing, transaction ordering and the release of private information are different authority decisions.

<a id="page-464"></a>

## Sunset and recovery / remove circular upgrade authority

<sub>[PDF page 464](wwaa-master-specification-v5.6.1.pdf#page=482) · section key `pq_crypto_rotation`</sub>

Precommit an independently protected recovery path before an operational suite is weakened; do not depend on that weakened suite to create the escape path.

| Transition element | Required policy and state |
| --- | --- |
| Suite status evidence | A scoped authorized feed publishes a signed, versioned warning/deprecation with evidence, effective conditions and freshness. ORIGIN can retain that evidence; it does not acquire global account-control authority. |
| Precommitted recovery | The owner selects recovery keys, thresholds, delay/challenge conditions and optional high-entropy secret commitment. Keep recovery custody outside the ordinary agent-signing boundary. |
| Latch activation | The actual policy authority applies its accepted rule to all affected purposes: SPEND, DELEGATE, grant changes and ROTATE_AUTH as applicable. Enforce the epoch and scope at effect time; disabling rotation alone leaves forged spending possible. |
| Recovery and reconciliation | Bind successor keys/root, original operation, inherited holds and pending effects. A source/destination timeout remains unresolved; activation cannot erase balances, warranties or care claims. |

**CRY-032:** suite deprecation and recovery MUST be authorized by the accepted scoped policy independently of the weakened suite, and address every affected effect permission; a ROTATE_AUTH-only latch is insufficient. An arbitrary SPINE-ORIGIN assertion MUST NOT impose a network-wide kill switch or confiscation.

**CRY-033:** recovery MUST preserve account identity, current epoch/fence, accepted liabilities and unresolved operations. **CRY-034:** stale status and partitions MUST have explicit bounded-risk/pending behavior; immediate network-wide enforcement cannot be assumed when nodes are disconnected.

**CRY-035:** a seed-preimage recovery option MUST use a high-entropy purpose-bound secret, protect it from disclosure/reuse and bind its proof to the account, nonce, successor and operation; qualify PQ soundness, backup access and custody independence. If its ZK mechanism is unavailable, clients MUST NOT silently reveal the seed or drop a required factor. Chapter 38 supplies source-applicability and successor gates; an advisory alone cannot decide a universal activation time.

> **RECORD WHAT CANNOT BE RETROFITTED**
>
> If the old operational scheme is already broken and no independent precommitted recovery authority or trusted prior checkpoint exists, the protocol cannot cryptographically distinguish the owner from an attacker with the same signing power. That case needs the accepted external review/recovery process; it is not solved by asking the broken key to approve a new one.

<a id="page-465"></a>

## Migration / preserve old evidence without reusing old authority

<sub>[PDF page 465](wwaa-master-specification-v5.6.1.pdf#page=483) · section key `pq_crypto_migration`</sub>

**Proposed v5.6.1 application** · [475a / What assurance survives composition?](37-mathematical-models-and-verification.md#page-475a)

Fresh PQ genesis and migration of an existing community have different starting conditions; the latter must inventory what already exists.

| Migration stage | Required outcome |
| --- | --- |
| Inventory and policy | Enumerate accounts, object roots, archives, mandates, credentials, receipts, payment rails and software/transport trust. Classify historical verification, current authorization and confidentiality separately. |
| Precommit and checkpoint | While current authority is still accepted, establish independent recovery and authenticated suite-policy transitions. Archive exact original bytes, evidence, encumbrances and qualified checkpoint provenance. |
| Dual representation | Retain immutable legacy identifiers and publish authorized typed successor commitments. Rehashing old bytes authenticates those bytes under a new record; it does not recreate a valid original signature after compromise. |
| Cutover and recovery | Fence superseded operational authority, preserve original operations and protected claims, and validate successor access before enabling new risk. Keep export, restore and late authorized recovery paths usable. |

**CRY-036:** migration MUST maintain an explicit mapping between original evidence and successor commitments, with the authority/time basis for every attestation. New authorization MUST use the selected current policy; historical verification MUST NOT become an executable mandate.

**CRY-037:** migrations MUST preserve accepted terms, royalties, escrows, guarantees, dispute state, care commitments and resource fences. A suite sunset MUST NOT itself void a claim or impose an unaccepted forfeiture deadline.

**CRY-038:** every legacy-only dependency MUST remain marked with its actual assurance. Unsupported BBS-style presentations, curve-based identity/Privacy Pass profiles or external rail signatures MUST be replaced by a separately qualified compatible profile, explicitly crossed as mixed assurance, or withheld from the no-ECC claim.

Draft BIP-361 discusses legacy-signature sunset after a future PQ output/signature path, with a proposed schedule and unresolved rescue assumptions. It supplies a migration debate, not an adopted WWAA deadline or authority to strand holders. \[[344](references.md#ref-344)\]

No automatic 0% capability-loss claim is made. Privacy, signature size, interaction, performance and third-party compatibility can change. Preserve an accessible, funded assistance and review path without silently introducing another operational god-key. Recorded ciphertext and bootstrap/code-delivery exposure have separate retention and recovery limits in Chapter 38.

<a id="page-466"></a>

## Qualification / prove the selected implementation boundary

<sub>[PDF page 466](wwaa-master-specification-v5.6.1.pdf#page=484) · section key `pq_crypto_qualification`</sub>

**Proposed v5.6.1 application** · [475a / What assurance survives composition?](37-mathematical-models-and-verification.md#page-475a)

Formal reasoning, adversarial testing and measurement complement one another; each produces a different kind of evidence.

| Evidence class | Required artifact |
| --- | --- |
| Mechanized transition model | State definitions, assumptions and theorems for authorized effects, conservation, replay, policy epochs and recovery. Bind the model version to an implementation-refinement argument; distinguish proved lemmas from axioms or placeholders. |
| Cryptographic validation | Known-answer and negative vectors, independent cross-implementation encoding/verification, composition analysis, side-channel/fault review and pinned library/toolchain versions. |
| Adversarial implementation tests | Malformed keys/proofs, omitted transcript inputs, downgrade, replay, stale policies, cloned sessions, cross-tenant substitution, verifier upgrade and crash/recovery sequences. |
| Performance and operations | Signature/handshake/proof bytes, verify/prove latency, peak memory, energy, batch delay, throughput, failure rates, status availability and signer recovery on target hardware. |

**CRY-039:** release claims MUST identify the implemented suite and verifier versions, actual formal-proof scope, independent vectors and adversarial outcomes. AI-generated code or Lean source containing unproved obligations MUST NOT be presented as completed verification.

**CRY-040:** operational admission MUST be bounded by measured resources, retained evidence and recoverable failure behavior; invalid traffic MUST NOT force unlimited proving/verification work. A batch proof or advertised compression factor MUST NOT replace finality, funded settlement, source authentication or source availability.

The coding pipeline can use LLM-guided differential fuzzing to propose unusual inputs and compare independent implementations. Keep generated tests and minimized counterexamples reproducible, sandbox model access, and require an authorized reviewer for security-policy or production-key changes. Learned verifiers are not allowed to rewrite the cryptographic acceptance predicate.

> **SPECIFICATION FIRST, THEN IMPLEMENTATION CLAIMS**
>
> The proposed no-ECC path is concrete enough to implement in stages: typed commitments and stateless signing; complete sessions and policy recovery; then qualified proof aggregation and optional sealed ordering. A laboratory proof cost is not a public-network capacity promise.

This master specifies requirements and fixtures. It contains no running WWAA PQ circuit, audited composite construction, independently measured border implementation or completed Lean refinement proof.

<a id="page-467"></a>

## Research status / standards, drafts and WWAA proposals

<sub>[PDF page 467](wwaa-master-specification-v5.6.1.pdf#page=485) · section key `pq_crypto_sources`</sub>

Primary-source status checked 26 November 2026. Keep the date and scope attached when citing emerging research.

| Source | Verified status and use in this master |
| --- | --- |
| NIST FIPS 203 / 204 / 205 | Final standards published 13 August 2024 for ML-KEM, ML-DSA and SLH-DSA. Pin applicable errata and implementation evidence; algorithm selection is not module validation. \[[333](references.md#ref-333)\] \[[334](references.md#ref-334)\] \[[335](references.md#ref-335)\] |
| EF PQAI #0 / #1 | Posts dated 23 and 24 November 2026. They advocate a hash-centered transition and recommend Keccak-family primitives; they do not announce completed deployment or prove immunity to future AI cryptanalysis. \[[331](references.md#ref-331)\] \[[332](references.md#ref-332)\] |
| EIP-8292 | Draft aggregator-role proposal, created 7 June 2026. It delegates cryptographic/wire details to leanSpec and discusses stateful XMSS-style signatures and proof costs; it supplies no universal 250x WWAA compression guarantee. \[[340](references.md#ref-340)\] |
| EIP-8141 / EIP-8184 | Draft frame-transaction and LUCID proposals. They provide account-abstraction and commit-before-reveal precedents, not an implemented WWAA account or universally PQ encrypted mempool. \[[341](references.md#ref-341)\] \[[342](references.md#ref-342)\] |
| BIP-360 / BIP-361 | Draft P2MR and legacy-signature migration proposals. Distinguish long/short key exposure and proposed adoption schedules; neither is a WWAA standard. \[[343](references.md#ref-343)\] \[[344](references.md#ref-344)\] |
| IETF RFC 10073 | Proposed Standard published November 2026 for ML-DSA with traditional algorithms in X.509/PKIX. The two-PQ-scheme AND construction here is separately proposed and needs analysis. \[[339](references.md#ref-339)\] |
| FRI / WHIR / Fiat-Shamir | Primary proof-system research with explicit constructions and assumptions. Applicability to an instantiated recursive verifier must be demonstrated. \[[345](references.md#ref-345)\] \[[346](references.md#ref-346)\] \[[347](references.md#ref-347)\] |

The five-round-versus-35-round comparison is attributed to the EF rationale, not elevated to a protocol invariant or an apples-to-apples security score. This profile preserves a declared threat model, conservative selection, explicit migration and measured implementation qualification. Source statuses on this page were checked for v5.3; Chapter 38 adds the dated v5.4 evidence and successor selections.

[← Chapter 35 — From a bounded workflow to the mesh](35-from-a-bounded-workflow-to-the-mesh.md) · [Contents](README.md) · [Chapter 37 — Mathematical models and verification →](37-mathematical-models-and-verification.md)
