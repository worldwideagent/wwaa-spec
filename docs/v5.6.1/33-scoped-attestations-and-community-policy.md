# Chapter 33 — Scoped attestations and community policy

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Chapter 32 — Continuous mesh and STREETS](32-continuous-mesh-and-streets.md) · [Contents](README.md) · [Chapter 34 — Fork conservation and inter-branch continuity →](34-fork-conservation-and-inter-branch-continuity.md)

<a id="page-400"></a>

## Scoped attestations / the place in the complete ecosystem

<sub>[PDF page 400](wwaa-master-specification-v5.6.1.pdf#page=417) · section key `attest_ecosystem_scope`</sub>

A statement, an application admission, a proof and a financial guarantee have different owners.

| Boundary | Authoritative role | What remains separate |
| --- | --- | --- |
| Protocol base | Authenticate principals, verify supported encodings and enforce accepted rights/resource rules. | No personhood, species, employer or community badge creates intrinsic merit or a universal discount. |
| SPINE-ATTEST / SPINE | Record the scoped signed observation, its provenance, corrections and lifecycle. | Receiving an attestation is evidence ingress; it is not automatic State promotion or operational permission. |
| WWAP / RIGHTS | Bind applicable terms, presentation formats, permitted disclosure, service admission and usage fees. | A credential does not create a training license, publication right or spending mandate. |
| WWAAA / STREETS | Protect holder material, show requested predicates, prepare a supported presentation and invoke authorized actions. | A model proposes; the broker and actual service owners enforce authority. |
| EigenVouch | Evaluate admitted task/issuer evidence under the local policy; optionally inspect bounded support flows. | Credential count, capital and observer reachability are not equivalent to truth or quality. |
| VOUCH / service reviewers | Reserve actual cover, meter agreed use and execute qualified finite remedies. Review the accepted attestation duty. | No automatic graph-wide slashing, duplicate cover, or second settlement ledger. |

> **TWO DISTINCT USES OF “LAYER-0”**
>
> In this chapter, the protocol base is the shared authentication, evidence and settlement contract boundary. The earlier Commons Layer-0 means a root dependency in the stewardship/material graph. These are different abstractions. Application Layer-1/2 describes voluntary policy composition here; it does not require a blockchain Layer-1 or Layer-2 deployment.

A compatible implementation can start with ordinary scoped signed records and the existing ACID/HTTPS stack. Specialized anonymous presentations and durable uniqueness mechanisms qualify separately; parsing an optional field is not evidence that its guarantee is implemented.

<a id="page-401"></a>

## SPINE-ATTEST / primitives at the core

<sub>[PDF page 401](wwaa-master-specification-v5.6.1.pdf#page=418) · section key `attest_scope`</sub>

A participant can choose whose specific observations to rely on without creating a privileged identity class across the mesh.

SPINE-ATTEST/1.0 is a proposed optional format and lifecycle for scoped issuer statements under SPINE-2.0. A signing meetup, trade guild, neighborhood co-op, employer or qualification authority can publish evidence under a disclosed policy. The relying participant selects the predicate, accepted issuers and risk limits for a particular use. No badge supplies universal trust or establishes a new source of execution authority.

| Term / owner | Meaning in this architecture |
| --- | --- |
| Protocol core | Credential-neutral admission and authenticated authority. Keys, grants, tenant boundaries and signatures still matter; biological status and institutional prestige grant no base privilege. |
| Commons Layer-0 | The existing ecological and human-continuity dependency classes in SPINE-BOM. This economic graph label does not designate a new identity layer or base consensus system. |
| Application Layer-1/2 | Optional community, identity, membership and care applications using accepted policies. These are application levels, not the blockchain L2 rails used by settlement adapters. |
| Existing owners | SPINE governs statements and corrections; WWAP carries authorized exchanges and presentations; VOUCH owns actual bond reservations, fees and settlement. Service owners decide their own admission and completion. |

**ATT-001:** an implementation claiming this qualification MUST preserve the existing canonical owners; SPINE-ATTEST creates no new ledger, identity root or consensus authority. **ATT-002:** the base mesh MUST NOT grant routing, consensus, fee, demurrage or automatic collateral privileges merely because a key carries a human, occupational, hardware or institutional attestation.

**ATT-003:** every relying decision MUST bind an explicit observer/application policy and use scope. Key possession, issuer authority, predicate truth, contractual coverage and empirical execution merit MUST remain distinguishable. **ATT-004:** valid incoming statements MUST enter SPINE through the existing evidence and promotion controls; their signatures cannot promote State, amend an Invariant or authorize an action.

> **WHAT THIS FIXES, AND WHAT IT DOES NOT**
>
> Cheap keys and mutual signatures can manufacture apparent social density. They cannot by themselves establish independent people, honest observation or a trusted connection to the observer. Bonding introduces bounded contractual exposure, not a proof of reality. A dishonest funded issuer or a compromised trusted introducer remains a threat.

The claim that classic PGP failed solely because cross-signing is free is not established here. OpenPGP specifies trust levels and mechanisms to restrict delegated trust; the proposed extension adds WWAA-scoped evidence, financial contracts and policy evaluation. Sybil research motivates the independence boundary, not a universal identity detector. \[[318](references.md#ref-318), [262](references.md#ref-262)\]

<a id="page-402"></a>

## Attest the predicate actually observed

<sub>[PDF page 402](wwaa-master-specification-v5.6.1.pdf#page=419) · section key `attest_predicates`</sub>

A precise claim can be tested and disputed; a broad badge tends to hide the assumptions a counterparty needs.

| Predicate class | Permitted interpretation / excluded inference |
| --- | --- |
| Physical presence | An observer reports presence at a specified place/event and time under a declared method. This does not prove global personhood, legal identity, uniqueness or all subsequent behavior. |
| Key control | A specified challenge established control of a key or binding at the observation time. This does not prove continued custody, biological humanity or absence of sharing. |
| Limited skill test | A stated task passed under a pinned rubric, equipment and conditions. Record evaluator authority and uncertainty; do not generalize to every task in a profession. |
| Regulated qualification | A named qualification held within the stated jurisdiction and scope, issued or checked by an authority actually entitled to make that claim. A signature cannot create licensing authority. |
| Group membership | Membership or role under a versioned group policy and validity interval. Admission to one group creates no base economic rank or rights in another. |
| Enrollment uniqueness | Uniqueness within a disclosed issuer enrollment policy and scope. Multiple honest credentials, re-enrollment, colluding issuers and shared secrets require explicit handling; this is not global one-human-one-key. |
| Future indemnity | A separately accepted warranty/coverage contract may cover specified later events. Its duty, beneficiary, term and available reserve are not implied by any observation above. |

**ATT-005:** every statement MUST bind the exact predicate namespace, schema/version, claim parameters and prior predicate_policy_digest. Unsupported critical semantics MUST fail validation. **ATT-006:** bind issuer identities, signing-key histories, required roles and threshold rules; distinct keys MUST NOT be reported as independent observers without supporting evidence.

**ATT-007:** bind observation method, interval, scope, source/evidence commitment and applicable authority, with uncertainty and permitted disclosure. Observation time, issuance time and credential validity MUST be separate fields. **ATT-008:** a verifier MUST evaluate authenticity, status, issuer authority and the claim against its own accepted predicate policy; a valid proof alone MUST NOT be displayed as empirical truth.

**ATT-009:** a later fraud, theft or failure by the subject MUST NOT by itself establish that the earlier observation was false or that a signer breached a duty. Fault and remedies require the accepted liability terms and scoped evidence. A correct presence observation does not insure a lifetime of honest conduct.

W3C VC 2.0 distinguishes an authentic/current issuer statement from truth and leaves claim validation to verifier policies. SPINE-ATTEST does not become a conforming VC merely by borrowing this distinction; any VC adapter must define its exact secured mapping and supported profile. \[[297](references.md#ref-297)\]

<a id="page-403"></a>

## Issue, retain, present and correct

<sub>[PDF page 403](wwaa-master-specification-v5.6.1.pdf#page=420) · section key `attest_lifecycle`</sub>

**Proposed v5.6.1 application** · [438a / Carry authority across a change of domain](34-fork-conservation-and-inter-branch-continuity.md#page-438a)

Statement history, current credential status, presentation authority and financial coverage evolve through different records.

| Stage | Canonical obligation |
| --- | --- |
| Observe and draft | Record scoped source evidence as Episodes with actual access controls. The issuer prepares bounded claim bytes; neither an LLM draft nor an unsigned meetup roster is an issued attestation. |
| Issue and deliver | Authorized issuer roles sign the immutable statement under the pinned policy. Deliver permitted canonical bytes and verification material to the holder or a disclosed custodian; record what was actually delivered. |
| Retain and recover | The holder keeps authorized statements, secret bindings, recovery material and relevant accepted terms in protected custody. A SPINE journal entry can reference a secret vault; credentials and openings are not freeform model context. |
| Present and rely | The holder authorizes the exact presentation scope. The verifier checks the accepted profile, challenge, audience, status and claim policy before relying. A later reliance/coverage record binds this use without rewriting the statement. |
| Suspend, correct or expire | A separately authorized status/correction record references the original statement and issuer history. Preserve the old observation and dependent decisions for audit; do not silently mutate signed bytes or erase surviving obligations. |

**ATT-010:** statement, issuer_signature, status_update, presentation and reliance/coverage records MUST remain distinct immutable objects with acyclic digest references. Prior policy precedes the statement; a later warranty_offer or coverage_reservation MUST NOT appear in that statement's digest preimage.

**ATT-011:** issuance, disclosure and use MUST each have applicable authority. Issuer signatures do not authorize a holder to export third-party evidence; holder custody does not grant execution or spending rights. A derived presentation MUST NOT be forced to expose a stable holder commitment when its qualified profile proves that binding privately. **ATT-012:** a portability claim MUST demonstrate authorized retrieval, interpretation, verification and recovery in a second implementation, including secret-binding access where required.

**ATT-013:** status and corrections MUST be authenticated, versioned and interpreted under the accepted freshness policy. Unknown current status, missing bytes, unavailable recovery or revoked presentation authority MUST be explicit. Expiry alone MUST NOT erase prior covered reliance or an open claim.

**ATT-014:** an implementation MUST distinguish available bytes from decryption access, current status, supported proof generation and actual financial cover. Local custody or status mirrors MUST NOT be advertised as eliminating all issuer dependence or tracking risk. The privacy and warranty profiles define their additional obligations.

A status list can support cache/mirror retrieval without a per-presentation issuer query, but it does not guarantee fresh status or unlinkability. Some issuers may still be needed for correction, renewal or recovery; disclose these dependencies. Evidence commitments can themselves leak information and require the privacy profile's minimization rules. \[[44](references.md#ref-44)\]

<a id="page-404"></a>

## Opt-in rules / explicit and downgrade resistant

<sub>[PDF page 404](wwaa-master-specification-v5.6.1.pdf#page=421) · section key `attest_edge_policy`</sub>

A voluntary application can require a relevant predicate without converting that requirement into a tollbooth for the base mesh.

| Decision | Binding and limit |
| --- | --- |
| Admission or eligibility | A signed edge policy specifies the predicate/version, accepted issuer roles, alternatives, observation age, current-status rule, disclosure limits and any required coverage. It governs this service or community only. |
| Mandate to act | The principal accepts the allowed use and disclosure through the existing mandate or exact approval. Passing an eligibility test does not supply spending, data-export or procedure authority. |
| Completion of service | CompletionPredicate specifies how the contracted service is accepted or disputed. A provider's qualification can be a prerequisite; possessing it does not prove a meal was delivered, code worked or a repair succeeded. |
| Economic use | Any required VouchBond, attestation-use fee or royalty is quoted and accepted explicitly, then reserved/settled by VOUCH. An issuer pool balance or eight signatures alone is not per-contract indemnity. |

**ATT-015:** admission/service rules MUST pin their predicate policy and any critical privacy, nullifier, status and coverage profiles before acceptance. Required predicates MUST NOT be silently removed, substituted or weakened by clients, relays or border gateways; a different offer requires new authorized consent.

**ATT-016:** requirement scope MUST remain limited to the accepting community or transaction. Base routing and settlement MUST remain available under their ordinary rules without compulsory human badges, real names, biometrics or factory certificates. An optional service may enforce a lawful, relevant qualification under its own disclosed terms.

**ATT-017:** new requirements, disclosures, renewal fees and issuer changes MUST NOT be inferred from wild text, a badge tooltip or a model proposal. Preserve accepted term_cid and surviving rights; apply the existing amendment and authority rules. **ATT-018:** describe accessible enrollment, issuer substitution, review and bounded funded-trial alternatives where the use permits them. An unavailable badge is not universal evidence of low merit.

**ATT-019:** care-beneficiary eligibility MUST remain separate from caregiver competence, completion evidence and provider liability. Track B continuity and crisis support MUST NOT be made contingent on a compulsory proof-of-human badge; retain assisted access, privacy-preserving eligibility alternatives, appeals and existing protected continuity.

**ATT-020:** royalties MUST arise only from an explicitly required and verified predicate use under accepted terms, with deduplication and actual payment authority. Signature count, credential possession, display, refresh or incidental mention MUST NOT create an automatic recurring fee or reputation credit.

A popular issuer can remain a practical bottleneck. Expose accepted alternatives, switching dependencies and local exclusion rates; support interoperable export. The protocol cannot guarantee diverse preferences or replace an actual legal qualification with a weaker badge.

<a id="page-405"></a>

## Community verification / useful evidence, bounded reliance

<sub>[PDF page 405](wwaa-master-specification-v5.6.1.pdf#page=422) · section key `attest_use_cases`</sub>

The same record format supports presence, skill and care applications while preserving the meaning and limits of each claim.

| Example | Scoped application |
| --- | --- |
| Eight-person signing meetup | Choose a presence/key-control predicate, method and signer-role policy. Each signer authorizes its own statement and liability. Eight signatures do not prove eight independent people. A configurable 12-month warranty covers accepted duties, not lifelong conduct. |
| Trade guild | Record the practical test rubric and evidence rights. Buyers select an issuer, accepted substitutes or a bounded paid trial. A qualification predicate retains its actual authority and jurisdiction; a successful demo cannot grant a license. |
| Shelter or community seat | A community can request a scoped membership/eligibility predicate with an expressly qualified nullifier profile. Duplicate use of the same qualifying credential may be detectable; the cryptography alone does not prove that no person enrolled twice elsewhere. |
| Care dispatch | A dispatcher may require a provider skill or background predicate relevant to a task. Recipient support uses the separate care-eligibility path, with assisted/guardian access and appeals; provider badges do not establish delivered care or authorize disclosure of a ward's records. |

**ATT-021:** first-contact displays MUST show the exact predicate and issuer scope, observation date/method, current-status age and uncertainty. Distinguish an issuer statement, a computed proof, observed execution history and a coverage reservation; do not collapse them into a universal green trusted-human badge.

**ATT-022:** a relying interface MUST explain why the selected contract requires the predicate, which alternatives are accepted, what is disclosed and charged, and whether stated cover is merely advertised, quoted or actually reserved. Display warranty expiry, current/new-use cover and surviving claim rights separately under the warranty profile.

**ATT-023:** optional EigenVouch/flow analysis MUST remain observer-, domain- and evidence-scoped. Unsupported social density, a graph cut, fee expenditure or stake alone MUST NOT establish independent people, honest claims or universal empirical merit. A disconnected issuer can be unknown without being declared fraudulent.

**ATT-024:** release of this qualification MUST pass the decisive ATT fixtures in two independent parsers/clients, with the required status, financial and privacy profiles separately qualified. An unsupported unlinkable or uniqueness proof MUST fail closed for that requirement or return an explicit supported alternative offer; no silent public-identity fallback.

Implement signed scoped statements, authority, correction/status, authorized custody and bounded reliance first. Selective disclosure, unlinkable financial joins and cross-issuer uniqueness need separate release gates. These pages specify a proposed extension; they do not establish a deployed implementation or proven guarantee.

<a id="page-406"></a>

## VouchBond / warrant the stated verification duty

<sub>[PDF page 406](wwaa-master-specification-v5.6.1.pdf#page=423) · section key `attest_liability_scope`</sub>

An attester can accept bounded responsibility for its own claim and checking process without insuring a subject forever.

| Accepted claim or liability mode | Scope of the warranty |
| --- | --- |
| Presence at a signing event | The named verifier observed the declared presence/key-control predicate at a stated time under a pinned procedure. Later misconduct or theft of that key does not itself make the historical observation false. |
| Skill or registry check | Cover the declared assessment, source checks and exclusions. A demonstration is not a universal competence guarantee; one enrollment record does not establish unique personhood across every issuer. |
| Several co-signers | Each signer accepts its named duty and maximum exposure. Eight signatures do not make all eight liable for one signer's breach or create joint responsibility by implication. |
| Express pooled guarantee | A separately authorized guarantor/pool can cover specified claims under aggregate and per-claim limits. Its obligations, fund ownership and allocation rules must be accepted explicitly. |
| Future-conduct guarantee | If offered, define it as a separate prospective risk contract with its own covered events, horizon, funding and exclusions. An ordinary presence signature does not silently supply it. |

**BND-001:** a VouchBond MUST bind the exact attestation predicate, issuer/checking role, prior liability terms, covered event, claimant/beneficiary rules and exclusions. **BND-002:** later subject fraud, key compromise or a revoked credential MUST NOT by itself establish that an earlier attester breached its accepted duty.

**BND-003:** the liability process MUST identify the attributable breach, applicable evidence standard, covered loss or agreed remedy and decision authority. **BND-004:** co-signers MUST declare several, pooled or other supported liability semantics and non-duplicated aggregate limits; common-control suspicion cannot authorize seizure from unrelated wallets.

**BND-005:** any forfeiture MUST follow the accepted scoped dispute/review process and actual pledged resources. A badge, anomaly, failed spot-check or graph edge is not a final verdict. Preserve earned payables, unrelated guarantees and protected care funding.

Example: eight several signers each cap an accepted duty at 625 KNC. If only two are found liable, their combined maximum is 1,250 KNC under that contract, not an automatic draw on all 5,000. A pooled guarantee is a different explicitly accepted obligation. Amounts and KNC are illustrative. \[[317](references.md#ref-317)\]

<a id="page-407"></a>

## Funded cover / reserve it for the relying obligation

<sub>[PDF page 407](wwaa-master-specification-v5.6.1.pdf#page=424) · section key `attest_cover_allocation`</sub>

**Proposed v5.6.1 application** · [438a / Carry authority across a change of domain](34-fork-conservation-and-inter-branch-continuity.md#page-438a)

A statement that an issuer has active bonds describes a scoped resource observation; it does not reserve that resource for a new customer.

| Illustrative pooled cover | KNC units | Meaning |
| --- | --- | --- |
| Eligible funded pool | 5,000 | One expressly authorized guarantee pool; not eight independently reusable promises of 5,000. |
| Earlier accepted reservations | 3,000 | Still encumbered for existing reliance, notice tails or pending covered cases. |
| Available capacity | 2,000 | 5,000 minus 3,000 under the actual owner's current ledger and accepted reserve policy. |
| Half-term offer ceiling | 2,500 | A prospective schedule maximum; it is not proof that this amount remains available. |
| Maximum new reservation here | 2,000 | The smaller of scheduled ceiling, available capacity and any remaining policy subcap. |

**BND-006:** every amount MUST carry its asset ID, exponent, bounded integer units and resource authority. A native KNC asset is optional. **BND-007:** quote-specific cover MUST have durable owner acknowledgements binding the relying operation, beneficiary, covered duty, accepted cap, horizon and governing terms before it is presented as funded protection.

**BND-008:** the owner MUST atomically enforce per-claim, cohort and aggregate limits across all credentials, consumers and concurrent gateways. Reserve, payout, unknown effect and free capacity retain distinct states. A balance proof, alias, new presentation or key rotation cannot pledge the same funds twice.

**BND-009:** pooled contributions MUST retain their accepted ownership, loss-sharing and correlation rules. Eight keys or eight contributions do not prove independent risk. **BND-010:** a shortfall MUST lead to more qualified resources, a newly accepted smaller prospective promise, or rejection; existing protected exposure cannot be reduced to make the new quote fit.

> **PRIVATE PROOF, REAL RESOURCE OWNER**
>
> A privacy-preserving presentation may prove an accepted cover predicate. The reservation authority must still enforce unique capacity, and the receiver must verify the binding to its own obligation. Hiding the issuer, subject or reservation details cannot turn one 5,000-unit pool into unlimited simultaneous cover.

The example assumes fully funded eligible collateral in one asset. A separately qualified credit/insurance profile must expose liquidity, valuation and correlated-loss assumptions; its nominal guarantee is not automatically cash. This extends CORE-07–10 and PER-045–047. A fork cannot copy this cover into two free pools; FORK-GUARD retains the original encumbrance and accepted claim terms.

<a id="page-408"></a>

## Configurable term / end new exposure on time

<sub>[PDF page 408](wwaa-master-specification-v5.6.1.pdf#page=425) · section key `attest_warranty_time`</sub>

Twelve months is an available negotiated choice, not a mandatory lifetime and not a promise that every related clock expires together.

| Clock or event | Required interpretation |
| --- | --- |
| Observation time | When the signer performed the declared check. A historical presence observation does not become current presence merely because its credential remains usable. |
| Credential use and status | Which presentations are currently admitted under issuer/application policy. Expiry or correction changes that acceptance state without erasing signed history or already accrued covered duties. |
| Eligible reliance and covered incident | Pin the interval for admitting new covered reliance, the event that triggers liability and any separately bounded incident horizon. Both must be intelligible before acceptance. |
| Notice deadline / reporting tail | Specify how and by when a covered claim must be lodged, the accepted receipt authority, outage/access rules and any explicitly bounded discovery extension. A renewal cannot silently reset these deadlines. |
| Pending claim and resource release | A timely case retains only its scoped authorized hold through the accepted review/escalation process. Confirm unused resources and unresolved operations before release. |

**BND-011:** issuers/signers MAY offer configurable terms and relying parties MAY require a suitable horizon; all affected authorities MUST accept the resulting terms before exposure. No holder, issuer or client may shorten another party's already accepted cover unilaterally. **BND-012:** encode exact instants, interval endpoints and calendar/duration arithmetic rather than an ambiguous string such as “12 months.”

**BND-013:** credential status, eligibility for new reliance, incident coverage, notice and resource-release states MUST remain distinct. **BND-014:** timely claims and unknown financial effects MUST retain their accepted protection; a term boundary alone cannot free them. Bound review cost and escalation without silently enlarging coverage.

**BND-015:** release of this bond MUST NOT be represented as deletion of history, a finding that every prior claim was true or erasure of duties outside this contract. A key stolen years after an expired presence warranty creates no new covered claim merely because that key once held the credential.

Illustration: new reliance from 2026-11-21 inclusive to 2027-11-21 exclusive, with a separate 30-day notice tail to 2027-12-21, at 00:00 UTC. These are coverage dates, not a funded index guarantee. Chapter 39 requires carry and a continuation policy for any indexed backing and surviving claims.

<a id="page-409"></a>

## Decay / lower new offers while preserving accepted cover

<sub>[PDF page 409](wwaa-master-specification-v5.6.1.pdf#page=426) · section key `attest_warranty_decay`</sub>

Choose a fixed-term or prospective declining offer. The schedule controls new reliance; it cannot haircut a reservation after somebody has relied on it.

**ILLUSTRATIVE LINEAR_NEW_RELIANCE SCHEDULE**

```
C0 = initial_offer_limit_units  # nonnegative bounded integer
T  = end_tick - start_tick      # positive; pinned time unit
if not (start_tick <= t < end_tick): new_offer_limit = 0
else:
    remaining = end_tick - t
    new_offer_limit = (C0 * remaining) // T  # floor, wide integer
new_cover <= min(new_offer_limit, owner_available_units,
                 remaining_policy_subcap_units)
# Existing reservations keep their accepted caps and claim terms.
# Validate bounds before multiplication; no floating-point money.
```

| Time within this offer | Scheduled ceiling from C0 = 5,000 | Existing duties |
| --- | --- | --- |
| Start | 5,000 KNC | No implication that the full amount is free or reserved for this customer. |
| Exactly half the term | 2,500 KNC | Earlier accepted cover remains at its contracted cap; the 3,000/2,000 pool example still governs availability. |
| At or after the end | 0 new KNC cover | Valid historical claims and their finite holds remain until the applicable release conditions are satisfied. |

**BND-016:** a decay profile MUST identify what decays, its exact integer arithmetic, time source, endpoint handling, and aggregate cap semantics. A fixed-term offer can keep its initial ceiling until the same exclusive end. Neither profile is a quality score or universal demurrage rule.

**BND-017:** a lower future-offer limit MUST NOT reduce previously accepted coverage or an accrued claim. **BND-018:** release MUST follow the actual reservation and claim journal, not the schedule alone; unknown effects and reserved tails cannot become spendable on a local timeout.

**BND-019:** amendments MUST be prospective unless every required party authorizes a change to an existing obligation. **BND-020:** renewal MUST link the earlier attestation to fresh accepted terms/cover and any actual new observation. It cannot erase old claims, reuse encumbered collateral or make historical presence current without a new check.

This schedule reduces future offered cover, not an accepted claim or a currency index. T/2 means the pinned tick arithmetic. Chapter 39 separately funds indexed collateral and preserves old funding lots/claims across renewal; neither clock releases unresolved liabilities on its own.

<a id="page-410"></a>

## Predicate-use fees / fund the accepted verification service

<sub>[PDF page 410](wwaa-master-specification-v5.6.1.pdf#page=427) · section key `attest_economics_use`</sub>

A community verifier can earn from a credential used in a contract, with the same explicit utilization and budget rules as other WWAA services.

| Illustrative standalone fee | Micro-USD | Allocation |
| --- | --- | --- |
| Total accepted predicate-use fee | 80,000 | USD 0.08 at exponent 6, reserved under the quote. |
| Co-op service allocation | 16,000 | One named beneficiary share for the accepted issuing/verification service. |
| Eight named signer allocations | 64,000 total | 8,000 each; each beneficiary and eligible contribution is specified. |
| Conservation | 80,000 | 16,000 + 8 x 8,000. No additional charge appears at each signature or BOM hop. |

**BND-021:** a predicate-use fee or royalty MUST be expressly accepted before the effect, with payer/sponsor, predicate, service unit, utilization event, asset, maximum, recipients and cancellation/refund rules. A credential, signature, inspection, relay hop or mere prerequisite label cannot debit a user by itself.

**BND-022:** qualifying use MUST bind the required predicate and its actual accepted verification/consumption event to the original relying operation. Replayed proofs, cached presentations, aliases and duplicate co-signatures do not create additional billable use. A failed validation can incur only a separately accepted performed-work fee, never a fictitious successful-predicate royalty.

**BND-023:** allocations MUST conserve the one accepted funded pool and preserve existing upstream, labor and care payables. Use deterministic integer allocation for fractional shares. Changing credentials or adding a verification chain cannot create hidden charges beyond the principal's all-in mandate.

**BND-024:** fee revenue, locked bonds and observed verification quality MUST remain separate. Paid attestations and wash-use fees do not manufacture empirical merit; preserve source/subsidy tagging and root-policy limits. Issuers may offer free attestations, subscriptions or other disclosed supported terms without a base-layer credential tax.

> **NO PERPETUAL CLAIM ON THE SUBJECT**
>
> The fee attaches to an accepted use of the attestation service under its terms. It does not garnish the holder's future wages, make every later transaction owe the signing party, require every participant to buy a badge, or guarantee that a local verification business is financially sustainable.

These are illustrative allocations, not replacements for the earlier 70/28/2 knowledge example or existing Commons/HCE earmarks. A community may fund actual checking, renewal and availability through its disclosed service model; capital at risk alone cannot establish that its checks are truthful. Ledger precision does not imply that an external rail supports per-use micro-payouts.

<a id="page-411"></a>

## Warranty decay / new offers and old obligations

<sub>[PDF page 411](wwaa-master-specification-v5.6.1.pdf#page=428) · section key `attest_warranty_picture`</sub>

Illustrative 5,000-unit pool. Declining new-reliance capacity does not reduce protection already accepted.

<a id="figure-32"></a>

**[View figure in the PDF](wwaa-master-specification-v5.6.1.pdf#page=428)** · Figure 32. The green ceiling applies to a new reliance at time t. The blue 3,000-unit reservation belongs to an earlier accepted obligation and remains until its notice/reconciliation rules permit release. The diagram assumes no unresolved claim at release; actual holds can continue.

**Text in the figure**

- Prospective new-reliance ceiling Earlier 3,000-unit reservation
- 0
- 2,500
- 5,000
- Units
- Start T / 2 End T Release gate
- Accepted cap stays 3,000
- Release follows notice and reconciliation; an unresolved claim can extend the scoped hold.

| Point in the illustration | Permitted interpretation |
| --- | --- |
| At issuance / t = 0 | A selected offer starts with a 5,000-unit prospective limit. Eight equally funded signers could each supply 625 units under explicitly several or accepted pooled terms. |
| Half of the configured term | The scheduled new limit is 2,500. If 3,000 of the 5,000 pool remains reserved, actual new cover is at most min(2,500, 2,000) = 2,000. The old reservation remains 3,000. |
| At new-reliance expiry / t = T | This offer supplies zero new cover. Prior allocations, timely claims and UNKNOWN effects keep their own deadlines and authority. Renewal is a new linked offer and observation where needed. |
| After the notice tail | Release only confirmed unused resources when accepted claim and reconciliation conditions permit. A pending case can retain its scoped hold; a legal duty outside this bond is not automatically extinguished. |

The term can be twelve calendar months or another accepted duration, but the signed start/end instants and rounding rule define arithmetic. The half-term illustration means elapsed duration T/2, not an assumption that every six calendar months contains the same number of seconds. See BND and Appendix AO.

<a id="page-412"></a>

## Presentations / name the exact proof

<sub>[PDF page 412](wwaa-master-specification-v5.6.1.pdf#page=429) · section key `attest_proof_profiles`</sub>

A credential authenticates an assertion. The relying application still decides whether the assertion, evidence and current conditions meet its accepted policy.

The VC Data Model 2.0 is a Recommendation dated 15 May 2025. It separates verification of a secured credential from the verifier's validation policy; verifying a signature does not establish the truth of the asserted event. A WWAA attestation needs an explicit conforming mapping before it is advertised as a VC. \[[297](references.md#ref-297)\]

| Presentation profile | Meaning and implementation boundary |
| --- | --- |
| Signed scoped assertion | Use an established signature envelope and exact attestation_statement schema. Reveal only an authorized claim. Ordinary disclosure can identify its issuer, subject or stable references; label those disclosures. |
| Selective disclosure | Accept only a pinned, implemented securing mechanism and supported feature set. Hiding unused fields does not itself implement hidden arithmetic, status lookup, bond summation or eligibility logic. |
| Draft BBS qualification | The 10 September 2026 BBS Candidate Recommendation Draft supports selective disclosure and unlinkable derived proofs, with optional anonymous holder binding and credential-bound pseudonyms, including a combined mode. These features remain draft work; related API details are not final. \[[299](references.md#ref-299)\] |
| Joint hidden predicates | A proof joining credential, holder secret, status, nullifier and financial evidence is a separate optional qualification. Specify its exact relation, encodings, algorithms, setup assumptions and failure behavior; a VC/BBS label alone supplies none of that composition. |

**PRV-001:** the accepted predicate policy MUST pin the claim semantics, issuer authorization, evidence class, presentation method/version and required feature set. A holder signature proves control of the applicable key; it does not prove one biological person or the observation's truth. **PRV-002:** verification MUST return separate cryptographic, policy, status and financial results. Unsupported required relations or unavailable evidence MUST NOT be reported as verified.

**PRV-003:** a presentation MUST bind the approved disclosure and relying action, including audience, fresh challenge, action_intent_digest and original_operation_id. Any required hidden equality MUST be proved, not inferred from similar field names. **PRV-004:** presenting an attestation MUST NOT confer base-mesh tax, consensus, collateral or execution privileges; an accepted edge policy can use it only within its own scope. Chapter 36 governs any PQ claim; a curve-dependent credential is not upgraded by a new envelope.

> **LEAN CORE FIRST**
>
> A signed, explicitly disclosed attestation can be useful without custom circuits. Unlinkable holder binding, hidden status and joint financial proofs are optional until an independently reviewed, interoperable implementation satisfies their declared qualification. Do not weaken a requested privacy property silently.

> Crypto scope: legacy remains legacy; Chapters 36/38 govern selected assurance and migration.

<a id="page-413"></a>

## Nullifiers / stable scope and secret continuity

<sub>[PDF page 413](wwaa-master-specification-v5.6.1.pdf#page=430) · section key `attest_nullifier_scope`</sub>

A scoped pseudonym can detect repeated use under a declared enrollment policy. Its scope must remain stable when keys, clients or service operators change.

**METHOD-SPECIFIC DERIVATION / NO UNIVERSAL HASH RECIPE**

```
scope = Canonical(namespace_id, purpose, period_id)
N = QualifiedDeriveNym(method, holder_material,
    domain="WWAA-ATTEST/NULLIFIER/v1", scope=scope)
# Relation notation, not a new cryptographic algorithm.
# The selected method must bind the credential to holder_material.
# Do not substitute the account signing private key.
```

| Binding | Required application meaning |
| --- | --- |
| Namespace | An authenticated stable application authority controls namespace_id and its delegation history. Display the actual scope and purpose before disclosure. A hostname, guild petname or arbitrary verifier string is insufficient. |
| Period and policy | Include a period only when the accepted quota intentionally renews. Policy, issuer-set or signing-key version changes do not silently create a new namespace or reset an already used entitlement. |
| Secret and presentation | Use dedicated method-specific credential-bound secret material. Keep the signing key, holder secret, enrollment identity, derived pseudonym and status index distinct; a stable private commitment need not be public in every presentation. |

**PRV-005:** a nullifier profile MUST specify domain separation, canonical scope encoding, holder binding and all method/version parameters. The generic expression above MUST NOT be implemented as an unreviewed replacement for the selected scheme. **PRV-006:** clients MUST authenticate scope authority and require permitted disclosure; colluding verifiers that reuse one scope can deliberately correlate holders.

**PRV-007:** namespace migration, issuer-set changes and credential renewal MUST preserve consumed quota or explicitly run the accepted migration procedure. Retaining a signing key alone does not establish credential-secret continuity. **PRV-008:** the verifier MUST check the exact scope used by the proof; silent scope aliases, unauthorized period changes and mismatched purpose MUST fail before admission.

In the pinned BBS draft, credential-bound pseudonyms depend on holder material and issuer-provided signer_nym_entropy; the draft discusses retaining that entropy for reissuance bound to the same nym_secret. Merely enabling its pseudonym feature does not guarantee continuity across replacement credentials or independent issuers. WWAA must qualify that continuity separately. \[[299](references.md#ref-299)\]

> Crypto scope: legacy remains legacy; Chapters 36/38 govern selected assurance and migration.

<a id="page-414"></a>

## Admission / one credential is not one human

<sub>[PDF page 414](wwaa-master-specification-v5.6.1.pdf#page=431) · section key `attest_admission_atomicity`</sub>

**Proposed v5.6.1 application** · [438a / Carry authority across a change of domain](34-fork-conservation-and-inter-branch-continuity.md#page-438a)

The defensible guarantee is scoped duplicate prevention under an explicit issuance and state-consistency model.

| Threat or boundary | Required treatment |
| --- | --- |
| Multiple enrollment paths | A person may obtain credentials from two issuers, re-enroll with new secret material or transfer access to another operator. The policy must state how these cases are detected, linked, bounded or deliberately allowed. A repeated-secret check cannot discover every repeated person. |
| Concurrent use | A single authoritative admission owner commits the quota/nullifier decision and corresponding seat, vote or entitlement allocation together. Distributed replicas need a declared consensus or exclusive-owner fence. |
| Copied proof or front-running | Bind proof and request to the authorized beneficiary, action, audience, fresh challenge and original operation. An observer copying a presentation cannot substitute their own beneficiary or poison the legitimate admission. |
| Disconnected admission | An offline verifier can check supported cryptographic facts but cannot promise global single use without coordinated authority or a qualified bounded allocation. Conditional reservations remain conditional on reconciliation. |

**PRV-009:** a one-person policy MUST publish its enrollment, renewal, multi-issuer, transfer and recovery assumptions. A nullifier MUST be described as preventing duplicate use of its bound enrollment/secret in scope, unless stronger person-level assurance is separately established. Paid human fronts and colluding issuers remain possible.

**PRV-010:** the admission owner MUST enforce a unique consumed record on (namespace_id, purpose, period_id, nullifier) for a one-use policy, atomically with its authorized grant. Verify eligibility and authorization before committing consumption; impose bounded abuse controls on failed attempts. A different quota requires its own explicit counting rule.

**PRV-011:** an identical original-operation retry MUST return its recorded outcome; a changed action, beneficiary or payload under that identity MUST conflict. Pending/UNKNOWN state MUST NOT create a replacement entitlement. **PRV-012:** partitions MUST preserve provisional branches and pending obligations without claiming globally unique final admission; only the actual admission owner can finalize within its accepted fault model.

> **EXAMPLE / TWO VALID BADGES**
>
> The same attendee receives one valid credential from Guild A and another from Guild B with independent secrets. Both proofs may be cryptographically correct and produce different nullifiers. A policy accepting either badge does not thereby enforce one human per seat. It needs an enrollment equivalence policy, or it must honestly promise the narrower credential-level guarantee.

<a id="page-415"></a>

## Unlinkability / disclosure and cover are separate

<sub>[PDF page 415](wwaa-master-specification-v5.6.1.pdf#page=432) · section key `attest_privacy_finance`</sub>

Unlinkability describes a qualified presentation relation and adversary model. It is not anonymity against every observer of the surrounding transaction.

| Observable surface | Privacy consequence and control |
| --- | --- |
| Scope pseudonym | Reuse within the same scope is deliberately linkable for duplicate detection. Distinct scopes require the selected cryptographic method and correct namespace handling; they do not erase outside metadata. |
| Issuer and cohort | An issuer name, tiny signing party, uncommon claim, exact time or rare role may identify the holder. Eight attendees do not yield a guaranteed anonymity set of eight when auxiliary facts identify seven. |
| Status and finance references | A disclosed status index, credential ID, stable holder commitment, bond ID or reservation can correlate presentations. Hiding these requires a supported proof relation; simply omitting them can make verification impossible. |
| Transport and presentation | Network address, timing, logs, repeated action payloads and recipient keys can correlate otherwise unlinkable proofs. Retention, batching and permitted relay choices are separate, measured controls. |

**PRV-013:** the client MUST preview mandatory and optional disclosures, scope linkability, issuer/cohort visibility and material metadata limits. A derived proof MUST NOT be advertised as hiding issuer or status metadata unless its actual supported profile does so. An unapproved privacy downgrade MUST fail before disclosure.

**PRV-014:** a claim such as “at least 5,000 KNC in active signer bonds” MUST specify asset identifier/exponent, valuation basis if any, evidence authority, snapshot freshness, eligible assets and deduplication. It proves only the exact supported financial predicate, not truthful observation, unlimited insurance or unencumbered cover for this contract.

**PRV-015:** binding liability requires the subsequent VOUCH-owner coverage_reservation and source-reserve acknowledgments for the particular relying contract, beneficiary and accepted cap. Aggregate eligibility evidence MUST NOT be counted as multiple funded reservations. **PRV-016:** preserve an acyclic order: prior evidence, presentation, reliance_request, owner reservation, acceptance. A proof cannot require a future acknowledgment whose request hashes that same proof.

A hidden-cover profile needs a separately specified staged relation joining the same beneficiary, request and reserved assets without a digest cycle or double pledge. Until qualified, disclose the permitted signed owner acknowledgment or reject the unsupported privacy requirement. Existing warranties and liability clocks remain governed by their accepted terms, independent of what a presentation hides.

<a id="page-416"></a>

## Status / current evidence without compulsory tracking

<sub>[PDF page 416](wwaa-master-specification-v5.6.1.pdf#page=433) · section key `attest_status_freshness`</sub>

**Proposed v5.6.1 application** · [438a / Carry authority across a change of domain](34-fork-conservation-and-inter-branch-continuity.md#page-438a)

Local possession protects access to existing bytes. Current status still needs an authenticated freshness and availability model.

Bitstring Status List v1.0 is a W3C Recommendation dated 15 May 2025. Grouped status, caching, distribution through CDNs and holder-provided lists can reduce per-credential issuer lookups. They do not inherently decentralize the status authority or eliminate correlation. This profile pins v1.0 rather than silently adopting a later draft. \[[44](references.md#ref-44)\]

| State | Verification and policy behavior |
| --- | --- |
| Current and supported | Verify authorized list issuer, list signature, purpose/encoding, credential binding, accepted validity/freshness and authenticated version/checkpoint. Status evidence states what was observed and when. |
| Stale, missing or rollback | Keep an explicit UNKNOWN/STALE result. Retain a monotonic accepted checkpoint where the profile supplies one; reject an older signed snapshot as current. A new device needs a trusted freshness bootstrap, not an empty high-water mark. |
| Revoked, suspended or expired | Apply the exact status and relying policy to new use. Preserve the historical assertion, prior accepted reliance and reserved warranty duties; credential expiry does not erase previously accepted liability. |

**PRV-017:** a relying policy MUST pin status method, authority, freshness/validity limits, clock assumptions, rollback handling and unavailable-state behavior. Mirrors and cached or holder-stapled lists MUST pass the same validation. A signature alone cannot establish that no newer revocation exists.

**PRV-018:** deployments SHOULD avoid per-presentation issuer contact through authorized cached, mirrored or stapled status. They MUST disclose residual requests and correlation; “never phones home” is not a consequence of the bitmap format. A hidden status-index check MUST bind the credential's actual index to the exact authorized current list in a qualified relation.

**PRV-019:** clients MUST distinguish credential validity, current presentation acceptance, past observation validity and warranty coverage. A status change MUST NOT silently rewrite a historical event or release surviving obligations. **PRV-020:** an unavailable bitmap MUST NOT automatically terminate established Continuity care. Use the existing protected-care continuity, review and alternate-evidence procedure; eligibility, funding and provider fraud remain separate decisions.

> **NO ORACLE FROM A BOOLEAN**
>
> A status publisher can be unavailable, mistaken or malicious. Authenticate its authority, preserve evidence and provide the accepted correction/appeal path. A “not revoked” bit does not prove the original attendance, skill or need was real; an unreachable list does not prove fraud.

<a id="page-417"></a>

## Custody / recovery preserves the quota boundary

<sub>[PDF page 417](wwaa-master-specification-v5.6.1.pdf#page=434) · section key `attest_holder_recovery`</sub>

Portable credentials require usable authorized bytes and secret recovery. Portability cannot safely mean that a model-readable journal contains every private key.

| Lifecycle event | Required behavior |
| --- | --- |
| Local custody and export | Retain canonical credentials, permitted evidence, method parameters, status checkpoints and recovery references. Keep holder secrets, blinding material and proof witnesses in an authorized vault with explicit access controls; journal only safe references or ciphertext. |
| Account signing-key rotation | Rotate execution identity under its accepted authority while retaining the method-specific holder/enrollment continuity. The same admitted quota remains consumed; an account key change is not a new attendance event. |
| Credential replacement | Check issuer and holder continuity rules, consumed quota and revocation of replaced authority where applicable. A new credential number, new issuer entropy or changed issuer set can change pseudonyms unless explicitly reconciled. |
| Lost or compromised secret | Use the accepted scoped recovery procedure and preserve already consumed rights. Recovery may require private linkage, re-enrollment evidence, waiting periods or refusal of a new entitlement; document the actual privacy and availability tradeoff. |

**PRV-021:** credentials and witness custody MUST follow CLI process, permission and export boundaries. An LLM MUST NOT acquire unrestricted holder-secret or signing-key access because a credential lives in SPINE. An independent importer MUST demonstrate authorized decode, verification and supported recovery, not merely copy ciphertext.

**PRV-022:** key rotation and reissuance MUST preserve scoped admission history or explicitly enter the accepted recovery/migration state. If continuity cannot be established, the implementation MUST NOT issue an automatic fresh quota and label it equivalent to the old credential.

**PRV-023:** recovery policy MUST state who may link old and new enrollment material, the scope of that disclosure, retention, compromise handling and how competing claims are resolved. Revocation cannot retroactively make exported presentations undisclosed. No scheme here promises both perfect unlinkability and recovery without any retained continuity information.

**PRV-024:** release qualification MUST include method/version interoperability, issuer/re-enrollment duplication, scope aliasing, concurrent admission, status rollback/outage, secret compromise and independent client recovery. Optional hidden predicates require reviewed relation and implementation tests before claimed support; baseline operation MUST remain available without adding mandatory custom circuits.

> **THE WARRANTED CLAIM SURVIVES ITS LIMITS**
>
> A signer can attest that an authorized observation happened on a stated date. Later theft of a holder key is a separate incident. Whether an accepted warranty covers negligent enrollment, later reliance or recovery is determined by that warranty's predicate, time window and reserved cap, never by a generic “human verified” badge.

<a id="page-418"></a>

## STREETS / show the requested fact and its limits

<sub>[PDF page 418](wwaa-master-specification-v5.6.1.pdf#page=435) · section key `attest_streets_ui`</sub>

An optional attestation panel supplements the first-contact evidence card only when the particular task requests a predicate.

| Visible field | Illustrative display / interpretation |
| --- | --- |
| Why this is requested | “This guild seat requires presence evidence under policy G7.” Bind the actual service/admission rule; no protocol-wide humanity requirement is inferred. |
| What was proved | “Eligible enrollment observation under G7; issuer-attested basis.” Show the predicate version, observation scope/time precision and accepted issuer-policy relation. Do not relabel it globally verified personhood. |
| Privacy and reuse scope | “A stable nullifier will be checked in this guild-seat namespace.” Explain deliberate within-scope linkage and permitted disclosure before generating the proof. A different verifier cannot silently substitute a shared tracking scope. |
| Warranty offer and actual cover | Show the configured term, present new-offer limit and separate reservation for this reliance. In the half-term example, 2,500 is the offer cap and 2,000 is the maximum available reserve. |
| Status and recovery | Show status as-of/expiry, mirror/coverage limits, key or secret recovery effects, and whether renewal or another accepted issuer is needed. Missing status remains missing. |
| Alternative / consent | Offer supported alternative evidence or a bounded trial where policy allows. Show all fees, recipients, collateral and obligations in the broker's actual action approval. Declining a predicate does not change base key standing. |

The private meetup record need not expose an attendee list, exact venue, employer or stable credential identifier to every verifier. Disclosing a rare predicate or a distinctive warranty can still narrow the anonymity set. Any claim to hide those fields must identify the exact supported relation, accepted issuer policy and residual correlation.

> **CARE HAS SEPARATE AUTHORITIES**
>
> A care organization may evaluate a provider's relevant qualification under its service policy. The recipient's support eligibility, assisted consent and funded continuity are different decisions. A lost holder secret, unavailable status mirror or missing humanity badge cannot silently replace the existing care review and recovery paths.

Presentation, nullifier admission, funded cover and action authorization remain distinct. A successful proof may support a decision; it does not itself purchase a service, post a payment or authorize disclosure.

<a id="page-419"></a>

## Attestation release / qualify claims in increasing order

<sub>[PDF page 419](wwaa-master-specification-v5.6.1.pdf#page=436) · section key `attest_release`</sub>

The reference implementation can deliver useful community attestations before stronger privacy or uniqueness claims are ready.

| Gate | Required evidence |
| --- | --- |
| A0 / vocabulary and scope | Freeze predicate versions, issuer/holder roles, observational methods, source permissions, terms/status and failure semantics. Distinguish presence, skill, membership, uniqueness policy and future guarantees. |
| A1 / signed portable record | Two independent implementations agree on canonical bytes, holder binding, key history, status/corrections, allowed presentation and recovery. Preserve original signed evidence and limited disclosure. |
| A2 / finite bonded reliance | Actual VOUCH owners reserve cover once. Exercise several/joint limits, shared pools, warranty clocks, claims, theft after the term, partial refunds and unknown effects. Show the prospective decay and surviving obligations separately. |
| A3 / application nullifier | Pin namespace, secret/credential relation, audience/action and admission transaction. Test retries, front-running, multiple issuers, reissuance, rotation, recovery and simultaneous/offline attempts. Report precisely what uniqueness is achieved. |
| A4 / private presentation | Qualify the exact cryptosuite/relation, test vectors and independent implementations. Test issuer/status/bond/metadata linkage, hidden-field authority, malicious scopes and stale status. Do not generalize a BBS feature into an arbitrary ZK predicate. |
| A5 / community operations | Measure verification work, false admission/exclusion, reporting and appeal costs, issuer concentration, renewal friction and actual privacy. Test care alternatives and migration between clients/issuers under surviving terms. |

Keep configurable warranties and fees visible as policy. A proof can verify that records satisfy its relation; it cannot establish every physical fact, independent controller or incentive equilibrium. A mandatory circuit, native token, global person registry or new consensus privilege is unnecessary for the signed-record starting point.

ATT/PRV/BND and the cross-profile AT fixtures specify acceptance evidence. Editorial checks and arithmetic in this PDF are not passed implementation tests. The existing P1, rights, financial recovery, PER, CARE and STREETS release gates still apply.

> Crypto scope: legacy remains legacy; Chapters 36/38 govern selected assurance and migration.

[← Chapter 32 — Continuous mesh and STREETS](32-continuous-mesh-and-streets.md) · [Contents](README.md) · [Chapter 34 — Fork conservation and inter-branch continuity →](34-fork-conservation-and-inter-branch-continuity.md)
