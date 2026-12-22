# Chapter 38 — Cryptanalytic resilience and v5.4 migration

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Chapter 37 — Mathematical models and verification](37-mathematical-models-and-verification.md) · [Contents](README.md) · [Chapter 39 — Conserved decay and protected commitments →](39-conserved-decay-and-protected-commitments.md)

<a id="page-476"></a>

## Research update / respond to a verified result

<sub>[PDF page 476](wwaa-master-specification-v5.6.1.pdf#page=495) · section key `v54_research_scope`</sub>

The November 30 disclosure motivates explicit alternatives and migration readiness. Its implications must be assessed against the actual deployed construction.

Anthropic has published a four-paper lattice research package and accompanying Lean artifacts. Its repository attributes discovery to an internal Claude research model. The collection covers a quantum module-lattice algorithm and three sets of lattice reductions. The repository and CIRG statement provide primary confirmation; the protocol need not depend on the authenticity of a preceding social-media leak. \[[351](references.md#ref-351)\] \[[352](references.md#ref-352)\]

| Evidence level | Meaning for this revision |
| --- | --- |
| Published research | Record the exact theorem, definitions, artifact revision and known qualifications. An asymptotic algorithm is a mathematical result with a particular input family and cost model. |
| Present practical assessment | CIRG reports current attack costs far above existing attacks, with even 2^1000 quantum operations below its estimate for the smallest ML-KEM/ML-DSA sets. It recommends continuing PQ migration, strong supported parameters, diversity and agility. \[[352](references.md#ref-352)\] |
| Protocol decision | Introduce qualified hash-signature and alternative confidentiality options, inventories and migration gates. A new specification is not evidence that a live enclave already implements them. |
| Unknown future improvement | Track new reductions, concrete attack estimates and independent analysis. Neither a predicted breakthrough date nor an unsupported universal emergency deadline becomes a protocol fact. |

**RCH-001:** security claims MUST distinguish publication, mathematical validity, construction applicability, concrete attack cost and demonstrated exploitation. **RCH-002:** an advisory MUST retain its source revision, observed date, assumptions and unresolved questions; a social post or changed confidence level cannot alone authorize key replacement.

**RCH-003:** an assurance inventory MUST identify the actual v5.3 dependencies before assigning v5.4 status. The earlier session profile explicitly allowed a qualified ML-KEM choice; it did not already prohibit every structured-lattice KEM.

The claimed 85% insulation has no defined denominator or dependency measurement and is not adopted. Architectural scope is established per protected action and secret, under the existing CRY and owner-authority requirements.

<a id="page-477"></a>

## Asymptotics / keep the input family attached

<sub>[PDF page 477](wwaa-master-specification-v5.6.1.pdf#page=496) · section key `v54_theorem_scope`</sub>

The fixed-rank, growing-degree statement does not directly express the concrete security of every standardized lattice parameter set.

**SCOPE OF THE RELEASED MODULE-LWE STATEMENT**

```
T(n,k) <= 2^(c * k^8 * floor(log2(n))^2)
# A published theorem family, not a measured WWAA attack time.
# k fixed; n ranges over sufficiently large powers of two.
# The stated search instance also restricts modulus, noise and matrix.
# Machine steps are not fault-tolerant physical gate operations.
```

The release presents a search Module-LWE theorem for fixed positive rank, sufficiently large ring degree, bounded noise/modulus conditions and almost all square matrices. Its example requires 11\*k\*noise^2\*n &lt;= q &lt;= 2^n. These premises belong to the result; they cannot be erased when comparing a concrete scheme. \[[351](references.md#ref-351)\]

| Mapping step | Question the assessment must answer |
| --- | --- |
| Scaling variable | Which dimension, rank, modulus and error distribution actually vary? CIRG notes that NIST parameter families raise rank while retaining ring degree n=256; this differs from fixed-rank degree asymptotics. \[[352](references.md#ref-352)\] |
| Problem and transformation | Is the target search/decision LWE, key recovery, a short-vector task or signature forgery? Identify any reduction, matrix-shape conversion, rounding and distribution changes, with their costs. |
| Concrete resources | Account for constants, success amplification, memory, precision, preprocessing, oracle assumptions and fault-tolerant realization. A quantum word-RAM step count is not a wall-clock estimate. |
| Signature construction | Dilithium design analysis distinguishes MLWE key-recovery and SIS-family forgery assumptions. Mapping the new search theorem to an actual ML-DSA attack requires additional work. \[[354](references.md#ref-354)\] |

**RCH-004:** applicability reports MUST map the exact scheme/version and parameter distribution to the cited theorem. **RCH-005:** reports MUST separate asymptotic complexity from concrete security estimates and operational urgency. **RCH-006:** reports MUST NOT represent common ring structure or a broken proof assumption alone as a demonstrated key-recovery or forgery procedure.

The last rule does not establish safety of ML-DSA: a practical key-recovery attack can defeat signing. It requires the construction-level analysis that distinguishes a risk signal, an applicable attack and an executable compromise.

<a id="page-478"></a>

## Exposure inventory / classify the protected property

<sub>[PDF page 478](wwaa-master-specification-v5.6.1.pdf#page=497) · section key `v54_exposure_matrix`</sub>

Record what a dependency protects and how failure would reach an actual WWAA object or effect.

| Surface | v5.4 interpretation and action |
| --- | --- |
| SHAKE roots and Merkle commitments | The disclosed module-lattice method does not directly target their algebraic construction. Retain exact hash domains, security budgets, original bytes and migration maps; do not label them immune to all attacks. |
| Hash-based proof path | Keep the no-curve/no-lattice-wrapper target where selected. Verify the actual polynomial commitment, transcript, soundness, recursion and complete verifier chain; hash use alone does not qualify a STARK. |
| SLH-DSA roots and recovery | Retain qualified stateless hash-based authority. Protect key custody, standardized parameter choices, message binding and independent recovery; a cryptographic assumption does not attest physical truth. |
| SLH-DSA AND ML-DSA border | A correctly composed AND verifier retains the uncompromised component as a barrier, subject to composition and implementation assumptions. Change future suite requirements through accepted policy; never strip a required signature from an old envelope. |
| ML-DSA-only session authority | Inventory active authentication, delegation and transcript uses. Provide a qualified replacement profile and bound lifetime; assess concrete attacks separately from family-level concern. |
| Transport, archive and external gateway | Inventory actual KEM, certificate, PSK, resumption and payload-encryption paths. Assess recorded ciphertext separately from active impersonation. A browser name or TLS version does not identify the complete negotiated protection. |

**RCH-007:** dependency records MUST separate confidentiality, authenticity, integrity, proof soundness and recovery. **RCH-008:** assurance MUST be the intersection of required path guarantees, including external authorities and stored historical material; counts of nominally unaffected modules MUST NOT replace that assessment.

**RCH-009:** new-suite admission MUST preserve accepted terms, nonces, resource holds, royalty payables and unresolved operations. An advisory or deprecation cannot convert evidence of an earlier event into a fresh authorization or cancel outstanding cover.

This is a WWAA design assessment, not a claim that the publication audited every STARK, wallet, HSM or browser. Module-level labels are inputs to the existing full-path CRY qualification, not certificates of complete safety.

<a id="page-479"></a>

## Hash security / distinguish search, collisions and composition

<sub>[PDF page 479](wwaa-master-specification-v5.6.1.pdf#page=498) · section key `v54_hash_budget`</sub>

Removing cyclotomic structure changes the assumption set. It does not eliminate generic quantum attacks or common implementation failures.

| Property | Qualified engineering interpretation |
| --- | --- |
| Preimage search | For an ideal b-bit target with the applicable oracle access, Grover-style search has a square-root query scaling, often expressed as roughly 2^(b/2). Real cost also includes coherent evaluation, depth and parallelism. \[[355](references.md#ref-355)\] |
| Collision search | The generic quantum collision setting has different query scaling: Brassard-Hoyer-Tapp gives a cube-root bound under its model, commonly associated with roughly 2^(b/3) for ideal collision targets and suitable resources. Grover-only claims omit this distinction. \[[356](references.md#ref-356)\] |
| SHAKE and truncation | A wider XOF output does not increase strength indefinitely. The construction capacity, required property, output length, number of targets and total queries all matter. Preserve Chapter 36 exact function and domain rules. \[[336](references.md#ref-336)\] |
| Merkle and proof composition | Identify which reductions require collision, second-preimage, preimage, multi-target or quantum random-oracle assumptions. Include tree size, reused keys, transcript count and proof soundness in the total failure budget. |

**RCH-010:** hash-security claims MUST state the property, output length, capacity/construction, adversary query model and concrete resource assumptions. **RCH-011:** cryptographic profiles MUST retain a cumulative security budget for the object lifetime and workload; arbitrary output widening MUST NOT be labeled equivalent security-bit growth.

**RCH-012:** a no-structured-lattice profile MUST inventory its shared hash, implementation, entropy and custody failure domains and retain a separately authorized future-suite path. Function-family uniformity simplifies some engineering while increasing correlated exposure.

> **NO IMMUNITY CLAIM**
>
> The proposed hash-heavy direction narrows the particular algebraic dependency under review. Its assurance still depends on correct constructions, actual parameter choices, uncompromised secrets, current authorization and reviewed implementations.

These query models are background for threat budgeting, not practical attack benchmarks on SHAKE256. No new universal security exponent is assigned to the full WWAA stack.

<a id="page-480"></a>

## Formal artifacts / evidence for a scoped migration decision

<sub>[PDF page 480](wwaa-master-specification-v5.6.1.pdf#page=499) · section key `v54_formal_response`</sub>

Machine checking strengthens a precise mathematical claim. Operational response still needs statement review, implementation mapping and an accountable authority.

The release records formalization differences, unformalized remarks and a conditional result; statement-to-paper correspondence still needs review. This publication inspected the documentation without replaying the build. \[[351](references.md#ref-351)\]

| Review gate | Evidence to retain |
| --- | --- |
| Reproducible artifact | Source commit/digests, toolchain and dependency pins, exact theorem/definition names, build/checker outputs, permitted axioms and an explicit list of excluded or conditional statements. |
| Independent interpretation | A review of whether the formal statement means the claimed attack and whether its inputs include the intended scheme. Successful checking cannot repair a statement about the wrong parameter family. |
| Operational classification | Observation, applicability review, candidate mitigation, qualified admission, scheduled deprecation or incident response. Each state names its owner, affected objects and actual trigger. |
| Continuity and rollback control | Precommitted recovery, monotonic policy epochs, authenticated suite negotiation and durable original-operation records. Preserve pending obligations; reject downgrade and replay during coexistence. |

**RCH-013:** a formal-verification claim MUST identify the checked statements, trusted definitions/axioms, checker versions and scope; publishing a repository is not evidence that the reporting operator reproduced its checks. **RCH-014:** implementation admission MUST additionally qualify parsing, state, arithmetic, side channels, entropy and failure recovery.

**RCH-015:** source confidence and cryptographic policy MUST have separate owners. Authenticated research advisories are evidence, not a global SPINE-ORIGIN power to rotate or seize accounts. **RCH-016:** migration triggers MUST be explicit and prospective, with tested replacement capacity, independent recovery and partition behavior; unsupported emergency assumptions cannot bypass existing rights or authority.

The repository also labels this lattice project as a research artifact with manual CI selection and no Palomar submission at observation time. These labels describe distribution and checking scope, not a verdict on mathematical correctness. \[[353](references.md#ref-353)\]

<a id="page-481"></a>

## Signing policy / prefer a stateless agent authority

<sub>[PDF page 481](wwaa-master-specification-v5.6.1.pdf#page=500) · section key `v54_signing_scope`</sub>

WWAA-CRYPTO-PQ/0.2 removes mandatory module-lattice signing from fresh agent admissions while retaining explicit compatibility and migration rules.

| Proposed path | Accepted meaning |
| --- | --- |
| Root and independent recovery | Retain the exact SLH-DSA profile, scoped recovery policy and protected key custody. No new global recovery issuer is introduced. |
| Fresh cloneable agent authority | Candidate default WWAA-SIG-SLH-256s/0.1: SLH-DSA-SHAKE-256s with the canonical WWAA action/transcript binding. Amortize authentication through qualified bounded sessions; do not substitute one-time signing keys in a VM image. |
| Fresh border admission | A prospectively accepted pure-SLH suite may replace the earlier AND suite for new operations. Existing required components remain binding until an authorized policy transition. |
| Optional stateful acceleration | WWAA-SIG-STATEFUL/0.1 is a separately qualified signer service with exclusive key/state ownership. Agents request signatures; they do not hold clonable one-time private material. |
| Alternative signature families | MAYO or CROSS may be evaluated as research profiles. A family name, benchmark or current submission status is not an interoperability or deployment approval. |

**SIG-001:** fresh admissions selecting the v5.4 signature target MUST declare the actual SLH-DSA parameter set, canonical payload, context, authority, account epoch and replay rules. **SIG-002:** cloneable agent runtimes MUST NOT own stateful one-time signing material under this target; a separately admitted service MUST expose its actual isolation and state guarantees.

**SIG-003:** session or batch amortization MUST retain per-action mandate, original-operation and resource checks. A valid channel cannot authorize arbitrary later actions. **SIG-004:** compatibility with ML-DSA or a former composite MUST be explicitly scoped; a parser MUST NOT infer that a changed document version has removed an accepted signature requirement.

This is a forward engineering choice, not a statement that an online ML-DSA deployment has been practically forged. The cryptanalytic evidence assessment remains separate from the owner's adopted suite policy. CRY authority, recovery and confidentiality requirements continue to apply.

<a id="page-482"></a>

## Short-lived delegation / scope the authority and its cost

<sub>[PDF page 482](wwaa-master-specification-v5.6.1.pdf#page=501) · section key `v54_signing_delegation`</sub>

Reducing how often a long-lived key signs can reduce work. It does not erase signature bytes, delegated authority or restart state.

| Exact standardized choice | Public key / signature bytes |
| --- | --- |
| SLH-DSA-SHAKE-256s | 64 / 29,792. Proposed small-signature default for new root, agent and border credentials. |
| SLH-DSA-SHAKE-256f | 64 / 49,856. A distinct candidate when measured signing cost justifies its larger wire object. |
| Earlier 256s + ML-DSA-87 AND pair | 2,656 / 34,419 before framing. Moving to pure 256s removes 4,627 signature bytes; moving to pure 256f increases total signature bytes by 15,437. |
| SLH-DSA-SHAKE-128s / 128f | 7,856 / 17,088 signature bytes belong to different security-category parameter sets. They are not the sizes of the 256s/256f target. |

These signature sizes follow the standardized parameter sets; they are not full handshake sizes or latency measurements. A delegated public key, certificate chain, proof of inclusion, KEM ciphertext, retransmissions and policy evidence add bytes. \[[335](references.md#ref-335)\] \[[334](references.md#ref-334)\]

**SIG-005:** a short-lived delegation MUST bind issuer/account epoch, child public key and exact suite, purpose, audience, tenant, permitted roles, time/usage limits and revocation policy. A delegation proves authorization within that scope; it does not establish a shared secret. **SIG-006:** child admission MUST verify possession of its own key and bind the actual peer/session transcript; cached issuer evidence MUST satisfy current freshness and policy rules.

**SIG-007:** a Merkle batch of delegated keys MUST define leaf encoding, root signature, child inclusion proof, validity and single-key scope. A generic WOTS+ leaf is not a complete standardized protocol. **SIG-008:** implementations MUST measure end-to-end signing, verification, admission and transport on the selected hardware and workload, including cold-start tree generation and denial-of-service load.

No microsecond or millisecond service guarantee is adopted. Transferable receipts require an admitted asymmetric authorship relation; a shared MAC lets both holders produce valid tags. Stateless signatures also do not make account nonces, permissions, entropy sources or private-key custody stateless.

<a id="page-483"></a>

## Optional stateful service / a restart is not a safety proof

<sub>[PDF page 483](wwaa-master-specification-v5.6.1.pdf#page=502) · section key `v54_signing_stateful`</sub>

An in-memory tree can be copied before its next leaf is used. Expiry limits acceptance time but cannot undo a reused one-time key.

| Failure or control | Required service behavior |
| --- | --- |
| Two VM clones share the same seed and leaf counter | Both can sign different messages with one one-time key. Exclude this custody model even when the tree is short-lived or RAM-only. |
| Crash after reservation or signature release | Consume the reserved leaf durably before release. Preserve the original operation; return its exact stored result or a bounded unresolved result. Never recycle an uncertain index. |
| Fresh tree after restart | Create independent key material using qualified entropy outside restored state. Obtain a fresh authorized incarnation/lease; fence the old one under the relying party's accepted policy. |
| Parallel signers and failover | Use one linearizable allocation owner or provably disjoint key spaces with controlled transfer. Backups and restore drills must preserve consumed capacity. A replicated counter without anti-rollback enforcement is insufficient. |

RFC 10033 specifically describes process/VM cloning, state reuse and backup hazards. NIST SP 800-208 profiles carefully controlled stateful HBS environments. These support treating a dedicated signer as an optional operational design rather than placing one-time keys inside arbitrary agent snapshots. \[[357](references.md#ref-357)\] \[[338](references.md#ref-338)\]

**SIG-009:** the service MUST bind tree identifier, exact algorithm/parameters, signer incarnation and exclusive state owner. **SIG-010:** it MUST enforce a monotonically consumed allocation before signature release, fail closed on uncertain ownership and retain auditable operation/result linkage without exposing secrets.

**SIG-011:** restoration MUST prove safe continuation or abandon the affected tree; expiry, process termination and a new wall-clock timestamp are insufficient. **SIG-012:** the implementation MUST preserve standardized hash/type identifiers and test vectors. RFC 9858 adds specific SHAKE256 HSS/LMS sets; replacing an algorithm's internals with arbitrary Keccak permutations is a new construction. \[[358](references.md#ref-358)\]

Non-exportable hardware can assist state ownership, but an HSM label alone proves neither rollback resistance nor correct failover. A parent SLH signature authenticating a tree does not prevent the child signer from misusing its leaves. The service remains unsupported until its failure tests pass.

<a id="page-484"></a>

## Border cutover / change the policy before changing the envelope

<sub>[PDF page 484](wwaa-master-specification-v5.6.1.pdf#page=503) · section key `v54_signing_cutover`</sub>

**Proposed v5.6.1 application** · [475a / What assurance survives composition?](37-mathematical-models-and-verification.md#page-475a)

A conjunctive verifier continues to require every committed component until the actual authority has approved a new suite.

| Transition state | Allowed action and preserved boundary |
| --- | --- |
| Inventory and proposal | Record the current suite, keyset, authority, active grants, receipt retention and peer support. Propose the exact successor suite and activation condition. |
| Authorized policy update | Use the current independently accepted update/recovery path. Bind predecessor epoch, successor keys/suite and the intended account. Require the actual owner and relying-party consent for changed assurance. |
| New admissions after activation | Accept the selected pure SLH profile only under the new epoch and negotiated rules. Reject omitted required signatures, OR fallback, algorithm confusion and stale-policy substitution. |
| Historical and in-flight work | Retain original signatures and policy meaning. Continue reconciliation under the original operation. Migration cannot erase escrow, warranty cover, royalties, care duties or dispute evidence. |

**SIG-013:** retiring ML-DSA-87 from an AND envelope MUST create an explicitly different suite and authorized policy transition; it MUST NOT silently reinterpret existing bytes as an SLH-only envelope. **SIG-014:** the remaining SLH component MUST authenticate the entire typed operation and required keyset/suite binding. The intended hedge assumes its implementation, key custody and parser remain sound.

**SIG-015:** a peer requiring two independently selected families MAY refuse a single-family successor. Such a requirement is a negotiated profile condition; it does not change universal base-layer admission. **SIG-016:** MAYO/CROSS evaluation MUST pin the actual specification, parameters, implementation, proof assumptions and side-channel review; source diversity alone does not prove independent failure modes.

NIST's May 2026 announcement advances MAYO to round three; CROSS is absent from that list. MAYO's current submission uses oil-and-vinegar maps; CROSS v2 specifies restricted-decoding assumptions and a Fiat-Shamir construction. Neither is adopted here as a standardized replacement. \[[359](references.md#ref-359)\] \[[360](references.md#ref-360)\] \[[361](references.md#ref-361)\]

<a id="page-485"></a>

## Physical evidence / separate enrollment from continuing trust

<sub>[PDF page 485](wwaa-master-specification-v5.6.1.pdf#page=504) · section key `v54_signing_devices`</sub>

A device-controlled key can reduce repeated dependence on a vendor signature path. The enrollment evidence and later device state retain their own limits.

| Proposed object or event | Required treatment |
| --- | --- |
| Enrollment record | Bind the verifier challenge, actual device key possession, measured state, firmware/TCB version, vendor chain, accepted assurance and owner. Keep the original evidence bytes and verification time. |
| Operational key or Merkle schedule | Register the device's own credential under the accepted policy. Bind purpose, measurement scope, freshness, sequence and lifecycle. Hashing a key does not prove that a particular physical sensor controls it. |
| Later telemetry | Authenticate observations under current credentials; preserve calibration, counterparty corroboration and audit uncertainty. A valid key cannot make a sensor reading true or prove that the device is still uncompromised. |
| Firmware change, compromise or custody transfer | Follow an explicit re-enrollment/rotation/revocation rule and scoped review. Retain prior observations and funded warranty/care obligations; do not reset history or key-use state. |

**SIG-017:** a PoPE enrollment MUST state exactly which physical/firmware assertions came from vendor evidence and which came from independent observation. **SIG-018:** a later hash-based credential MUST NOT advertise that its predecessor enrollment has become stronger than the original evidence; a forged or compromised enrollment remains a trust defect.

**SIG-019:** continued use MUST pin freshness, re-attestation triggers, key expiry, compromise reporting and owner revocation. If live acceptance still relies on a vendor chain, that chain remains inside the assurance inventory. **SIG-020:** symmetric telemetry keys MUST be audience-scoped; MAC verification alone MUST NOT be treated as transferable device authorship or independent multi-party corroboration.

The reviewed AMD ABI 1.58 specifies ECDSA P-384/SHA-384 report signing. AMD's current capabilities page separately lists LMS PQ support for a later processor generation and links ABI 1.59, whose bytes were not retrieved here. This evidence does not establish universal ML-DSA adoption by TPM, SNP, TDX or HSM products. Inventory each actual device/firmware/chain. \[[362](references.md#ref-362)\] \[[363](references.md#ref-363)\]

<a id="page-486"></a>

## Qualification / measure the full signing service

<sub>[PDF page 486](wwaa-master-specification-v5.6.1.pdf#page=505) · section key `v54_signing_qualification`</sub>

The deployable artifact is an authenticated operation with durable ownership, not a fast primitive benchmark.

| Gate | Evidence required before enabling the profile |
| --- | --- |
| Interoperable signing | Known-answer and negative vectors for exact canonical contexts, payloads, parameter sets, pure/prehash modes and suite encodings across independent implementations. |
| Clone and rollback resistance | Fault injection before/after allocation, signature release, journal persistence, restore and failover. No repeated one-time index; no restarted action budget. Stateless paths still fence replay and copied credentials. |
| Capacity and latency | Actual full-message sizes, signing/verification latency distributions, CPU/memory cost, cold starts, tree precomputation and queue behavior under adversarial load. |
| Delegation and cutover | Expired/revoked/wrong-audience credentials, unknown policy epochs, missing hybrid components, old receipts and unresolved operations. All accepted obligations retain their original owners. |
| Physical enrollment | Device key substitution, forged or stale vendor evidence, firmware downgrade, cloned telemetry state, shared-MAC ambiguity and loss of calibration/custody. |

**SIG-021:** the conformance report MUST identify software/hardware versions, test vectors, fault model, measured workload and unsupported cases. **SIG-022:** batch or session optimization MUST report amortized cost together with maximum message size, first-use latency, cache/freshness behavior and the cost of reconnecting after compromise.

**SIG-023:** production authority MUST be withheld from an unqualified stateful service or experimental composite; the supported stateless path, an explicit pending state or owner review remains available under its declared policy. **SIG-024:** status changes MUST propagate through the same accepted authority and original-operation recovery rules as the rest of WWAA, with no global key, retrospective signature upgrade or automatic release of protected funds.

> **BENCHMARK THE FAILURE PATH**
>
> The decisive test for an ephemeral tree is two restored instances trying to use the same leaf. The decisive test for enrollment is a valid-looking credential bound to the wrong device or stale measurement. Successful nominal signatures do not answer either question.

These requirements refine CRY-001-040, CLIENT/ENCLAVE/BORDER and LAB/CARE/PoPE behavior. They supply a qualification plan and proposed fixtures; no running signer, device fleet, timing claim or signature implementation is certified by this document.

<a id="page-487"></a>

## Confidential channels / establish the actual secret

<sub>[PDF page 487](wwaa-master-specification-v5.6.1.pdf#page=506) · section key `v54_channel_scope`</sub>

Separate authentication, secret establishment, payload protection and transport. Each has a distinct dependency and failure time.

The proposed WWAA-CONFIDENTIAL-OBJECT/0.1 profile under WWAA-CRYPTO-PQ/0.2 makes the chosen KEM or provisioned secret explicit. Sensitive objects may receive an application envelope before crossing a browser, proxy, relay or settlement gateway. This does not establish that current TLS traffic is practically decryptable or that every browser negotiates the same group.

| Boundary | Required interpretation |
| --- | --- |
| Identity and authorization | An approved signature authenticates a key and transcript. Current policy still determines what its holder may disclose, request or settle. |
| Secret establishment | A KEM or independently provisioned high-entropy PSK supplies secret material. A public hash, signature, Merkle proof or MAC label does not establish private entropy between strangers. |
| Object protection | A qualified KDF and authenticated-encryption construction bind keys to the exact session/object context. KMAC alone is not an encryption scheme. |
| Transport and endpoints | TLS, proxies, client code, key discovery and updates retain their own trust requirements. Application encryption does not protect plaintext from its authorized endpoint or a compromised runtime. |

**CHN-001:** every confidential-channel claim MUST name the actual key-establishment suite, parameter set, key lifetime, authentication path, KDF and record protection. **CHN-002:** a profile requiring independence from cyclotomic module lattices MUST reject a solely ML-KEM-derived application secret; transport negotiation alone cannot satisfy that requirement.

**CHN-003:** retain TLS and validate its real negotiated group and certificate path; declare its scope separately from application protection. **CHN-004:** classify payload confidentiality lifetime, recording exposure and access to past ciphertexts before choosing migration urgency. Historical encryption risk and future signature-forgery risk are different questions.

RFC 10024 is a Proposed Standard published August 2026. Its X25519MLKEM768 group combines both shared secrets inside the TLS transcript/key schedule; its analysis cannot be transferred to an arbitrary WWAA combiner. The group is not a SHAKE-only or ECC-free construction. \[[364](references.md#ref-364)\]

<a id="page-488"></a>

## KEM candidates / pin variants before comparing costs

<sub>[PDF page 488](wwaa-master-specification-v5.6.1.pdf#page=507) · section key `v54_channel_candidates`</sub>

Unstructured LWE and binary Goppa-code KEMs diversify the assumed hard problem. Neither supplies immunity to future cryptanalysis.

| Candidate | Public key / ciphertext / secret bytes | Qualification point |
| --- | --- | --- |
| FrodoKEM-976-SHAKE | 15,632 / 15,792 / 24 | Standard salted variant; targets category 3. |
| FrodoKEM-1344-SHAKE | 21,520 / 21,696 / 32 | Standard salted variant; targets category 5. |
| eFrodoKEM-976 / 1344 | Same public keys; ciphertexts 15,744 / 21,632 | Distinct limited-reuse variants; never silently substitute their smaller encodings. |
| mceliece6688128 | 1,044,992 / 208 / 32 | Large cached public key; pc variant adds 32 ciphertext bytes. Pin the exact variant. |

The current Frodo specification uses SHAKE128 for public-matrix expansion, including the 976/1344 SHAKE variants; other specified hashing uses SHAKE256. Replacing SHAKE128 to fit a purity slogan would define a modified cryptosystem. The standard and ephemeral variants have different multi-ciphertext protections. \[[365](references.md#ref-365)\]

**CHN-005:** pin the complete authoritative algorithm revision, parameter/variant, exact byte lengths and interoperable vectors. **CHN-006:** public discovery MUST NOT advertise eFrodoKEM as an unrestricted reusable key. Its lifetime limit concerns ciphertexts produced under the key, not merely accepted business calls; the default candidate is the standard salted variant.

**CHN-007:** qualify implementation, entropy, decapsulation behavior, side channels, memory and message limits on the target platform. **CHN-008:** a key URI MUST resolve to authenticated, available bytes with a pinned digest, role, epoch and expiry. Caching reduces distribution traffic without extending the key authority or secrecy lifetime.

FrodoKEM and specified Classic McEliece sets entered ISO standardization in June 2026; the cited Frodo Internet-Drafts remain drafts. ISO status does not qualify a WWAA integration. For one million encapsulations under one cached mceliece6688128 public key, key-plus-ciphertext bytes average about 209.045 per encapsulation; this excludes signatures, framing, retrieval, rotation and all compute cost. It is arithmetic, not a performance benchmark. \[[367](references.md#ref-367)\] \[[366](references.md#ref-366)\] \[[368](references.md#ref-368)\] \[[369](references.md#ref-369)\]

<a id="page-489"></a>

## Authenticated establishment / bind the whole negotiation

<sub>[PDF page 489](wwaa-master-specification-v5.6.1.pdf#page=508) · section key `v54_channel_establishment`</sub>

An independently strong KEM cannot protect a channel whose peer key or selected suite can be silently substituted.

**BINDING CHECKLIST / NOT A NEW CRYPTOGRAPHIC CONSTRUCTION**

```
Bind before admission:
  protocol/version, branch/domain, tenant and endpoint roles
  stable peer anchors + active policy/key epochs
  offered-suite digest + selected complete channel suite
  each KEM/signature key digest, purpose and validity bounds
  fresh challenges, session id and restart incarnation
  actual KEM ciphertexts + application-context commitment
Then: approved authentication -> qualified KDF/combiner
      -> directional keys -> key confirmation -> ACTIVE
```

**CHN-009:** authenticate the exact peer KEM key and negotiated transcript under a currently accepted signing policy. Pin offers, selection, roles and all component keys to prevent downgrade, reflection and unknown-key-share substitutions. A signed URI without authenticated returned key bytes is insufficient.

**CHN-010:** select a reviewed complete key-establishment protocol and KDF/combiner. Multi-KEM protection requires an applicable security argument, explicit component ordering and failure semantics; concatenating secrets or XORing them is not by itself a specification. Do not transplant the TLS combiner outside its transcript assumptions. \[[364](references.md#ref-364)\]

**CHN-011:** use explicit key confirmation, directional key separation, nonce/sequence discipline and exact associated data. Invalid lengths, failed authentication, unsupported required suites or failed confirmation MUST abort activation without revealing a decapsulation oracle or triggering a commercial effect.

**CHN-012:** separately define PSK provisioning, peer scope, entropy, custody, replacement and revocation. A PSK transported solely through the dependency being avoided does not create independent confidentiality. Human passwords, public commitments and duplicated fleet-wide secrets cannot stand in for a qualified pairwise PSK.

> **APPLICATION MEANING SURVIVES THE CHANNEL**
>
> The confirmed session admits only its named permissions. Bind ciphertext to its tenant, recipient, object type, operation and policy context; a valid envelope cannot broaden disclosure or create a second payment. Existing WWAP, CLIENT and VOUCH owner checks remain required.

<a id="page-490"></a>

## Key lifetime / distinguish erasure from future recovery

<sub>[PDF page 490](wwaa-master-specification-v5.6.1.pdf#page=509) · section key `v54_channel_lifetime`</sub>

**Proposed v5.6.1 application** · [475a / What assurance survives composition?](37-mathematical-models-and-verification.md#page-475a)

Forward secrecy, compromise recovery and resistance to a later algorithmic break are separate claims.

| Event or design | What can and cannot follow |
| --- | --- |
| Long-lived recipient KEM key is compromised | Recorded ciphertexts to that key may reveal earlier session secrets. Caching the public key does not provide forward secrecy. |
| Ephemeral KEM key is erased after confirmation | This can limit later secret-state compromise under the selected protocol assumptions. A future practical algorithm recovering the secret from public transcript data is a different threat. |
| Only a symmetric hash/KDF ratchet advances | Erasing prior state can protect earlier message keys against a later state snapshot. An attacker who learns the current state can follow deterministic future updates. |
| Fresh secret is injected after compromise | Post-compromise recovery needs a specified protocol, authentic fresh entropy unknown to the attacker, and an endpoint no longer controlled by the attacker. |
| Object key is rewrapped under a stronger KEM | A captured older weak wrapper can still expose the same object key. Migration cannot erase an adversary's retained ciphertext or recover lost secrecy. |

**CHN-013:** define key epochs, reuse limits, erasure points, retained recovery material and the maximum retrospective exposure window. **CHN-014:** forward-secrecy or post-compromise claims MUST name the attacker model, fresh-secret source, erasure assumptions and endpoint/trust dependencies; a hash ratchet alone MUST NOT be labeled healing.

**CHN-015:** snapshot/restore MUST fence prior session incarnations, counters and nonce spaces before transmitting. Retry unresolved business work under its original operation; restoring cryptographic state does not replenish spending capacity. **CHN-016:** archive migration MUST inventory every decryptable key wrapper, backup and recipient copy; retain an explicit historical-exposure record when old ciphertext remains reachable.

The Frodo security guidance distinguishes reusable-key safety from forward secrecy: later private-key compromise exposes past sessions for that key. The lifetime rules above extend that distinction into WWAA object, archive and operation ownership. \[[366](references.md#ref-366)\]

<a id="page-491"></a>

## Channel rollout / qualify endpoints and preserve recovery

<sub>[PDF page 491](wwaa-master-specification-v5.6.1.pdf#page=510) · section key `v54_channel_rollout`</sub>

Deploy a narrow independent payload path where its confidentiality lifetime justifies the cost, then measure the complete implementation.

| Stage | Admission evidence |
| --- | --- |
| Inventory | Actual TLS group, termination points, KEM/signing dependencies, update delivery, payload lifetime, backups and required readers. No assumed browser or vendor suite. |
| Select and test | Pinned candidate, authenticated key distribution, complete transcript, KDF/record profile, test vectors, malicious ciphertext handling and platform limits. |
| Operate | Observable key epochs and status, bounded key retrieval, privacy-preserving telemetry, restart fencing, key confirmation and exception paths. |
| Migrate | Owner-approved new sessions and content keys; preserved operation IDs, durable reservations and pending settlement reconciliation. Historical exposure remains recorded. |

**CHN-017:** independent application confidentiality MUST include trusted client code and update delivery. A browser page loaded through a compromised authentication path can substitute encryption code or exfiltrate plaintext. Use an independently authenticated runtime/key bootstrap when asserting independence from that path.

**CHN-018:** no silent fallback is allowed when a required independent KEM, peer key, current policy or confirmation is unavailable. Fail or enter a declared pending path; ordinary compatibility traffic may use a separately labeled policy without inheriting the stronger claim.

**CHN-019:** protect large-key retrieval and decapsulation with bounded sizes, caching, expiry, request budgets and admission controls. Benchmark cold and warm key fetch, memory, throughput, tail latency, loss/fragmentation, denial-of-service exposure and rotation costs instead of promising microsecond handshakes.

**CHN-020:** session replacement MUST retain the previous operation's journal and unresolved-effect state. A timeout after external capture or execution remains UNKNOWN until reconciled; a new channel, suite, certificate or key epoch cannot release a hold or authorize replay by itself.

> **DEPLOYMENT STATUS**
>
> These are candidate channel contracts and qualification gates. No substitute KEM, browser integration, combiner or endpoint implementation is declared deployed by publishing v5.4. The source findings motivate agility and defense diversity; the actual risk owner chooses compatible scope and timing.

<a id="page-492"></a>

## Migration / activate a qualified successor under its owner

<sub>[PDF page 492](wwaa-master-specification-v5.6.1.pdf#page=511) · section key `v54_migration`</sub>

**Proposed v5.6.1 application** · [475a / What assurance survives composition?](37-mathematical-models-and-verification.md#page-475a)

Treat a research advisory, a policy decision and a production cutover as different events.

| Stage | Required evidence and state |
| --- | --- |
| Observe | Archive the source, reviewed claim and exact applicability. Identify signatures, secrets, history, hardware or transport actually relying on it. Do not convert a warning into a global emergency key. |
| Prepare | Select the successor suites and independent recovery. Inventory device credentials, delivered clients, archives, external partners, pending operations and protected funds; define unsupported paths explicitly. |
| Qualify | Run the selected record, signing, channel and migration fixtures. Measure complete bytes, latency, key distribution, peak memory, invalid-input cost and recovery behavior on target systems. |
| Authorize | The actual account/service owner accepts a signed transition naming old/new policy roots, epoch, scope, activation condition, compatibility behavior and preserved obligations. Current valid authority or independent recovery supplies the authorization. |
| Activate | Fence superseded new-action authority; establish authenticated successor sessions; keep historical verifiers and exact old bytes. Apply the chosen policy to delayed packets and pending operations without duplicate effects. |
| Reconcile and retain | Resolve UNKNOWN outcomes under original operations. Keep warranties, earned claims, consent, care cover and incident evidence. Rollback changes the permitted future deployment only through accepted policy; it does not restore a compromised key. |

> **NO UNIVERSAL CONSTANTS-COLLAPSE TRIGGER**
>
> A decision uses the actual affected construction, attacker capabilities, data lifetime, implementation evidence and accepted risk policy. An asymptotic improvement alone supplies no agreed numeric emergency threshold or synchronized network-wide switch.

Deploy a bounded HIA workflow and one qualified peer path first. Plaintext confidentiality must be checked at client execution, enrollment, storage, relay and recipient boundaries; maintain real service access and recovery through failures.

[← Chapter 37 — Mathematical models and verification](37-mathematical-models-and-verification.md) · [Contents](README.md) · [Chapter 39 — Conserved decay and protected commitments →](39-conserved-decay-and-protected-commitments.md)
