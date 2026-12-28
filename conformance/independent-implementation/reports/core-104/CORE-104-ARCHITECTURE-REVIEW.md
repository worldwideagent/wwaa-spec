# CORE-104 and CORE-105 architecture review

**State of 24 December 2026.** An outside reviewer that wrote neither the text nor a program read the proposals and the SDK at `bf867c8`, before the corrections. The findings at the end say what was corrected afterwards. Sources are the proposal files under `spec/docs/proposals/`, the published v5.6.2 master, and the SDK at that commit. Named companies and projects are prospective participants. All new records and experiments in this review are synthetic.

## Traceability

The columns `Go` and `Exchange` were filled after the review, from the [fixtures](../../fixtures/README.md) and the [final result](CROSS-IMPLEMENTATION-RESULTS.json). `no case` means that nothing examined it in a second program. The SDK columns show the state at `bf867c8`. Line references are one-based. Test names are recorded only after locating them; execution results are stated separately.

Abbreviations: R = service `README.md`; P = `PROFILE.md`; I = independent-implementation `README.md`; S = `sdk/wwaa_core/services.py`; E = `service_evidence.py`; C = `canonical.py`; T = `sdk/tests/test_services.py`; TE = `test_service_evidence.py`; SC = `spec/composition/test_service_discovery.py`. `Absent` means no covering test was found in the supplied tree, not that the behavior fails. All IIC duties are claim/examination duties, so the SDK has no qualifying implementation of them.

| Clause | Source line | Responsible authority | SDK code line | Positive test | Negative test | Unresolved test | Not enforced by software | Go | Exchange |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CORE-104 | R:9 | Each active participant | S:250-314; E:152-204 | T:`test_no_mixed_terms` | T:`test_no_replacement_from_directory` | TE:`test_qualified_refusal...` | Authority, actual contribution and compensation remain owner decisions | no case | no case |
| SD-01 | R:30 | Offering issuer | S:80-128 | T:`test_origins_are_contacted...` | T:`test_malformed_offer` | Absent | No-enrollment, endorsement and delegation duties are text only | no case | no case |
| SD-02 | R:34 | Searching/matching participant | S:250-314 | T:`test_origins_are_contacted...` | T:`test_no_mixed_terms` | Absent for an uncheckable predicate | Sensitive-query permission, exposure, adapter semantics and several hard predicates | 37 cases, all pass | in all four directions |
| SD-03 | R:38 | Ranker/history presenter | S:157-162,250-314 | T:`test_rank_admitted_roles...` | T:`test_free_sponsored_and_typed_gates` | Absent for source coverage | Trial bounds, affiliation, reviewer disclosure and NET forwarding | no case | no case |
| SD-04 | R:42 | Parties and final effect owners | S:237-261 | T:`test_offer_semantics...` | T:`test_no_replacement_from_directory` | Same negative test covers prior states | Agreement, quote, mandate, standing, reserves, closure and recovery are external | no case | no case |
| SD-05 | R:46-48 | Utilization owner | E:152-204 | TE:`test_one_fee_across_roles...` | TE:`test_one_fee...` excludes unobserved adapter | TE:`test_disputes_conflicts...` | Actual use, grants, beneficiary rights, allocation and contributor explanation | no case | no case |
| SD-06 | R:52 | Relying observer | E:40-204; S:60-64 | TE:`test_qualified_refusal...` | Same test, wrong reason | Same test, unexamined row | Appendix N.1 record, censoring, coverage and independent evidence acquisition | no case | no case |
| SD-07 | R:56-58 | Observer admitting KNC | E:152-204 | TE:`test_distinct_funding_groups...` | TE:`test_payment_never_substitutes...` | TE:`test_pending_final...` | Control verification, source completeness, recurrence policy and all ledger/economic limits | 88 cases, all pass | same cases for both programs |
| SD-08 | R:62 | Observer keeping affected records | E:107-204; S:172-199 | TE:`test_net_revisions...` | TE:`test_disputes_conflicts...` | TE:`test_later_loss...` | Portable challenge/exit, old liabilities and no collateral/payable seizure | 5 cases, all pass | same cases for both programs |
| IIC-01 | I:17 | Profile editors | None | Absent | Absent | Absent | Text-only; linked ambiguity register and several schemas are absent here | [register of ambiguities](SPECIFICATION-AMBIGUITY-REGISTER.md), found while building the Go program | no case |
| IIC-02 | I:21 | Independent implementers/claimant | None | Absent | Absent | Absent | Provenance and independence declaration; its linked schema is absent here | [declaration](declarations/go.json) | no case |
| IIC-03 | I:25 | Interoperability claimant | No exchange adapter | Absent | Absent | Absent | Bidirectional record exchange; no runner or second implementation is present | 420 cases, all pass | signed records in all four directions, the rest as the same cases |
| IIC-04 | I:29 | Claimant and profile editors | Partial S:172-194 | Absent as an independent comparison | T:malformed/stale/conflict cases | Absent as an independent comparison | Agreement between implementations | 926 cases, all pass | signed records in all four directions, the rest as the same cases |
| IIC-05 | I:33 | Publisher of usability claim | None | Absent | Absent | Absent | Outside-developer evidence | [outside developers](CORE-104-DEVELOPER-EXPERIENCE.md), with the Python SDK only | no case |
| IIC-06 | I:37 | Cross-operator guarantee claimant | None | Absent | Absent | Absent | Separate administration, keys, records and business state | not examined, one operator only | not examined |
| IIC-07 | I:41 | Stateful profile editors and successor | S:196-199 | T:withdrawal restart portion | T:stale replay portion | Absent for missing floor | Open obligations and authenticated floor handoff are not implemented | 156 cases, all pass | 1074 handovers of the whole state between the programs pass. No open obligation |
| IIC-08 | I:45 | Interoperability claimant | E:152-204 is only one side | Absent | Absent | Absent | Cross-implementation semantic comparison | 230 cases, all pass | same cases for both programs |
| IIC-09 | I:49,108 | Examination publisher | None | Absent | Absent | Absent | Result schema, reproducible report, contest/withdrawal process | [published result](CROSS-IMPLEMENTATION-RESULTS.json) with its schema | no case |
| IIC-10 | I:53 | Profile change editors/claimant | None | Absent | Absent | Absent | Old/new negotiation and accepted-obligation fixtures | 3 cases, all pass | in all four directions. Records of a newer version only, no obligation accepted under an older one |
| P approved origins | P:17 | Consumer operator/transport | S:201-223 | T:`test_origins...` | T:contact-budget portion | Absent | Redirect/DNS/TLS enforcement belongs to callback; no learned locator is called | no case | no case |
| P route sequence | P:21 | Issuer and consumer | None for WWAP-ROUTE | Absent | Absent | Absent | Text-only cross-format rule; SDK has no route advertisement reader | no case | no case |
| P strict JSON | P:57 | Record consumer | C:11-50 | T:real-signer duplicate control exists but was not run | T:`test_real_issuer...` duplicate control not run | Absent | UTF-8, duplicate and trailing rejection is implemented; signed vector unavailable | 89 cases, all pass | signed records in all four directions, the rest as the same cases |
| P external authentication | P:59 | Agreed authentication profile/consumer | S:172-177,225-235; commerce.py:59-75 | T:`test_origins...` uses synthetic pins | T:`test_real_issuer...` not run | Absent | Actual algorithm, key status, capability and endpoint policy are callbacks | 19 cases, all pass | in all four directions |
| P closed fields | P:64 | Publisher and consumer | S:71-113; C:33-50 | T:valid publication throughout | T:`test_malformed_offer` extra field | Absent | None material in shape checker | 191 cases, all pass | same cases for both programs |
| P integer syntax/range | P:69 | Publisher and consumer | C:11-50; S:44-45 | T:valid records throughout | T:`test_malformed_offer` Boolean/negative | Absent | Lexical checks apply to parsed wire input | 9 cases, all pass | same cases for both programs |
| P immutable labels | P:71 | Accepting parties | None | Absent | Absent | Absent | Text-only resolution to immutable documents; SDK compares only selected labels | no case | no case |
| P sponsorship not quality | P:76 | Ranker/presenter | S:157-162,277-291 | T:`test_free_sponsored...` | T:sponsored excluded by default | Absent | NET-013 disclosure content and forwarding | 25 cases, all pass | in all four directions |
| P operations/issuers | P:78 | Offer issuer and consumer | S:96-112,301-313 | T:`test_origins...` refund join | T:`test_no_mixed_terms` operations | Absent | Explicit missing-status/reconcile validation test absent; actual driver support external | 67 cases, all pass | signed records in all four directions, the rest as the same cases |
| P record size | P:80 | Record consumer | S:24,116-120,172-175 | Absent at exact boundary | Absent | Absent | Implemented only; no covering boundary test found | 6 cases, all pass | signed records in all four directions, the rest as the same cases |
| P portable state/floor | P:102 | Predecessor and successor | S:196-199 | T:withdrawal restart portion | T:stale replay portion | Absent for absent checkpoint | No checkpoint schema, floor export or incomplete answer | 156 cases, all pass | same cases for both programs |
| P uncheckable need | P:106 | Searching consumer | S:250-314 lacks several inputs | Absent | Absent | Absent | Text-only for scope/authority/exposure; unsupported arguments raise `TypeError` | no case | no case |
| P query permission | P:107 | Searching consumer | S:201-223 callback boundary | Absent | Absent | Absent | No remote query or permission decision is implemented | no case | no case |
| P result coverage | P:111 | Consumer/remote responder | S:148-162,250-314 | T:`test_local_coverage...` truncation | T:conflict hides candidate | Absent for incomplete source | Reasons, query/policy refs, age, per-source state and incomplete result are missing | 50 cases, all pass | in all four directions |
| P commitment handoff | P:112 | Parties, quote and recovery owners | S:237-244,261 | T:exact `offer` lookup | T:`test_no_replacement...` | Same test | Quote contents, reservation, negotiation and original-owner recovery external | no case | no case |
| P fee partition | P:146 | Evidence reader | E:176-201 | TE:`test_one_fee...` one fee | TE:same test, two fees | TE:`test_disputes...` | Explicit partition cannot be represented; actual allocation external | 11 cases, all pass | same cases for both programs |
| P separate evidence | P:150 | Local ranking observer | S:157-162; E:115-128 | T:`test_rank_admitted...` | T:adverse exclusion portion | TE:unknown histories | No scalar merge; affiliation and private display policy external | no case | no case |

**Only in text:** the organizational, privacy, contractual, economic and CORE-105 duties marked external above. **Only in code/guide:** local caps of 256 directory keys and 4,096 combinations (`S:180,289`; `sdk/SERVICES.md:82`) are implementation limits, not profile rules. **Test contradicts text:** TE:`test_observer_scope_time_and_revision_separate` expects useful work to be unknown before payment maturity; P:148 and LIQ-012 separate those questions. No normative rule was found only in a test without any text basis.

## Conflicts

No text contradiction with the listed master rules survived checking. SDK mismatches are findings A-01 through A-04 below.

| Existing authority and place | CORE-104/105 place | Result |
| --- | --- | --- |
| NET-013, master:11267; NET-014:11276; NET-015:11278; NET-016:11280 | R:38; P:76,111 | Holds. Query/snapshot/coverage binding, paid-placement disclosure, export limits and local re-ranking retain their owners. The Boolean `sponsored` is expressly insufficient alone. |
| FLW-025, master:13280; FLW-026/027:13282; FLW-028:13284 | R:46-48 | Holds. Actual admitted use, accepted rights, bounded exposure and prospective budgets remain prerequisites. A discovery result supplies none. |
| LIQ-012, master:5665-5684; LIQ-017:8676 | R:56-58; P:144-148 | Text holds. Work and paid demand are separate, revisions append, and the four-part sale key matches. A-04 is an SDK contradiction of this separation. |
| Manifest contract, master:15217-15265 | P:11-15; INTEGRATION.md:11 | Holds. Appendix A gives an illustrative, extensible manifest and calls for negotiated extensions. `service_catalog` is optional; other members remain under their owners. |
| WWAP-ROUTE, master:8069,8089-8097,8133-8158 | P:21,106-112 | Holds in authority and intent. One sequence is now required. Cross-format comparison is not implemented by this SDK. |
| Settlement driver, master:4142-4157 | P:11,77-78,108,112 | Holds. Advertised operations are capability claims; quote and driver validation still establish actual reserve, refund, status and finality support. Discovery cannot synthesize them. |
| Appendix N.1/TRU-001, master:7451-7453,16888-16903 | R:52; P:148,163 | Text holds. SD-06 explicitly adopts the existing observation and its ACL, censoring, uncertainty, correlation and supersedes fields. The SDK `Use` is only a lossy local projection. |
| Epoch-0, master:58,1646,2783-2809; LIQ-001:1371 | R:56-58; P:144-150 | Holds. Observation has no posting power, fixed supply and rates are untouched, and no discovery fee or currency is imposed. |
| CORE-101, master:1343-1359; CORE-102 TS-01–08; CORE-103 ER-01–08 | R:34,42,52,62; I:39-53 | Holds. Each final owner rechecks standing; evidence never becomes permission; unresolved operations and accepted obligations survive discovery or implementation changes. |

The combined file `service-discovery/WWAA-CORE-104-review.md` is a generated reading copy. This review uses the corrected standalone proposals and the published master as its authorities.

## Discovery, routing and neutrality

| Case | What the text says | What follows | What remains missing or local |
| --- | --- | --- | --- |
| Several registries, one service | Forwarding preserves the signed record; array order is meaningless; identical bodies count once (P:15-21,88-94). | Registries can copy availability without gaining issuer authority. SDK keys and digests deduplicate one issuer/role/capability/audience (`S:172-199`). | No global completeness or alias detection. Different issuers remain different subjects. |
| Conflicting descriptions | Different bodies at one held sequence quarantine all until an authentic higher sequence (P:93). | Arrival order cannot select a winner. `T:test_withdrawal_replay_conflicts_and_restart` covers this. | Contradictions across different keys, and semantic truth of any one signed claim, need other evidence. |
| Stale entries | Lower sequences change nothing; expiry is exclusive; sources carry freshness/coverage labels (P:75,91,111). | A fresh transport cache cannot revive an old offer. | Clock uncertainty and freshness thresholds are deployment policy. |
| Withdrawal | A higher signed tombstone suppresses the offer; withdrawal of either route advertisement or offer withdraws both (P:21,86-98). | New selection stops. Existing charges, work and recovery do not disappear. | Live route-to-service withdrawal propagation is not tested here. |
| Key rotation | Issuer identity is stable across keys; sequence does not restart; key status is checked at every use (P:59,74,92). Master:8069 agrees. | One currently accepted signature suffices. Old evidence stays scoped to its basis. | Actual key history, retirement and equal-body witness retention belong to the authentication profile and store. |
| Change of ownership | A controller change requires demonstrated continuity; this profile defines no continuity record, so evidence does not carry over (P:152). | A new owner starts with new qualification. Old contracts remain with their obligated owners. | Ownership transfer, writer fencing and assignment use UNC-11 and the affected owner’s process. |
| Change of consequential scope | Any basis field except sequence/expiry creates a new evidence basis; standing is rechecked at each effect (P:152; R:42). | Terms, effect, endpoint, rail or release changes cannot inherit utility automatically. | A need containing an unrepresented scope is unresolved, not silently ignored (P:106). |
| Provider gone | A cached offer is only a discovery hint; exact records and current status are revalidated before commitment (P:107,112). | Selection proves neither reachability nor execution. An in-flight effect can remain unresolved indefinitely. | Offer TTL, outage deadlines, funded assistance and recovery are accepted-term choices. |
| Registry gone | Local caches and approved alternative origins remain usable; source state must say stale, unreachable or incomplete (P:102,107,111). | Discovery can continue with explicit coverage limits. Prior duties survive. | The SDK returns only `LOCAL_SNAPSHOT_ONLY`, not the required per-source detail. |
| Paid placement | Paid influence needs NET-013–016 disclosure; sponsorship is not quality; joined candidates inherit either offer’s label (P:76,111). | A client may exclude or separately display sponsored candidates and re-rank locally. | A relay can still omit candidates. No signature proves mesh-wide non-omission (master:11265-11280). |
| Independent re-ranking | A private client may recalculate order on permitted inputs; local shortlists need not be public (P:111,150). | The first directory or SDK has no ordering privilege. | Withheld candidates and unavailable evidence cannot be reconstructed by re-ranking (NET-015). |
| Version change | A recognizable authentic higher sequence suppresses its predecessor even when unsupported; IIC-10 covers old/new meetings (P:94-96; I:53). | A reader must not resurrect an old offer after a newer unsupported one. Accepted obligations retain their old meaning. | Negotiation and extension cases need two implementations. A-03 shows the SDK currently fails the suppression path. |
| Historical obligations | Handover includes signed heads/conflicts and, after key retirement, authenticated sequence floors (P:98-102; I:41). | Discovery migration cannot release exposure or replace an accepted obligation. | Checkpoint format, evidence custody and open-operation recovery need a negotiated profile and tests. See A-06. |
| Exclusive authority claims | Capability identifiers are nonexclusive; no name confers market title (P:70). Anyone may examine or report (I:9,49,108). | Neither a registry, SDK, examiner nor first implementation acquires exclusive discovery or certification power. | Namespace delegation can still control a particular organizational name, without owning the capability market. |
| Unavailable evidence | Unknown, contradictory and incomplete facts stay distinct; unknown history is not adverse; no dependent effect follows (R:38,52; P:106,111,126; I:45). | A permitted trial may examine a newcomer. An existing operation stays exposed and enters recovery. | Evidence availability and minimum assurance are negotiated. No result can prove an unobserved remote absence. |
| Migration | Signed state is replayable in any order; internal storage stays private; portable evidence remains scoped (P:100-102; R:62). | A successor can use different software without importing private storage or permissions. | Missing floors make the answer incomplete. Older commitments need their original terms and owners, not just discovery records. |
| Replace whole discovery engine | The wire profile is optional, local records can satisfy SD duties, and selection is a replaceable local service (R:11; P:102,111; NET-016). | An unrelated operator can implement another language, registry, ranker or client and refuse the SDK entirely. | It must still honor retained obligations, current authority, disclosure limits and any negotiated wire/auth profiles. |

**Competitive boundary.** An unrelated operator can compete with the first implementation using public text, closed source, its own registry and its own evidence policy. No examination is required to participate. Claiming independent interoperability adds IIC duties, not a permission gate. A wire-compatible deployment still touches WWAA at the manifest/route and authentication agreements, immutable terms and quote formation, receiver-side Temporal Standing, SPINE/VOUCH/EigenVouch evidence owners, and correction/recovery duties. A wholly private implementation may meet SD duties with local records without using WWAP-SERVICE/0.1.

## Privacy and choice

| Activity | Disclosure and recipient | Necessity and control |
| --- | --- | --- |
| Publish | A manifest reader or scoped feed recipient sees stable issuer, role, capability, release, audience, endpoint, terms/proof labels, effect, sponsorship and rail/settlement relationships (P:25-52,64-78). A forwarder can retain them. | These fields support authentication and matching, but stable identifiers, endpoints and `allowed_issuers` can link organizations and capabilities. Public publication is optional. Use scoped feeds, separate handles for unrelated scopes and approved coarse metadata (R:11; RV-01:23). `audience` limits authority, not readability. |
| Search | A remote registry can learn the asker, time, capability, audience, terms/proof, effect, asset, operations, issuer restrictions, scope and exposure requested (P:106-111). | Local search avoids this release. A sensitive remote query needs permission. Query references and NET-013 digests must obey RV-03:42-46: do not publish a bare digest of guessable private input, and count overlapping queries. Query retention limits remain deployment terms. |
| Negotiate/execute | Counterparties and final receivers learn the exact accepted terms, scoped inputs, mandate, resource and outcome predicate needed for their own effects (P:71,108,112; UNC-02/03). | This disclosure is necessary for the selected bargain, not for every listed candidate. A route or match grants no disclosure or execution right (R:42). Private SPINE graphs, workflows and unrelated customer history stay outside the offer. |
| Keep evidence | The observer and authorized custodians may hold subject/release, original operation/unit, authority, timing, outcome, funder group, fee, source receipts, correlation, exposure and dispute/correction history (E:53-88; master:16899). | The profile requires no public identifier, raw case data, transaction history or wallet graph (R:58; P:152). Apply ACLs, visibility ceilings, minimum extracts, retention/erasure terms and scoped challenge (ER-07; RV-01–03). Access to a conclusion does not open its inputs. |
| Qualify | An examination publisher identifies implementations, versions, profile, environment, inputs/outputs, gaps and examiner (I:49). Operator claims identify actual control dependencies to authorized reviewers (TS-08; ER-08). | Synthetic records are the default where owners have not agreed to more (I:129). Public disclosure of real-world operator identities and source code is unnecessary. The absent result schema prevents checking exact minimization in this checkout. |

**Closed software.** It can participate as a provider, client, registry, examiner or settlement operator. SD-01 gives open and proprietary implementations the same boundary duties (R:30). UNC-01/02 allow proprietary and opaque systems with declared trust and sufficient observable evidence. IIC-09 explicitly permits black-box examination and forbids a source-publication condition (I:49). Closed internals do not excuse missing enforcement or evidence.

**Certification power.** CORE-105 creates no central certification authority, including by its qualification levels. Levels apply only to a named capability/profile/version/implementation pair; anyone can repeat or contest a result; participation requires no examination (I:9,49,59,84-112). A deployment may choose to require a level as local policy. That choice confers no network-wide power.

## Findings

Earlier findings in `known/` are not repeated here. The four SDK programs below were run with `PYTHONPATH=sdk py/bin/python3.12 -B`; all identifiers and signatures were synthetic.

### A-01 · P1 · Evidence references are not the profile’s references

- **Requirement:** SD-06/SD-08, IIC-03/IIC-08, P:152 (AMB-025).
- **Place:** P:152 versus `sdk/wwaa_core/services.py:60-64` and `canonical.py:53-60`.
- **Scenario:** Discover one free offer and compute its portable evidence basis.
- **Expected:** `sha256:` plus SHA-256 of `WWAP-SERVICE/0.1/basis`, zero, and RFC 8785 `[unsigned offer without sequence/expires, rail object or null]`.
- **Observed:** SDK `_subject` hashes domain `/subject`, uses SHAKE-256 without the prefix, and serializes a paid rail as a positional tuple. Program output for the free case:
  `expected sha256:8277bd64b94c8b4b6b1a6a42ca730a174777f0080a69f046b9e711238d9fd9f2`;
  `observed 3516f2cd6f642029fba07144d7b190edb0ca6f582f8dfa75ee634ff55d91fa7b`.
- **Cause:** The older internal `Subject.binding` algorithm was retained after AMB-025 fixed the portable algorithm.
- **Smallest correction:** Implement the exact P:152 bytes and rail object; add cross-language vectors for free, paid and settlement subjects; migrate stored references as distinct old evidence, never by relabeling it.
- **Residual limit:** Correct references still do not establish that the underlying work occurred.
- **State:** Corrected. The SDK has `basis()` with the exact bytes of the profile, and the published vectors are a test. Go gives the same values. Bindings of the first review build are different and are not relabelled.

### A-02 · P1 · Direct feeds reject forwarding changes that the profile declares insignificant

- **Requirement:** IIC-03/IIC-04, P:19 (AMB-017), P:57.
- **Place:** P:19 versus `sdk/wwaa_core/services.py:172-175`; manifest refresh recanonicalizes at S:221-223.
- **Scenario:** Prepend one space to an authentic canonical signed record from a scoped direct feed. The canonical body and signature are unchanged.
- **Expected:** Accept the intact record, as the profile permits white space, member-order and escape changes.
- **Observed:** `d.ingest(b" " + raw)` raised `ValueError("noncanonical offer")`; the same record returned `CURRENT` without the space. The manifest path accepts it after recanonicalization, so input paths disagree.
- **Cause:** `ingest` requires input bytes to equal their canonical encoding instead of requiring only a canonical signing input.
- **Smallest correction:** Parse strict JSON, remove and verify `signature` over the canonical body, and do not compare raw bytes with canonical bytes. Retain original bytes separately where audit requires them. Test all input paths with white space, reordered members and equivalent escapes.
- **Residual limit:** Duplicate names, invalid UTF-8 and trailing data remain malformed.
- **State:** Corrected, XD-002. A manifest and a direct feed accept every JSON layout.

### A-03 · P1 · A newer profile record cannot suppress the old offer

- **Requirement:** IIC-10 and P:58,94-96, especially authentic higher-sequence unsupported records.
- **Place:** `sdk/wwaa_core/services.py:16-17,172-194` versus P:58,94-96.
- **Scenario:** Hold sequence 1 of `WWAP-SERVICE/0.1`. Receive authentic sequence 2 of `WWAP-SERVICE/0.2`, signed under the ASCII value of its own `profile` as P:58 requires.
- **Expected:** Recognize the common header, authenticate it under the agreed successor authentication profile, advance the floor and offer nothing from either version.
- **Observed:** `signature or role rejected`; a subsequent search returned the sequence-1 offer (`old_still_visible 1`). `checked` always receives the fixed 0.1 `DOMAIN` before `_header` can recognize the successor.
- **Cause:** Verification uses the implementation’s version rather than the record’s declared profile.
- **Smallest correction:** Parse and validate only the portable header first, select the pre-agreed authentication rule for that profile, verify the corresponding signing input, then advance state before full version-specific validation. Add two-implementation 0.1/0.2 fixtures.
- **Residual limit:** A record under an unknown or unagreed authentication profile is not authentic to this reader; its arrival must remain visible as incomplete coverage where required.
- **State:** Corrected in both programs, XD-004.

### A-04 · P1 · Payment maturity hides independent utility and adverse work

- **Requirement:** SD-06/SD-07, P:148; LIQ-012 at master:5665-5674.
- **Place:** `sdk/wwaa_core/service_evidence.py:183-201`; contrary expectation in `sdk/tests/test_service_evidence.py:31-36`.
- **Scenario:** A caller has independently established useful work at time 1. It is now 10, evidence expires at 200, and the unrelated payment matures at 100. Repeat with adverse work and free funding.
- **Expected:** Utility is `useful=1` or `adverse=1`; KNC backers and net paid support remain zero until their own conditions hold.
- **Observed:** Both calls returned `Track(useful=0, adverse=0, unknown=1, knc_backers=0, knc_micro=0, expired=0)`. `not row.mature <= now` suppresses the outcome itself. The existing test locks this behavior for useful work.
- **Cause:** The maturity gate wraps both outcome accounting and paid-support accounting.
- **Smallest correction:** Count current independent useful/adverse outcomes without `final` or `mature`; apply finality and maturity only inside the KNC-support predicate. Add pre-maturity useful, adverse, free and non-KNC cases.
- **Residual limit:** An unverified or disputed underlying result remains unknown; this correction does not accelerate paid support.
- **State:** Corrected, XD-003. The test that locked the old behavior now expects the rule of the text.

### A-05 · P1 · The supplied CORE-105 examination claim has no runnable evidence package

- **Requirement:** IIC-01/IIC-03/IIC-09 and the experimental-claim limit at I:112.
- **Place:** I:5 links the suite, matrix and first examination; I:21 and I:49 link declaration/result schemas. `spec/conformance/independent-implementation/INTERFACE.md:5,32,39,76` links the runner and more schemas.
- **Scenario:** An outside examiner tries to reproduce the claimed Python/Go first examination from this checkout.
- **Expected:** The named runner, schemas, qualification matrix, fixtures and report are available; results identify both implementations and directions.
- **Observed:** Only `INTERFACE.md` is a file. `fixtures/`, `runners/` and `reports/` contain no files; the other linked files are absent. No Go implementation is present. This observation is limited to the supplied checkout.
- **Cause:** The normative proposal and its interface were incorporated without the artifacts needed to substantiate or repeat the examination.
- **Smallest correction:** Supply the pinned artifacts and results, or mark the links and first-examination claim unavailable until they exist. Keep `Go` and `Exchange` open until actual evidence is supplied.
- **Residual limit:** Missing local evidence does not prove that no examination occurred elsewhere; it prevents reliance on that claim here.
- **State:** Not a defect of the package. The reviewer worked on a copy without the suite and the reports, so that they could not influence the review. The files are part of this branch and the [permanent check](../../../../composition/test_independent_implementation.py) needs them.

### A-06 · P2 · Authenticated checkpoint handoff is required but undefined

- **Requirement:** IIC-07 and P:100-102.
- **Place:** P:102; `sdk/wwaa_core/services.py:196-199`; `sdk/SERVICES.md:81`.
- **Scenario:** A successor receives signed records after keys have retired. It needs to reject a replay below the predecessor’s highest sequence.
- **Expected:** A defined authenticated checkpoint binds each key floor and its completeness; a successor without it reports incomplete answers.
- **Observed:** The text requires an authenticated checkpoint but defines no record, signer scope, canonical bytes or completeness rule. SDK `snapshot()` returns only retained signed records. Its docstring asks the caller to supply a rollback-protected checkpoint. `Search` has no incomplete-restore state.
- **Cause:** Portability is specified for current signed heads, while the anti-rollback artifact is left to an unnamed integration.
- **Smallest correction:** Define or name a negotiated checkpoint profile with issuer, key floors, cut, expiry, authentication and canonical representation. Add missing, stale, conflicting and cross-implementation restore vectors. Until a valid floor is installed, mark affected answers incomplete.
- **Residual limit:** Discovery handoff still does not transfer mandates, open settlement exposure or receiver state; those remain with their existing owners.
- **State:** Open, documented. The profile now says what a checkpoint must contain and that predecessor and successor agree on its form. Without an agreed one, answers stay incomplete. A signed form is a proposal for a later version, see section 5 of the [profile](../../../../docs/proposals/service-discovery/PROFILE.md).

### A-07 · P3 · A manifest accepted a number that a direct feed refused

- **Requirement:** P:69, IIC-04. Found while the corrections were checked, not by the outside reviewer.
- **Place:** `sdk/wwaa_core/services.py`, `refresh`.
- **Scenario:** A signed record writes the exponent as `-0`.
- **Expected:** Refused on every path.
- **Observed:** `ingest` refused it. `refresh` parsed the whole manifest with ordinary rules first, so `-0` became `0` and the record was accepted.
- **Cause:** Two ways to parse one record.
- **Correction:** `refresh` keeps `-0` recognizable, and `ingest` refuses the entry. Test `test_manifest_and_direct_feed_apply_the_same_number_rule`, which fails without the correction.
- **Residual limit:** Other sections of a manifest may contain any JSON number.
- **State:** Corrected.
