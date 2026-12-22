# Opening and orientation

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[Contents](README.md) · [Master v5.6 shared contracts →](00-shared-contracts.md)


---

<a id="page-0a"></a>

## World Wide Agent Architecture

<sub>Proposed v5.6.1 · Edition guide · [Folio 0a](wwaa-master-specification-v5.6.1.pdf#page=1) · section key `v561_0a`</sub>

### WWAA Master Specification

Engineering Draft 0.1  /  21 December 2026

### When independent decisions have to agree

A booking can close while its payment is still collectible. A document can be withdrawn while a worker is promoting an older revision. In each case a locally correct decision can leave another actor relying on a fact that no longer holds.

This proposed edition follows those dependencies through admission, effect, recovery and review. Start at folio 37a for CORE-COMPOSITION, 102a for the memory race, 553a for the audit and 735a for capture versus void.

> Proposed v5.6.1 reading copy. The public v5.6 manuscript remains authoritative for that edition. The added requirements need explicit adoption. Publisher incorporation and independent review remain open.

### Sources and terms

The public v5.6 PDF of 20 December 2026 and its matching Markdown supply the numbered leaves. Lettered leaves, cross-links, figures and the new audit trail are changes proposed on 21 December. Numeric references still address the original folios. Use the PDF bookmarks or the chapter index for the new leaves.

Original work © 2026 ryade76, publishing as The Higher Intelligence Agency. Text and figures under CC BY 4.0. Code boxes and their captions and contributed data examples also carry CC0 1.0. See the edition notes for attribution, source links and reproduction.

Related folios · [1](00-opening-and-orientation.md#page-1) · [3](00-opening-and-orientation.md#page-3) · [37](00-shared-contracts.md#page-37) · [748](40-commerce-closure-and-replacement.md#page-748)


---

<a id="page-0b"></a>

## Where decisions meet

<sub>Proposed v5.6.1 · Edition guide · [Folio 0b](wwaa-master-specification-v5.6.1.pdf#page=2) · section key `v561_0b`</sub>

### Reading the proposed text

The printed number and section key on each original leaf remain stable. A letter after a number marks an insertion at that point. A link below an original footer opens the relevant proposed text. Page numbers in a viewer without labels count physical sheets instead. The Markdown PDF links use physical positions.

### Shared duties and worked paths

37a  /  CORE-101, the universal rule. 38a assigns each decision to its authority. 39a applies the duty to each enabled bundle. 42a records DEC-227 through DEC-230. 51a gives the common transition discipline. 93a traces an ordinary path through it.

102a and 105a  /  SPINE. Can a withdrawal invalidate a pending promotion? What happens to published derivatives, quarantined records and work already performed?

### Review and release

Each transition sheet identifies the chapters and contract appendices it applies. 475a covers assurance, 553a and 558a define the audit and release decision, and 668a defines the added vocabulary. The interaction register links these duties to implementation evidence.

### Commerce and recovery

735a  /  Locate the final payment writer. 736a serializes the exclusive choice. 738a tracks contradictory evidence. 742a follows an actual commit. 743a accounts for the fee. 745a and 745b specify CLS-T17. 747a defines the release boundary.

> The worked cases and diagrams explain the proposed rules. A reader can implement a different mechanism if the selected contract allows it and the same required invariants hold under the declared failures.

Related folios · [37a](00-shared-contracts.md#page-37a) · [38a](00-shared-contracts.md#page-38a) · [39a](00-shared-contracts.md#page-39a) · [42a](00-shared-contracts.md#page-42a) · [51a](00-shared-contracts.md#page-51a) · [93a](00-shared-contracts.md#page-93a) · [102a](02-memory-and-provenance.md#page-102a) · [105a](02-memory-and-provenance.md#page-105a) · [553a](appendix-p-implementation-audit.md#page-553a) · [558a](appendix-p-implementation-audit.md#page-558a) · [735a](40-commerce-closure-and-replacement.md#page-735a) · [745a](40-commerce-closure-and-replacement.md#page-745a)

<a id="page-1"></a>

## World Wide Agent Architecture

<sub>[PDF page 1](wwaa-master-specification-v5.6.1.pdf#page=3) · section key `cover`</sub>

**Proposed v5.6.1 application** · [0a / World Wide Agent Architecture](00-opening-and-orientation.md#page-0a)

MASTER SPECIFICATION V5.6 / ENGINEERING DRAFT 0.1<br>
WWAA<br>
World Wide<br>
Agent Architecture<br>
Sovereign Knowledge, Compute &amp; Commerce<br>
Concept, Core Idea &amp; Technical Execution<br>
Booking recovery and safe replacement<br>
Chapter 40 and audit / Open page [723](40-commerce-closure-and-replacement.md#page-723)<br>
SPINE<br>
Governed memory<br>
WWAP<br>
Attested exchange<br>
EigenVouch<br>
Observer-relative trust<br>
VOUCH<br>
Rail-agnostic clearing<br>
ORIGIN / RIGHTS / SCARCITY / COMPUTE / COMMERCE / LOGISTICS<br>
LABOR / CARE / HUMAN CONTINUITY / STEWARDSHIP / SYSTEMIC RISK / COMMONS<br>
ENCLAVES / BORDER / PORTABLE EXECUTION / ZK-PER / STREETS / CONTINUOUS MESH<br>
ryade76  |  The Higher Intelligence Agency<br>
20 December 2026  |  Public edition   |   github.com/worldwideagent/wwaa-spec<br>
Proposed architecture and implementation blueprint. No production certification implied.

<a id="page-2"></a>

## Manifesto / return agency to the participants

<sub>[PDF page 2](wwaa-master-specification-v5.6.1.pdf#page=4) · section key `manifesto`</sub>

Make platform functions replaceable services, with participants controlling their terms, evidence and decisions.

> **THE PROPOSITION**
>
> People who build, host, move, discover, create and care should coordinate through shared protocols and retain agency. People who need support should have a funded path to dignity without first becoming profitable.

WWAA aims to defang platform rent extraction by making discovery, negotiation, rights, reservations, payment and review contestable. Hosts, drivers, tradespeople, researchers, creators and stewards should retain agency over useful work and accepted terms. The same evidence and obligation framework extends to robots, fleets and natural systems; neither identity nor a graph entry alone earns a perpetual claim. \[[205](references.md#ref-205)\] \[[239](references.md#ref-239)\] Human continuity adds disclosed beneficiary support and paid care without a perpetual claim on the recipient. \[[270](references.md#ref-270)\]

| Commitment | What it means in the design |
| --- | --- |
| People retain authority | A received answer is attributed evidence. Local owners control promotion, disclosure, purchasing and action. |
| Publishers choose their bargain | Offer open, paid, restricted, time-sensitive or exclusive uses under rights actually held and exact accepted terms. |
| Useful work receives funded value | Pay accepted work and eligible ongoing use from finite allocations. Earned wages, utilization royalties, warranties and stewardship budgets retain distinct obligations. |
| Evidence travels with obligations | Export permitted contracts, receipts and correction history. Retain privacy, pending liabilities and the new observer's independent judgment. |
| Coordination stays contestable | Allow alternative clients, relays, coordinators and employers; preserve authorized portable history, private rights and pending obligations through exit. |
| Shared capital has a public purpose | Optional Commons programs fund maintained infrastructure, stewardship and human continuity under actual rights, budgets and accountable governance. |

This manifesto synthesizes the WWAA architecture and economic proposals \[[82](references.md#ref-82), [83](references.md#ref-83)\] \[[205](references.md#ref-205)\]. NANDA has its own published mission. This document neither claims its authorship of these commitments nor implies partner endorsement.

<a id="page-3"></a>

## The intent / decentralize the platform

<sub>[PDF page 3](wwaa-master-specification-v5.6.1.pdf#page=5) · section key `platform_intent`</sub>

**Proposed v5.6.1 application** · [0a / World Wide Agent Architecture](00-opening-and-orientation.md#page-0a)

People who provide the home, the ride, the goods and the expertise should retain economic agency over the value they create.

WWAA challenges the platform tollbooth: an intermediary that becomes the compulsory route to customers, reputation and settlement can keep charging for access to a market its participants sustain. Airbnb, Uber, Amazon and delivery marketplaces make this problem concrete. A host, driver, maker or expert should be able to reach a buyer through interchangeable services, set terms, retain authorized records and change providers without rebuilding the whole business. \[[205](references.md#ref-205)\]

> **THE ECONOMIC COMMITMENT**
>
> Make coordination a common capability. Let participants buy discovery, computation, payments, protection and review from competing providers. Route value to the people and institutions performing those services under transparent, accepted terms.

The mechanism is a shared protocol boundary: portable identities and evidence; signed offers; supplier-controlled bounded pricing; explicit rights and capacity; recoverable settlement; and review with recorded authority. Local WWAAA agents reduce the labor of finding compatible offers and checking terms. Federated operators and cooperatives can provide the infrastructure while remaining replaceable.

Coase identified search, negotiation, contracting and enforcement costs as central to the organization of production. WWAA applies that insight as an engineering hypothesis: lower the cost of dealing directly, and more coordination can move to an open market of services. It does not follow that firms disappear or that every service costs only electricity. \[[206](references.md#ref-206)\]

| Success means | Evidence required |
| --- | --- |
| More choice | Independent clients and relays complete equivalent authorized transactions; migration preserves usable history and pending obligations. |
| Lower total cost | Matched transactions retain equivalent payment, support, risk coverage, fulfillment and dispute obligations. |
| Stronger bargaining position | Publishers control offered uses, future prices and availability; buyers inspect and accept or reject the complete contract. |

This is the project's economic direction. Fee observations, technical guarantees and adoption forecasts remain separate claims.

<a id="page-4"></a>

## Four commitments / atoms, bits and fleets

<sub>[PDF page 4](wwaa-master-specification-v5.6.1.pdf#page=6) · section key `economic_four_laws`</sub>

Reward demonstrated service, bind new royalties to use, price exclusive claims and fund the risks imposed on others.

> **THE DESIGN COMMITMENT**
>
> Providers—human, robotic, cooperative or corporate—face the same task-evidence and obligation rules. Biology, brand and factory identity grant no merit privilege. Human support is an explicit beneficiary policy, separately reconciled in DEC-59.

| Law | Operational meaning | Boundary to preserve |
| --- | --- | --- |
| No credentialed provider privilege | Evaluate service, evidence and uncertainty; no biometric free tier or manufacturer-gated merit. | Authentication and operating rights remain distinct. Disclosed needs-based beneficiary programs follow CORE-27 and DEC-59. |
| Utilization-bound royalties | A new royalty accrues against an eligible, non-reused service-use event and accepted contribution rule. | Wages, salary/R&amp;D budgets, deferred pay, deposit return and warranty release are distinct. Internal policy cannot erase earned external royalties. |
| Anti-rent and anti-hoarding | Opted-in asset, publication and custody profiles price their stated resource or exclusive claim with bounded, prospective terms. | Protected claims and private memory are not free treasury. Chapter 39 indexes adopted private backing while separately funding fixed claims; qualified public-purpose capital keeps its own restrictions. |
| Asymmetric skin in the game | Admission collateral reflects covered exposure, correlated failure and enforceable recovery; riskier commitments require more capacity. | A large bond does not make evidence true. Remedies follow attributable breach and accepted authority, within available recovery. |

WWAA-ECONOMICS/1.1 is the prospective charter profile, adding the explicit beneficiary-policy distinction to prior 1.0. Financial effects still need issuer, scope, version and accepted authority. Care recipients need not produce income; providers earn for admitted service. No existing contract is silently rewritten. \[[239](references.md#ref-239)\] \[[270](references.md#ref-270)\]

“One physics” describes a common design discipline: evidence, finite obligations, state and recovery. It is not a theorem that software can observe every physical event, identify every controller or force every outside market to participate.

<a id="page-5"></a>

## Reward the work; maintain the world

<sub>[PDF page 5](wwaa-master-specification-v5.6.1.pdf#page=7) · section key `economic_material_intent`</sub>

The economic project extends from knowledge to the useful physical state that people and machines create, and the natural systems that make that activity possible.

A repaired pump, a maintained roof, a reusable welding demonstration and an intact watershed are different contributions. WWAA should make their service visible, connect agreed compensation to evidenced use or delivered stewardship, and preserve the obligations that come with extracting value. A historical identity or an unused graph entry should not manufacture an indefinite income stream. \[[239](references.md#ref-239)\]

| Contribution | What enters the system | What earns |
| --- | --- | --- |
| Installed labor or machinery | A work order, execution observations, accepted installation epoch and bounded warranty. | The accepted task fee; optional future use payments while its contracted contribution is supported. |
| Knowledge, code or demonstrated skill | A versioned information artifact, source/use grants and evidence of application. | Accepted use of a licensed contribution; unchanged bytes do not guarantee continuing accuracy or usefulness. |
| Living systems and resource stocks | Scoped condition, capacity, custody and material-flow records, with uncertainty. | Funded stewardship, permitted capacity or conservation service; ancestry alone does not invoice every descendant. |
| Capital and infrastructure | Available resources, actual funding, explicit risk and service commitments. | Delivered service or agreed use of contributed capacity, with bounded charges and liability. |

The intended direction is a market in useful contributions with replaceable intermediaries and less reward for enclosure alone. Federation and independent operators may become attractive when correlated exposure and service costs are priced. Scale can also produce real efficiencies; whether the proposed incentives reduce concentration is an empirical question. Care is itself useful service; a recipient's worth or support eligibility is not priced by downstream market output.

> **FROM A PLANETARY CLAIM TO A BUILDABLE CONTRACT**
>
> Layer-0 records the dependence of production on natural systems. A participating trust can administer only rights and funds actually entrusted to it. Voluntary leases, easements, service agreements and funded acquisitions provide a migration path; a protocol declaration cannot transfer everyone else's land.

<a id="page-6"></a>

## Human continuity / dignity beyond payroll

<sub>[PDF page 6](wwaa-master-specification-v5.6.1.pdf#page=8) · section key `social_continuity_intent`</sub>

A useful automated economy should sustain people through dependency, recovery, disability and old age, while paying the people who provide care.

The Human Continuity Endowment (HCE) extends the Commons purpose to nutrition, housing support, essential connectivity, accessible services and continuing care. It aims to turn part of the value available from participating capital and resources into funded help, including for people who hold no royalties and cannot earn market income. Caregiving is useful work in its own right. \[[270](references.md#ref-270)\]

| Purpose | Protocol mechanism | What makes it credible |
| --- | --- | --- |
| Support people | A disclosed human-beneficiary program with needs-based service scope and recipient choice. | Eligibility does not depend on supplying labor, profitable data or network reputation. |
| Pay care providers | Bounded care orders, accepted delivery evidence, funded allocations and recoverable payouts. | The caregiver earns for the actual contracted service; the recipient need not create downstream revenue. |
| Make coordination contestable | Local cooperatives, neighbors and providers can offer qualified services; coordinators have explicit roles and fees. | Export, provider replacement, independent review and full-cost reporting prevent a permanent toll on a person's future. |
| Finance continuity | Restricted program capital and realized permitted inflows, with a spending plan, liquidity and stress limits. | Actual funds cover commitments. A token quote, expected fine or forecast of automation is not available cash. |

> **EXPLICIT CHARTER CHOICE**
>
> The human-beneficiary scope is a deliberate distributive policy. The proposed WWAA-ECONOMICS/1.1 charter scopes no-credentialism to provider merit, price privilege, reputation and earned royalties, while permitting disclosed beneficiary programs. A literal all-purpose identity ban would exclude HCE; DEC-59 records this prospective change. Prior accepted 1.0 terms retain their meaning.

“Layer-0 Human Invariant” expresses a commitment to continuity and agency. It neither prices a person by market value nor creates collateral over their body, future wages, medical records or relationships. Universal dignity is the goal; each operating program must disclose its actual coverage and funding.

<a id="page-7"></a>

## Qualification / establish need, preserve continuity

<sub>[PDF page 7](wwaa-master-specification-v5.6.1.pdf#page=9) · section key `social_continuity_path`</sub>

Use an accessible local process with independent checks, clear reasons and a durable support decision.

| Stage | Proposed behavior |
| --- | --- |
| 1 / Reach help | Accept assisted, offline and direct requests. Urgent provisional service uses an explicit finite bridge budget; missing documents or a lost device are not automatic ineligibility. |
| 2 / Establish functional support needs | Record the person's preferences, daily-life barriers and relevant observations. Request clinical evidence only for predicates that actually need it; retain its scope and uncertainty. |
| 3 / Decide independently | Apply a published program policy with conflict-screened reviewers and a reasoned decision. Separate eligibility, decision support, provider selection and money authority. |
| 4 / Retain enduring decisions | For stable ongoing needs, allow an indefinite baseline without repeated proof of irreversible impairment. Update the service plan when relevant facts or preferences change. |
| 5 / Verify delivered service | Confirm the accepted meal, visit, equipment or availability unit using appropriate evidence. Recipient assent, telemetry and audits can fail; preserve alternative paths and review. |
| 6 / Correct without abandonment | Use accessible appeal, credential recovery and funded provider handover. A provider fraud flag, expired key or unresolved payment does not silently cancel recipient eligibility. |

Track A supports chosen stabilization and access. Track B supports enduring needs without a productivity graduation requirement. The tracks can overlap and change; they are service configurations, not permanent classes of human worth. Any optional activation bonus is a separate capped outcome contract, never a garnish on the recipient's earnings.

CARE-ELIGIBILITY/1.0 supplies the decision states and fixtures. WWAP-CARE/1.0 supplies delivery and provider recovery. VOUCH-CONTINUITY/1.0 supplies the actual program budget. None can infer the other two decisions from a signature or a high score. \[[270](references.md#ref-270)\]

<a id="page-8"></a>

## Enterprise adoption / local policy, portable evidence

<sub>[PDF page 8](wwaa-master-specification-v5.6.1.pdf#page=10) · section key `enterprise_adoption_intent`</sub>

An organization can adopt shared evidence and external obligations while retaining an explicit internal compensation model.

WWAA should be useful before an enterprise changes its payroll, ownership structure or research strategy. The enclave profile separates records of observed work from the policy that distributes an available internal budget. Management can fund exploratory research, pay stable salaries, choose caps or retain a declared share of eligible margin. These decisions cannot rewrite evidence or discharge an external obligation by changing an internal multiplier. \[[291](references.md#ref-291)\]

| Adoption proposition | Proposed mechanism | What must be measured |
| --- | --- | --- |
| Deploy for internal value | Governed observations, reproducible cost attribution, accepted budgets and existing compensation arrangements. | Integration cost, evidence coverage, false attribution, useful decisions and staff burden. |
| Connect suppliers and customers | A gateway composes external grants, accepted terms, reservations, scoped risk coverage and recoverable settlement. | Actual counterparties, qualified funded volume, retained liability and failure recovery. |
| Make organizational value inspectable | Compare declared compensation and risk absorption with suitable external opportunities; permit authorized portable evidence. | Comparable cohorts, benefits, capital costs, switching barriers and feasible alternatives. |
| Support voluntary movement | Workers and teams can present permitted evidence to new counterparties without exporting a proprietary graph. | Export success, privacy leakage, issuer obstruction, independent verification and real newcomer access. |

> **ORGANIZATIONS CAN EARN THEIR MARGIN**
>
> An enterprise may provide salaries, insurance, equipment, coordination, commercial access and patient R&amp;D funding. Their cost and value should be visible under accepted terms. A large retained share is not, by itself, proof of exploitation; neither does an internal allocation policy establish that the share is deserved.

The proposed route from internal adoption to public participation and talent mobility is a testable market hypothesis. Financing, employment conditions, network effects and access to customers can keep inefficient structures in place. The protocol supplies observability, interoperable contracts and authorized exit tools; it does not guarantee that any particular hierarchy disappears.

Historical execution portability is supported as a capability. The initial profile uses scoped signed assertions. Selective disclosure and aggregate zero-knowledge proofs have separate qualification gates; they cannot turn private work into an invented public-mesh history.

<a id="page-9"></a>

## Portable work / carry evidence of contribution

<sub>[PDF page 9](wwaa-master-specification-v5.6.1.pdf#page=11) · section key `per_intent`</sub>

Confidential work should leave its contributor with useful, permitted evidence as the work occurs.

A builder may spend years improving a private system while being unable to show its code, customers or architecture to a future collaborator. WWAA aims to reduce that evidentiary barrier. Portable Execution Receipts preserve an authorized account of contribution that a holder can later present under surviving terms. The optional zero-knowledge presentation is called ZK-PER. Its purpose is practical mobility with controlled disclosure. \[[302](references.md#ref-302)\]

| Design choice | Contribution to voluntary exit |
| --- | --- |
| Issue during the work | Agree permitted claims and recovery prospectively; issue periodic contributor evidence. An employer exit signature is not required for a presentation already authorized by those terms. |
| Keep the evidence specific | Separate internal execution, external receipts, attributed roles, independently observed outcomes and unresolved events. A company logo supplies no automatic merit. |
| Protect confidential context | Keep source code, private topology and unnecessary identifiers out of the authorized package. A qualified proof can hide defined witness fields; metadata and disclosed facts still require analysis. |
| Let new counterparties evaluate | A receiver can select a trial or arrange explicit risk coverage using relevant evidence. The receipt does not itself grant credit, validator authority, a wage or a royalty. |

> **CONTINUOUS PORTABILITY IS THE ADOPTION CONTRACT**
>
> The strong commitment is a dependable evidence-delivery and recovery service during participation. Once sufficient authorized inputs are held, supported local proof generation does not need a new discretionary approval at departure. A missing witness, key, status source or proof implementation remains a real availability limit.

The enterprise keeps its accepted compensation policy and confidential assets. The contributor keeps the permitted evidence and its review route. New employers, cooperatives and customers evaluate the claim independently. Measure export availability, disclosure, contested corrections, newcomer access and actual switching cost; cryptography alone cannot make every transition frictionless.

WWAP-PER/1.0 adds an optional lifecycle to WWAP-EXECUTION-ATTESTATION/1.0. WWAP-EXECUTION-ZK/0.1 remains research. These profiles preserve the existing economic charter, earned obligations and authority boundaries.

<a id="page-10"></a>

## STREETS / a window into the living mesh

<sub>[PDF page 10](wwaa-master-specification-v5.6.1.pdf#page=12) · section key `streets_intent`</sub>

One set of rights, evidence and obligations applies whether a counterparty is a person, a program or a cooperative.

STREETS is a proposed terminal into the actual WWAA network. A conversation, a research task, a maintenance visit and an archive consultation use the same accepted contracts and settlement systems as the rest of the architecture. There is no separate fictional balance, instanced chapter, replay currency or authoritative lore state. Narrative material can live in public forums, blogs, local notes and ordinary network services. Ordinary principals publish that content. \[[305](references.md#ref-305)\]

The attraction is an open environment in which a useful stranger can become a collaborator without inheriting permission from a platform owner. A key might be controlled by one person, a model, an organization or a changing group. Participants evaluate the proposed service and its evidence rather than granting privilege to a claimed substrate. An evocative handle such as Iven can make the network memorable; it cannot sign for anyone else, alter a contract or override the memory kernel.

| Design commitment | Concrete consequence |
| --- | --- |
| Continuity | Keep active operations, accepted terms and unresolved obligations through client, relay and key changes. Local evidence branches retain their history; effects remain subject to their actual authority. |
| Replaceable mediation | Separate discovery, presentation, authorization, evidence custody and settlement. Show paid placement and actual fees; preserve independent export and recovery paths. |
| Substrate-neutral participation | No creator god-key, biological exemption or factory credential grants merit. Actual grants, risk and task evidence retain scope. Key control does not prove personhood or full anonymity. |
| Operational honesty | A continuously operating federation still has latency, partitions, missing data and failed services. It is not one synchronous database, a universal clock or guaranteed global uptime. |

> **THE TERMINAL DOES NOT BECOME THE PLATFORM**
>
> STREETS implements the same public profiles as alternative clients. Its convenience must not depend on a proprietary contract interpreter, privileged discovery ranking or an unexportable pending transaction. Founders and operators retain only their explicitly disclosed, scoped authority.

The v5.1 audit below retains existing protections and adds the missing interfaces. DEC-105–120 distinguish design goals from production guarantees.

<a id="page-11"></a>

## Primitives at the core / policy at the edge

<sub>[PDF page 11](wwaa-master-specification-v5.6.1.pdf#page=13) · section key `attest_intent`</sub>

Communities can verify facts and accept finite responsibility without creating an official class of participants.

A neighborhood key-signing party, a trade guild and a disaster-relief group need different evidence. WWAA should give each a way to express a precise claim, protect its holder, accept a bounded warranty and carry the resulting evidence between applications. The common protocol must not decide that a biological person, a corporate credential or a particular issuer deserves superior standing. This is the purpose of the proposed SPINE-ATTEST primitive. \[[317](references.md#ref-317)\]

| Common primitive | Application choice |
| --- | --- |
| Scoped signed statement | Define exactly what was observed: key control, presence at a time, a specified skill test, membership or a qualification under a named authority. |
| Explicit liability and funding | Choose a warranty period, accepted breach predicate, finite cover, claim process and fee. A signer need not insure every future action of the subject. |
| Privacy and local custody | Select a supported disclosure or proof mode, a permitted status path, holder recovery and an application-specific reuse rule. State what can still be linked. |
| Observer-relative reliance | A buyer or guild chooses whether the predicate is relevant and sufficient for a particular purpose. Evidence from another application supplies no automatic base-layer privilege. |

The intended outcome is practical community infrastructure: neighbors can organize verification, professional groups can state their own competence standards, and people can carry permitted evidence without handing their complete social graph to an intermediary. Honest work can be paid under accepted issuance, verification or utilization terms. A signature, a payment or a large signing circle still does not establish the truth of the claim.

> **CONFIGURABLE RESPONSIBILITY, NOT PERMANENT EXPOSURE**
>
> A twelve-month warranty is a selectable example. Signers and relying parties accept its scope and duration before reliance. New coverage may decline with age; previously accepted coverage and timely claims retain their terms. A later stolen key is not automatically evidence that an earlier presence check was false.

Core neutrality preserves authenticated principals, capability checks and tenant authority. It excludes privilege based solely on personhood, brand or community credentials. Layer terminology and the existing Commons meaning of Layer-0 are separated in Chapter 33.

<a id="page-12"></a>

## Branch choice / carry the obligations with the state

<sub>[PDF page 12](wwaa-master-specification-v5.6.1.pdf#page=14) · section key `fork_intent`</sub>

A participant should be able to change compatible infrastructure while retaining usable evidence, accepted rights and access to actual resources.

Open infrastructure needs a way to survive incompatible upgrades, disputed administration and the failure of an intermediary. A ledger branch can provide a new execution domain, but copying its records does not create another physical asset, another funded care reserve or another right to spend the same ancestor balance. WWAA v5.2 adds explicit protocol profiles for that boundary. \[[319](references.md#ref-319)\]

| Proposed profile | Purpose in the existing architecture |
| --- | --- |
| WWAA-FORK-GUARD/0.1 | Bind messages to an authenticated branch context and conserve accepted ancestor principal through an actual allocation authority or a pre-agreed disjoint plan. |
| WWAA-IBC/0.1 | Carry scoped evidence and royalty obligations between accepted peers, with qualified client verification, packet recovery and actual settlement. |
| WWAA-REALITY-LOCK/0.1 | Coordinate exclusive physical claims and funded continuity obligations through their actual asset and program authorities. |

These profiles extend the same memory, rights, clearing, commerce and client owners. A community can normally choose local policies through an enclave or service profile without creating a new ledger. A branch is useful only when its authority, data, resource allocation and recovery terms are intelligible to the participants who rely on it.

> **PORTABILITY INCLUDES RESPONSIBILITY**
>
> Prior earned payables, reserved cover, accepted licenses, pending cases and care obligations retain their actual terms. A copied historical record is not another spendable balance. A new branch label cannot grant permission to erase a liability or allocate somebody else's assets.

The branch profiles concern operation continuity, allocation and recovery. Governance amendment procedures fall outside this specification.

<a id="page-13"></a>

## From a useful workflow to a verifiable network

<sub>[PDF page 13](wwaa-master-specification-v5.6.1.pdf#page=15) · section key `v53_intent`</sub>

HIA, HireTenure and Virideon provide the proposed application path; explicit authority and cryptographic agility provide the engineering boundary.

The practical entry point is one repeatable workflow: a bounded intake, booking, staffing handoff or service request with identifiable inputs, an accountable owner and a recoverable outcome. The HIA case study connects that local work to WWAA discovery, governed memory, provenance and settlement. This revision makes that connection concrete without turning a research result or a product description into evidence that the combined system already runs. \[[325](references.md#ref-325)\]

| Addition | Purpose in the complete architecture |
| --- | --- |
| Workflow admission and verification | AgentFacts-style metadata and MCP/A2A adapters describe a service. A deterministic owner policy admits a typed action using its actual mandate, evidence, resource reservations and disclosure permissions. |
| Post-quantum assurance and succession | Chapter 36 defines the assurance boundary introduced by WWAA-CRYPTO-PQ/0.1. Chapter 38 selects the v5.4 /0.2 successor; earlier admissions retain accepted policy until authorized transition. |
| Auditable models and implementation | Royalties, trust flow, demurrage and liability formulas retain units, funded resources, accepted terms and review. Formal statements and test fixtures make their assumptions explicit. |
| HIA publication brief | A repository-scoped brief connects the commercial homepage to a research hub. It preserves existing copy and requires source, interface and implementation checks before publication. |

> **REUSABLE COMPONENTS, EXPLICIT OBLIGATIONS**
>
> A workflow can reuse domain schemas, verifier modules and infrastructure under accepted grants. Its execution can then produce attributable receipts and funded payments. Reuse does not automatically create a royalty entitlement, grant access to tenant records or authorize a tool call.

The target is a network whose participants can replace tools and intermediaries while keeping their records, rights, reserves and obligations intelligible. Local enclaves remain useful before federation. A larger mesh adds discovery and exchange; it does not remove the actual decision owners.

Chapters 35–37 describe an integration design and its evidence requirements. Running services must declare their actual capabilities independently.

<a id="page-14"></a>

## Resilience when a cryptographic assumption changes

<sub>[PDF page 14](wwaa-master-specification-v5.6.1.pdf#page=16) · section key `v54_intent`</sub>

A useful network must be able to change its protection without losing its records, owners or obligations.

The v5.4 profile aims to reduce dependence on structured module lattices after the November 2026 research release. The resulting v5.4 target favors stateless hash-based authentication, explicitly qualified confidential key establishment, and prospective suite migration. Its purpose is continuity under changing evidence, with each security claim tied to its actual implementation and threat model. \[[350](references.md#ref-350)\]

| Addition | Role in the complete WWAA ecosystem |
| --- | --- |
| Research applicability | Record the published result, parameter regime, source status and missing implementation evidence. A mathematical advance informs decisions; it does not itself authorize a key change. |
| Fresh authentication target | Use stateless SLH-DSA for the selected agent and border profile. Existing conjunctive envelopes retain every required signature until an independently authorized transition changes future admissions. |
| Confidential objects and sessions | Choose and authenticate actual KEM or securely provisioned PSK material, derive keys and protect records. Ordinary transport, delivered client code, backups and past ciphertext retain their own exposure. |
| Physical evidence and inherited trust | Separate vendor enrollment evidence from device-controlled operational credentials, continuing measurements, key status and physical causation. No certificate is a universal truth oracle. |
| Preserved economic state | Identity, original operations, accepted terms, royalties, bonds, care funding and unresolved effects survive the crypto transition under their existing owners. |

> **THE ADOPTION CONTRACT**
>
> WWAA-CRYPTO-PQ/0.2 is a proposed selectable successor profile. It does not mean every existing node, public rail, browser or credential already implements it. The protocol can maintain accurately labeled compatibility paths while qualifying stronger fresh paths.

Chapter 38 governs the revised cryptographic deployment profiles. A deployment must qualify its particular suite and boundary independently.

<a id="page-15"></a>

## Close the shelter / preserve the promise

<sub>[PDF page 15](wwaa-master-specification-v5.6.1.pdf#page=17) · section key `v55_intent`</sub>

Holding money for a customer must protect the agreed claim without turning the hold into a private exemption.

The earlier spendable-balance rule allowed a private shelter. A party controlling both sides of a private contract can move capital into an exempt hold without creating an independent economic obligation. Cancellation is only one path; ordinary settlement, disputes and warranty labels can preserve the same shelter. The v5.5 accounting profile makes currency backing and promised face value separate objects. \[[370](references.md#ref-370)\]

| Design decision | Role in the complete ecosystem |
| --- | --- |
| One index per adopted asset | Every redeemable private share position in that authority domain follows the same baseline index, regardless of wallet, hold, bond or warranty state. This is an opted-in asset profile, not a tax on every rail. |
| Fund the promise | A fixed seller price, refund or secured claim is supported by sufficient shares, explicit carry and exclusively reserved restitution cover through a stated funded horizon. |
| Preserve public purpose | Qualified non-redeemable Commons capital remains exempt. Donor control and depositor refunds are excluded; authorized public-purpose payments remain possible and enter the appropriate private share regime. |
| Keep the quote intelligible | The broker reserves the full accepted buyer exposure, including carry, fees and bounded extensions. Seller cover is a separate reservation. Users approve an all-in ceiling and can inspect each component. |
| Keep recovery honest | Disputes and renewals preserve original operations, funding lots, accrued claims and refund references. A finite buffer cannot insure an unlimited delay. |

> **THE ADOPTION CONTRACT**
>
> VOUCH-COMMONS-DECAY/1.0 and VOUCH-HOLD/1.1 are proposed selectable profiles under the existing economic charter. Prior contracts and non-demurrage assets retain their accepted terms. No existing customer, creator or care entitlement is reduced to pay the transition.

Chapter 39 defines the accounting rules. Chapter 40 applies them to outstanding purchases, compensation and delayed payment evidence.

<a id="page-16"></a>

## Document map / concept and shared contracts

<sub>[PDF page 16](wwaa-master-specification-v5.6.1.pdf#page=18) · section key `guide`</sub>

One master for the full WWAA/P ecosystem, with proposed requirements, examples and explicit research boundaries.

| Section | Page |
| --- | --- |
| [NEW   /   Booking recovery, terminal evidence and replacement](40-commerce-closure-and-replacement.md#page-723) | [723](40-commerce-closure-and-replacement.md#page-723) |
| [Manifesto / platforms and four economic commitments](00-opening-and-orientation.md#page-2) | [2](00-opening-and-orientation.md#page-2) |
| [Human continuity / dignity and care](00-opening-and-orientation.md#page-6) | [6](00-opening-and-orientation.md#page-6) |
| [NANDA and interoperability context](00-opening-and-orientation.md#page-31) | [31](00-opening-and-orientation.md#page-31) |
| [Shared charter, invariants and reconciliation](00-shared-contracts.md#page-37) | [37](00-shared-contracts.md#page-37) |
| [Concept and complete ecosystem](01-concept-and-architecture.md#page-95) | [95](01-concept-and-architecture.md#page-95) |
| [SPINE / memory and provenance](02-memory-and-provenance.md#page-100) | [100](02-memory-and-provenance.md#page-100) |
| [SPINE-ORIGIN / attribution evidence](03-origin-evidence-and-attribution.md#page-106) | [106](03-origin-evidence-and-attribution.md#page-106) |
| [WWAP / exchange and assurance](04-exchange-and-assurance.md#page-115) | [115](04-exchange-and-assurance.md#page-115) |
| [WWAP-RIGHTS / permissions and grants](05-publisher-rights-and-use.md#page-120) | [120](05-publisher-rights-and-use.md#page-120) |
| [WWAP-SCARCITY / supply and mechanisms](06-information-scarcity-and-supply.md#page-129) | [129](06-information-scarcity-and-supply.md#page-129) |
| [VOUCH / money and royalties](07-value-and-royalty-clearing.md#page-138) | [138](07-value-and-royalty-clearing.md#page-138) |
| [VOUCH-CLEAR / multilateral obligations](08-multilateral-obligation-clearing.md#page-144) | [144](08-multilateral-obligation-clearing.md#page-144) |
| [Commons / reserve and stewardship](09-commons-research-profile.md#page-153) | [153](09-commons-research-profile.md#page-153) |
| [Human Continuity Endowment / funding and solvency](10-human-continuity-endowment.md#page-161) | [161](10-human-continuity-endowment.md#page-161) |
| [Utilization, demurrage and systemic exposure](11-utilization-and-systemic-economics.md#page-170) | [170](11-utilization-and-systemic-economics.md#page-170) |
| [Enterprise enclaves / internal policy](12-sovereign-enterprise-enclaves.md#page-181) | [181](12-sovereign-enterprise-enclaves.md#page-181) |
| [Border gateway / accepted external duties](13-border-duties-and-recovery.md#page-189) | [189](13-border-duties-and-recovery.md#page-189) |
| [Portable work / receipts, ZK and reliance](14-portable-execution-evidence.md#page-197) | [197](14-portable-execution-evidence.md#page-197) |
| [Economic scenarios and policy transition](15-economic-models-and-examples.md#page-220) | [220](15-economic-models-and-examples.md#page-220) |
| [WWAP-PRICE / selected pricing policy](16-pricing-and-abuse-controls.md#page-231) | [231](16-pricing-and-abuse-controls.md#page-231) |
| [EigenVouch / evidence and outcome consensus](17-trust-and-outcome-evidence.md#page-237) | [237](17-trust-and-outcome-evidence.md#page-237) |

> **STATUS AND EVIDENCE**
>
> v5.6 adds a signer-held record of cancellation, independent payment checks and an exclusive replacement rule. The existing page anchors through p. [722](references.md#page-722) remain stable. Open Chapter 40 at p. [723](40-commerce-closure-and-replacement.md#page-723).

Engineering Draft 0.1  /  CORE-01–100 and DEC-01–226. The PDF is authoritative. The repository contains chapter Markdown, a continuous text edition and reproducible checks.

<a id="page-17"></a>

## Document map / services and technical execution

<sub>[PDF page 17](wwaa-master-specification-v5.6.1.pdf#page=19) · section key `guide_technical`</sub>

Knowledge, compute, trade, care, natural systems and continuity share one implementation and recovery plan.

| Section | Page |
| --- | --- |
| [FINANCE-EVAL / forecasts and outcomes](18-finance-evaluation-profile.md#page-248) | [248](18-finance-evaluation-profile.md#page-248) |
| [Multiple rails and compartments](19-multiple-ledgers-and-compartments.md#page-255) | [255](19-multiple-ledgers-and-compartments.md#page-255) |
| [WWAP-ROUTE / routing and discovery](20-routing-and-discovery.md#page-262) | [262](20-routing-and-discovery.md#page-262) |
| [WWAP-COMPUTE / execution and co-op economics](21-cooperative-compute.md#page-274) | [274](21-cooperative-compute.md#page-274) |
| [Commerce, hospitality and mobility](22-commerce-and-merchant-evidence.md#page-286) | [286](22-commerce-and-merchant-evidence.md#page-286) |
| [WWAP-LABOR / work and embodied skill](23-labor-and-physical-execution.md#page-297) | [297](23-labor-and-physical-execution.md#page-297) |
| [WWAP-CARE / funded care and provider accountability](24-care-delivery-and-accountability.md#page-307) | [307](24-care-delivery-and-accountability.md#page-307) |
| [CARE-ELIGIBILITY / access and continuing support](25-eligibility-and-enduring-support.md#page-317) | [317](25-eligibility-and-enduring-support.md#page-317) |
| [Logistics / capacity and custody](26-logistics-and-custody.md#page-326) | [326](26-logistics-and-custody.md#page-326) |
| [WWAP-ECOLOGY / resources and stewardship](27-planetary-stewardship-and-resources.md#page-328) | [328](27-planetary-stewardship-and-resources.md#page-328) |
| [WWAAA / owner-controlled application](28-wwaaa-edge-application.md#page-341) | [341](28-wwaaa-edge-application.md#page-341) |
| [Voluntary migration / actual rights and funding](29-voluntary-adoption-and-transition.md#page-351) | [351](29-voluntary-adoption-and-transition.md#page-351) |
| [Technical execution and release gates](30-technical-execution.md#page-356) | [356](30-technical-execution.md#page-356) |
| [Prototype-to-hyperscale addendum](31-lean-core-and-hyperscale-work.md#page-365) | [365](31-lean-core-and-hyperscale-work.md#page-365) |
| [STREETS / continuous-mesh audit and execution](32-continuous-mesh-and-streets.md#page-372) | [372](32-continuous-mesh-and-streets.md#page-372) |
| [SPINE-ATTEST / community policy, privacy and finite bonds](33-scoped-attestations-and-community-policy.md#page-400) | [400](33-scoped-attestations-and-community-policy.md#page-400) |
| [Forks / principal, inter-branch settlement and continuity](34-fork-conservation-and-inter-branch-continuity.md#page-420) | [420](34-fork-conservation-and-inter-branch-continuity.md#page-420) |
| [Chapter 39 map / conserved decay and protected holds](00-opening-and-orientation.md#page-20) | [20](00-opening-and-orientation.md#page-20) |

### Reading paths

| Reader | Recommended route |
| --- | --- |
| Concept / partnership | Manifesto, NANDA, master charter, full workflow and economic examples. |
| Systems engineering | Shared invariants; module contracts; state/recovery, schema and conformance appendices. |
| Commerce / economics | Orders, work, care/eligibility, resources, systemic risk, HCE and explicitly scoped economic scenarios. |
| Engineering audit | Master ownership/reconciliation registers, then Appendix P and every referenced module. |

The PDF has linked contents and page bookmarks. Source references appear in brackets; their URLs and scope notes are collected at the end. Examples and diagrams explain proposed behavior and do not certify an implementation.

<a id="page-18"></a>

## Document map / the v5.3 additions

<sub>[PDF page 18](wwaa-master-specification-v5.6.1.pdf#page=20) · section key `guide_v53`</sub>

Use this map to locate the workflow, cryptographic and model requirements introduced in v5.3.

| Section | Page |
| --- | --- |
| [Intent / one useful workflow to a verifiable network](00-opening-and-orientation.md#page-13) | [13](00-opening-and-orientation.md#page-13) |
| [Crypto precedence and shared CORE-67–76 requirements](00-shared-contracts.md#page-75) | [75](00-shared-contracts.md#page-75) |
| [DEC-157–182 / reconciled proposal and evidence status](00-shared-contracts.md#page-78) | [78](00-shared-contracts.md#page-78) |
| [HIA workflow architecture / private context to admitted action](35-from-a-bounded-workflow-to-the-mesh.md#page-444) | [444](35-from-a-bounded-workflow-to-the-mesh.md#page-444) |
| [Post-quantum assurance / complete trusted path](36-post-quantum-security-and-cryptographic-continuity.md#page-455) | [455](36-post-quantum-security-and-cryptographic-continuity.md#page-455) |
| [Implementation stages and publication gates](37-mathematical-models-and-verification.md#page-475) | [475](37-mathematical-models-and-verification.md#page-475) |
| [Appendix P.10 / implementation ownership](appendix-p-implementation-audit.md#page-562) | [562](appendix-p-implementation-audit.md#page-562) |
| [Appendix AX / integrated workflow and crypto fixtures](appendix-ax-integrated-v5-3-assurance.md#page-639) | [639](appendix-ax-integrated-v5-3-assurance.md#page-639) |
| [Workflow, crypto and model terminology](glossary.md#page-665) | [665](glossary.md#page-665) |

### Reading paths

| Reader | Recommended path |
| --- | --- |
| HIA product and site work | Chapter 35 describes the case study. Appendix AV gives the implementation criteria and acceptance fixtures. |
| Security and protocol engineering | Shared crypto precedence, Chapter 36 and Appendix AU. Trace every relied-on transport, credential, proof and settlement authority. |
| Economic and formal review | Chapter 37 and Appendix AW. Inspect assumptions, dimensional consistency, resource conservation, proof status and model-to-code refinement. |
| Implementer | Appendix P.10 and AU–AX define ownership, evidence and integration boundaries. Preserve stable Section keys. |

The public repository includes a Markdown edition and a page index. The PDF carries the figures and is the authoritative edition.

<a id="page-19"></a>

## Document map / v5.4 cryptographic resilience

<sub>[PDF page 19](wwaa-master-specification-v5.6.1.pdf#page=21) · section key `guide_v54`</sub>

Follow the new target from source assessment through signing, confidentiality, hardware evidence and migration.

| Section | Page |
| --- | --- |
| [Intent / changing assumptions without losing continuity](00-opening-and-orientation.md#page-14) | [14](00-opening-and-orientation.md#page-14) |
| [Profile precedence / fresh target and earlier obligations](00-shared-contracts.md#page-82) | [82](00-shared-contracts.md#page-82) |
| [DEC-183–196 / reconciled research and proposed fixes](00-shared-contracts.md#page-85) | [85](00-shared-contracts.md#page-85) |
| [Chapter 38 / research applicability and exposure](38-cryptanalytic-resilience-and-v5-4-migration.md#page-476) | [476](38-cryptanalytic-resilience-and-v5-4-migration.md#page-476) |
| [Hash-based signing and qualified stateful delegation](38-cryptanalytic-resilience-and-v5-4-migration.md#page-481) | [481](38-cryptanalytic-resilience-and-v5-4-migration.md#page-481) |
| [Confidential channels, KEM choices and recorded ciphertext](38-cryptanalytic-resilience-and-v5-4-migration.md#page-487) | [487](38-cryptanalytic-resilience-and-v5-4-migration.md#page-487) |
| [Suite migration / owner decisions and activation gates](38-cryptanalytic-resilience-and-v5-4-migration.md#page-492) | [492](38-cryptanalytic-resilience-and-v5-4-migration.md#page-492) |
| [Appendix P.11 / implementation ownership](appendix-p-implementation-audit.md#page-563) | [563](appendix-p-implementation-audit.md#page-563) |
| [Appendix BB / integrated adversarial fixtures](appendix-bb-integrated-resilience.md#page-645) | [645](appendix-bb-integrated-resilience.md#page-645) |

| Reader | Start here |
| --- | --- |
| Protocol/security implementation | Shared CORE-77–84; revised Chapter 36; Chapter 38; Appendices AY–BB. |
| HIA workflow or public research site | Retain Chapter 35 workflow owners; update the research page from the current crypto selection and qualified source ledger. |
| Engineering audit | Use Appendix P.11 and stable requirement IDs to trace revised profile ownership. |
| Continuity and finance review | Confirm preserved original operations, claims and reserves during handshake failure, suite quarantine and owner recovery. |

The versioned chapters retain earlier assurance labels and qualification limits. See Chapter 40 for evidence that concerns commerce recovery.

<a id="page-20"></a>

## Document map / v5.5 conserved decay

<sub>[PDF page 20](wwaa-master-specification-v5.6.1.pdf#page=22) · section key `guide_v55`</sub>

Follow the adopted asset from exact accounting to protected holds, public funds and one-time fee credits.

| Section | Page |
| --- | --- |
| [Intent / close private shelters while preserving claims](00-opening-and-orientation.md#page-15) | [15](00-opening-and-orientation.md#page-15) |
| [Shared scope / current profile and accepted history](00-shared-contracts.md#page-87) | [87](00-shared-contracts.md#page-87) |
| [DEC-197–214 / audit findings and reconciliations](00-shared-contracts.md#page-90) | [90](00-shared-contracts.md#page-90) |
| [Chapter 39 / complete protected-value path](39-conserved-decay-and-protected-commitments.md#page-493) | [493](39-conserved-decay-and-protected-commitments.md#page-493) |
| [Index, conservation and exact worked arithmetic](39-conserved-decay-and-protected-commitments.md#page-494) | [494](39-conserved-decay-and-protected-commitments.md#page-494) |
| [Carry buffers, liens, disputes and warranties](39-conserved-decay-and-protected-commitments.md#page-501) | [501](39-conserved-decay-and-protected-commitments.md#page-501) |
| [Commons exemptions and settlement fee credits](39-conserved-decay-and-protected-commitments.md#page-508) | [508](39-conserved-decay-and-protected-commitments.md#page-508) |
| [Release / ownership and implementation gates](39-conserved-decay-and-protected-commitments.md#page-513) | [513](39-conserved-decay-and-protected-commitments.md#page-513) |
| [Appendix P.12 / implementation mapping](appendix-p-implementation-audit.md#page-564) | [564](appendix-p-implementation-audit.md#page-564) |
| [Appendix BF / cross-profile acceptance fixtures](appendix-bf-integrated-decay-fixtures.md#page-653) | [653](appendix-bf-integrated-decay-fixtures.md#page-653) |

| Reader | Start here |
| --- | --- |
| Ledger implementation | CORE-85–94, IDX/HLD/CMS requirements, Chapter 39 and Appendices BC–BF. Use the exact numerator and funding-lot definitions together. |
| Commerce or program owner | Read the quote, carry sponsor, funded horizon, continuation and refund rules before accepting a fixed promise. |
| Audit and code review | Use Appendix P.12 and Chapter 39. Numerical checks alone cannot qualify SQL concurrency or external rails. |

Chapters 36 and 38 define the v5.4 cryptographic profile. The accounting rules in Chapter 39 preserve those algorithm selections.

<a id="page-21"></a>

## Document map / audit and decomposition

<sub>[PDF page 21](wwaa-master-specification-v5.6.1.pdf#page=23) · section key `guide_agent`</sub>

The same master supports concept review, service implementation and a consistency audit.

| Section | Page |
| --- | --- |
| [Appendices A–G / core contracts](appendices-a-g-concrete-contracts.md#page-514) | [514](appendices-a-g-concrete-contracts.md#page-514) |
| [Appendix H / routing](appendix-h-routing-implementation.md#page-524) | [524](appendix-h-routing-implementation.md#page-524) |
| [Appendix I / local application](appendix-i-wwaaa-runtime-profile.md#page-529) | [529](appendix-i-wwaaa-runtime-profile.md#page-529) |
| [Appendix J / Commons and models](appendix-j-commons-and-interoperability-contracts.md#page-531) | [531](appendix-j-commons-and-interoperability-contracts.md#page-531) |
| [Appendix K / compute](appendix-k-compute-contracts.md#page-535) | [535](appendix-k-compute-contracts.md#page-535) |
| [Appendix L / origin](appendix-l-origin-evidence-contracts.md#page-538) | [538](appendix-l-origin-evidence-contracts.md#page-538) |
| [Appendix M / clearing](appendix-m-clearing-contracts.md#page-543) | [543](appendix-m-clearing-contracts.md#page-543) |
| [Appendix N / outcome trust](appendix-n-outcome-trust-contracts.md#page-547) | [547](appendix-n-outcome-trust-contracts.md#page-547) |
| [Appendix O / commerce and logistics](appendix-o-commerce-and-logistics-contracts.md#page-549) | [549](appendix-o-commerce-and-logistics-contracts.md#page-549) |
| [Appendix P / implementation audit](appendix-p-implementation-audit.md#page-553) | [553](appendix-p-implementation-audit.md#page-553) |
| [Appendices Q–S / rights, scarcity and finance](appendix-q-rights-contracts.md#page-565) | [565](appendix-q-rights-contracts.md#page-565) |
| [Appendix T / labor and physical execution](appendix-t-labor-and-physical-execution-contracts.md#page-573) | [573](appendix-t-labor-and-physical-execution-contracts.md#page-573) |
| [Appendix U / stewardship and resources](appendix-u-stewardship-and-resource-contracts.md#page-576) | [576](appendix-u-stewardship-and-resource-contracts.md#page-576) |
| [Appendix V / utilization and systemic risk](appendix-v-utilization-and-systemic-risk-contracts.md#page-579) | [579](appendix-v-utilization-and-systemic-risk-contracts.md#page-579) |
| [Appendix W / voluntary migration](appendix-w-voluntary-migration-contracts.md#page-582) | [582](appendix-w-voluntary-migration-contracts.md#page-582) |
| [Appendices X–Z / care, eligibility and funding](appendix-x-care-delivery-contracts.md#page-585) | [585](appendix-x-care-delivery-contracts.md#page-585) |
| [Appendices AA–AC / enclaves, border and exports](appendix-aa-enclave-policy-contracts.md#page-593) | [593](appendix-aa-enclave-policy-contracts.md#page-593) |
| [Appendices AD–AG / PER lifecycle, proofs and reliance](appendix-ad-portable-receipt-lifecycle.md#page-601) | [601](appendix-ad-portable-receipt-lifecycle.md#page-601) |
| [Appendices AH–AL / continuous-mesh hardening](appendix-ah-network-trust-and-infrastructure.md#page-608) | [608](appendix-ah-network-trust-and-infrastructure.md#page-608) |
| [Appendices AM–AP / scoped attestations and warranties](appendix-am-scoped-attestation-contracts.md#page-617) | [617](appendix-am-scoped-attestation-contracts.md#page-617) |
| [Appendices AQ–AT / fork and continuity contracts](appendix-aq-fork-conservation-contracts.md#page-624) | [624](appendix-aq-fork-conservation-contracts.md#page-624) |
| [Appendices AU–AX / crypto, workflows and model contracts](appendix-au-cryptographic-profiles-and-fixtures.md#page-631) | [631](appendix-au-cryptographic-profiles-and-fixtures.md#page-631) |
| [Appendices AY–BB / research, signing and confidential channels](appendix-ay-cryptanalytic-evidence-and-response.md#page-640) | [640](appendix-ay-cryptanalytic-evidence-and-response.md#page-640) |
| [Appendices BC–BF / indexed backing and protected holds](appendix-bc-index-and-conservation-contracts.md#page-646) | [646](appendix-bc-index-and-conservation-contracts.md#page-646) |
| [Glossaries precede the source register](references.md#page-669) | [669](references.md#page-669) |

> **REVIEW SEQUENCE**
>
> Read the shared charter and DEC-01–226, then trace the owners, evidence and recovery rules for each selected profile. Start the commerce review at p. [723](40-commerce-closure-and-replacement.md#page-723).

Appendices A–BF contain contracts and fixtures. Chapter 40 adds receipt examples and release gates. Section keys identify the same topics in both public formats.

<a id="page-22"></a>

## Five controls that become contestable services

<sub>[PDF page 22](wwaa-master-specification-v5.6.1.pdf#page=24) · section key `platform_chokepoints`</sub>

Defanging rent extraction means reducing the ability of any one operator to control the entire transaction.

| Platform control | WWAA replacement | Boundary that still matters |
| --- | --- | --- |
| Discovery and paid visibility | ROUTE publishes scoped capability and rights metadata. Clients choose discovery services and ranking policy. | Base lookup requires no advertising auction. Optional placement is labeled and is not evidence of skill; relays still incur costs. |
| Captive history and reputation | Signed receipts, permitted observations and decisions can be exported and evaluated by other observers. | Portable evidence does not guarantee the same score or import a proprietary badge. Protect counterparties and private evidence. |
| Price and operational data | SPINE retains private inputs; PRICE and RIGHTS bind the supplier's selected terms. | Metadata, answers and customer interactions still disclose information. A hostile recipient can copy delivered plaintext. |
| Inventory and settlement dependence | Service authorities reserve stock/capacity; VOUCH offers separately selected rails, custody profiles and CLEAR. | A local hold cannot reserve another channel or bank. Pending payouts, credit and protection promises survive migration. |
| Opaque dispute and exclusion decisions | Preserved evidence, declared authority, response, appeal and scoped remedies. | Authenticity differs from fact-finding. Review costs money; an allegation cannot automatically seize funds or ban a provider globally. |

A marketplace UI can bundle these services for convenience. Its competitive position must survive participants taking their permitted records and future business elsewhere. Identify who resolves names, ranks offers, holds money, evaluates evidence and decides a remedy.

> **DECENTRALIZATION IS AN OPERATING PROPERTY**
>
> Conformance includes export/import, alternate clients and relays, documented custody, and recovery with an operator unavailable. Open source, a token or many servers alone does not establish these properties.

<a id="page-23"></a>

## Hosts, drivers and makers / one open market

<sub>[PDF page 23](wwaa-master-specification-v5.6.1.pdf#page=25) · section key `platform_blueprints`</sub>

Common contract boundaries support distinct services without erasing their operational responsibilities.

| Use case | Proposed direct workflow | Service-specific work |
| --- | --- | --- |
| Hospitality | Discover coarse location and availability; quote exact nights and terms; accept; authorize capacity and funds; privately release access to the booked guest. | Shared calendar authority, cleaning buffers, cancellation/no-show rules, deposits, controlled credentials, condition observations and funded claims. |
| Mobility and delivery | Send a bounded private request; qualified drivers offer short-lived terms; accept one assignment binding pickup, route/fare limits and service responsibilities. | Driver/vehicle eligibility, trip-time capacity, location privacy, metering, cancellation, incident response and protection obligations. |
| Physical and digital goods | Discover permitted catalog metadata; buy inventory, delivery and specified rights; pay designers their contracted shares; preserve order-linked returns and claims. | Shared stock, exact variants, title/license assertions, taxes, warranties, delivery costs, returns and permitted design/model use. |

A cooperative can operate regional discovery, dispatch, support or review as a disclosed service. Participants may choose other operators or self-host supported functions. A municipal label or cooperative form does not itself supply insurance, licensing, solvency or fair governance.

The cold-start path combines useful local WWAAA workflows with permitted native and legacy discovery. Direct contact and onboarding require the relevant authority. Funded referral/RFK programs can create demand; a domain challenge proves present control, not entitlement to every historic work, review or reward.

These are proposed compositions, not transactions performed by this document. Native stay/ride contracts extend Commerce below. Migration of incumbent listings, ratings and balances requires actual access and rights. \[[205](references.md#ref-205)\]

<a id="page-24"></a>

## Compete on the complete cost of coordination

<sub>[PDF page 24](wwaa-master-specification-v5.6.1.pdf#page=26) · section key `platform_costs`</sub>

Compare fees using the same transaction denominator, service scope and funding obligations.

| Published context / 20 Nov 2026 | Qualification |
| --- | --- |
| Airbnb | The help page describes a transition to a single fee, usually 15.5%, with exceptions and a remaining split-fee description. One rate is not every booking's cost. \[[207](references.md#ref-207)\] |
| Uber | The service fee varies by trip; insurance, taxes, tolls and other charges also affect the rider/driver difference. The whole difference is not the service fee. \[[208](references.md#ref-208)\] |
| Amazon | Referral fees vary by category; selling plans, fulfillment and optional advertising are separate components. There is no universal 40% tariff. \[[209](references.md#ref-209)\] |
| DoorDash / stated US restaurant plans | Delivery commissions are 15%, 25% or 30%, with scope/eligibility conditions. Direct online ordering uses different charges. \[[210](references.md#ref-210)\] |

### Illustrative $1,000 service subtotal / matched scope

| Assumed alternative cost | Amount |
| --- | --- |
| Payment processing | 30 |
| Discovery / relay and computation | 10 |
| Risk coverage / expected claims funding | 35 |
| Support and dispute operations | 15 |
| Governance, reserves and continuity | 10 |
| Coordination total / remaining producer gross | 100 / 900 |

Against an equivalent $200 bundled channel cost, these invented inputs save $100: producer gross is $900 instead of $800. A $220 alternative leaves $780, or $20 less than that baseline. Assume nonoverlapping, nonrefundable coordination charges; refundable deposits or reserve balances are tracked separately. This is a scenario, not a measured WWAA quote. Producer labor, property/vehicle costs, taxes and other common costs remain outside this comparison.

A 2% coordination charge is not a 98% net margin. Compute includes hardware, energy, operations and verification; mutual credit changes the payment asset or timing, not resource consumption. Insurance requires a defined, funded coverage arrangement.

<a id="page-25"></a>

## Keep the replacement platform replaceable

<sub>[PDF page 25](wwaa-master-specification-v5.6.1.pdf#page=27) · section key `platform_exit`</sub>

Open interfaces make dependence harder to sustain; concentration still requires active measurement and governance.

| Mechanism | Required operating behavior |
| --- | --- |
| Identity and keys | Document export, signer succession, rotation and recovery. Discovery providers need not own a participant's permanent identity. |
| Portable authorized records | Export permitted contracts, receipts, outcomes and scoped execution history with provenance and corrections. PER adds periodic holder delivery and recovery under surviving terms; retain third-party rights and privacy. |
| Independent assessment | A new observer verifies evidence and computes its own score. Paid placement and provider eligibility remain separate from evidence quality. |
| Multiple clients and relays | Publish compatible endpoints and policy digests; exercise another client/relay. A relay enforces its scope without becoming every participant's account authority. |
| Financial/service continuity | Identify custodian, creditor and pending obligations. Use authorized settlement, assignment or handoff; preserve disputes and nontransferable grants. |
| Governance and fee changes | Publish beneficiaries, decision authority and prospective terms. Accepted contracts retain their agreed modification rules. |

Monitor concentration in issuers, models, routing, custody, insurers, evidence and review. Measure successful exits, switching costs and newcomer access. Systemic profiles assess covered exposure and uncertainty; graph associations or large wealth do not automatically authorize charges or forfeiture.

> **EXIT DRILL**
>
> Move to a second client and relay with a paid consultation, restricted grant, pending refund and disputed booking. Verify that no liability disappears, no private record becomes public, and the new observer can reconstruct its own assessment. Separately present an authorized work assertion after offboarding without exporting the employer's DAG or inheriting its compensation multiplier.

<a id="page-26"></a>

## Different information needs different bargains

<sub>[PDF page 26](wwaa-master-specification-v5.6.1.pdf#page=28) · section key `publisher_choice`</sub>

Abundant public knowledge and information valued for timing, audience or exclusivity can coexist on the same network.

| Information or service | Possible policy | What must be preserved |
| --- | --- | --- |
| Open fact or standard | Free use, citation-only access or paid convenience. | Existing rights; paid retrieval creates no exclusive ownership of a public fact. |
| Maintained expert advice | Per-answer, subscription, retainer or organization license. | Scope, revisions, corrections, qualified use and renewal/usage limits. |
| Sensitive personal/institutional data | Restricted audience, no resale, short retention or refusal at any price. | Required authority/consent; a payment cannot manufacture disclosure permission. |
| Congestible strategic insight | Finite recipients, qualified buyers, restricted resale and a forecast horizon. | An entitlement and issuer covenant; bytes remain copyable and outcomes uncertain. |
| Embargoed reporting/research | Lead license, later regional distribution, then a defined public release. | Effective times and rights per stage; elapsed time alone creates no publication right. |
| R&amp;D, design or model | Field-of-use exclusivity; negotiated sublicensing, training or inference terms. | Rights actually held, prior encumbrances, license scope and contracted beneficiary claims. |
| Room, vehicle, GPU or transport | Time/quantity-bound capacity under service-specific terms. | Resource units, allocation authority and fulfillment; knowledge editions are different records. |

RIGHTS, SCARCITY and domain evaluation are composable profiles, not mandatory price presets. Choose independent usage actions, audience, retention, supply, pricing, assurance, evaluation and remedies. Publishers can offer several menus, restrict a namespace, negotiate custom terms or refuse unsupported uses.

Digital bytes are often non-rival, while strategic utility can be congestion-sensitive. Confidentiality, licensed exclusivity, contractual scarcity and physical capacity have distinct enforcement boundaries. \[[202](references.md#ref-202), [203](references.md#ref-203), [204](references.md#ref-204)\]

<a id="page-27"></a>

## Why should I care?

<sub>[PDF page 27](wwaa-master-specification-v5.6.1.pdf#page=29) · section key `why_care`</sub>

Researchers, publishers, hosts, drivers, merchants and buyers gain different forms of control and utility.

| Participant | Practical reason to participate | Evidence of success |
| --- | --- | --- |
| Researcher / expert | Use personal and institutional knowledge locally; sell bounded expertise or answer funded requests without publishing the whole source collection. | Useful answers, controlled compute/data release, reviewed attribution and redeemable earned balances. |
| Publisher / creator | Choose usage, audience, timing, supply and pricing; retain correction history and claim eligible funded allocations. | Net revenue, honored grants, reviewed attribution and useful control across open or scarce offers. |
| Host / driver / merchant | Choose interoperable demand, work and payment services; retain permitted evidence and explicit fulfillment duties. | Complete cost, usable migration, earned compensation and funded remedies. |
| Enterprise / lab | Consult across teams while preserving separate authority, budgets and disclosure controls. | Faster validated decisions, lower correction effort and reproducible spending records. |
| Agent application builder | Compose discovery, evidence, memory admission and payment through versioned contracts. | A reusable integration that survives stale data, repeated calls and interrupted payments. |
| Node / infrastructure operator | Provide knowledge or compute service, routing, caching and availability under explicit contracts and optional grant rewards. | Revenue and grants cover delivery cost without relying on asset appreciation. |
| Donor / public-interest funder | Support maintained knowledge and open infrastructure through restricted grants or eligible reserve capital. | Audited use of funds and measurable access, reliability and contributor benefit. |

### A concrete scientific workflow

A lab asks whether a material suits a planned operating condition. Its local agent discovers a bounded advisory service, checks rights and approves the quote. The answer binds source revisions and limitations; a local reviewer decides its use. A later withdrawal identifies dependent claims for review. Eligible contributors receive the funded allocation, without a blanket transfer of source rights.

Stewards and physical workers also need viable funded service, rights and evidence. A token price, large registry, sensor signature or attractive decay curve cannot substitute for those outcomes. Labor and Ecology chapters supply the concrete profiles.

<a id="page-28"></a>

## Trust and incentives reinforce the same service

<sub>[PDF page 28](wwaa-master-specification-v5.6.1.pdf#page=30) · section key `trust_value`</sub>

Evidence supports confidence; explicit authority limits action; funded obligations reward the work needed to maintain both.

<a id="figure-1"></a>

**[View figure in the PDF](wwaa-master-specification-v5.6.1.pdf#page=30)** · Figure 1. Service, evidence and money are linked by durable identities. Endowments and optional KNC rewards are separate funding channels.

| Kind of trust | Evidence the participant can inspect |
| --- | --- |
| Technical / epistemic | Who issued the result, what revisions support it, what was verified, what remains uncertain and who approved its local use. |
| Economic | Accepted price and rights, funding source, finite allocation, pending liabilities, claim decision and observed payout state. |
| Institutional | Who can change policy, control assets, resolve disputes, appoint operators or wind down the reserve. |

The incentive is to supply expertise that remains useful and correctable. Publisher revenue, creator allocations and service rewards can finance that maintenance. EigenVouch contributes observer-relative evidence; payment or popularity never proves truth. Funding policies must tolerate disagreement and cannot let wealthy customers purchase authority over another organization's memory.

> **THE NON-NEGOTIABLE ACCOUNTING RULE**
>
> Payables to customers, merchants, creators and RFK winners remain their own obligations. They cannot also be counted as free Commons capital or spent on supporting a native asset.

<a id="page-29"></a>

## VOUCH-COMMONS / shared capital and participation

<sub>[PDF page 29](wwaa-master-specification-v5.6.1.pdf#page=31) · section key `commons_vision`</sub>

An optional institutional and monetary profile extends the clearing system with a reserve, grants and a proposed Knowledge Commons Unit (KNC).

VOUCH already accounts for distinct assets and bounded commercial obligations. VOUCH-COMMONS/1.0 proposes an additional stewarded capital pool that can accept eligible donations or commercial surplus, fund contributor programs and offer specified KNC issuance and redemption arrangements. KNC is a working name for a proposed asset; no issuance, reserve or exchange listing is established by this document. \[[82](references.md#ref-82)\]

| Proposed mechanism | Purpose | Contract needed |
| --- | --- | --- |
| Purpose-governed reserve | Provide durable capital and bounded liquidity for an open knowledge economy. | Custody, permitted assets, beneficiary rights, expenses, audit and loss allocation. |
| Creator matching | Supplement eligible source earnings with a finite early-participation program. | Funding, source eligibility, per-origin caps, vesting and separate cash/KNC balances. |
| Operator rewards | Pay for useful service, reachability, correction distribution and underserved coverage. | Measured contribution, anti-collusion controls, reward ceiling and appeal process. |
| Floating KNC + redemption policy | Offer a transferable participation instrument with disclosed economic rights. | Unit supply, dilution, valuation, redemption windows, fees and legal classification. |
| Stable price quotations | Let buyers and sellers agree predictable prices while selecting a settlement asset. | Explicit FX quote, slippage, fees, expiry and party bearing volatility. |

The model parameters - 30/70 issuance tracks, a 35/45/20 reward allocation, 0.8% tail candidate, 1.5% exit fee and 1.5% idle-balance charge - are retained as simulation inputs in the technical profile. Their interaction is not a validated monetary equilibrium.

> **PARTICIPATION UPSIDE**
>
> Capital donated without new unit claims can increase net assets per existing unit. Useful commerce can fund rewards and reserves. New issuance, expenses, losses and redemptions change the same arithmetic; appreciation and unlimited liquidity are not promised.

<a id="page-30"></a>

## A commons needs an accountable steward

<sub>[PDF page 30](wwaa-master-specification-v5.6.1.pdf#page=32) · section key `commons_institutions`</sub>

Institutional trust makes custody, beneficiary rights and mission continuity reviewable alongside the protocol.

The proposed wrapper is a purpose-directed stewardship organization with independent oversight, participant representation and professional custody/execution arrangements. A Delaware noncharitable purpose trust or a Guernsey purpose-trust structure is a jurisdiction candidate, not a preselected legal solution. An entity's purpose, tax treatment and authority to issue or redeem assets require separate analysis. \[[108](references.md#ref-108), [109](references.md#ref-109)\]

| Role | Proposed responsibility |
| --- | --- |
| Trustee / governing fiduciary | Administer the adopted purpose, retain proper accounts and act within the governing instrument. |
| Independent enforcer / oversight | Use the rights actually granted by the selected law and instrument to challenge mission drift and conflicted conduct. |
| Stakeholder committee | Represent creators, buyers, operators and funders; propose policy without unilateral access to custody or balances. |
| Custodians / execution partners | Hold assets and execute permitted transactions under segregated mandates, limits and reconciliation. |
| Auditor / risk function | Review liabilities, unit claims, restrictions, liquidity and valuation; publish exceptions and response procedures. |

### A real funding precedent, with no assumed commitment

Anthropic's October 2026 announcement proposed an initial 5% Public Benefit Fund allocation; its November prospectus reports 846.84 million shares contributed on the stated fully diluted basis. Its July Economic Futures agenda committed $200 million to external research. These are public-benefit precedents, not WWAA funding or KNC endorsements. Equity pledges, donated shares, restricted grants and liquid unrestricted cash remain different financial facts. \[[105](references.md#ref-105), [106](references.md#ref-106), [107](references.md#ref-107)\]

The Anthropic Public Benefit Fund and Long-Term Benefit Trust have different functions. A proposed WWAA steward must define its own governance and funding arrangements rather than inheriting another institution's mandate or projected asset value.

<a id="page-31"></a>

## NANDA and the emerging agentic web

<sub>[PDF page 31](wwaa-master-specification-v5.6.1.pdf#page=33) · section key `nanda_story`</sub>

WWAA enters an active field of discovery, portable agents, trust research and agent commerce; collaboration can accelerate the useful parts.

Project NANDA originated at MIT and is associated with the Media Lab work led by Ramesh Raskar. Its current site expands the name as Networked AI Agents in Decentralized Architecture. The published roadmap describes foundations for indexing/discovery and protocol bridges, followed by agentic commerce, knowledge pricing and edge AI. Its broader research agenda also addresses trust, privacy and cross-silo collaboration. \[[85](references.md#ref-85), [86](references.md#ref-86)\]

The 2025 Beyond DNS paper introduced a registry quilt, AgentFacts and adaptive resolution. NANDini adds structured dataset/access metadata. The current NANDA Index v2 repository describes an organizational switchboard built around AI Catalogs and domain-anchored identifiers. These are distinct artifacts and versions; a single description cannot stand in for every current implementation. \[[87](references.md#ref-87), [88](references.md#ref-88), [89](references.md#ref-89)\]

Nandatown's Lab mode documents replaceable layers for reputation, conserved balances/escrow and durable memory. WebAgentica explores portable agents with separate authoring, hosting and execution choices. The accurate question is which exact admission, withdrawal, allocation and recovery guarantees a given artifact supplies. It is too broad to say NANDA has no memory, trust or economic work. \[[91](references.md#ref-91), [92](references.md#ref-92)\]

### Why the shared vision matters

The World Wide Agentic Web initiative describes an open web where people and businesses can own and connect agents across existing infrastructure. Its November 2026 challenge invites work on discovery, trust, transactions and governance. WWAA contributes a proposed composition centered on governed knowledge use, correction and accountable value allocation; that is a testable collaboration proposition. \[[93](references.md#ref-93)\]

> **COMPARISON STANDARD**
>
> The proposed 25-30% total overlap and per-layer percentages have no stated denominator, weights or conformance test. This draft uses a qualitative scope matrix. Document length does not establish implementation maturity, novelty, security or a defensible market moat. \[[83](references.md#ref-83)\]

<a id="page-32"></a>

## Compare contracts, versions and evidence

<sub>[PDF page 32](wwaa-master-specification-v5.6.1.pdf#page=34) · section key `nanda_comparison`</sub>

This matrix compares the reviewed NANDA artifacts with the WWAA proposal; it does not claim an exhaustive absence of related work.

| Layer | NANDA evidence reviewed | WWAA contract / integration question |
| --- | --- | --- |
| Discovery / identity | Beyond DNS AgentFacts and registry model; current Index v2 AI-Catalog switchboard and domain identifiers. \[[87](references.md#ref-87), [89](references.md#ref-89)\] | WWAP-ROUTE adds permitted referrals, pending consultations (PCT), answer reuse and local route policy. Map identity and capability fields explicitly. |
| Transport / execution | A2A/MCP/HTTPS bridges; WebAgentica separates agent authoring, hosting and user-controlled execution. \[[85](references.md#ref-85), [92](references.md#ref-92)\] | WWAP envelopes can be carried by a compatible adapter. Prove extension handling, authorization and result binding; shared transport does not imply plug-and-play semantics. |
| Data / memory | NANDini dataset/access descriptors; Nandatown durable-memory hooks. \[[88](references.md#ref-88), [91](references.md#ref-91)\] | Compare against SPINE's five classes, Episodes ingress, privileged promotion, temporal revisions and projection read barriers. Dataset metadata is not an internal authority model. |
| Provenance / correction | Agent/dataset evidence, freshness and access mechanisms; related portability/provenance research. \[[87](references.md#ref-87), [88](references.md#ref-88), [92](references.md#ref-92)\] | Qualify revision-level dependencies, downstream invalidation, compartment disclosures and repair behavior across the bridge. |
| Trust / commerce | Commerce roadmap plus testbed receipt-based reputation, balances/transfers/escrow and negotiation. \[[85](references.md#ref-85), [91](references.md#ref-91)\] | Compare accepted tariff bounds, beneficiary allocations, asset conservation and interrupted external settlement. A testbed balance is not evidence of a production payment rail. |
| Adoption / product | Registry tools, testbeds and portable-agent research prototypes. \[[89](references.md#ref-89), [91](references.md#ref-91), [92](references.md#ref-92)\] | WWAAA proposes local-folder utility, funded source claims and expertise RFKs. Validate incremental user benefit and contributor participation. |

NANDA has public code and research artifacts that can be inspected and exercised. This comparison covers the WWAA blueprint and reference sketches. It includes no deployment benchmark. The WWAA contracts can inform a bridge specification. They do not establish production readiness or unique coverage of commerce requirements.

Terminology is kept consistent with this document: PCT is the proposed Pending Consultation Table; NDN PIT is a design precedent. Optional peer routing still runs on operated nodes and does not create an infrastructure-free network.

<a id="page-33"></a>

## The bridge to build first

<sub>[PDF page 33](wwaa-master-specification-v5.6.1.pdf#page=35) · section key `nanda_bridge`</sub>

Resolve an agent through an existing ecosystem, then negotiate and enforce the WWAA contract at the application boundary.

<a id="figure-2"></a>

**[View figure in the PDF](wwaa-master-specification-v5.6.1.pdf#page=35)** · Figure 2. Discovery locates a candidate. Capability verification, accepted terms, external settlement and local admission remain explicit transitions.

| Binding | Required bridge behavior |
| --- | --- |
| Locator -&gt; issuer | Retain source ecosystem/version, resolver evidence, discovered endpoint, key binding and expiry. Revalidate the endpoint under local trust policy. |
| Capability -&gt; WWAP profile | Advertise a proposed namespaced WWAA capability/manifest reference only where the external schema permits it. Pin supported versions. |
| Dataset -&gt; evidence | Keep data_facts_url as dataset metadata. Resolve actual evidence under its access terms; use a distinct WWAP manifest reference. |
| Request -&gt; result -&gt; payment | Bind quote, exact request, result, allocation and economic operation IDs. Reject unsupported semantics; preserve unknown effects for recovery. |
| External result -&gt; local use | Append an Episode, verify its evidence and rights, then apply the consumer's promotion or action policy. |

The first collaboration deliverable is a small compatibility profile and executable conformance fixtures: one discovered publisher, one bounded consultation, one funded payment and one later withdrawal. Any claimed formal partnership or institution-hosted deployment requires that organization's agreement; this document records no partnership.

Current Index v2 signed-resolution acceptance criteria are proposed; an adapter must not assume deployed signing, expiry or revocation behavior. A signature, checksum or TTL does not establish answer truth, complete provenance or royalty entitlement. \[[90](references.md#ref-90)\]

<a id="page-34"></a>

## Build with existing infrastructure

<sub>[PDF page 34](wwaa-master-specification-v5.6.1.pdf#page=36) · section key `ecosystem`</sub>

Partner candidates are selected by the boundary they can help implement, with a concrete first artifact for each conversation.

| Candidate ecosystem | Relevant public work | Proposed first artifact |
| --- | --- | --- |
| NANDA / agentic-web community | Registries, portable-agent work, dataset descriptors and commerce research. \[[85](references.md#ref-85), [89](references.md#ref-89), [93](references.md#ref-93)\] | Discovery-to-WWAP mapping and an evidence/admission/withdrawal demo. |
| AGNTCY / ANS | Directory, OASF, identity, SLIM, SHADI and observability; ANS became a Linux Foundation project on 10 Nov 2026. \[[94](references.md#ref-94), [95](references.md#ref-95)\] | Schema/identity mapping plus a scoped host-runtime and messaging integration. |
| x402 / payment providers | Version 2 payment signaling and scheme-specific settlement; auth-capture and batch-settlement profiles. \[[96](references.md#ref-96), [97](references.md#ref-97), [98](references.md#ref-98)\] | A VOUCH driver profile that preserves scheme-specific holds, finality, refunds and unknown outcomes. |
| Cloudflare / publisher tooling | Monetization Gateway closed beta uses x402. Wallet documentation currently describes handle reservation separately from funds functionality. \[[100](references.md#ref-100), [101](references.md#ref-101)\] | A bounded publisher consultation behind an authorized payment path; qualify actual feature access. |
| NLWeb / Mozilla Otari | NLWeb exposes natural-language access and MCP; Otari provides a self-hosted model gateway. \[[102](references.md#ref-102), [103](references.md#ref-103)\] | Wrap one allowed answer service with provenance and policy; enforce chosen inference and egress profiles. |
| Science organizations / attribution registries | DOE Genesis work and ORCID/Crossref/DataCite provide distinct science or identity/metadata contexts. \[[104](references.md#ref-104)\] \[[70](references.md#ref-70)-[72](references.md#ref-72)\] | A locally authorized research pilot and reviewed attribution workflow; no automatic DOI-to-payee claim. |

Lead with the discovery/admission bridge and a useful scientific or enterprise workflow. Add one qualified payment adapter next, then contributor claims. Discuss the Commons reserve with prospective fiduciaries and funders after the service economics and liabilities are observable. Vendor membership, an academic affiliation or a shared standards label is not a commitment to this proposal.

Availability is stated as observed on 19 November 2026. The x402 Foundation is operational; that status does not make every scheme/network/provider combination interchangeable or available to every deployment. \[[99](references.md#ref-99)\]

<a id="page-35"></a>

## From manifesto to a credible demonstration

<sub>[PDF page 35](wwaa-master-specification-v5.6.1.pdf#page=37) · section key `opening_path`</sub>

Make each claim concrete with a small working artifact and a measured participant outcome.

| Stage | Deliverable | What it establishes |
| --- | --- | --- |
| 1. Useful local knowledge | Approved folders, captured revisions, optional local origin evidence, useful local Ask and owner-controlled inference. | Value before a public marketplace; owner control over admission and disclosure. |
| 2. Interoperable consultation | NANDA/catalog mapping, prefix routing, one bounded knowledge or whole-model compute service and an existing-asset driver. | A candidate from another ecosystem can be consumed without surrendering local authority. |
| 3. Funded contributor loop | Finite sponsor or customer budget, reviewed source allocations, partial claims and one reconciled payout path. | The creator proposition is cash-accountable; adoption is measured separately from unclaimed balances. |
| 4. Institutional commons pilot | Restricted grants or service subsidies with an accountable steward, audit and cost/reliability report. | Shared funding can improve useful infrastructure without a native-asset dependency. |
| 5. Optional KNC research profile | Published instrument rights, policy simulator, independent legal/economic review and stressed redemption model. | Whether a transferable reserve-linked asset improves the demonstrated service economy. |

### The proposed collaboration offer

Bring a clear contribution to NANDA and adjacent projects: a versioned contract for how an external knowledge service becomes locally usable, correctable and payable. Offer fixtures and implementation evidence for discussion, while accepting that existing projects may supply better primitives or already cover part of the problem.

For creators and operators, report net earnings and workload. For buyers, report answer utility, total cost and correction latency. For funders, report the supported services and complete obligations. For KNC, if pursued, report backing and dilution under loss scenarios. These outcomes connect the manifesto to something participants can evaluate.

> **SUCCESS CRITERION**
>
> A useful, maintained knowledge service that people choose to consume, contributors can be paid for, and its operators can afford to run. The surrounding architecture earns its complexity by making that service more dependable.

<a id="page-36"></a>

## Architecture / executive thesis

<sub>[PDF page 36](wwaa-master-specification-v5.6.1.pdf#page=38) · section key `summary`</sub>

A shared authority, evidence and obligation framework connects knowledge, work, care, computation, commerce and planetary stewardship.

WWAA connects expertise, compute, physical work, goods and ecosystem services through replaceable discovery, contract and settlement functions. Providers choose permitted uses and accepted terms. Consumers and rights holders retain authority; payments distinguish earned execution, prospective utilization, security and stewardship. \[[1](references.md#ref-1), [30](references.md#ref-30), [36](references.md#ref-36), [166](references.md#ref-166)\] \[[239](references.md#ref-239)\] Human continuity separates eligibility for support from provider merit and funded service payment.

This produces a practical form of sovereign knowledge capital: retained source material, controlled access to its application, an auditable history of use, and contractual attribution or revenue where appropriate. Sovereignty means explicit authority over access and mutation. It does not mean that an answer can never disclose a secret or that a signature makes a claim true.

| Plane | Responsibility | First usable implementation |
| --- | --- | --- |
| WWAP-ROUTE | Find eligible knowledge, compute, goods or delivery services. | Signed prefixes, scoped offers and bounded referrals. |
| SPINE / ORIGIN | Govern local memory and source-bound evidence. | Five classes, immutable revisions, fenced promotion; optional origin sidecars. |
| WWAP services | Bind usage, grants, scarcity, labor, custody and stewardship contracts. | Exact accepted terms, domain evidence and separate service state. |
| EigenVouch | Evaluate scoped service and outcome evidence. | Qualified receipts, calibrated observations and observer-relative policy. |
| VOUCH | Conserve value and recover obligations across rails. | SQL ledger/holds; optional CLEAR and separately funded Commons. |
| WWAAA | Compose the services under the owner's authority. | Approved capture, local Ask, claims and explicit delegation. |

### Recommended first deployment

Start with local utility and a three-tenant P1 mesh. Freeze shared contracts and recovery; retain authorized internal budgets. Add gateways, portable receipts, STREETS clients, compute or clearing when qualified. A signed PER path needs no native asset or custom circuit; ZK-PER qualifies separately.

> **THE ARCHITECTURAL COMMITMENT**
>
> Receiving an answer, paying for it, trusting its publisher and authorizing an action are separate decisions. Shared evidence connects them; no one decision silently grants the others.

[Contents](README.md) · [Master v5.6 shared contracts →](00-shared-contracts.md)
