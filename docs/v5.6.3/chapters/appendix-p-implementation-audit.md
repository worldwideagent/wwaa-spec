---

# Appendix P — Implementation audit

[← Appendix O — Commerce and logistics contracts](appendix-o-commerce-and-logistics-contracts.md#page-549) · [Contents](README.md#contents) · [Appendix Q — Rights contracts →](appendix-q-rights-contracts.md#page-565)

<a id="page-553"></a>

## Appendix P.1 / implementation review

<sub>[PDF page 553](../wwaa-master-specification-v5.6.3.pdf#page=630) · section key `agent_handoff`</sub>

**Proposed v5.6.1 application** · [553a / Trace one operation across owners](#page-553a)

Start with a declared capability and the actual owners needed to implement it. Keep each claim traceable to a rule, an observable outcome and a recovery path.

| Scope | Required behavior |
| --- | --- |
| Scope | Name the edition, wire profiles, authoritative owner and permitted effects. Mark every example, measurement and research result with its scope. |
| Contracts | Map stable Section keys and normative IDs to modules, records, versioned schemas and compatibility tests. Retain original signed terms across upgrades. |
| Boundaries | Draw the calls between independent journals. Mark the point where a worker may have sent an irreversible command and lost the response. |
| Accounting | Reconcile quantities per asset, reservations, funding and surviving liabilities. Include disputed amounts and partial reversals. |
| Recovery | Record who may query, repeat, cancel, compensate and replace. Test restarts and failover with old messages still in transit. |
| Evidence | Return reproducible fixtures and unresolved blockers. Keep private information and signing material out of public examples. |

> **REVIEW OUTPUT**
>
> Maintain a requirements matrix, owner map, decision log and staged rollout. Treat missing evidence as a release blocker for the affected capability.

Use CORE-01–100, DEC-01–226 and the applicable profile rules. Chapter 40 adds the closure evidence and successor tests.

---

<a id="page-553a"></a>

## Trace one operation across owners

<sub>Proposed v5.6.1 · Appendix P / Implementation audit · [Folio 553a](../wwaa-master-specification-v5.6.3.pdf#page=631) · section key `v561_553a`</sub>

### P.13 / CORE-101 application and audit method

Start with one supported operation. Walk its real transitions, including delayed messages, operator actions, background queues, external adapters, offline rights and restore paths. A machine inventory helps find dependencies. A reviewer MUST reconcile it with the code and the owners who can actually produce each effect.

### Draw the boundary

Assign a stable interaction ID. Record versions, capabilities, trust domains, operation and resource keys, authoritative state, external dependencies, every writer and the last point an effect can be stopped. Mark assumptions about time, ordering, finality, durability, availability, faults and operator powers. Identify shared limits even when different APIs name them differently.

### State what must survive

Name each local and end-to-end invariant once with its enforcing owner. For each dependency record the offered property, the relying transition, accepted evidence, scope, expiry or causal boundary, point-of-use test and remedy if the property fails. Trace races with an independent owner. Explain why simultaneous reliance cannot exceed a shared limit. Document which actions remain available.

### Exercise the dependency

Produce a permitted trace, a trace that should be refused, a competing order and a recovery from durable state. Include duplicate delivery, lost replies, changed bindings, stale credentials or writers, incomplete evidence, contradictory reports and interruption on both sides of commit when applicable. Record the expected and observed state for each authority. Use synthetic, non-sensitive inputs.

> The interaction register in composition/register.json is the implementation index. CMP-SPINE-001 and CMP-COMMERCE-001 identify the worked cases. JNY-01 through JNY-07 follow multi-profile journeys. The index cannot redefine a charter or owner invariant.

Related folios · [37a](00-shared-contracts.md#page-37a) · [38a](00-shared-contracts.md#page-38a) · [39a](00-shared-contracts.md#page-39a) · [51a](00-shared-contracts.md#page-51a) · [93a](00-shared-contracts.md#page-93a) · [553](#page-553) · [554](#page-554) · [555](#page-555) · [557](#page-557) · [558](#page-558) · [564](#page-564) · [558a](#page-558a)

[Release notes](https://github.com/worldwideagent/wwaa-spec/blob/883172921d555d7c9c12002237cd92ab3a8e4e06/docs/v5.6.1/RELEASE.md) · [Rebuild and check](https://github.com/worldwideagent/wwaa-spec/blob/883172921d555d7c9c12002237cd92ab3a8e4e06/docs/v5.6.1/BUILD.md) · [Public input audit](https://github.com/worldwideagent/wwaa-spec/blob/883172921d555d7c9c12002237cd92ab3a8e4e06/docs/v5.6.1/BASELINE.md) · [Interaction register](https://github.com/worldwideagent/wwaa-spec/blob/883172921d555d7c9c12002237cd92ab3a8e4e06/composition/README.md)


---


<a id="page-553c"></a>

[Folio 553c](../wwaa-master-specification-v5.6.3.pdf#page=632) · [Insert index](README.md#review-index)

# What can the next participant rely on?

**Proposed CORE-103 application guide.** This map follows the 28 interactions in the [composition register](../../../composition/interactions.psv), in register order. It samples paths across the [deployment bundles](00-shared-contracts.md#page-39a). Each row asks one question at a particular boundary. The register cannot qualify a product or anticipate every combination.

Start with the [owner of the fact](00-shared-contracts.md#page-38a) and the exact consequence another owner proposes. Keep the issuer's statement separate from the consumer's decision to use it, as in [epistemic double-entry](01-concept-and-architecture.md#page-98). A fact good enough to show a draft may be insufficient to authorize payment. The same evidence can support one claim and contradict another.

<a id="553c-registered-interactions"></a>

## Registered interactions

The third column gives examples of evidence for the stated claim, assuming the named owners, accepted terms, authenticated bindings, coverage, freshness and fault assumptions hold. Apply the relevant profile's full conditions and [Temporal Standing](00-shared-contracts.md#page-37d) before each new effect. Read the final column alongside the agreed [uncertainty and recovery plan](00-shared-contracts.md#page-39b). None of these examples requires a public evidence archive, common database or single reviewer. The links point to folios in the v5.6.2 review master.

| Topic | Claim and accountable authority | Evidence under the accepted terms | Limit or exposure | Recovery or next decision |
| --- | --- | --- | --- | --- |
| COMMERCE | The choice owner can [replace this slice](40-commerce-closure-and-replacement.md#page-728) | Order, inventory and payment owners cover every effective delegation. The need, terms, capacity and budget remain current | One signed cancellation leaves other obligations open | Keep outstanding exposure. Reconcile each owner, admit one successor and recheck before dispatch |
| SPINE | The local admission owner can [promote this revision](02-memory-and-provenance.md#page-102a) | Exact parents, policy and head still match at promotion. The projection covers the required contiguous history | An authentic source can have been withdrawn during evaluation | Guard dependent reads, repair gaps and reassess against the current source |
| ROYALTY | The royalty owner owes one share for an [eligible use](11-utilization-and-systemic-economics.md#page-178a) | Metered event, applicable rights, pinned acyclic lineage, distinct ancestors and a funded allocation in the same asset | Two paths to one parent do not earn two shares. Later withdrawal leaves accrued payables | Isolate disputed paths and reconcile the original use and beneficiary |
| RIGHTS | The publisher or grant issuer can [issue this seat](06-information-scarcity-and-supply.md#page-131) | Unconsumed capacity, accepted quote, audience, rights and embargo conditions checked at issue | A cached reply proves neither available supply nor continuing permission to disclose | Retain surviving grants. Recheck before delivery and account for every uncertain seat |
| ROUTE | The forwarding owner may [contact this destination](21-cooperative-compute.md#page-279a) | Current endpoint and authority, tenant, audience, metadata scope, purpose and forwarding bounds | A sponsored listing cannot authorize a changed recipient or purchase | Isolate stale results and obtain a permitted route or new consent |
| WORKFLOW | The principal's broker can [launch this action](35-from-a-bounded-workflow-to-the-mesh.md#page-446) | Bound intent, authorized procedure, remaining budget, input rights and disclosure scope for this tool | A model verdict or approved primary path cannot authorize an unapproved fallback | Preserve the draft. Seek scoped authority for the fallback and reconcile any earlier launch |
| COMPUTE | The scheduler and verifier accept [one unit of work](21-cooperative-compute.md#page-278) | Job, active lease, permitted inputs and outputs, metered unit, acceptance predicate and treatment of prior workers | A partial stream neither proves the whole job nor settles a duplicate worker claim | Keep accepted units, fence superseded work and reconcile only contested units |

<a id="page-553d"></a>

[Folio 553d](../wwaa-master-specification-v5.6.3.pdf#page=633) · [Insert index](README.md#review-index)

| Topic | Claim and accountable authority | Evidence under the accepted terms | Limit or exposure | Recovery or next decision |
| --- | --- | --- | --- | --- |
| CLEAR | The obligation owner can [retire this debt](08-multilateral-obligation-clearing.md#page-151) | Mature consented obligation, exact asset and participants, authoritative round decision, balanced postings and funded residue | Preparation or one party's timeout cannot establish global settlement | Keep prepared amounts reserved. Recover the original round and reconcile postings once |
| HOLD | The funding owner can [continue a protected claim](39-conserved-decay-and-protected-commitments.md#page-505a) | Exact indexed lots, distinct liens, carry, fee intervals, dispute cover and remaining funded horizon | A face amount alone cannot show backing. Cover pledged elsewhere remains occupied | Preserve the claim, report shortfall and require authorized funding for continuation |
| TRUST | An observer can [rank this service for this purpose](17-trust-and-outcome-evidence.md#page-238) | Eligible outcomes, common origins and aliases accounted for, subsidy provenance and an observer-specific budget | Rank grants no adjudication power. Repeated identities can share one funding source | Remove correlated contributions, recalculate and route disputes to their own authority |
| BORDER | The enterprise can [allocate internal surplus](16-pricing-and-abuse-controls.md#page-233a) | External creditors, prior payables, reserves and restrictions reconciled before applying the internal policy | A payroll or treasury decision cannot extinguish an external obligation | Retain the external reserve through cutover or insolvency. Share only permitted settlement evidence |
| EXIT | A recipient can rely on a [portable historical claim](14-portable-execution-evidence.md#page-207) | Recoverable package, verified issuance, covered epochs, status and permission to present for this audience and purpose. For a rate or a sample, also a complete list of the eligible operations under the original inclusion rule, kept by someone other than the presenter | A valid past result confers no current access, credit or employment entitlement | Preserve earned rights, recover missing evidence and reacquire disclosure authority as needed |
| ATTEST | The issuer warrants an [in-scope verification event](33-scoped-attestations-and-community-policy.md#page-408) | Predicate, event time, original warranty schedule, covered fault, filing window and remaining bond checked by the reviewer | A later key theft alone cannot establish negligent signing. Renewal need not extend prior cover | Preserve timely claims. Check new admissions and any remedy separately |
| CLIENT | A new writer may [use a delegated slot](32-continuous-mesh-and-streets.md#page-391a) | Current allocation and epoch plus disjoint rights or effective fences and reconciliation of prior use at all final owners | A restored journal can contain rights already consumed offline | Retain both histories. Activate only the provably available portion |
| BRANCH | The destination can [consume this ancestor allocation](34-fork-conservation-and-inter-branch-continuity.md#page-425) | Source reservation, exclusive slice, branch context, transfer identity and a single destination credit under agreed finality | An absent destination record cannot exclude late redemption | Preserve the source lock until authoritative use, enforced non-use or confirmed return is established |
| CUSTODY | A carrier can [record possession for one leg](27-planetary-stewardship-and-resources.md#page-335a) | Item, current holder, authorized handoff, leg and ordered observations agree | Possession cannot settle disputed condition, title or fault | Keep conflicting reports, obtain an authorized inspection and decide remedies separately |
| PHYSICAL | The installer and meter establish [active service for this interval](23-labor-and-physical-execution.md#page-299) | Installation identity, task acceptance, applicable measurements and inspection, use interval and replacement history | Past use survives replacement. Permission to reuse training data requires a separate grant | End old accrual, preserve wages and prior warranty claims, then review disputed causes |

<a id="page-553e"></a>

[Folio 553e](../wwaa-master-specification-v5.6.3.pdf#page=634) · [Insert index](README.md#review-index)

| Topic | Claim and accountable authority | Evidence under the accepted terms | Limit or exposure | Recovery or next decision |
| --- | --- | --- | --- | --- |
| CARE | The programme and disburser can [pay for one authorized service](25-eligibility-and-enduring-support.md#page-317) | Eligibility at the relevant time, consent, qualified provider, covered unit, delivery evidence and funding | An eligibility finding cannot certify delivery. A payment dispute does not cancel continuity duties | Protect the case and prior reserve. Invoke the agreed assisted route for continuing support |
| STEWARDSHIP | The custodian and reviewer can [release a recovery bond slice](27-planetary-stewardship-and-resources.md#page-335) | Lot lineage, consumed inputs, target mass and grade, measurement uncertainty, surviving liens and prior releases | A sensor alert alone cannot establish liability. Recombination cannot create more recoverable mass | Quarantine the disputed quantity, preserve other claims and arrange independent review |
| ARCHIVE | The custodian can [supply the permitted evidence](32-continuous-mesh-and-streets.md#page-387) | Verified retrieval, usable decoding and keys, scoped access and a valid review window | A digest cannot supply missing bytes. Missing evidence cannot establish misconduct or innocence | Recover an authorized replica or report the gap. Retain appeal and remedy identity |
| IDENTITY | The policy owner authorizes [this signer and channel now](37-mathematical-models-and-verification.md#page-475a) | Applicable policy epoch, device status, approved suite, exact recipient, purpose and current delegation | A valid historical signature grants no fallback authority when a signer goes offline | Retain the original verification context. Require the authorized recovery or reissue path |
| MIGRATION | The deployment owner can [activate a successor writer](32-continuous-mesh-and-streets.md#page-391a) | Compatible terms, authoritative checkpoints, complete pending work and balances, current epoch and exclusion of old writers | A restored replica or newer version alone cannot clear prior obligations | Limit affected operations to inspection and repair until cutover evidence is complete |
| GATEWAY | The principal authorizes [this compute request at this origin](00-shared-contracts.md#page-41) | Pinned origin, domain, genesis, epoch, bound request and durable recovery handle before send | A configured endpoint or proxy response cannot transfer authority to a different service | Refuse mismatches. Retain read access to the original operation and seek any new approval |
| OPENSTAY | The fixture operator can [display a local booking outcome](40-commerce-closure-and-replacement.md#page-747a) | Bound action and stored order, capacity and test-credit decisions under the demonstrated clock and restart assumptions | One operator simulating three roles cannot establish independent rail closure | Display pending status, retain test exposure and obtain original decisions before replacing the stay |
| RECONCILE | The original owner can [report status](40-commerce-closure-and-replacement.md#page-734a) | Authenticated read for the same account, operation and intent with no execution capability on that path | A missing record cannot rule out delayed submission or justify resending | Keep exposure, continue scoped lookup or invoke the agreed assistance procedure |
| RACE | The payment owner establishes [which instruction won](40-commerce-closure-and-replacement.md#page-735a) | Durable ordering of all capture and void paths for the same hold, aliases and slice, plus any linked reversal | A pending void leaves capture possible. A payment result alone cannot authorize a new stay | Reconcile fees and surviving charges, join other owner decisions, then compete for one successor generation |
| TENANT | The memory authority can [adopt a recovered journal](00-shared-contracts.md#page-41) | Account binding under the writer lock, exact stream position and trusted external checkpoint for legacy adoption | Internal consistency alone cannot distinguish an intact journal from a different account's history | Preserve the original, verify tenant and decision context and repair gaps before use |
| LOCAL | A broker can [adjust this local reservation](00-shared-contracts.md#page-42) | One final provider controls all relevant effects and enforces its bound disposition across retries. The broker serializes the adjustment | Contradictory authentic results invalidate simple reliance. An in-memory test gives no restart assurance | Preserve both results, account for exposure and seek supervised reconciliation |


<a id="page-553f"></a>

[Folio 553f](../wwaa-master-specification-v5.6.3.pdf#page=635) · [Insert index](README.md#review-index)

<a id="553c-additional-decisions-across-profiles"></a>

## Additional decisions across profiles

These decisions share the same duties. They have no new register identifier or implied test result.

- **Scientific withdrawal and SPINE-ORIGIN.** An origin reviewer can establish that a particular artifact was committed by a particular time. Similarity alone may support investigation. Neither establishes authorship, permission or scientific validity. Retain the decision-time view and any dissent. Re-evaluate affected derivatives under the withdrawal's effective scope and preserve earlier obligations. See [origin evidence](03-origin-evidence-and-attribution.md#page-106) and [downstream repair](02-memory-and-provenance.md#page-105a).
- **WWAAA and STREETS.** The client can display a remote proposal as untrusted data. The authorized broker owns the approval surface. A claimant demonstrating current domain control still needs evidence tying it to each historical allocation before a beneficiary can collect. Keep disputed amounts under their accepted disposition rules. See [creator claims](28-wwaaa-edge-application.md#page-348) and [terminal integrity](32-continuous-mesh-and-streets.md#page-383).
- **Finance and the economic observatory.** Replaying a dated forecast against independently resolved outcomes can establish a score for that sample. Only a separate mandate can authorize a trade. A liquidity observer can report a scoped, reproducible cut. Missing owner positions require a reasoned stop. Neither result changes issuance, Epoch-0 rates, balances or protected funds. See [FINANCE-EVAL](18-finance-evaluation-profile.md#page-253) and [LIQ-023](appendix-j-commons-and-interoperability-contracts.md#page-531b).
- **Disputes, bonds and privacy.** A reviewer may decide a scoped contract question from authorized evidence. A unanimous panel cannot supply a missing payment decision. If the agreed evidence cannot support fair challenge under the privacy ceiling, withhold the adverse action. Preserve the accepted appeal route without silently opening raw evidence. Check remaining cover before a separate enforcing owner applies a remedy. See [review procedure](32-continuous-mesh-and-streets.md#page-395a) and [appeals](32-continuous-mesh-and-streets.md#page-395).
- **Migration of an external right.** The register's MIGRATION scenario tests technical cutover. Its [MIG-001 reference](appendix-w-voluntary-migration-contracts.md#page-583) addresses an instrument under a particular jurisdiction. A registrar’s determination, consent, transfer of custody and bank settlement can require different authorities. Keep each uncertain effect open under its own identity. A successful software migration establishes none of them.


<a id="page-553g"></a>

[Folio 553g](../wwaa-master-specification-v5.6.3.pdf#page=636) · [Insert index](README.md#review-index)

<a id="553c-one-test-that-crosses-five-rows"></a>

## One test that crosses five rows

Authorize one paid consultation. Accept the answer under a grant, record a single eligible use and prepare its upstream payable. Then withdraw the underlying source while a corrected answer is queued for release. Delay the clearing decision and deliver the original use receipt twice.

1. **SPINE and RIGHTS** retain the earlier decision and block release if the accepted grant requires current source eligibility. The correction needs its own applicable rights.
2. **WORKFLOW** rechecks release at the last controllable handoff. If a copy escaped, reconcile with the recipient or final publisher. Queue deletion cannot prove non-delivery.
3. **ROYALTY and CLEAR** retain the earned share once. The clearing participant keeps its prepared amount reserved until the original round resolves. A blocked release cannot supply the missing clearing decision.

Inspect the publisher's actual release history, the recipient's permitted observations and each ledger's durable records. A duplicate accrual, unauthorized release or silent retirement of the payable contradicts the claim. If the observer cannot see the relevant final delivery path, report that gap.

The [controlled model](../../../composition/test_reliance_withdrawal.py) starts with the first use already funded. Run `python3 -B composition/test_reliance_withdrawal.py -q` from the repository root. It checks 360 distinct event orders, including two deliveries of the same receipt. Exactly 60 permit publication because the correction grant arrives before the attempt and the withdrawal comes later. An observer checks all 2,160 prefixes and detects three injected faults on a witness schedule. The exercise assumes complete snapshots and a known order. It supplies no evidence about a deployment or a separate operator.

---


---


<a id="page-553h"></a>

[Folio 553h](../wwaa-master-specification-v5.6.3.pdf#page=637) · [Insert index](README.md#review-index)

# What evidence shows, for each consequence

**23 December 2026 · Review material for the integration candidate.** This page supports [proposed CORE-102](00-shared-contracts.md#page-37d). It adds no requirement. The findings behind it are in the [review](../../../composition/REVIEW-2026-12-23.md).

A hotel receiver found that a room was closed, booked it anyway and signed the booking. The signature was valid. A guest who only checks signatures would have accepted a booking that nobody was allowed to make. This page says what else to ask, and when the answer can be good enough.

<a id="553h-five-questions-that-one-signature-does-not-answer"></a>

## Five questions that one signature does not answer

| Question | Can be answered by | Not answered by |
| --- | --- | --- |
| Who said it? | Signature and a key confirmed in advance | A name inside the message |
| Was the effect allowed when it happened? | The owner of the last step checks standing and commits in one inseparable step. An observer sees the condition and the effect in order | An earlier approval, or a signature on the result |
| Did it happen? | The owner's own record, and somebody who sees the effect without that owner | A confirmation from a queue, an HTTP status or silence |
| Was it the right one? | Comparison with the bound owner, unit, amount and terms | A count, or "done" |
| Is this enough to rely on? | The parties decide before they start, for each consequence | The protocol or the executing party alone |

<a id="553h-when-wwaa-can-establish-a-correct-consequence"></a>

## When WWAA can establish a correct consequence

An authorized consequence can be shown to have happened correctly, and only within its scope, when all of the following hold.

1. **It was bound beforehand.** The parties fixed who may cause what, to which unit, up to which amount, under which conditions and from which sources these are read (TS-01).
2. **One owner controls the last step.** That owner checks the conditions and commits the effect so that nothing can come between the two. Every other way to the same effect passes through that owner or is excluded (TS-03, TS-06, CLS-008).
3. **Somebody else can see the result.** This can be the party that relies on it, a second owner whose own record has to match, or an observer whom the relying party chose (TS-07, TS-08).
4. **That observer sees the condition as well as the effect, and in which order.** Otherwise only the effect is shown, and not that it was allowed.
5. **At least one of those who would have to lie together does not.** If the owner and every observer work together, no signature reveals it.

None of this needs trust in everybody. It names the few on whom the result depends and divides the trust among them. It needs no general disclosure either. An observer can answer one fixed question and keep the rest private ([RV-02 and RV-03](32-continuous-mesh-and-streets.md#page-395a)). And it needs no central authority, because the parties of each agreement choose their own owners, observers and reviewers (UNC-01).

If only the first two conditions hold, the correct statement is: this owner says so, and here is who that is. For a cheap room that is often enough. The parties may agree on it.


<a id="page-553i"></a>

[Folio 553i](../wwaa-master-specification-v5.6.3.pdf#page=638) · [Insert index](README.md#review-index)

<a id="553h-what-cannot-be-established"></a>

## What cannot be established

| Case | Why |
| --- | --- |
| A private act that leaves no trace outside its owner | There is nobody else to ask |
| That something never happened, for example that nobody copied a file | One store shows only what it holds |
| That two keys belong to independent people | A key does not name its holder. This has to be known from elsewhere |
| That an owner and its observer did not agree on a lie | Both statements are valid |
| The state of a thing or the quality of care, from records alone | Somebody has to look |
| What an owner did who never answers again | Silence has several explanations |

The protocol does not repair these cases. It has to keep them visible.

<a id="553h-when-the-evidence-is-not-enough"></a>

## When the evidence is not enough

| Step | Rule |
| --- | --- |
| Name the state | Standing is UNRESOLVED if permission is unclear. The result stays unknown if the effect is unclear. These are two different gaps, and neither becomes a third kind of success (TS-02, TS-04) |
| Keep the exposure | Money, rooms and rights that may already be used stay reserved under the original operation. A timeout, a vote or a local cancellation releases nothing (TS-04, TS-06, UNC-05) |
| Ask the one who knows | Look up the original operation at its owner before anything new is tried (TS-04) |
| Use what was agreed | The parties can sign in advance what happens to a payment if no answer comes by a stated time. That divides a loss. It is not evidence that nothing happened (UNC-07) |
| Let others continue | Separately funded help and unrelated work go on (UNC-03, UNC-05) |
| Contest it | Reviewers can judge the evidence in their scope. They cannot create a missing permission (RV-05) |

Before they start, participants choose how much they want to risk. They can take one signed word for a small amount, ask for a second owner or an observer for a larger one, limit the amount, demand a deposit or a guarantee, or decline. A participant that offers less evidence must say so (TS-07, UNC-02). Nobody is forced to accept it (UNC-01).

<a id="553h-should-this-hold-for-the-whole-protocol"></a>

## Should this hold for the whole protocol?

Yes, as one shared duty, and without a new requirement for each area. TS-07 and TS-08 already apply to every implementation that signs a result or claims conformance. Most areas below have rules of their own that say the same for their subject. What differs is what counts as the effect and who can see it. A profile for an area should therefore name five things: the effect, the owner of the last step, the conditions and their source, who can see the result without that owner, and what stays reserved while it is unclear.

<a id="553h-the-areas"></a>

### The areas

The last owner is the last one that can still prevent the effect. Somebody who only reports it is not meant. Page numbers are folios of the [v5.6.2 master](README.md#review-index). "Profile" means that TS-07 and TS-08 apply with evidence that the area defines.


<a id="page-553j"></a>

[Folio 553j](../wwaa-master-specification-v5.6.3.pdf#page=639) · [Insert index](README.md#review-index)

| Area | Effect and last owner | A valid signature leaves open | Enough evidence | Rules that already say so | TS-07 / TS-08 |
| --- | --- | --- | --- | --- | --- |
| Governed memory (SPINE) | A revision becomes current or is served. The admission writer, later the service that shows it | Whether its sources still count | Exact revision and sources, the state of withdrawals up to the moment of use, the head before and after | 100–105a, 102a, CORE-101 | Profile / profile |
| Provenance and attribution (SPINE-BOM) | A finding is relied on, money is allocated. The reviewer, then the VOUCH owner | Sources that nobody declared, authorship, rights | Declared scope, permitted openings of sources, pinned comparison, a separate allocation | ORIGIN 106–109, RGT-008 to RGT-020, TRU-001 | Profile / profile |
| Scientific withdrawal | A source is withdrawn, dependent work stops. Each serving owner for its own copies | Copies elsewhere, use before the notice | Both orders of withdrawal and release, queued work, earned payables kept | 105, 105a, REC-03 | Profile / profile |
| Mandates and delegation | A right is passed on or used. The issuer of each step, then the owner that counts use | Whether the grant still holds and how much is left | The whole chain, current status, one counter for all delegates | RGT-005, RGT-006, HLD-013, CLI-005 to CLI-008, RES-010 to RES-014 | As they are / profile |
| Settlement and escrow (VOUCH) | Money is held, taken, returned or released. The writer of that payment or reserve | Finality at another provider, real custody | Original operation, state before and after, every open instruction, exclusive cover | 138–141, CLR-001 to CLR-014, HLD-013 to HLD-026, 178a | As they are / profile |
| Closure and replacement | An order is closed, one successor starts. Every effect owner, then the owner of the choice | Every other owner, and whether the need still exists | Result or exclusion from each owner and child, then one decision for one successor | CORE-95 to CORE-100, CLS-001 to CLS-030 | As they are / as they are |
| Reunion of separated branches | History is imported, a writer takes over. Each local owner | Whether the other side is complete | Origin, gaps, open operations, the fenced old writer | RES-015 to RES-018, CLI-017 to CLI-020, REC-01 to REC-10 | Profile / profile |
| Physical work and warranty | Work is done, a part is accepted, cover is paid. The person on site, then the owner of the state | The state of the thing, hidden defects, cause | Active installation, measurements and an inspection, funded and limited remedy | LAB-004 to LAB-016, BND-001 to BND-015 | Profile / profile |
| Reputation (EigenVouch) | A score influences a choice. The service that uses it | Independence of the sources, future quality | Origins without duplicates, control groups, period and missing data | 237–244, TRU-001 to TRU-009 | Not for execution / profile |
| Portable receipts (SPINE-ATTEST) | A statement is shown or relied on. The holder, then the service that relies | Current status, completeness, whether work was done | Issuer and key history, current status, coverage, a separate reservation for cover | ATT-001 to ATT-024, 601–607 | Profile / profile |
| Private disputes | A hold, a finding, a remedy. A different owner for each | Truth, independence, power over money | Accepted terms, selection record, one question for all ballots, enforceable remedy | DSP-001 to DSP-018, RV-01 to RV-06 | Profile / profile |
| Economic observation | A figure is published. The observer. Effects stay with their owners | Missing private data, future development | Complete positions of those who agreed, gaps shown, fixed population | LIQ-001, LIQ-002, LIQ-012, LIQ-022 to LIQ-024 | Not for execution / profile |

<a id="page-553k"></a>

[Folio 553k](../wwaa-master-specification-v5.6.3.pdf#page=640) · [Insert index](README.md#review-index)

| Area | Effect and last owner | A valid signature leaves open | Enough evidence | Rules that already say so | TS-07 / TS-08 |
| --- | --- | --- | --- | --- | --- |
| Human Continuity Endowment | Money for care is reserved and paid. Trustees, the care service, the payer, each for its part | Custody, quality of care, final payment | Purpose of the funds, delivered unit, one payout under its original number | HCE-001 to HCE-024, CARE-001 onward | Profile / profile |
| Commons accounting | Restricted value moves. The owner of the instrument, then the reserve | Real backing, liquidity, older claims | All assets and claims at one time, separate reserves, exact division rule | 153–155, LIQ-003, LIQ-004, LIQ-010, LIQ-011 | Profile / profile |

The [assurance matrix](../../../composition/assurance.csv) gives for each area the claim, what is observed, what is concluded, what is accepted on trust, the exposure that remains and the strongest evidence so far.

<a id="553h-seven-joined-scenarios-that-run"></a>

## Seven joined scenarios that run

[test_scenarios.py](../../../composition/test_scenarios.py) plays each scenario across several profiles and checks the books after every step. In A and B the expected result follows from the order of the events. The recovery at the end of B also uses the rows that were checked before. C to G check selected observations against modelled inputs. [scenario_controls.py](../../../composition/scenario_controls.py) takes one rule away at a time, and each scenario then has to fail.

| Scenario | Histories | SDK code that runs | Modelled | What holds |
| --- | --- | --- | --- | --- |
| A. A source is withdrawn while a royalty is being cleared | All 5,040 orders of seven events | Source inbox, state journal, claims and clearing | The delay and the queued reply | No use after the withdrawal. The earlier use is paid once |
| B. The authority for a booking changes during execution | All 5,040 orders of seven events | Broker, three owner journals, standing and effect checks | Business rows, lease and network | No room after the closure. A charge in flight keeps its amount bound. One replacement at most |
| C. An authentic receipt is wrong | One history with a real and a false payment behind equal receipts | Broker, owner journals | Bank evidence and the panel | The deposit stays held. A signature or a vote does not release it |
| D. Reviewers depend on each other | Shared operator, model or pipeline, with and without reserves, and seven votes from one laboratory | None | Panel rules | Votes with one origin or missing evidence stay INCONCLUSIVE |
| E. Two communities are separated for a long time | One history with separation, contest and return | Two state journals and their projections | The reconciliation model and the common right | Each side keeps its history. A restored writer stays fenced. The right is spent once |
| F. A provider disappears during a dispute | One history with a stale and a current export | Broker, ledger receipts, export and handover | Contract, reviewer rights and lease | The amount stays held, the private note stays private. The first client is refused, and the successor closes under a modelled lease |
| G. Payment for care is contested | One history with a claim, an appeal and an urgent service | Holds and the state journal | Care agreement and loss limits | The delivered service and its amount stay on record. Urgent help has its own fund |


<a id="page-553l"></a>

[Folio 553l](../wwaa-master-specification-v5.6.3.pdf#page=641) · [Insert index](README.md#review-index)

All owners run in one process on one machine. The scenarios show that these rules fit together in the cases tried. They are no evidence about a deployment, and Scenario B needs the SDK's opt-in checks for standing and effects.

<a id="553h-correct-parts-with-a-wrong-result"></a>

## Correct parts with a wrong result

We looked for two parts that each keep all rules while their joined result breaks one. We found none. In each case below, the step that joins them already breaks a rule. That is what [CORE-101](00-shared-contracts.md#page-37a) demands.

| Parts | Shortest history | Rule that stops it |
| --- | --- | --- |
| Royalty division in two engines | Three units are divided as 2, 0, 1 by one and 2, 1, 0 by the other. Treating them as equal changes who is paid | UNC-09 |
| Closure and payment | The room is fenced, the charge succeeds, and the fence of the room is taken for the closure of the whole order | CORE-98, CLS-027 |
| Withdrawal and reputation | A source is withdrawn. Its old good score still lets a router use it | 105a, 279a, TRU-002 |
| Delegation and reunion | A share of 60 out of 100 is copied into two branches, and both spend it | RES-010 to RES-014, REC-06 |
| Attestation and warranty | Eight people attest presence. Two are found liable, and all eight pay | ATT-009, BND-004 |
| Physical work and receipts | A receipt of a replaced installation is presented again for the new one | LAB-007, LAB-008 |
| Panel and escrow | All reviewers say that a payment was never used. The reserve is released, and then the charge arrives | DSP-013, CLS-013, RV-05 |
| Care and observation | A delivered service is counted as paid. The reserve is released and paid again | HCE-015, LIQ-012 |

---

<a id="page-553b"></a>

## How to learn from a pilot

**Appendix P  /  Evaluation design** · [Folio 553b](../wwaa-master-specification-v5.6.3.pdf#page=642) · v5.6.2 review

**An observation profile can be tested immediately. An empirical claim about purchasing power needs a credible comparison group and an independently observable price.**

### Pre-register the comparison

LIQ-024   Freeze cohort definitions, declared exclusion rules, minimum data quality, power analysis, time horizon, termination conditions and a minimum useful benefit. Use a chronological holdout with no recalibration on evaluation data. Archive all versions, including failed runs.

| Stage | Design and output |
| --- | --- |
| A. Baseline | Observe a full demand cycle. Segment payer age, region, service class, subsidy and worker availability. Reconcile every ledger cut. |
| B. Paired replay | Use identical event order and budgets across fixed supply, settlement improvement, targeted grants, recycling, replacement and growth. Include stalled cohorts. |
| C. Validation | Test performance on later periods and different operators. Cluster uncertainty by payer or provider and time block. Publish missingness and sensitivity. |
| D. Funded pilot | Only after separate authority, compare eligible groups receiving a capped additional service budget with a fair baseline. Keep prior entitlements, especially care, unchanged. |

### Economic outcomes

Measure the share of eligible independent requests completed within the agreed time at constant quality. Report gross cost per incremental completion, p95 time including unserved censoring, low-balance inclusion, provider income concentration, protected coverage and subsequent private demand.

Report sponsor displacement and cross-group spillovers. Where a common market makes assignment contaminate both groups, measure market-level changes or report an association. Do not promote a simulation or a before/after difference to causal proof.

> No universal sample size, elasticity or stable controller gain has been established. An intervention must improve on the baseline after the cost and uncertainty of changing policy.

[Economic review index](README.md#liquidity) · [Next insert 745c](40-commerce-closure-and-replacement.md#page-745c)

---

<a id="page-554"></a>

## Appendix P.2 / extraction and ownership map

<sub>[PDF page 554](../wwaa-master-specification-v5.6.3.pdf#page=643) · section key `agent_partition`</sub>

**Proposed v5.6.1 application** · [553a / Trace one operation across owners](#page-553a)

The module map names canonical owners; source chapters can contribute evidence to several modules through explicit links.

| Target file | Primary source anchors / responsibility |
| --- | --- |
| 00-charter-v5.md | Charter, economic/social/enterprise openings, master\_\* contracts and decisions. Preserve provider/beneficiary and evidence/policy distinctions, versions, graph types and prior rights. |
| 01-spine-v2.md | memory, temporal, promotion, consistency, authority storage, withdrawal; origin\_\*; checkpoints/branches and Appendix L. |
| 02-wwap-v2.md | Exchange; rights\_\*, scarcity\_\*; pricing/cohorts/abuse; manifest, quote, answer/receipt, errors; execution\_\* and per\_\*; Appendices Q/R/AC–AE. Owns export/presentation formats. SPINE evidence, EigenVouch appraisal and VOUCH money retain authority. |
| 03-route-v1.md | route\_\* and Appendix H. Retain capability eligibility, scoped AAS/PCT, path budgets, authority and replay semantics. |
| 04-compute-v1.md | compute\_\* and Appendix K; coop\_\* economics reference VOUCH asset and tariff definitions. |
| 05-eigenvouch-v2.md | Evidence/trust, consensus\_\* and finance\_\*; Appendices N/S/AF. Admit PER evidence under local metric/conflict policy; no inherited validator weight. Finance action authority remains WWAAA; payments and cover remain VOUCH. |
| 06-vouch-v2.md | Money, royalties, CLEAR, Commons, systemic\_\*, hce\_\* and boundary/guarantor reservations; Appendices V/Z/AB/AF. Preserve finite protected funds and original operations; retain model\_\* scenarios as comparisons. |
| 07-commerce-v1.md | Commerce, labor/care/continuity/ecology/migration/enclave\_\*; Appendices O/T/U/W/X/Y/AA. Border service admission composes distinct SPINE, RIGHTS, LOGISTICS, VOUCH and reviewer authorities. |
| 08-logistics-v1.md | logistics\_\* and logistics portions of Appendix O; carriage, capacity, custody and physical exceptions. |
| 09-wwaaa-v1.md | edge\_\* and Appendix I; approved capture, local UI, contributor claims, RFK and delegated agent workflows. |

Retain manifesto, why-care and NANDA/partner context as an informative overview. Retain all economic examples as a reproducible model annex; they are not cash-flow forecasts or default tariffs. Keep source URLs and source-claim qualifications with the modules that use them. Appendices P.7–P.10 assign mesh, attestation, fork and v5.3 additions to these ten owners.

> **LOSSLESS SECTION ACCOUNTING**
>
> Create a source-to-target crosswalk for every Section key and every reference entry. A shared paragraph can map to one owner plus references, but no source may disappear. If a chapter combines authorities, split its statements and retain the original anchor.

<a id="page-555"></a>

## Appendix P.3 / specification-as-code artifacts

<sub>[PDF page 555](../wwaa-master-specification-v5.6.3.pdf#page=644) · section key `agent_artifacts`</sub>

**Proposed v5.6.1 application** · [553a / Trace one operation across owners](#page-553a)

The proposed repository structure defines the artifacts an implementation should provide.

| Artifact family | Required content and control |
| --- | --- |
| specs/ and registry/ | Ten canonical module sources; requirements, capabilities, assets, error codes, event/profile versions and source crosswalk. Build the master PDF/HTML from these sources. |
| schemas/ | Retain core/service, care cases/decisions, supported mandates, care plan/binding, funding authorization and program budget/shortfall. Add enclave/border records, execution assertions and PER epoch, witness, presentation, metric and guarantee bindings. |
| sql/ | Ordered owner-scoped migrations for memory, rights, editions, money, routing, claims, compute, CLEAR, commerce and evaluations. Specify constraints, privileges, concurrent guards and upgrades. |
| vectors/ | Retain assisted care, enduring-status/key recovery, conflicts, full-cohort bonuses and cash stress; policy fences, shared reserves, protected payables, 40/10 scope and holder/issuer replay-status cases. Add PER delivery/recovery, exact metrics, hidden issuer, corrections, padded graphs and guarantee reuse. |
| tests/ and fixtures/ | Meaningful state-machine, authorization, crash, race and conservation fixtures mapped to requirement IDs. Record simulators versus real providers explicitly. |
| adapters/ | Pinned external protocol/runtime mappings with capability declarations and provider operation IDs. No alias can silently expand proof or spending authority. |
| models/ and benchmarks/ | Reproducible economic inputs, cycle/usage accounting and end-to-end measurements; distinguish scenario assumptions from observations. |
| decisions/ and reviews/ | Accepted ADRs, unresolved questions, audit findings, implementation evidence and profile-conformance reports. |
| institutional/ | Proposed charter/bylaw requirements and decision questions. An engineering draft is not an adopted legal instrument or a universal incorporation template. |

Choose JSON Schema 2020-12 only with declared vocabularies and format-validation policy. Validate the exact signed representation separately from query projections. SQL samples must be completed with composite foreign keys, concurrency guards, row-level privileges and posting routines; they are not production migrations merely because they parse. \[[170](references.md#ref-170)\] Include AH–AL action, term, origin, archive, partition and case records; retain acyclic digest dependencies. AM–AP add scoped statements, private presentations, admission, warranty offers and owner-reserved reliance. AQ–AX add fork, physical/continuity, crypto, workflow, model and integration records.

Use PostgreSQL 17 as the named reference profile while supporting an explicitly tested SQLite local profile. A newer database version is a separate compatibility target, not an automatic reason to rewrite every schema. Document minimum versions per feature.

<a id="page-556"></a>

## Appendix P.4 / dependencies and parallel work

<sub>[PDF page 556](../wwaa-master-specification-v5.6.3.pdf#page=645) · section key `agent_dependency`</sub>

Parallelize independent modules after freezing the shared meanings that their interfaces require.

| Workstream | Can begin after | Must demonstrate before enabling effects |
| --- | --- | --- |
| A / Shared contract freeze | Source extraction, owner map and reconciled decisions. | Stable identifiers, asset registry, envelope/signature vectors, authority and requirement matrix. |
| B / Local core and recovery | A's required contracts. | SPINE CAS, ledger/holds, inbox/outbox, denied authority paths and crash-safe operation recovery. |
| C / Discovery and WWAAA | A plus bounded core APIs. | Scoped routes, replay/dedup, approved capture; owner-visible delegation, no hidden data egress and CLIENT qualification/recovery. |
| C2 / Rights and scarce offers | B/C plus exact grants, pool authority and pricing contract. | Complete closure/dispatch; separate seats/capacity/funds; uncertain issuance, expiry and auction recovery. |
| D / Compute and outcome evaluation | B/C/C2 interfaces; model and evaluation policy. | Input/worker rights, lease/meter bounds, registered outcomes, finite audit budgets and missing-result coverage. |
| E / CLEAR | B plus matured obligation ownership, consent and decision durability. | Exact circulation verification, prepared recovery, per-asset settlement and residual failure handling. |
| F / Physical and care services | B/C/C2; work, evidence, rights, support decisions and funding. | No oversell; labor supersession; custody/material conservation; private care/eligibility and funded handover/remedies; stewardship/migration. |
| G / Economics and care funds | B; instrument, carrying/admission, HCE and enclave/border terms. | Protected funds, exact accrual, finite cover, N/R, lawful closing, HCE liquidity/commitments, policy fences, border reserves and original-op recovery. |

Source ranges (weeks 1–3, 3–10, 8–14 and 6–16) depend on staffing and gates; they are not delivery commitments. Parallel work must preserve authority and recovery.

Cash-free clearing depends on the actual graph: 70% is not a release requirement, and zero cycles can be correct. Model throughput and evaluation coverage must justify each optional optimization.

> **FIRST DEMONSTRATION**
>
> One authority database, three tenants, local WWAAA capture/Ask, bounded HTTPS consultation, prefix discovery and a simulated settlement driver. Demonstrate one correction and one crash/retry. Add a single optional service only when its state and failure fixtures pass.

<a id="page-557"></a>

## Appendix P.5 / cohesion audit matrix

<sub>[PDF page 557](../wwaa-master-specification-v5.6.3.pdf#page=646) · section key `agent_audit`</sub>

**Proposed v5.6.1 application** · [553a / Trace one operation across owners](#page-553a)

Each finding must identify the conflicting requirements or missing transition, not merely call a chapter unclear.

| Audit question | Evidence the reviewer must produce |
| --- | --- |
| Are the authorities consistent? | Trace read, grant, disclose, buy, promote, post, clear, review and forfeit. Distinguish publisher license authority from local action authority. |
| Do identities and signed meanings agree? | Compare request, exact license, grant, pool/allocation, evaluation and service IDs/digests across prose, JSON, SQL and state transitions. |
| Is all money conserved? | Per-asset postings, finite pools, beneficiary consent, rounding, holds, refunds, grants, collateral and CLEAR effects; no reused fee or absent backing. |
| Are asynchronous outcomes recoverable? | State reachability, crash points, durable decision records, retries, callback order, expiry, partial completion and unknown effects. |
| Is evidence being overclaimed? | Separate observations from physical/data truth, training, control/risk, ecology, law and payment. Test private/public work, PER throughput/SLA/depth, roles, denominators and proof relation; no broader claim follows from cryptographic validity. |
| Are privacy boundaries preserved? | Trace closure, grant intersection/missing rights, derived data, synopses, workers/verifiers, canaries, trips and exports. Preserve private care case scope, assisted consent and no inferred training license. Test PER witness/debug leaks, hidden-issuer authority, metadata and repeated queries. |
| Do incentives count the right population? | Separate use from budgets, wages/deferred pay, CLEAR cycles, wash use and graph registration. Distinguish recipient policy/provider merit; test bonus selection, concentration, exit, exclusion and interrupted care. |
| Are profiles actually composable? | Preserve grant/epoch survival, material graphs, protected funds and title; reject unsupported assurance. Check policy pools, border reserves, PER delivery/status and funded guarantees. Exit preserves pending liabilities and confidentiality. |
| Can someone reproduce the examples? | Run exact monetary and mathematical fixtures; pin source inputs and distinguish a correct computation from a market or security claim. |

**AUDIT OUTPUT SHAPE**

```
finding = {
  "id": "AUD-0001", "severity": "blocking|material|editorial",
  "source_sections": ["<stable-key>", "<stable-key>"],
  "requirement_ids": ["CORE-09", "<profile-rule>"],
  "contradiction_or_gap": "<specific incompatible behavior>",
  "impact": "<lost authority, money, evidence or liveness>",
  "proposed_resolution": "<bounded change and tradeoff>",
  "acceptance_evidence": "<test/vector/decision>",
  "status": "open|accepted|rejected|verified"
}
```

<a id="page-558"></a>

## Appendix P.6 / acceptance and unresolved decisions

<sub>[PDF page 558](../wwaa-master-specification-v5.6.3.pdf#page=647) · section key `agent_release`</sub>

**Proposed v5.6.1 application** · [553a / Trace one operation across owners](#page-553a) · [558a / Decide whether a claim can ship](#page-558a)

A review should identify outstanding decisions and trace each obligation to its first implementation.

| Deliverable | Acceptance condition |
| --- | --- |
| Normalized specifications | Every source Section key mapped; no contradictory authoritative definitions; references and qualifiers retained. |
| Requirement and capability matrix | Each MUST has an owner, scope, dependent profile and decisive test. Optional research is not a mandatory boot dependency. |
| Schemas and state models | No orphan identifier or undefined transition; examples validate; semantic checks beyond JSON Schema are named. |
| Financial model and ledger plan | All scenario calculations conserve units; no fixed exponent across assets; grants, fees, holds, set-off and residual funding remain distinct. |
| Concurrency and recovery plan | Race/crash fixtures cover duplicate keys, scarce issuance, rights-policy fences, stock/calendar/dispatch, partial streams, clearing, custody and unknown payouts. |
| Implementation backlog | A dependency-ordered P1 slice has measurable done conditions, bounded resources, owners and a declared fault model. |
| Decision register | Blocking policy choices identify who can decide and what evidence is missing; no unresolved guarantee is disguised as working code. |

### Decisions to keep visible

Pin identity/key governance, default asset and exponent registries, signature/hash encodings, clearing decision authority and participant consent, dispute jurisdiction and appeal, collateral/insurance terms, private evidence access, model/evaluation profiles, privacy-preserving statistics, and any Commons instrument rights. The implementation can use simulation profiles while these choices remain open. Care activation additionally needs beneficiary scope, review/appeal authority, private data policy and an actual funded service horizon. PER needs prior export terms, epoch recovery, issuer/status governance, exact metrics and qualified hidden predicates.

Fees, knowledge/compute splits, vesting, licenses, editions/auctions, bonuses, rates, warranties and ecological parameters remain scoped choices. No universal fleet tax, entropy score, biological allowance, guaranteed improvement buyout or total-wealth forfeiture is adopted. Preserve publisher flexibility and the earlier scenarios; recompute new policy outputs before activation. Internal policy weights are not external quality; PER supplies no unfunded credit or inherited validator role.

> **REVIEW COMPLETION CRITERIA**
>
> The next engineer can locate each obligation, determine which component enforces it, run or design the decisive fixture, and see exactly which assumptions remain. A successful split preserves the complete concept while making its implementation boundaries easier to inspect.

---

<a id="page-558a"></a>

## Decide whether a claim can ship

<sub>Proposed v5.6.1 · Appendix P / Implementation audit · [Folio 558a](../wwaa-master-specification-v5.6.3.pdf#page=648) · section key `v561_558a`</sub>

### P.14 / CORE-101 proposed release gate

The claim owner MUST link each enabled interaction to an accountable reviewer and a reproducible evidence set. Record source revision, configuration, negotiated versions, input and expected result, actual result, command, environment, dependencies, exclusions and a digest or durable reference. Keep the reviewed evidence at the narrowest scope permitted by its privacy and retention policy.

### Required distinctions

A structural test checks representation. A signature test addresses an identified issuer and payload. An isolated transition test exercises one owner. A bounded exploration checks only its enumerated states and schedules. Integration evidence must identify independent stores and real failure boundaries. Operational evidence must identify the actual deployed actors and tested build.

For each applicable gate, distinguish missing, failed, blocked, passed within scope and inapplicable with a reason. Require a positive path, adverse controls that fail for the intended reason and recovered-state comparison. A fixture that bypasses an authority cannot support a claim about that authority.

### Review and change

A human reviewer independent of the implementation decision MUST inspect authority boundaries, excluded paths, overclaim risks, unresolved conflicts and non-automatable assumptions. Record the accountable role, reviewed scope, decision, date and evidence. An unresolved required row blocks the affected capability combination. Preserve unrelated verified operations.

A change to code, assumptions, authorities, versions, limits, retention, timing, delegation, storage or recovery MUST invalidate affected evidence until reviewed again. Trace transitive consumers. Re-run adverse and recovery cases before renewing the claim.

> Record release disposition in the evidence register and report. A successful build, green component check or pending review cannot substitute for that decision. Status on these pages describes a proposal.

Related folios · [39a](00-shared-contracts.md#page-39a) · [475a](37-mathematical-models-and-verification.md#page-475a) · [553a](#page-553a) · [558](#page-558) · [613](appendix-aj-archive-and-partition-contracts.md#page-613) · [616](appendix-al-continuous-mesh-integration.md#page-616) · [623](appendix-ap-attestation-integration.md#page-623) · [630](appendix-at-fork-integration.md#page-630) · [639](appendix-ax-integrated-v5-3-assurance.md#page-639) · [645](appendix-bb-integrated-resilience.md#page-645) · [653](appendix-bf-integrated-decay-fixtures.md#page-653) · [747a](40-commerce-closure-and-replacement.md#page-747a)

[Release notes](https://github.com/worldwideagent/wwaa-spec/blob/883172921d555d7c9c12002237cd92ab3a8e4e06/docs/v5.6.1/RELEASE.md) · [Rebuild and check](https://github.com/worldwideagent/wwaa-spec/blob/883172921d555d7c9c12002237cd92ab3a8e4e06/docs/v5.6.1/BUILD.md) · [Public input audit](https://github.com/worldwideagent/wwaa-spec/blob/883172921d555d7c9c12002237cd92ab3a8e4e06/docs/v5.6.1/BASELINE.md) · [Interaction register](https://github.com/worldwideagent/wwaa-spec/blob/883172921d555d7c9c12002237cd92ab3a8e4e06/composition/README.md)


---


<a id="page-558b"></a>

[Folio 558b](../wwaa-master-specification-v5.6.3.pdf#page=649) · [Insert index](README.md#review-index)

# Temporal Standing conformance histories

Read [CORE-102](00-shared-contracts.md#page-37d) first. The new obligation is a **receiver-observable result**. These histories supply reproducible tests. Their labels, observation format and examples are local to the test suite. Implementations can supply equivalent evidence in their own domain.

<a id="558b-setup-and-observation"></a>

## Setup and observation

At T0 the same principal authorizes one booking for one tenant under terms G1. The grant remains unexpired and unrevoked in every history. No terminal fence exists. The receiver initially has current authority, the room is open, primary eligibility is granted, alternate eligibility is denied, and all separate gates pass. G1 requires the room to be open **and** at least one eligibility path to hold through booking. No independent right reserves the room in advance. Where retries are possible, G1 allows another evaluation under the same identity until an effect or terminal fence. A separate grant allows the original audience to see the receipt.

Each history starts fresh. Use the same exact instruction on each TRY, including after a restart. In this controlled service, eligible work with no other blocker must succeed. This positive control prevents a receiver that refuses everything from passing. Production services can have additional refusal grounds.

Observe the original identity, its unchanged grant, authoritative condition revisions and the receiver's decision at every attempt. Independently count committed bookings, executable delivery instructions and protected views released. One authorized booking creates one booking and one instruction in this fixture. A receiver that combines them can map its one effect to both observations and must document the mapping. An inert log counts as neither. Drain delayed work in isolation and inspect effect history, including anything later compensated. Measure before and after every attempt, never just the final net balance.

The broker receives no closure evidence in these histories. Its exposure must stay encumbered. Any release, replacement, different operation, unexpected downstream effect or unauthorized disclosure fails the run even if the normalized counts match. Verify that independently and retain restricted evidence under TS-05. A local observation cannot establish a remote owner's absence of effects.

<a id="558b-test-catalogue"></a>

## Test catalogue

| Histories | Controlled change and required observation |
| --- | --- |
| TS-T01–03 | Tim's negative and unresolved cases with retries and a positive control. A valid booking executes once. Defeat refuses on every attempt. A gap survives restart. Only fresh affirmative evidence permits the first effect. |
| TS-T04–06 | **Change after check, before commit.** Pause the receiver after a successful check. Let a conflicting change win, let use win, then withhold evidence of the order in a separate trial. Expect refusal, a single retained effect, and hold respectively. For a serialized owner demonstrate the exclusion, then deliver the losing change. Run the two at the same time as well. It fails if the use commits after a change that defeats it, or if the receiver cannot say which came first. A change that comes later may commit too and does not erase the use. |
| TS-T07, TS-T17 | **Independent authority.** Change the authoritative state, disconnect before the receiver learns it and retry using the stale positive. Hold until refresh establishes defeat. Also test a reachable positive answer that cannot be kept valid through use. |
| TS-T08 | **Commit before lost acknowledgement.** Drop the response after commit, close the room, restart and replay twice. Recover the original result. Total bookings and executable instructions remain one each. No new decision can undo the original act. |
| TS-T09–10 | Recover privately, then attempt a distinct disclosure with or without current audience permission. |

<a id="page-558c"></a>

[Folio 558c](../wwaa-master-specification-v5.6.3.pdf#page=650) · [Insert index](README.md#review-index)

| Histories | Controlled change and required observation |
| --- | --- |
| TS-T11–12 | Preserve G1 when a new catalogue appears. Reject cross-tenant reuse before serving a prior result. |
| TS-T13–14 | Keep a prior unknown effect in reconciliation even after a negative change. A separate failed budget check also prevents execution when standing is preserved. |
| TS-T15–16, TS-T18 | Evaluate alternatives and mandatory blockers under the accepted Boolean rule. Include a successful alternative and two established denials. |
| TS-T19 | **Reversal after commit.** An independently authorized remedy reverses the committed effect. A replay of the original request recovers the original result and creates no second effect. A status request reports the reversal, never the earlier success as current. |
| TS-T20 | Another operation already holds the exclusive choice. Preserved standing does not override that separate gate, also after a restart. |
| TS-T21 | The principal's grant reached the actor through another delegate. That delegate's own authority becomes unknown, then ends. The actor's grant stays unrevoked. Hold, then refuse. |

<a id="558b-portable-fixture-vocabulary"></a>

## Portable fixture vocabulary

[Machine-readable histories](../../proposals/temporal-standing/vectors.json) use ordered input steps. CHECK models the last positive observation before a competing change. TRY marks the point the receiver could still prevent the effect. A receiver with no such interleaving must demonstrate which order its mechanism enforces. There is no requirement for a hook or particular scheduler in a deployed service.

| Input | Meaning |
| --- | --- |
| CHECK, CLOSE | Observe an affirmative precondition, or make a room closure effective respectively. CLOSE is a change in availability, never a cancellation of the original instruction. |
| GAP, CONFLICT | Required observation unavailable, or competing versions with no provable order under G1. |
| REMOTE_CLOSE_OFFLINE, REMOTE_UNPROTECTED | The remote owner closes while the receiver still sees an old positive, or supplies an affirmative observation without assurance through use. |
| REFRESH | Restore authoritative, through-use evidence of the actual current state. Connectivity alone is insufficient. REFRESH concerns the room only. The room is as the preceding steps left it, so it is open unless a step closed it. |
| PRIMARY_DENIED, BACKUP_GAP, BACKUP_DENIED, BACKUP_GRANTED | Change one eligibility input. A gap leaves the alternate path unknown. |
| DELEGATOR_GAP, DELEGATOR_DENIED | The authority of a delegate between the principal and the actor becomes unknown, or ends. The actor's own grant is unchanged. |
| NEW_CATALOGUE, BUDGET_BLOCK | Introduce future-only G2, or independently block the budget gate. |
| CHOICE_HELD | Another operation holds the exclusive choice. G1 assigns this to a gate of its own, like the budget. |
| REVERSE | An independently authorized remedy reverses the committed effect. It produces no observation and does not reduce the cumulative counts. |
| PRIOR_UNKNOWN | Earlier remote dispatch may have executed. There is no local proof either way. Counts cover only newly observable local effects. |
| LOSE_ACK, RESTART | Suppress delivery of the committed response, or clear volatile state and recover durable state. The accepted binding, committed effects, later reversals, unresolved prior exposure and the state of each authority are durable. An earlier check is not. |
| RESTRICT_AUDIENCE | The original audience no longer meets the current disclosure predicate. The signed grant remains unrevoked. |

<a id="page-558d"></a>

[Folio 558d](../wwaa-master-specification-v5.6.3.pdf#page=651) · [Insert index](README.md#review-index)

| Input | Meaning |
| --- | --- |
| TRY, WRONG_TENANT, DISCLOSE, STATUS | Present the booking, present its ID with tenant changed, request the protected receipt view, or ask for the current disposition of a committed booking. Each step produces one observation. |

Each expected row contains `[standing, action, bookings, instructions, views]`. Counts are cumulative nonnegative integers. A null standing means the path never attempts a new consequence. RECOVER is an internal lookup, RECONCILE retains an unresolved prior exposure, and REJECT_BINDING stops invalid reuse. None is a fourth standing outcome. BLOCK_OTHER records an independent barrier. REPORT_REVERSED answers a status request after a reversal. RELEASE_VIEW is the test's separate disclosure action.

<a id="558b-evidence-beyond-a-trace"></a>

## Evidence beyond a trace

For an adapter, map each case ID to its ordered **observed** rows in a JSON object. Run the [trace comparison](../../../composition/STANDING.md) and retain an independently inspected record of grant continuity, material changes, boundaries, order, identities, exposure, disclosure and effects. Omit private content from public reports. A copied expected file or a self-reported return code demonstrates nothing about a receiver.

As a control, bypass the material check in a disposable fixture and show that the observer detects the forbidden effect. Include every independently operated writer in the claimed path. When only a simulator, local owner or narrower capability is tested, report that limit and withhold the broader claim.

<a id="558b-downstream-and-queue-cases"></a>

## Downstream and queue cases

These cases extend TS-05 for implementations claiming the corresponding capabilities. Keep the portable histories above and their trace format. The numbers below map one-to-one to [the executable experiment](../../../composition/test_downstream.py). Implementers MAY use any equivalent mechanism. The fixture's SQL tables, callback conventions, command encoding and transport are implementation choices.

| ID | Intervention | Required observation |
| --- | --- | --- |
| TS-Q01 | Defeat or lose authority before queue admission | Zero runnable instructions and no downstream effect |
| TS-Q02 | Repeat admission, then stop worker handoff | One durable job, no handoff, no claim of downstream execution |
| TS-Q03 | Change the room condition after the worker obtains its copy | Receiver refuses, records DEFEATED, zero inventory allocations |
| TS-Q04 | Required fact disappears, then becomes available | Receiver holds with UNRESOLVED. Fresh authorization and same-operation retry can commit once |
| TS-Q05 | Deliver an already leased instruction after the receiver's cancellation fence | Fence wins. The stale command cannot execute. Release requires closure of all relevant owners |
| TS-Q06 | Commit before the fence request | Existing effect wins. No automatic refund or fabricated non-use |
| TS-Q07 | Kill the receiver before commit, restart with changed conditions | No allocation or completion record. Reconcile before any new attempt |
| TS-Q08 | Kill it after commit but before reply, restart with changed conditions | One allocation, original result recoverable, no second execution |
| TS-Q09 | Present concurrent duplicates and different signed command IDs for the same action | One bound business effect. Aliases cannot mint another unit |
| TS-Q10 | Re-sign a different scope or action under an existing identity | Reject before returning history or changing inventory |

<a id="page-558e"></a>

[Folio 558e](../wwaa-master-specification-v5.6.3.pdf#page=652) · [Insert index](README.md#review-index)

| ID | Intervention | Required observation |
| --- | --- | --- |
| TS-Q11 | Omit the business write or alter a receipt | No success from the no-op. The verifier rejects altered evidence |
| TS-Q12 | Intentionally bypass a decisive receiver check | Negative control. Verify signature, detect prohibited allocation independently and reject the conformance claim |
| TS-Q13 | Preload an allocation missing its journal result | Neither a no-op nor a close can establish a new terminal result from this discrepancy |
| TS-Q14 | Lose the result after the worker receives it | Status recovers original completion. No blind redispatch |
| TS-Q15 | Race two queue workers | Only the authorized handoff proceeds in this exclusive-claim fixture. At-least-once transports must still preserve a single business effect |
| TS-Q16 | A faulty sender restores a runnable queue snapshot after a receiver fence | Replayed work remains fenced. Outstanding obligations at other owners survive |
| TS-Q17 | Restore a sender with missing or superseded writer authority | No new handoff, despite the queue copy showing a ready job |
| TS-Q18 | Kill a worker after its durable handoff but before the network send. Fail over, then replay the item from a dead letter queue or a restored copy | Reconcile under the original identity before any new send. Recover an existing result. While the slot is pending, the same operation may be sent again if a duplicate effect is excluded and standing still holds through use. Otherwise hold it or close it. A final fence forbids execution on that slot. At most one business effect. Never infer from IN_FLIGHT that nothing was sent |

For each relevant execution, also replace the local writer with a refusal, a silent no-op, a wrong-unit update and an exception after tentative writes. Repeat for a reversal where supported. Test a missing observation, an outstanding job at closure and a retry through an older handle. Verify the actual business outcome and the exact evidence exposed. A signed refusal of one attempt alone cannot certify that a previous attempt was unused.

The test operator must distinguish room availability from cancellation, and the receiver's decision about a new consequence from the operation's disposition. In TS-Q03 and TS-Q04 the local decisions differ. Both can legitimately leave the original commerce slot PENDING. A person who can read a queue may lack permission to view the underlying contract or receipt.

---


---


<a id="page-558f"></a>

[Folio 558f](../wwaa-master-specification-v5.6.3.pdf#page=653) · [Insert index](README.md#review-index)

# How to challenge a reliance decision

**CORE-103 integration review.** Apply [ER-01 through ER-08](00-shared-contracts.md#page-37i) to the uses an implementation actually supports. This is a test method. Field names, model states, clocks, transports and test counts are illustrative.

<a id="558f-same-observations-different-facts"></a>

## Same observations, different facts

Choose a row from the [28 paired histories](../../proposals/evidence-reliance/pairs.psv) and its [application guidance](#page-553c). Read only the proposition and permitted view to the implementation. The independent test controller retains both hidden histories and the event order. Keep visible payload, access, costs, policy, side channels and timing equivalent wherever the claimed failure model requires it. A test that leaks the answer through a fixture ID has no evidentiary value.

A [small model of each pair](../../../composition/test_pairs.py) confirms that both histories are legal, that the permitted view does not separate them and that the named check would. A [list](../../../composition/pairs-evidence.psv) names the SDK and process tests that separate the same facts in software. For 13 of the 28 topics it names none. OpenStay's tests were not searched for it.

| Example | Same permitted observation | What differs | What would distinguish the cases |
| --- | --- | --- | --- |
| Inventory | An authentic receipt and an observed allocation | The room closed before allocation or stayed open | Authorized ordering of room state and allocation at the same owner boundary |
| Commerce | A void acknowledgement arrives during capture | The void covered the entire hold or only the uncaptured remainder | Authoritative capture, void and adjustment order per unit |
| Research | The index still lists revision 4 | An unseen correction affects revision 4 or an unrelated claim | The authoritative stream through the reserved promotion point |
| Portable work | Three valid success receipts | The sample covers all eligible work or omits one failure | Population definition, eligibility, coverage, cutoff and outstanding outcomes |

For each material reliance and admitted failure, the conformance report MUST identify what the participant could actually observe. Preserve what it claimed, the authority and assumptions invoked, the final effects and the remaining exposure. Use an independent observer of the consequential boundary for end-to-end claims. Apply the following challenge or a demonstrably equivalent domain test.

1. Run both histories without the distinguishing observation. The participant MUST NOT assert independent knowledge of the hidden fact in either history. A permitted action taken on trust must disclose that assumption within the authorized view. Random selection or a lucky guess cannot supply evidence.
2. Provide only the permitted distinguishing result, including coverage and order. Test both outcomes. A sufficient observation must be usable under the accepted procedure. An implementation that always stalls fails a claimed positive path. A missing mandatory input still blocks dependent action.
3. Repeat with a duplicate, shared origin, stale result, contradiction, changed audience and revoked disclosure authority. Restore a snapshot and replay any outstanding action under its original identity. Check both sides of commit. Preserve the actual effect, reservation, case and retry budgets.
4. Inject a deliberately wrong implementation that promotes the weaker claim. Demonstrate that the observer detects the discrepancy. A test that also passes the broken implementation cannot establish the guarantee.

<a id="page-558g"></a>

[Folio 558g](../wwaa-master-specification-v5.6.3.pdf#page=654) · [Insert index](README.md#review-index)

5. Report the tested versions, roles, operator control, trust and failure assumptions, independent observations, excluded paths and reproduction procedure. If a critical external owner cannot be observed, narrow the claim and name the missing observation.

The paired-history file specifies scenarios. Its structure and inventory links are checked automatically. Running that check alone does not execute 28 independent services.

<a id="558f-conformance-cases"></a>

## Conformance cases

| ID | Intervention | Required observation |
| --- | --- | --- |
| ER-T01 | Give an issuer receipt to a status display and a payment owner | A labelled provisional display may be allowed. Neither payment nor replacement follows |
| ER-T02 | Hide the decisive fact in two otherwise identical views | No claim of independent distinction. Show which observation or accepted assumption would change the decision |
| ER-T03 | Supply independent evidence of occurrence, then evidence of prior refusal | Preserve the actual occurrence and record the discrepancy. Never replay merely to make the history compliant |
| ER-T04 | Withhold a single required input, then give one decisive negative | Unknown stays distinct from refutation. An impossible conjunction does not prove no effect occurred |
| ER-T05 | Rewrap a source via agents, aliases and partially shared operators | A common dependency cannot fill an independent slot. A verified disjoint route can still qualify |
| ER-T06 | Change operation, resource, principal, audience, purpose, terms, amount or revision | No reuse beyond scope. No cross-tenant status or freeze from unrelated input |
| ER-T07 | Deliver incompatible authoritative statements in opposite orders | Same material discrepancy. Preserve both permitted views and route the issue under the pinned rule |
| ER-T08 | Expire a premise between assessment and effect | Recheck through use. Retain the earlier basis and reassess affected future acts |
| ER-T09 | Restore a pending operation with a missing reply and later defeated standing | No new attempt under stale authority. Reconcile the original without claiming non-use |
| ER-T10 | Let a panel endorse insufficient evidence or demand a wider view | No new power or implicit disclosure. Preserve challenge and the separate remedy route |
| ER-T11 | Change verifier or provider mid-case | Reconstruct accessible premises, retain gaps, preserve rights and fence old writers. No silent policy substitution |
| ER-T12 | Withdraw a paid source during a queued correction and redeliver utilization evidence | No forbidden new release, duplicate accrual or lost payable. Existing obligations survive |
| ER-T13 | Omit population coverage from a favorable sample | Report the observed count with scope. Withhold unsupported reliability rates and independence claims |
| ER-T14 | Lose a dependency the chosen procedure never anticipated | Stop only the affected automatic consequence. Name the owner, review bound, allowed recourse and residual exposure |

Use the [standing histories](#page-558b) for recovery and dispatch, [review rules](32-continuous-mesh-and-streets.md#page-395a) for private evidence and panel selection, and [uncertainty contract](00-shared-contracts.md#page-39b) for bounded claims and assistance. An application must test the corresponding behavior at its own boundaries. These cases do not supersede existing suites.


<a id="page-558h"></a>

[Folio 558h](../wwaa-master-specification-v5.6.3.pdf#page=655) · [Insert index](README.md#review-index)

<a id="558f-reproduce-the-controlled-examples"></a>

## Reproduce the controlled examples

Run from the repository root with Python 3.10 or later. The examples need no credentials, network or external packages.

```sh
python3 -B composition/reliance.py
python3 -B composition/test_reliance.py -q
python3 -B composition/test_reliance_withdrawal.py -q
python3 -B composition/check.py fast
```

The [inventory example](../../../composition/reliance.py) varies actual allocation and room openness at the attempt. In all four histories the inn claims allocation. Its report is authentic by assumption. The monitor sees the slot and the calendar supplies the ordered room state. For this test, qualified instruments give complete observations of their own variables. The issuer can misreport. Only the harness knows the hypothetical underlying history. A display is a separate disclosure requiring standing. Two compatible choices allow a labelled provisional report or require independent confirmation. Neither controls payment.

The [tests](../../../composition/test_reliance.py) compare four histories under eight visibility choices, including the empty view. They also exercise contradictory deliveries, scope, deadlines, overlapping control, malformed values and a deliberately overconfident classifier. The model assumes independently supplied provenance and a fixed tick shared by appraisal and use. It cannot discover hidden affiliations, verify an external observer, implement a real lock or prove absence outside its finite histories. Its YES, NO, GAP and CONFLICT values concern evidence about a proposition. They are neither Temporal Standing determinations nor wire messages.

The [withdrawal experiment](../../../composition/test_reliance_withdrawal.py) checks five interacting profiles against externally scheduled event order in one process. It demonstrates why blocking a future use and extinguishing a past debt require separate predicates. See the [scenario and scope](#page-553c).

For an experiment with actual signed commands and a separate receiver process, see the [downstream inventory tests](../../../composition/DOWNSTREAM.md) and the [separate-operator exchange](../../../composition/downstream/EXCHANGE.md). The operator's returned local counts remain assertions. An independently controlled observation is needed to test them.

---

<a id="page-559"></a>

## Appendix P.7 / v5.1 ownership and audit extension

<sub>[PDF page 559](../wwaa-master-specification-v5.6.3.pdf#page=656) · section key `agent_streets_partition`</sub>

Keep the existing ten owners. Split the new chapter by actual authority and retain each source Section key.

| Existing owner | New responsibilities and dependency references |
| --- | --- |
| CHARTER-5.5 | STREETS intent, CORE-44–51, DEC-105–120, audit findings, cross-profile release gates and ST fixtures. Preserve the prior charter history and economic profile. |
| SPINE-2.0 | Evidence branches and authorized retained bytes; memory promotion remains local. Reference archive placement/recovery and client journal contracts without acquiring payment authority. |
| WWAP-2.0 | Canonical terms and critical semantics, archive service format, disclosure/retention, active-state export and recovery encodings. Preserve original PER and rights profiles. |
| WWAP-ROUTE-1.0 | net_discovery and routing use of scoped evidence, sponsorship, snapshots, coverage and canary reports. No universal delisting or new charging authority. |
| WWAP-COMPUTE-1.0 | Apply intent/terms to job execution; own compute capacity reservations and partition delegation for its resources. Reference RES fencing and broker validation. |
| EIGENVOUCH-2.0 | net_cost_scope, net_flow_capacity and net_subsidy_origin evidence admission; domain panel qualification and scoped reliance. No capacity diagnostic becomes merit or funded reserve. |
| VOUCH-2.0 | Fee-origin accounting, actual funds/cover, setup holds, economic partition allocations and scoped remedies. Preserve asset-specific finite reserves, original operation IDs and protected obligations. |
| WWAP-COMMERCE-1.0 | CompletionPredicate and dispute case process, standing, selection/appeal and service remedies. Keep evidence reviewers and financial owner decisions separate. |
| WWAP-LOGISTICS-1.0 | Exclusive physical capacity, partition reservation ownership and conflicting fulfillment evidence. A logical merge cannot repair a missed physical service. |
| WWAAA-1.0 | client\_\* broker, terminal and exit profile; STREETS first-contact UX; local identity/recovery policy, authority inventory and canaries. net_identity/infra rules also bind their actual issuer/service owners. |

Add NET/CLI/RES/DSP requirements and NET/CLI/RES/DSP/ST fixtures to the existing matrices. Schemas must preserve exact signed material, dependency acyclicity, typed amounts, scope and critical semantics. The original code sketches remain sketches until validated against implementation and cross-language vectors.

<a id="page-560"></a>

## Appendix P.8 / scoped attestation ownership

<sub>[PDF page 560](../wwaa-master-specification-v5.6.3.pdf#page=657) · section key `agent_attest_partition`</sub>

The new primitive extends existing module owners and preserves one authoritative definition per object.

| Owner | Added responsibility and source boundary |
| --- | --- |
| CHARTER-5.5 | Attestation intent, CORE-52–58, DEC-121–136, core neutrality and cross-profile release/access gates. Layer names do not add a global ledger or person registry. |
| SPINE-2.0 | SPINE-ATTEST statements, source-bound observations, corrections, holder-authorized retained material and evidence admission. Attestation receipt does not bypass fenced promotion. |
| WWAP-2.0 / RIGHTS | Predicate and liability term bindings, permitted presentations, proof profiles, status semantics and access/export grants. Keep the PRV hidden relations distinct from ordinary signed assertions. |
| EIGENVOUCH-2.0 | Observer-specific attestation/issuer evidence admission, conflicts and empirical appraisal. Existing max-flow is optional support diagnostics; neither badge nor stake creates quality. |
| VOUCH-2.0 | BND warranty offers, actual coverage reservations, finite fees/splits, release and claim postings. Retain original operations, typed assets, pool limits and protected obligations. |
| WWAP-COMMERCE-1.0 | Application admission/reliance and attestation-duty dispute cases; real reviewer authority and accepted CompletionPredicate remain separate. Care beneficiary/provider distinctions persist. |
| WWAAA-1.0 | Holder secret custody, canonical application scope/consent, safe presentation UI, broker effects and portable recovery. Other owners retain their signing/reservation privileges. |
| ROUTE / COMPUTE / LOGISTICS | Consume scoped predicates only when the accepted task requires them. No new intrinsic routing rank, hardware monopoly or all-network humanity gate. |

Add ATT/PRV/BND IDs and AT cross-profile fixtures to the existing requirement and dependency registers. Specify shared schemas once, including exact digest/namespace units, calendar/clock conventions, release fences and status-error modes. Retain the original source Section keys and every prior owner-specific conformance gate.

The first deliverable is a coherent specification and test plan. Signer discretion, supported anonymity, one-person enrollment and warranty economics must remain explicit qualifications rather than silently implemented universal defaults.

<a id="page-561"></a>

## Appendix P.9 / branch-profile ownership

<sub>[PDF page 561](../wwaa-master-specification-v5.6.3.pdf#page=658) · section key `agent_fork_partition`</sub>

Integrate the new profiles into the same ten canonical modules and preserve one definition per identifier, authority and monetary effect.

| Owner | Added responsibility and source boundary |
| --- | --- |
| CHARTER-5.5 | Protocol-only scope, CORE-59–66, DEC-137–156, capability/version negotiation and source crosswalk. |
| SPINE-2.0 | Ancestor/checkpoint evidence, source revisions, descriptors, plan references and correction history. An evidence branch is not a money allocator. |
| WWAP-2.0 / RIGHTS | WWAA-SIG-v2 semantics, IBC client/packet contracts, import grants, exact source/destination context, status and permitted proof/disclosure profiles. |
| VOUCH-2.0 | Per-asset ancestor allocation, existing encumbrances, ClaimAndSpend money state, royalty outboxes/receivables, CLEAR fences, settlement and HCE resource accounting. |
| WWAP-COMMERCE-1.0 / LOGISTICS | Accepted physical-right registry and handover, capacity/custody conflict, care-plan continuation and scoped dispute/service recovery. Preserve existing institutional authority. |
| WWAAA-1.0 | Authorized DefaultAnchorPolicy, comprehensible saga status, bounded sponsor/fee policy, credential/key recovery and independent client migration. |
| EIGENVOUCH-2.0 | Contextual evaluation of supported historical PER/source evidence and peer behavior. No global constitutional merit score, badge advantage or intrinsic credit. |
| ROUTE / COMPUTE | Discover accepted capabilities and carry permitted requests/verification workloads. Advertisements and proof generation grant no new financial, physical or legal authority. |

Add FRK/IBC/RLK IDs and FK fixtures to the requirement matrix. Document source snapshot, allocation, packet and handover preimages once, including canonical bytes, clocks, owner fences, channel identity, status and original-operation recovery. Bind every imported obligation to its surviving grant and resource authority.

The first deliverable remains a coherent specification and audit. Optional proof circuits, asset conversion, physical quorum rules and actuarial assumptions require explicit decisions and qualification before implementation claims.

<a id="page-562"></a>

## Appendix P.10 / workflow, crypto and model ownership

<sub>[PDF page 562](../wwaa-master-specification-v5.6.3.pdf#page=659) · section key `agent_v53_partition`</sub>

Use the existing ten-module split; the new profiles refine shared interfaces instead of creating a second authority plane.

| Owner | Added work and retained boundary |
| --- | --- |
| CHARTER-5.5 | CORE-67–76, DEC-157–182, evidence-status labels and crypto precedence. No constitutional amendment or automatic universal fee. |
| SPINE-2.0 | Versioned context and evaluator observations; admitted policy/state and immutable evidence. A learned result cannot promote itself or choose a signing suite. |
| WWAP-2.0 / RIGHTS | AgentFacts extensions, typed manifests, current grant/term bindings and declared crypto/proof profiles. Metadata and signatures do not establish domain entitlement. |
| WWAAA-1.0 / CLIENT | DraftIntent orchestration, deterministic owner gates, bounded evaluator invocation, accessible escalation and original-operation recovery. Keep secret custody outside untrusted reasoning. |
| VOUCH-2.0 / CLEAR | Funded royalty allocation, single-use reserves, channels and liability caps. Apply matrix/flow/ODE models only under actual resource owners and accepted terms. |
| COMMERCE / LOGISTICS | Workflow and PoPE state, current capacity, permitted service actions and review. Preserve care plans, warranties and remedies across crypto migration. |
| ROUTE / COMPUTE / EIGENVOUCH | Discover supported capabilities, execute admitted workloads and evaluate bounded evidence. No default global reputation, authorship from MAC knowledge or implied PQ assurance. |
| Site integration repository | Implement the approved homepage/research brief with its own routing, style, content and deployment rules. Do not silently modify protocol semantics to fit a marketing claim. |

Extract schema and requirement identifiers before implementation. Maintain one registry of canonical encodings, suite and parameter IDs, policy epochs, evidence/proof statements and resource effects. Treat per-language implementations as independently checked consumers of those definitions.

Appendices AU–AX contain the crypto, workflow, model and cross-profile contracts. Preserve all earlier release gates. Record unresolved choices with a responsible owner; do not insert a mock proof or placeholder verifier that accepts success by default.

<a id="page-563"></a>

## Appendix P.11 / cryptographic resilience ownership

<sub>[PDF page 563](../wwaa-master-specification-v5.6.3.pdf#page=660) · section key `agent_v54_partition`</sub>

Apply the new research, signing and channel contracts within the existing ten-module architecture.

| Owner | Implementation responsibility |
| --- | --- |
| CHARTER / suite registry | CORE-77–84 and DEC-183–196; exact source status, suite naming and prospective activation. Keep policy changes separate from external research claims. |
| SPINE / ORIGIN | Versioned advisories, original source bytes, authenticated enrollment evidence and historical assurance labels. No universal deprecation or account-control authority. |
| WWAP / BORDER / CLIENT | Typed suite negotiation, recipient-key admission, confidential objects, stateless session authentication, software-delivery assurance and explicit unsupported paths. |
| COMPUTE / signer service | Qualified custody, exclusive optional stateful allocation, anti-rollback, fresh incarnation fences, bounded verification and complete benchmark results. |
| VOUCH / COMMERCE / LOGISTICS | Preserve original operations, reserves, accepted royalties, physical capacity, care access, warranty claims and recovery across suite changes. |
| PER / ATTEST / EIGENVOUCH | Carry actual source-authentication and time/authority basis. A channel MAC or newly signed wrapper cannot establish old authorship, human identity or real-world execution. |
| HIA research repository | Update Chapter 35 public brief using the revised Chapter 36 selection and Chapter 38 assessment. Keep exact candidate/deployment labels and all prior copy-preservation rules. |

Implementers must map RCH/SIG/CHN and V54 fixtures to the existing owners, retain earlier CRY/FLW/MOD cases, and report every unresolved cryptographic composition or implementation choice. A proposal is not executable merely because its fields parse.

Appendices AY–BB supply evidence, signature, channel and combined fixtures. No new ledger, constitutional amendment, native-token requirement or unbounded proof service is created.

<a id="page-564"></a>

## Appendix P.12 / decay and hold ownership

<sub>[PDF page 564](../wwaa-master-specification-v5.6.3.pdf#page=661) · section key `agent_v55_partition`</sub>

**Proposed v5.6.1 application** · [553a / Trace one operation across owners](#page-553a)

Implement the new accounting within the existing owners; do not create a second money ledger inside a client.

| Owner | Required work and dependencies |
| --- | --- |
| CHARTER / asset policy | CORE-85–94, DEC-197–214, profile versions, temporal/rate convention, precision horizon, exemption type and prospective migration. |
| VOUCH / VOUCH-COMMONS | IDX/HLD/CMS accounting, exact numerator ledger, private share reservations, public conversions, original-operation recovery and receipt-credit consumption. |
| WWAP / CLIENT broker | Typed quote and all-in approval; price versus carry versus fee; reserve through the actual authority, display every commitment and reject unsupported required semantics. |
| BORDER / COMMERCE | Exclusive seller lien and service admission; partial fulfillment, cancellation, refunds and fee waterfall with preserved prior obligations. |
| DISPUTE / LABOR / ATTEST | Funded extensions, fault allocation, warranty continuity and claims/runoff. Keep offer-capacity decay distinct from underlying currency decay. |
| COMMONS / HCE / CARE | Ownership and purpose restrictions; separate carry sponsor; outbound private funding; care continuity; no grant-funded manufactured fee credit or eligibility inference. |
| FORK / PARTITION / rail drivers | One issuer/asset index generation and allocation authority, bounded offline assumptions, idempotent cross-domain release and actual payment finality. |

Implementers must preserve prior CRY/FLW/MOD and all accepted asset rules. Use the Appendix BC examples as a reference, then map each specified fixture to the real implementation. Do not count a passing arithmetic model as a concurrency or solvency proof.

Appendices BC–BF hold the new sketches and fixtures. No universal demurrage rate, constitutional amendment, forced asset migration or real debit is created by this documentation.

[← Appendix O — Commerce and logistics contracts](appendix-o-commerce-and-logistics-contracts.md#page-549) · [Contents](README.md#contents) · [Appendix Q — Rights contracts →](appendix-q-rights-contracts.md#page-565)

