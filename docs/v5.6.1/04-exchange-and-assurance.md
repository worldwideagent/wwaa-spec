# Chapter 4 — Exchange and assurance

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Chapter 3 — Origin evidence and attribution](03-origin-evidence-and-attribution.md) · [Contents](README.md) · [Chapter 5 — Publisher rights and use →](05-publisher-rights-and-use.md)

<a id="page-115"></a>

## A complete consultation on the wire

<sub>[PDF page 115](wwaa-master-specification-v5.6.1.pdf#page=125) · section key `wire_flow`</sub>

A small set of durable transitions makes the successful path and its recovery behavior explicit.

<a id="figure-10"></a>

**[View figure in the PDF](wwaa-master-specification-v5.6.1.pdf#page=125)** · Figure 10. The normal exchange. A consumer may retain an answer without promoting it; payment does not require local acceptance unless the quote explicitly purchases an outcome.

For a knowledge-answer tariff, discover an eligible publisher and accept a scoped quote. Pin units, rights, expiry, refunds, royalties, upstream terms, maximum obligation and settlement conditions. Bind the exact result/dependency manifest before capture; consent records the use and accepting authority.

The publisher reserves budget, checks and persists the answer as RESULT_READY, captures once, then releases the retrievable artifact. Compute instead may bill agreed capacity, prefill or partial-stream intervals: persist the required meter/evidence and promised output first. A timeout always reconciles the original operation, never a fresh charge.

The receiving gateway verifies the envelope and appends an Episode. Evaluation and promotion are local later steps. An optional vouch binds a qualified consumption event to an outcome record. Revalidation subscriptions remain active for the agreed retention and freshness period.

<a id="page-116"></a>

## Discovery, rights and API shape

<sub>[PDF page 116](wwaa-master-specification-v5.6.1.pdf#page=126) · section key `discovery`</sub>

Negotiate the service contract before accepting either content or economic liability.

Use HTTPS in the first interoperable profile. WWAP-ROUTE discovers a publisher when its host is unknown. Keep /.well-known/wwap.json as a proposed manifest alias; spine.json may be a documented compatibility alias. Public registration and namespace work remain necessary. A well-known location does not establish trusted identity. \[[26](references.md#ref-26), [50](references.md#ref-50)\]

| Operation | Proposed endpoint | Meaning |
| --- | --- | --- |
| ROUTE | POST /wwap/v1/route/interest | Bounded prefix/topic discovery; signed referral/quote or permitted reusable result. |
| DISCOVER | GET /wwap/manifest | Profiles, issuer keys, purpose limits, rails and correction feed; optional well-known alias. |
| QUOTE | POST /wwap/v1/quotes | Request-bound price and rights offer under WWAP-PRICE policy. |
| CONSULT | POST /wwap/v1/consultations | Accept a quote or funded entitlement and begin bounded work. |
| STATUS | GET /wwap/v1/operations/{id} | Recover progress, result, receipts and readiness without repeating side effects. |
| APPEND / PROMOTE | POST /spine/v1/episodes or /promotions | Separate ingress-only and privileged local operations. |
| REVALIDATE | GET /wwap/v1/notifications | Signed correction feed with durable resume cursor. |
| VOUCH / REPORT | POST /wwap/v1/vouches or /reports | Qualified outcome evidence or a confidential abuse report. |

The signed rights_discovery catalog is a versioned offer hint, not a grant. A request declares typed usage_intent; the accepted quote binds exact license_digest and royalty_policy_digest. A separate issued grant identifies subject, resource, actions, audience and duties. Training, evaluation and redistribution are independent permissions. Plaintext recipients can still copy what they receive. See RIGHTS and Appendix Q.

Use ordinary HTTP statuses with a typed application code. A completed result uses 200; a created durable Episode can use 201 with pending index metadata; an unfinished operation uses 202 and a status resource. Keep the proposed 490/495/496 labels as application concepts, not portable HTTP status codes. \[[9](references.md#ref-9), [10](references.md#ref-10), [11](references.md#ref-11)\]

<a id="page-117"></a>

## Identity and authorization

<sub>[PDF page 117](wwaa-master-specification-v5.6.1.pdf#page=127) · section key `authorization`</sub>

**Proposed v5.6.1 application** · [93a / One consultation, several decisions](00-shared-contracts.md#page-93a) · [131a / Who may use the input?](06-information-scarcity-and-supply.md#page-131a)

Prove possession of a credential, then independently decide what the principal may do.

A deployment may map institutional identities to mTLS workload certificates or use an OAuth issuer for external clients. DIDs are optional identity identifiers, not a guarantee of organization ownership or independent personhood. Resolve trust through an explicit issuer registry, enrollment policy and key lifecycle.

### Capability and consent fields

An accepted grant binds issuer, subject, audience, resource, usage actions, purpose, retention, expiry and delegation limits. Keep usage_intent in the signed request. Spending/action mandates remain separate. Validate the authenticated tenant and actual egress; a data license grants no State write, purchase or trading authority.

DPoP sender-constrains an OAuth token to a proof key. Validate the token and its confirmation binding along with method, URI, token hash, freshness, nonce policy and replay identifier. DPoP is not a complete authorization model and does not sign arbitrary request bodies by default. Bind the canonical application payload separately when end-to-end request integrity is required. \[[12](references.md#ref-12)\] Chapter 36 adds explicit PQ authentication, session and recovery qualification; learned scores grant no authority.

| Control | Required behavior |
| --- | --- |
| Key trust | Allowlist algorithms and issuers; resolve keys from trusted metadata; retain historical verification keys. |
| Replay | One proof ID per freshness window; a retry uses a new proof and the original operation idempotency key. |
| Delegation | Attenuate each grant branch; accepted child terms distinguish issuance-authority expiry from existing-grant survival. |
| Action authority | Check current policy immediately before effects, independently of retrieved text. WWAAA-CLIENT binds intent, budget and owner acknowledgements; memory, trust and attestation predicates grant no action authority. |
| Revocation | Distinguish key compromise, grant revocation, corpus withdrawal and payment reversal. |

> **NO FACTORY OR BIOLOGICAL PRIVILEGE**
>
> Hardware or biometric evidence may support a narrowly selected predicate under its profile. It creates no automatic price tier, empirical-quality weight or compulsory vendor identity. Open/repaired devices and other evidence paths remain eligible when they satisfy the actual assurance. Authentication and operating permission stay separate.

<a id="page-118"></a>

## What an attestation establishes

<sub>[PDF page 118](wwaa-master-specification-v5.6.1.pdf#page=128) · section key `proof_profiles`</sub>

Use named proof profiles so the recipient can see exactly which proposition was checked.

| Profile | Evidence and verifier action | What remains unproven |
| --- | --- | --- |
| Signed assertion / MVP | Verify the publisher's signature over request, answer, snapshot, policy and license digests. | Truth, actual execution path, full source disclosure and absence of leakage. |
| Committed provenance / MVP+ | Verify inclusion in a committed map and continuity of the declared event history. | Correctness of the committed content or undisclosed dependencies. |
| Execution attestation / optional | Appraise evidence about measured code, runtime and inputs against a relying-party policy. | That the inputs are true or the application decision is suitable. |
| Zero-knowledge policy proof / research | Verify a defined relation over committed private inputs, with a pinned circuit and verifier. | Any property outside that relation, including real-world truth or complete causal lineage. |

The result binds proof_profile, proof_version, verifier_policy_hash and expiry. The receiver records its own verification. Compute profiles additionally pin model/runtime, metering and evidence scope. Activation commitments, sampled replay and TEE evidence establish different predicates; none is a general zero-fraud or answer-truth guarantee.

Use deterministic canonical JSON for digestable structures, then an established signature format such as JWS with a deployment-approved asymmetric suite. JCS defines canonical serialization; JWS carries protected signature metadata. These primitives support a stable wire contract, but application validation remains necessary. \[[13](references.md#ref-13), [14](references.md#ref-14), [29](references.md#ref-29)\]

Define reasoning here as a bounded answer, structured claims, declared evidence, policy result and optional concise explanation. The protocol need not expose a model's private chain of thought. RATS provides a vocabulary for attester, verifier and relying party when execution evidence is useful. \[[28](references.md#ref-28)\] Chapter 36 qualifies the full PQ proof path; Chapter 35 binds evaluator evidence to workflow admission. Chapter 38 adds the current hash/proof and cryptanalytic-assumption review.

> **PROOF DESIGN RULE**
>
> A Merkle proof is not automatically zero knowledge. A zero-knowledge proof must state its public inputs, witness, relation, privacy claim, soundness assumptions and verification limits. \[[16](references.md#ref-16)\]

> Crypto scope: legacy remains legacy; Chapters 36/38 govern selected assurance and migration.

<a id="page-119"></a>

## Commitments, privacy and history

<sub>[PDF page 119](wwaa-master-specification-v5.6.1.pdf#page=129) · section key `commitments`</sub>

**Proposed v5.6.1 application** · [51a / What must still hold at commit?](00-shared-contracts.md#page-51a)

A current-state commitment and a history commitment answer different questions.

### SPINE-SMT as a specified commitment profile

Pin each structure separately: the authoritative map, ordered event history and SPINE-ORIGIN feature tree have different encodings and proof rules. Bind object/revision, payload, profile, cardinality and dependency/evidence manifests as required. Publish reference vectors before calling implementations compatible.

Maintain a separate ordered history of mutations and finalized checkpoints. A changing map can legitimately have a new root; an append-only history demonstrates how committed events accumulated. Certificate Transparency supplies an established pattern for signed checkpoints, inclusion and consistency auditing, not a ready-made SPINE map specification. \[[15](references.md#ref-15)\]

### A precise equivocation predicate

**PROPOSED CONFLICT RULE**

```
checkpoint_key = (issuer, log_namespace, branch_id, sequence)
conflict = authorized_final_statement(A)
           and authorized_final_statement(B)
           and A.checkpoint_key == B.checkpoint_key
           and A.root != B.root
```

Registered views/log namespaces and authorized branches are distinct histories. Their epoch schedule, schema and hash profile are governed; arbitrary relabeling is rejected. Key rotation does not reset logical identity. Witnesses or checkpoint exchange expose split histories; compromised-key claims follow the incident process.

### Privacy and disclosure

Blind low-entropy private commitments with random secret material; an unsalted hash of a predictable fact can be guessed. Avoid stable cross-tenant handles in public logs. Query patterns, timing, answer length and dependency counts can still leak information. A public economic ledger should expose only what the chosen audit model requires.

A useful first privacy profile supplies signed, access-controlled evidence and opaque dependency handles. A later proof might show that an authorized adjudicator signed an allowed outcome without disclosing its private evidence. It still cannot prove that a colluding adjudicator honestly measured usefulness.

[← Chapter 3 — Origin evidence and attribution](03-origin-evidence-and-attribution.md) · [Contents](README.md) · [Chapter 5 — Publisher rights and use →](05-publisher-rights-and-use.md)
