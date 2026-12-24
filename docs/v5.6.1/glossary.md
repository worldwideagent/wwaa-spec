# Reading reference and glossaries

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix BF — Integrated decay fixtures](appendix-bf-integrated-decay-fixtures.md) · [Contents](README.md) · [Reference register →](references.md)

<a id="page-654"></a>

## Glossary and design vocabulary

<sub>[PDF page 654](wwaa-master-specification-v5.6.1.pdf#page=676) · section key `glossary`</sub>

**Proposed v5.6.1 application** · [668a / Terms used across the new leaves](glossary.md#page-668a)

Terms used consistently throughout this engineering draft.

| Term | Meaning |
| --- | --- |
| WWAA | World Wide Agent Architecture: the overall composition of memory, exchange, trust and clearing. |
| WWAAA / RFK / funded suspense | Local WWAA application / Request for Knowledge / a funded liability awaiting a valid beneficiary allocation. |
| SPINE | The five-class governed memory model: State, Procedures, Invariants, Notes and Episodes. |
| WWAP | The proposed consultation and provenance boundary protocol. |
| WWAP-ROUTE / EFIB / PCT / AAS | Expertise discovery and forwarding / candidate routes / pending consultations and waiters / permitted signed-answer cache. |
| VOUCH / VOUCH-MULTI | The clearing contract and its multi-ledger proof, usage and checkpoint extensions. |
| EigenVouch | Observer-relative evidence ranking for services and their outputs. |
| WWAP-PRICE / WWAP-WEIGH | Governed quotation policy and policy-driven assessment of heterogeneous evidence. |
| Episode / promotion | A recorded observation or claim / a privileged decision creating an approved revision. |
| Checkpoint / OmniRoot | A signed logical history statement / a digest committing to permitted compartments. |
| Branch certificate | An authority-approved scope, ancestry and budget for an independent branch. |
| Commit token / watermark | An authoritative operation position / a contiguous applied prefix in a projection. |
| PoPC | Proof of paid consumption under a declared funding/finality policy, distinct from usefulness. |
| SPINE-BOM | An answer's declared, versioned bill of materials and its completeness limits. |
| Nullifier | A scoped anti-reuse identifier checked against authoritative spent state. |
| Outbox / inbox | Durable pending publication / deduplicated receipt of external events. |
| Saga / compensation | Coordinated local steps with explicit recovery / a new action that offsets an earlier effect. |
| Finality | A profile-specific acceptance condition; publisher checkpoint finality and rail settlement finality are different. |

Normative words express proposed reference-profile requirements, not certification against an established WWAA standard. Sources \[[1](references.md#ref-1), [30](references.md#ref-30), [36](references.md#ref-36), [47](references.md#ref-47), [50](references.md#ref-50), [67](references.md#ref-67)\] provide the concept; technical refinements are the engineering synthesis.

<a id="page-655"></a>

## Glossary / Commons and external interfaces

<sub>[PDF page 655](wwaa-master-specification-v5.6.1.pdf#page=677) · section key `glossary_commons`</sub>

Additional vocabulary for the trust, funding, model and interoperability layers.

| Term | Meaning |
| --- | --- |
| VOUCH-COMMONS | Optional proposed stewardship, reserve, grant and monetary profile; not required for core consultation or clearing. |
| KNC | Working name for the proposed Knowledge Commons Unit. An issuer/network/contract identifies an asset; its ticker alone does not. |
| Reserve R | Net reference-currency assets available to the specified unit claim after senior liabilities, restrictions and valuation adjustments. |
| Outstanding claim count N | Disjoint unlocked external, locked external and irrevocably awarded unminted claims entitled to the same backing. |
| Coverage reference / NAV | R/N under the declared instrument and accounting policy; distinct from market price and an executable redemption quote. |
| Liquid capacity | Eligible realizable assets over a stated horizon, less relevant senior cash outflows, without double counting. |
| Committed redemption | An accepted conversion of unit entitlement to a fixed cash payable; payment finality and recovery remain separate. |
| Epoch budget / vesting | Finite approved reward allocation / the conditions and schedule making an existing award transferable or redeemable. |
| Clock / usage issuance | The proposed 30% time component and 70% qualified-usage component within one authorized cap. |
| Demurrage | A proposed idle-balance levy. Redistribution changes ownership; only explicit destruction reduces supply. |
| NANDA / AgentFacts / Data Facts | External research/discovery ecosystem / agent metadata / dataset-access metadata. Version and implementation scope must be pinned. |
| x402 | External payment-signaling framework; the chosen version, scheme, network and flow define actual settlement behavior. |

The manifesto summarizes WWAA design principles. The NANDA and World Wide Agentic Web missions are separately attributed. No collaboration, funding, exchange listing or institutional endorsement is established here.

<a id="page-656"></a>

## Glossary / compute and origin evidence

<sub>[PDF page 656](wwaa-master-specification-v5.6.1.pdf#page=678) · section key `glossary_compute_origin`</sub>

Terms that distinguish an execution service from an evidence or payment decision.

| Term | Meaning |
| --- | --- |
| WWAA/P ecosystem | The combined WWAA architecture and WWAP service/protocol families used throughout this document. |
| WWAP-COMPUTE | Proposed compute-service profile carried through WWAP, routing, pricing, evidence and VOUCH clearing. |
| Compute job / attempt | Accepted logical work / a specific execution attempt with its own lease and observation state. Retry is not automatically a new payable job. |
| Model manifest | Exact weights, adapters, tokenizer, runtime, precision, decoding and relevant execution configuration, with declared identity and verifier scope. |
| Release manifest | Authorized description of what data may cross a processor boundary, for which recipient, purpose, retention and proof profile. |
| Mutual-credit asset | Issuer/pool-specific claims and debts under finite member limits; distinct from money, KNC and a capacity reservation. |
| SPINE-ORIGIN | Proposed profile for extracted source features, commitments, permitted comparison and origin-related review. |
| Origin sidecar | Immutable, source/profile-bound extraction evidence attached to a revision; not another memory class or an authorship verdict. |
| Exact evidence / retrieval feature | Full committed source/typed value / a possibly lossy code or bucket used to find candidates. |
| Pedigree | Corroborating history of drafts, experiments, receipts and anchored revisions, with the issuer and limits of each item retained. |
| Sentinel / origin case | An authorized evidence-search/reporting role / a scoped allegation and review record with no direct promotion or posting authority. |
| Compute vs knowledge tariff | Separately accepted allocation templates: the examples use 95/3/2 for compute and 70/28/2 for consultation. No default entitlement follows from a citation or model hash. |

Appendices K and L provide proposed records and sketches. Research mechanisms, reference normalization rules and deployment adapters require their own conformance evidence before interoperability or performance claims.

<a id="page-657"></a>

## Glossary / rights, scarcity and evaluation

<sub>[PDF page 657](wwaa-master-specification-v5.6.1.pdf#page=679) · section key `glossary_publisher`</sub>

Shared vocabulary prevents one service state or commercial label from silently acquiring another meaning.

| Term | Meaning in this master |
| --- | --- |
| usage_intent | Typed requested actions, purpose, audience and limits; part of the request binding. |
| license_digest | Digest of resolved exact terms, including applicable restrictions and duties; not merely a template name. |
| Grant | Issued authority binding a subject, resource and accepted terms. Distinct from catalog, quote and financial receipt. |
| Material dependency closure | Captured root and all required source/derived inputs considered for the actual permitted output. Missing required rights block that disclosure. |
| Information edition | Finite contractual issuance under a scoped authority/cap. It does not make delivered digital bytes uncopyable. |
| scarcity_binding | Accepted policy, pool, phase, target, license, quantity and reservation/slot bindings. |
| scarcity_allocation | Issued allocation and edition proof references. Proof membership alone does not establish a global supply cap. |
| capacity_binding | Service-owned stock/time/resource reservation; separate from information editions and monetary holds. |
| Evaluation descriptor | Pinned epistemic kind, target, resolution/evaluation policy and population binding. |
| Forecast coverage | Which registered eligible predictions resolved, remained pending, were unavailable or withheld under the declared evaluation rules. |
| Contestable coordination | Participants can choose compatible providers and export permitted evidence while retaining actual obligations. |

<a id="page-658"></a>

## Glossary / labor, stewardship and systemic exposure

<sub>[PDF page 658](wwaa-master-specification-v5.6.1.pdf#page=680) · section key `glossary_material`</sub>

Common economic rules coexist with different physical and legal predicates.

| Term | Meaning in this master |
| --- | --- |
| Utilization event | An eligible, scoped service-use observation under an accepted policy; not raw transaction count or proof of unlimited economic usefulness. |
| Installation epoch | The effective state interval linking accepted work to a defined component/service configuration; historical earnings survive supersession. |
| Embodied demonstration | Captured information about task execution, with independent recording, privacy and model/use rights. |
| State-bound royalty | A finite accepted allocation from eligible use while its contribution/state conditions hold; separate from an earned task fee. |
| Layer-0 root | A scoped natural-system accounting reference; not automatic ownership of all Earth or a limitless claim on descendant revenue. |
| Custodial interest | An actually acquired right and duty over a defined resource, interval and jurisdiction, evidenced under a named instrument. |
| Material recovery claim | A measured, uniquely assigned eligible output quantity under grade/process/coverage rules; not proof of identity for every atom. |
| Demurrage | A prospective charge on a declared eligible asset/claim base. Currency, publication maintenance and custody charges remain distinct profiles. |
| Systemic exposure | Estimated covered loss and correlated service dependence under a versioned scope; not equivalent to wealth, reputation or causal guilt. |
| Voluntary migration | An accepted transfer or service transition with actual rights, funding, prior obligations and explicit exit/recovery. |

<a id="page-659"></a>

## Glossary / human continuity and care

<sub>[PDF page 659](wwaa-master-specification-v5.6.1.pdf#page=681) · section key `glossary_care`</sub>

Keep care purpose, evidence and money separate when implementing the new profiles.

| Term | Meaning in this master |
| --- | --- |
| Human Continuity Endowment / HCE | A proposed restricted program within an adopting Commons institution, with defined human beneficiaries and actual funded obligations. Its assets are separate from KNC reserve R. |
| Continuity status | A scoped support decision; stable needs can have an indefinite baseline. It is not a global diagnosis, an assertion of incapacity or an infinite funded cash claim. |
| Bootstrap / continuity tracks | Voluntary stabilization support and ongoing dignity support. They may overlap and change with the person's situation and choices. |
| Care bounty | A finite accepted service opportunity with eligible fulfillment, evidence and funding. Posting a need does not itself authorize money or disclose private data. |
| Care dispatcher | An accountable coordinator with declared tasks, conflicts and compensation. It is not an infallible oracle or permanent owner of a recipient relationship. |
| Proof of Physical Execution / care evidence | A profile of observations and admission rules for a declared task. Signatures, devices, recipients and auditors can be wrong or compromised. |
| Activation bonus | An optional funded outcome award under a bounded evaluation policy; no recipient wage lien or automatic indefinite upstream royalty. |
| Bridge budget | Actual reserved capacity for provisional or continuing care during review or handover. A promise to find funds later is not that reserve. |
| Supported decision making | Assistance to express and implement the person's preferences. Any substitute authority has a separately established legal scope; no diagnosis automatically grants it. |

CARE governs service operations, ELG governs scoped support decisions within the care profile, and HCE governs financial activation in VOUCH. Shared privacy, rights, evidence and recovery requirements remain in force.

<a id="page-660"></a>

## Glossary / enclaves, border duties and portable work

<sub>[PDF page 660](wwaa-master-specification-v5.6.1.pdf#page=682) · section key `glossary_enclave`</sub>

These terms name scoped proposed capabilities and do not add universal institutional powers.

| Term | Meaning in this master |
| --- | --- |
| Enclave | An administrative domain with declared internal policy, access control and authority. Isolation does not waive external grants, accepted liabilities or shared core invariants. |
| KNC-Internal | The local accounting and distribution rail. Its issuer-specific units may be nonredeemable credits; they are not automatically the external KNC instrument. |
| KNC-External / public settlement | An explicitly selected external asset/rail and accepted economic profile. Public WWAA commerce also supports ordinary assets and does not require KNC. |
| Internal allocation policy | A versioned rule for an eligible funded pool: salaries, multipliers, caps, subsidies, holdbacks or other authorized terms. Distinct from observation and external reputation. |
| WWAP Border Gateway | A coordinator that binds service, rights, evidence, funds and covered exposure to an accepted external interaction. It is not a new global transaction manager. |
| Border bond / responsibility scope | Finite pledged collateral and declared coverage tied to actual duties and accountable parties. Supported shared failure changes exposure; it does not itself authorize seizure. |
| Execution attestation | A signed assertion about defined historical work, evidence and appraisal. The issuer, population, units, time, status and disclosure scope stay visible or verifiably bound. |
| Selective disclosure | Presentation of permitted claims with a qualified cryptographic mechanism. Hidden fields can still leak through identifiers, disclosed values, timing or repeated queries. |
| Zero-knowledge execution proof | An optional proof of a specified relation over authenticated records and private witness data. It does not independently establish world truth, complete history, legal rights or causal authorship. |
| Portable history | Authorized, recoverable evidence a holder may present across domains. A receiving observer builds its own assessment; there is no compulsory portable reputation score. |

ENCL = enclave requirements; BDR = boundary requirements; EXP = execution-portability requirements. The signed MVP and experimental aggregate-proof profile remain separate capabilities.

<a id="page-661"></a>

## Glossary / portable execution receipts

<sub>[PDF page 661](wwaa-master-specification-v5.6.1.pdf#page=683) · section key `glossary_per`</sub>

The receipt lifecycle, proof presentation and receiving decision are different objects.

| Term | Meaning in this master |
| --- | --- |
| PER / WWAP-PER/1.0 | Proposed optional lifecycle for scoped, periodically issued portable execution evidence and holder recovery. It uses existing evidence, rights and border authorities. |
| ZK-PER | A qualified zero-knowledge presentation of an authorized portable execution claim. It is a presentation form, not a currency, a global reputation credential or a new identity privilege. |
| Epoch manifest / checkpoint | An authenticated binding of a declared period, policy and committed records. It proves only its actual signature/commitment predicates and declared source coverage. |
| Contributor witness package | Permitted records, openings, signatures and supporting material delivered under contributor-specific protection. It is not a claim that every private graph fact is available. |
| Unilateral synthesis | A holder generates a supported presentation from sufficient already issued inputs without a fresh employer exit signature, subject to surviving terms and required status/proof availability. |
| Issuer-hiding mode | A separately qualified relation establishes accepted issuer/authority membership and relevant context while hiding permitted issuer fields. Ordinary selective disclosure alone does not establish this property. |
| Historical durability | Signed evidence and appended corrections retain their as-of meaning. Durability does not force current acceptance after a legitimate scoped correction or compromise. |
| Underwriting reliance | An accountable receiver assesses evidence and accepts an explicit exposure, guarantee and reserve arrangement. Proof validity is one input, not funding. |

See Chapter 14 and Appendices AC–AG. Existing cryptographic profiles, status and money types retain their earlier meanings.

<a id="page-662"></a>

## Glossary / continuous-mesh hardening

<sub>[PDF page 662](wwaa-master-specification-v5.6.1.pdf#page=684) · section key `glossary_streets`</sub>

These labels describe scoped contracts and observations, not new sources of universal authority.

| Term | Meaning in this master |
| --- | --- |
| STREETS | A proposed replaceable WWAAA client for the live WWAA mesh. Narrative content is ordinary evidence; there is no special game ledger or creator permission. |
| Capacity-cut diagnostic | An observer-local max-flow/min-cut view of bounded support under pinned inputs and shared limits. It is neither empirical quality nor spendable credit. |
| DraftIntent / action_intent | An unprivileged proposal / canonical proposed effect bound by an actual authorization. Approval and dispatch refer to the same bytes and purpose. |
| term_cid | A content-addressed binding to exact canonical governing terms and their supported semantic dependencies. A URL alone or a current replacement document is insufficient. |
| Active-state bundle | Authorized portable bytes, signatures, metadata, key-recovery references and ongoing operation/hold/case state needed to verify and resume a declared scope. |
| Custody / retrieval / reconstruction | Separate claims of holding shards, responding to a specified challenge and restoring usable authorized content. Distinct keys need not be independent stores. |
| Partition certificate | A scoped delegation to bounded disjoint resources under a declared exclusive authority/fencing model. Copyable signatures alone do not prevent double use. |
| CompletionPredicate | The accepted evidence and decision rule for a service, including proof, optimistic or adjudicable modes, timeout meaning and unknown/failure behavior. |
| Sealed dispute pipeline | Scoped allegation, restricted evidence, committed then revealed ballots and an accepted appeal process. It mitigates some visibility attacks without proving secrecy or cartel absence. |
| Canary exit | A consented, finite test of migration and recovery through specific clients/profiles. Its report is evidence for local reliance, not universal enforcement authority. |

See Chapter 32 and Appendices AH–AL. did:wwaa remains a proposed method name; existing supported identity and rail profiles remain available.

<a id="page-663"></a>

## Glossary / scoped attestations and finite warranties

<sub>[PDF page 663](wwaa-master-specification-v5.6.1.pdf#page=685) · section key `glossary_attest`</sub>

An attested fact, a presentation, an application admission and a bonded guarantee are different objects.

| Term | Meaning in this master |
| --- | --- |
| SPINE-ATTEST/1.0 | Proposed optional scoped attestation format/lifecycle under the existing SPINE owner, composed with WWAP rights, EigenVouch appraisal and VOUCH economics. |
| Core neutrality | No intrinsic privilege from personhood, biology, employer or application credential. Keys, tenant scope, grants and actual authority still require authentication. |
| Predicate policy | Versioned meaning of a claim, including observation/evidence method, issuer role, time/scope, acceptance, correction and permitted disclosure. |
| VouchBond | User-facing label for a scoped, actually funded warranty/coverage arrangement under VOUCH. It is not a new asset, generic honesty score or universal pooled guarantee. |
| Prospective decay | A declining offer for new reliance under accepted terms. It does not reduce already accepted obligations or timely claim reservations. |
| Notice tail / release gate | An agreed claim-reporting interval and the conditions for returning confirmed unused resources. Pending cases, unknown effects and surviving duties remain separate. |
| Credential-bound nullifier | A supported scope-specific derived value whose proof binds the accepted credential/secret relationship. It can enforce a defined reuse rule; it is not alone a natural-person registry. |
| Nullifier namespace | Authenticated application/purpose scope and continuity rules. Rotating a key, policy identifier or issuer set must not silently reset an intended enduring quota. |
| Private presentation | A qualified proof/disclosure mode with an explicit statement, witness, status/issuer policy and leakage model. Unlinkability of proof bytes does not cover all metadata. |
| Predicate-use receipt | An authenticated, deduplicated record of the actual agreed verification/use event and finite fee allocation. Receiving a credential alone creates no perpetual royalty. |

Chapter 33 and Appendices AM–AP specify the new records and acceptance fixtures. Existing KNC, CARE, PER, status, payment and dispute meanings remain unchanged.

<a id="page-664"></a>

## Glossary / branches, allocation and continuity

<sub>[PDF page 664](wwaa-master-specification-v5.6.1.pdf#page=686) · section key `glossary_fork`</sub>

A compatible peer, a valid historical proof and a funded destination balance are different states.

| Term | Meaning in this master |
| --- | --- |
| Execution branch | Authenticated versioned execution/asset context accepted by a declared authority or peer policy. Distinct from a local evidence branch or bounded offline certificate. |
| Ancestor entitlement | A scoped claim to eligible principal in one registered asset at an accepted snapshot, with encumbrances and allocation history retained. |
| Ancestor allocation authority | The accepted serialization/finality owner for allocating that entitlement, or the authority that fixed a disjoint plan before separation. Root exchange alone is not this owner. |
| ClaimAndSpend | Client orchestration of authorized allocation, destination activation and spending. Separate owners require recoverable intermediate states and original-operation reconciliation. |
| Protocol transition-validity proof | Evidence for a pinned execution relation and public inputs, under declared proof assumptions. It is not a certificate of constitutional lawfulness, physical fact or future solvency. |
| IBC royalty outbox | A durable source obligation/message record under accepted use and funding terms. Its inclusion proof does not by itself make destination-native money. |
| ForeignBOMStub | A source-domain/revision reference with evidence and accepted policy bindings. Registration alone supplies no license, scarce capacity or current status. |
| Physical mirror / fenced handover | A nonissuing representation of a scoped right, and an authority-controlled transition that prevents competing accepted issuance. Neither is proof of actual title from a coordinate. |
| Continuity allocation plan | An authorized mapping of program assets, liabilities, beneficiaries and service/funding responsibilities with consent, stress and shortfall handling. |
| Contingent migration stream | A contracted share of future income with uncertain timing and amount. It remains separate from cash, prefunded reserve and independently funded guarantees. |

Chapter 34 and Appendices AQ–AT define the new contracts and fixtures. The meanings of prior funds, royalties, SPINE-ATTEST warranties, care support, physical rights and dispute states remain intact.

<a id="page-665"></a>

## Glossary / workflow evidence and cryptographic assurance

<sub>[PDF page 665](wwaa-master-specification-v5.6.1.pdf#page=687) · section key `glossary_v53`</sub>

Use precise meanings when turning the proposal into a manifest, implementation or public research page.

| Term | Meaning in this master |
| --- | --- |
| Assurance closure | All necessary cryptographic and authority dependencies behind a particular claimed outcome, including inherited wrappers, certificates, credentials and rails. |
| Stateless signature | A signing primitive without a one-time-index allocation state; it does not remove account, channel, nonce, resource or recovery state. |
| Conjunctive hybrid | A specified envelope requiring every designated signature component on one bound context and payload; not OR fallback or an assumption of independent implementations. |
| Active policy epoch | Monotonic owner-visible authorization state under a stable account anchor, used to fence superseded keys and actions. |
| NLI faithfulness evidence | An evaluator's scoped alignment/entailment result against chosen evidence; not a general truth, permission or completeness proof. |
| Energy-Based Reasoner | A learned-energy reasoning approach used as optional bounded evidence or proposal generation under its qualified task profile. |
| Admission gate | The deterministic owner decision that checks present authority, required evidence, rights, capacity, funds, disclosure and recovery bindings. |
| Sealed ordering | A specified commit-before-reveal scheme with explicit key-release and availability assumptions; no generic guarantee of secrecy until finality. |
| Formal statement / refinement | A precise proposition about an identified model, plus the evidence connecting that model's semantics and assumptions to actual code and deployment. |
| Research publication status | A label separating design intent, verified source, proposed design, measured capability and qualified implementation. |

Canonical names remain WWAA and WWAP. WWAA-CRYPTO-PQ/0.1 is the earlier candidate profile; Chapter 38 selects the v5.4 /0.2 successor. Neither renames the economic or custody authorities. Sources and their status are recorded in the reference register.

<a id="page-666"></a>

## Glossary / cryptanalytic resilience and key establishment

<sub>[PDF page 666](wwaa-master-specification-v5.6.1.pdf#page=688) · section key `glossary_v54`</sub>

Use each term for the exact property it describes.

| Term | Meaning in this revision |
| --- | --- |
| Asymptotic result | A statement about a specified growing parameter family and cost model; not a measured attack on each deployed parameter set. |
| Fresh assurance target | A selected prospective profile with exact algorithms and qualified dependencies. Earlier accepted contracts retain their own policy until authorized transition. |
| Exclusive one-time allocation | One authority prevents the same signing leaf/index from being consumed for distinct payloads, including after concurrency, crash, clone or rollback. |
| Authenticated KEM material | The exact recipient public key, variant and context accepted under current authority before encapsulation; a location or hash alone grants no authority. |
| Forward secrecy | The stated protection of past session secrets against later specified long-term-key compromise, under the actual ephemeral-key and erasure assumptions. |
| Post-compromise recovery | A stated restoration of future secrecy after compromise using fresh protected entropy and authenticated recovery; deterministic derivation from exposed state is insufficient. |
| Recorded-ciphertext exposure | Risk retained by already captured ciphertext and key material under its original protection; replacing a current wrapper cannot erase the recording. |
| Enrollment evidence | A scoped historical statement about a device/key and observed state. It does not replace continuing key/firmware status or prove every future physical action. |
| Assurance inventory | A per-object map of algorithms, code delivery, keys, hardware, recovery, history, external dependencies and accepted threat claims. |

The new profiles supplement the existing glossary and owner model. Proposed names are explicit engineering identifiers, not claims of external registration or production deployment.

<a id="page-667"></a>

## Glossary / shares, carry and protected claims

<sub>[PDF page 667](wwaa-master-specification-v5.6.1.pdf#page=689) · section key `glossary_v55`</sub>

Keep currency value, contractual entitlement and available resources distinct.

| Term | Meaning in this revision |
| --- | --- |
| Decay share | An integer private position evaluated using the adopted asset index. Transfer of raw shares changes ownership without resetting economic time. |
| Exact numerator | The fixed-denominator value retained by the ledger before an atomic-unit display floor. It supports conservation without treating a view as a rounding levy. |
| Protected face entitlement | The agreed nominal beneficiary amount. Its backing must be sufficient under the admitted horizon; the claim is not a currency exemption. |
| Carry buffer | Separately funded value that absorbs indexed backing loss while preserving the accepted face amount. It is distinct from a service fee or slashing penalty. |
| Seller carry lien | An exclusive reserve for accepted restitution exposure, governed by fault, priority, horizon and release rules. It cannot simultaneously serve another pledged risk. |
| Refund reference | The preserved basis of the buyer’s accepted reimbursement across funding lots, renewals and authorized partial dispositions; changing the lock epoch does not reset it. |
| Guaranteed terminal index | A positive conservative index bound valid through the protected horizon. Sizing against an uncommitted forecast does not guarantee the claim. |
| Non-redeemable public capital | Accepted public-purpose ownership with no depositor withdrawal/refund or private beneficial-control right. Authorized programme payments remain possible. |
| Decay fee credit | A uniquely allocated realized receipt eligible against one explicitly offsettable Commons levy. It is not money, collateral, transferable tax shelter or another claim on the same decay. |

“Zero shelter” refers only to the stated closed-private-capital comparison, not identity, need or market demand. ERC-4626 provides a share/asset conversion and rounding precedent; this profile does not adopt its token dependencies. \[[371](references.md#ref-371)\]

<a id="page-668"></a>

## Glossary / commerce, clearing and outcomes

<sub>[PDF page 668](wwaa-master-specification-v5.6.1.pdf#page=690) · section key `glossary_master`</sub>

**Proposed v5.6.1 application** · [668a / Terms used across the new leaves](glossary.md#page-668a)

Terms that must keep the same meaning when this master is decomposed into independent specifications.

| Term | Defined meaning |
| --- | --- |
| Master suite / wire profile | A consolidated architecture revision / a separately versioned negotiated message and behavior contract. |
| Capability / deployment bundle | A specific supported role/assurance / a convenient collection of independently qualified capabilities. |
| Purchase mandate | Bounded authority to accept a particular commercial obligation; distinct from search, data sharing or a payment credential. |
| Item passport | Attributed history, identifiers, provenance and condition evidence for an item. It does not itself prove title, authenticity or current condition. |
| Custody attestation | Signed report of an observed handoff and its declared inspection limits; not a theorem about latent damage or exclusive liability. |
| Merchant conduct observation | Authenticated source evidence about a transaction. Breach, cure and remedy are separate interpreted/reviewed outcomes. |
| Matured eligible obligation | An identified, owned, consented debt that satisfies the clearing pool's asset, maturity, dispute and assignment rules. |
| Circulation / set-off | A capacity-bounded conserved flow on obligation edges / the authorized discharge represented by that flow. |
| Residual funding / transfer volume | New funds required from net debtors / sum of transfers at the specified measurement boundary; these are different metrics. |
| Prepared clearing state | A durable promise under a pinned proposal that cannot be released merely because a local offer TTL expired. |
| Outcome consensus | Observer- and domain-scoped evaluation evidence, not global truth or database consensus. |
| House equity | A proposed incentive model separating recoverable pledged funds, conditional grants and uncertain future business value. |
| Plurality diversity index | The optional arithmetic-mean-times-entropy score in the outcome profile; it does not replace local policy or prove guild independence. |

The technical chapters define the precise fields, states and tests. Examples of real companies are compatibility or market-context examples, not allegations established by this document.

---

<a id="page-668a"></a>

## Terms used across the new leaves

<sub>Proposed v5.6.1 · Glossary · [Folio 668a](wwaa-master-specification-v5.6.1.pdf#page=691) · section key `v561_668a`</sub>

### Supported composition

A combination of operations, capabilities, versions and dependencies that can run together under the declared profile. An enabled fallback, background worker or recovery tool can change which effects are possible.

### Relying transition and enforcing authority

The relying transition consumes a fact in deciding an action. The enforcing authority can make the fact true and keep it true for the agreed scope. A reporter or intermediary may be a different party.

### Point of use and fence

The point where a previously checked fact must still hold to admit an effect. A fence is a rule enforced at the consequential writer that excludes stale or incompatible work. An earlier read of the writer epoch alone cannot exclude a later race.

### Closure set and residual exposure

A closure set binds the relevant independent outcomes and the final covered delegation set. Residual exposure includes surviving money, service, capacity, liability, recovery or remedy obligations. A final charge may remain even when no service is due.

### Choice, slice and generation

A private coordination identity for an exclusive need, the smallest independently replaceable part allowed by its terms, and the ordered revision of the right to name a successor. A free successor still consumes that right.

### First decisive receipt

The arrival that makes a previously incomplete evidence set sufficient for the exact dependent decision, subject to revalidation at use. A receipt can be definitive for one owner while the combined decision remains pending.

### Recovery frontier

The authenticated boundary through which all required updates are known and reconciled. A high sequence number received across a gap is insufficient. An importer establishes current writer authority separately.

Related folios · [37a](00-shared-contracts.md#page-37a) · [51a](00-shared-contracts.md#page-51a) · [102a](02-memory-and-provenance.md#page-102a) · [553a](appendix-p-implementation-audit.md#page-553a) · [654](glossary.md#page-654) · [668](glossary.md#page-668) · [735a](40-commerce-closure-and-replacement.md#page-735a) · [736a](40-commerce-closure-and-replacement.md#page-736a) · [738a](40-commerce-closure-and-replacement.md#page-738a) · [745a](40-commerce-closure-and-replacement.md#page-745a)

[← Appendix BF — Integrated decay fixtures](appendix-bf-integrated-decay-fixtures.md) · [Contents](README.md) · [Reference register →](references.md)
