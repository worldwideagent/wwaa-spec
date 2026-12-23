# Chapter 3 — Origin evidence and attribution

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Chapter 2 — Memory and provenance](02-memory-and-provenance.md) · [Contents](README.md) · [Chapter 4 — Exchange and assurance →](04-exchange-and-assurance.md)

<a id="page-106"></a>

## SPINE-ORIGIN / evidence for attribution

<sub>[PDF page 106](wwaa-master-specification-v5.6.1.pdf#page=116) · section key `origin_overview`</sub>

Connect content similarity, earlier commitments and a documented work history to a reviewable provenance claim.

SPINE-ORIGIN/1.0 is the proposed origin-evidence profile. WWAAA extracts features from a captured artifact, binds them to its exact source revision and extractor, and attaches an immutable sidecar to SPINE. Authorized comparison can then identify earlier related material and support an attribution or rights dispute. The profile extends provenance and claims workflows; it creates no sixth SPINE memory class. \[[129](references.md#ref-129), [130](references.md#ref-130)\]

<a id="figure-8"></a>

**[View figure in the PDF](wwaa-master-specification-v5.6.1.pdf#page=116)** · Figure 8. Local capture, approved disclosure, evidence comparison and adjudication are separate transitions. A similarity result cannot directly post money or rewrite history.

| Question | Evidence from this profile |
| --- | --- |
| Is this the same captured artifact? | Exact byte/text digests, extraction lineage and immutable revision identity. |
| Does it contain related material? | Versioned semantic, structural, citation and numerical comparisons with source spans. |
| Was an evidence commitment present earlier? | Validated external anchor or witness evidence under an explicit time/clock model. |
| What action is warranted? | A separately authorized decision identifying the applicable right, accepted obligation, evidence standard and remedy. |

Similarity, priority and pedigree are corroborating evidence. They do not alone prove copying, novelty, authorship, ownership, license infringement or a royalty percentage. Independent discovery, common sources, replication and legitimate reuse remain possible.

<a id="page-107"></a>

## Complementary evidence / three feature families

<sub>[PDF page 107](wwaa-master-specification-v5.6.1.pdf#page=117) · section key `origin_modalities`</sub>

Each representation reveals a different kind of overlap and has a different failure mode.

| Feature family | Proposed representation | Interpretation and limit |
| --- | --- | --- |
| Text and semantic | Exact payload/text digests, standardized ISCC content components, optional granular ISCC-SCT codes with normalized offsets. \[[151](references.md#ref-151), [152](references.md#ref-152)\] | Exact equality and approximate semantic retrieval are different tests. The Semantic-Code extension is experimental and outside ISO 24138:2024. Pin and calibrate each profile. |
| Structure and citation | Typed equation/algorithm syntax, declared symbol roles, extracted claim relations, canonical reference IDs and citation sequence/proximity. \[[154](references.md#ref-154)\] | Shared formulas, citations and argument structures can indicate a common field or source. Restricted syntactic normalization does not solve general mathematical equivalence or prove derivation. |
| Quantitative evidence | Signed exact decimals, unit/quantity type, conditions, uncertainty/range, source span and separate lossy search buckets. \[[155](references.md#ref-155)\] | Unusual measurements can improve retrieval, but dependence, reused datasets, rounding and missing conditions affect specificity. A shared constant is weak evidence. |

Store confidence and captured source spans. A changed extractor profile creates a new sidecar; exact replay reuses the record. Divergent output for the same capture/profile is a reproducibility failure. Model-generated claim graphs may be wrong. C2PA soft bindings can help recover a manifest, subject to validation; registered ISCC support does not standardize experimental SCT or establish authorship. \[[157](references.md#ref-157), [158](references.md#ref-158)\]

PAN 2026 studies retrieval of sources for generated scientific documents. Its reported numeral-matching baseline performs substantially worse than combined retrieval methods. That research supports evaluating multiple signals; it does not establish an unavoidable numerical trap for every paraphrase or an automated authorship verdict. \[[153](references.md#ref-153)\]

> **COMPARABILITY RULE**
>
> Only compare codes directly when model, tokenizer, preprocessing, encoding and extractor version are compatible. A Hamming distance of 34 over 256 bits is a bit-distance threshold; it is not an 86.7% probability of semantic equivalence or copying.

<a id="page-108"></a>

## Canonicalization / preserve the scientific claim

<sub>[PDF page 108](wwaa-master-specification-v5.6.1.pdf#page=118) · section key `origin_normalization`</sub>

Use exact, narrow equality contracts and keep approximate retrieval features separate from the committed evidence.

| Layer | Required normalization contract |
| --- | --- |
| Text / offsets | Retain raw bytes and extraction digest. Pin markup handling, Unicode normalization and newline rules. Offsets refer to an identified normalized UTF-8 stream, with mappings to original page/region spans where available. |
| Typed syntax | Preserve scalar, vector, matrix and operator semantics; bind variable scopes and assumptions. Reorder only operators declared commutative in that domain. Treat unsupported constructs as unsupported. |
| Bound and free symbols | Bound renaming follows scope-aware rules. Free-symbol renaming must preserve repeated-symbol identity and declared semantic roles. Resolve tied subtrees with a proven canonical labeling scheme or retain an explicitly limited matcher. |
| Numbers / units | Keep sign, exact decimal value, quantity kind, units, conditions, uncertainty and reported precision. Temperature offsets, logarithmic units, ratios and interval-valued data need explicit handling. |
| Search buckets | Four-significant-figure buckets and noun-blind numeric keys are retrieval aids. Commit the full exact fact record, including concept and condition fields; never make the bucket the sole evidence. |

For an illustrative pressure measurement, 4.2 MPa and 42 bar convert to the same exact base-unit value under the selected unit profile. A negative pressure value must retain its sign, and gauge versus absolute pressure must retain its reference condition. A rounded unit conversion can be a tolerant candidate match without becoming exact evidence equality.

The original algorithm needs correction. abs(scaled) merges positive and negative values; rounding 9.9995 to four significant figures needs an exponent carry; force=True algebraic simplification can change expressions outside its assumptions. For x = y = -1, sqrt(x)sqrt(y) and sqrt(xy) differ. Repeated-symbol ties and bound-variable scope also defeat the proposed general canonicalizer. \[[130](references.md#ref-130)\]

Use a conforming RFC 8785 serializer and validation profile. Python json.dumps(sort_keys=True) is not a general JCS implementation; Unicode key ordering and numeric rules differ. Appendix L specifies corrected records and fixtures. \[[13](references.md#ref-13)\]

<a id="page-109"></a>

## Commit locally; disclose under an explicit policy

<sub>[PDF page 109](wwaa-master-specification-v5.6.1.pdf#page=119) · section key `origin_commitment`</sub>

A private fingerprint contains sensitive information even when it contains no copied paragraph.

| Artifact | Binding / disclosure rule |
| --- | --- |
| Captured revision | Bind tenant, object/revision, raw-payload digest, extracted-text digest and source coordinates. Preserve the immutable source independently of any derived index. |
| Extractor binding | Commit the exact executable/model/tokenizer/configuration profile, canonicalization version, feature counts and extraction result status. |
| Feature commitment | Salt and commit the complete typed feature, ordinal and source span. Include citations and full empirical tuples, not only their numerical bucket hashes. |
| Origin root | Use ordered, domain-separated tree rules with unambiguous size/shape. Bind the source/profile header and tree size; supply inclusion vectors and malformed-proof rejection tests. |
| Selective opening | An authorized reviewer receives the allowed feature, salt and inclusion/header evidence. The disclosed evidence can itself reveal measurements, topics or identities. |
| Public export | Publish only approved records. A private compartment normally exports an approved opaque root, if any; public features, counts, stable identifiers or matching queries require a separate release decision. |

Generate a revision-scoped secret from a cryptographically secure source and protect it in the vault. Derive per-feature salts with domain-separated HMAC and disjoint feature identities. Reuse the persisted secret for an idempotent replay of the same capture/profile; a fresh secret is a new commitment, not proof the old one matched. Key loss can make selective opening impossible.

Salting prevents straightforward dictionary comparison only while the salts and private feature values remain secret under the stated assumptions. A public semantic code, numerical bucket or full source digest may still reveal information. Even an opaque root can reveal publication timing or cross-record linkage through its envelope.

The original duplicate-last Merkle construction makes a three-leaf list and a four-leaf list ending in the repeated third leaf share a root unless size/structure is bound. The corrected profile binds cardinality and every feature identity; it does not reuse that ambiguous construction.

<a id="page-110"></a>

## Earlier evidence and longitudinal pedigree

<sub>[PDF page 110](wwaa-master-specification-v5.6.1.pdf#page=120) · section key `origin_time`</sub>

Record what a timestamp or history actually proves, including the issuer and the limits of its clock.

| Evidence source | Useful claim | Limit that remains |
| --- | --- | --- |
| Local SPINE times | The issuer recorded an observation or revision at its stated time and ordered stream position. | Valid/observed/recorded times are claims under that authority. They are not external timestamp proofs. |
| Witnessed transparency history | An accepted log/witness committed a particular root at a verifiable position; consistency checks constrain later rewriting. \[[15](references.md#ref-15)\] | Use a purpose-built log or approved witness profile. Public certificate logs are not general document stores and do not timestamp arbitrary web content. |
| OpenTimestamps / PoW anchor | A digest can be linked to an accepted Bitcoin history, with chain validation and anchoring assumptions. \[[156](references.md#ref-156)\] | A block timestamp is not an exact trustworthy wall-clock instant. Anchoring says nothing about the truth, origin or ownership of the preimage. |
| Registry / archive observation | A named third party observed particular metadata or a retrievable artifact under its documented process. | Bind the evidence to the exact bytes/revision where possible. DOI deposit dates, archive captures and signed Git dates have different semantics and may not prove content existence at an asserted date. |
| Drafts / experiments / receipts | Earlier anchored intermediate work can corroborate a contribution history, subject to selective disclosure. | A legitimate legacy or independent author may lack that history. A deep history may be fabricated before anchoring or omit decisive events. |

Represent temporal evidence with the commitment digest, provider/log/network identity, proof bytes, verification policy, verified position, verification time and an uncertainty or qualification statement. A later valid proof can establish an earlier anchoring event; that is different from trusting a self-entered observed_at field.

> **NO AUTOMATIC DIRECTION OF COPYING**
>
> If A was externally committed earlier than B and their features overlap, A is an earlier evidenced related work. B could still be an independent result, licensed derivative, replication or another descendant of C. Adjudication must determine the applicable relationship and rights.

<a id="page-111"></a>

## Candidate retrieval and calibrated triage

<sub>[PDF page 111](wwaa-master-specification-v5.6.1.pdf#page=121) · section key `origin_matching`</sub>

Index acceleration must preserve the promised search behavior, and a retrieval score must remain separate from a decision.

The original four-band equality prefilter is incomplete. Two 256-bit simprints differing in just one bit in each 64-bit band have total Hamming distance four, yet share no equal band. The pigeonhole statement for distance at most 35 guarantees a band with at most eight differences, not an exact match. An equality-only SQL predicate therefore drops true candidates. \[[130](references.md#ref-130), [159](references.md#ref-159)\]

Use a bounded, authorized exact Hamming scan as the Lean Core reference. Scale through a separately qualified multi-index or approximate index; report its candidate recall and then perform exact scoring on retrieved candidates. Approximate search cannot support a claim that no related work exists. Partition by tenant/audience and compatible extractor profile before searching.

| Source heuristic, retained as a research input | Permitted interpretation |
| --- | --- |
| At least 25% related chunks; no specific structure/data | Topic or background overlap candidate. Do not certify independence or suppress all further evidence. |
| At least 50% chunks within 24 bits | Strong text-overlap candidate for review. Check quotation, license, common source and denominator before any scoped hold. |
| At least 20% chunks plus two nontrivial AST matches | Structural-overlap candidate. Check domain boilerplate, assumptions and independent derivation. |
| Five or more rare empirical tuple matches | Numerical-overlap candidate. Validate conditions, dependence, shared datasets, extraction errors and rarity corpus. |

Thresholds are unvalidated proposal parameters. Measure them on independent work, textbook formulas, translations, surveys, legitimate quotations, replications and adversarial rewrites. Report per-domain false-positive/negative rates, prevalence and abstentions. No 10^-15 coincidence probability follows from counting tuples without an appropriate dependency model.

Count distinct aligned evidence spans or union coverage, with a stated denominator; overlapping chunks and repeated matches must not inflate evidence. Retain the matching profile, corpus snapshot, candidate-retrieval version and exact source spans for every review.

<a id="page-112"></a>

## From a match to a governed dispute

<sub>[PDF page 112](wwaa-master-specification-v5.6.1.pdf#page=122) · section key `origin_disputes`</sub>

A report is an allegation with evidence. Any provisional hold, final decision and appeal has its own authority and scope.

<a id="figure-9"></a>

**[View figure in the PDF](wwaa-master-specification-v5.6.1.pdf#page=122)** · Figure 9. Automated checks can validate evidence format and propose a case. A scoped decision controls claim, route and accounting effects through separate records.

| Transition | Required contract |
| --- | --- |
| REPORT_RECEIVED -&gt; EVIDENCE_READY | Authenticate reporter, bind both revisions/anchors, preserve private evidence under ACL, deduplicate incident and identify the alleged rule. |
| Review / provisional containment | An authorized reviewer may reserve a defined affected claim slice under accepted terms, with reason, expiry and response/appeal procedure. |
| DECIDED -&gt; APPEAL / FINAL | Record the evidence standard, findings, responsible authority, remedy, policy revision and effective interval. Classifier scores are inputs. |
| Apply / reconcile effects | Append claim-state changes, bounded routing policy updates, provenance corrections and funded compensating postings. Track each effect independently. |

A seven-day challenge window is an illustrative configurable term. It must fit the selected claim, provider, jurisdiction and payout rules; it is not a universal escrow entitlement. Reporting, evidence disclosure and any posted bond require explicit authority. Sentinel rewards consume a finite funded pool and an aggregate incident cap.

No external oracle or voting mechanism is adopted implicitly. Separate mechanically verifiable artifacts from evaluative decisions about contribution, licensing and remedy. Never confiscate an unrelated balance solely because a similarity threshold was crossed.

<a id="page-113"></a>

## Keep provenance, royalties and truth distinct

<sub>[PDF page 113](wwaa-master-specification-v5.6.1.pdf#page=123) · section key `origin_remedies`</sub>

**Proposed v5.6.1 application** · [105a / Repair a derivative without erasing history](02-memory-and-provenance.md#page-105a) · [131a / Who may use the input?](06-information-scarcity-and-supply.md#page-131a)

An attribution correction can change future rights and payment instructions without rewriting the past or declaring the science false.

| System plane | Effect of a substantiated decision |
| --- | --- |
| SPINE / SPINE-BOM | Append a new provenance assertion or superseding manifest naming the exact revisions and decision. Do not mutate old signed dependency manifests. |
| VOUCH / WWAAA claims | Apply the accepted beneficiary policy to eligible held funds. New commercial allocations need actual license/contract authority; historical refunds and recovery need their own authorized source of funds. |
| WWAP-ROUTE / EFIB | Publish a scoped, expiring eligibility or ranking update where permitted. A local route policy may restrict an adjudicated service, with restoration and appeal behavior. |
| EigenVouch | Record separately whether execution, answer quality, attribution or an accepted obligation failed. Do not turn an unreviewed allegation or unknown history into a global truth score. |
| SPINE correction propagation | If a factual premise is withdrawn, use normal dependency invalidation and revalidation. An attribution dispute alone does not invalidate an otherwise supported measurement. |
| Commons / co-op grants | Reassess only awards whose accepted qualification terms depend on the finding. A KNC award, cash royalty and compute credit remain separate assets and obligations. |

DERIVED_FROM identifies an evidentiary relationship. It does not itself transfer intellectual property or impose the consultation template's 28% royalty. A legitimate synthesis may add missing attribution while its commercial terms are resolved separately. Openly licensed or public-domain reuse can be valid without the proposed payment allocation.

A new publisher can have unknown evidence rather than zero legitimacy. Provide bounded exploration, independent evaluations, provenance review and an appeal path under local policy. Trusted seeds guide an observer's ranking; they do not prove who invented a result or guarantee that a disputed publisher receives no traffic anywhere.

> **IMMUTABILITY WITH REPAIR**
>
> Correct by addition: new evidence, new manifest, new accepted allocation or compensating journal entry. Keep the original result, receipt and decision available to authorized auditors with their historical status. Inter-branch corrections likewise require the actual authorized issuer, scoped status and recoverable propagation; a common root constant is not revocation authority.

<a id="page-114"></a>

## Worked example / a disputed pressure result

<sub>[PDF page 114](wwaa-master-specification-v5.6.1.pdf#page=124) · section key `origin_example`</sub>

Trace the evidence and remedy through the same system used for consultation, computation and contributor payments.

An illustrative lab captures a test result of 4.2 MPa under specified conditions, retains the sensor records and commits a salted origin root. A later publication reports 42 bar with rewritten prose. An approved public fingerprint index identifies a numerical and structural candidate match. This alone is not a determination that the later author copied the lab.

| Step | Cohesive WWAA/P behavior |
| --- | --- |
| 1. Recover permitted evidence | WWAAA resolves captured source revisions and extractor profiles. SPINE-ORIGIN validates the earlier commitment and authorized openings; retrieval access remains enforced. |
| 2. Check the relationship | The reviewer checks pressure reference, conditions, uncertainty, chronology, shared datasets, citation context, licenses and any evidence of independent work. |
| 3. Contain the affected claim | If accepted terms permit it, VOUCH holds only the disputed funded allocation while WWAAA records notice and response. Ordinary undisputed service balances remain accounted for. |
| 4. Decide and publish the allowed outcome | An authorized decision can reject the claim, confirm attribution, request a correction or impose a scoped remedy. Private experimental details are not automatically published. |
| 5. Repair future use | Append revised provenance and any agreed commercial allocation. Refresh permitted route/evidence projections. Only an actual factual withdrawal triggers the corresponding knowledge-repair path. |

If a compute peer helped analyze the documents, its metering and execution evidence belongs to the compute job. That fact does not make the peer the author of the measurement. Conversely, paying the peer and verifying its execution does not validate the input data or establish the rights of a claimant. The job receipt, scientific lineage and commercial allocation graph remain linked but distinct.

Release evidence: signed/root mismatch rejection; private-feature egress rejection; deterministic extractor fixtures; negative/affine-unit cases; bound-symbol tests; exact-search recall baseline; common-source false positives; duplicate reports; stale claim holds; appeal reversal; and no double payment after a corrected allocation.

[← Chapter 2 — Memory and provenance](02-memory-and-provenance.md) · [Contents](README.md) · [Chapter 4 — Exchange and assurance →](04-exchange-and-assurance.md)
