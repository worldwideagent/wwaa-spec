# Chapter 1 — Concept and architecture

WWAA Master Specification v5.3, Engineering Draft 0.1 (public edition) · PDF pages 79–84 of 647

> Converted mechanically from the PDF, which is the authoritative text. Figures appear only in the [PDF](wwaa-master-specification-v5.3.pdf).
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. Text licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); the code boxes are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See [Licence](../../README.md#licence).

[← Master v5.3 shared contracts](00-shared-contracts.md) · [Contents](README.md) · [Chapter 2 — Memory and provenance →](02-memory-and-provenance.md)

<a id="page-79"></a>

## WWAAA / the idea in one picture

<sub>PDF page 79 · section key `edge_picture`</sub>

A local assistant organizes approved material, finds missing expertise and accounts for explicitly funded rewards.

*Figure 3. WWAAA is the local application. SPINE governs memory; WWAP-ROUTE finds expertise; WWAP carries consultations; VOUCH records funded obligations.*

Start with one useful local node. Select folders, inspect what was captured, review draft knowledge and ask questions. The node can use approved local memory immediately; it does not require a populated public marketplace.

When knowledge is missing, policy may permit a mesh consultation, a web/paper lookup or a Request for Knowledge. Each source remains attributable, each purchase is bounded, and external evidence enters as an Episode before local approval.

> **TWO CONTROLS STAY VISIBLE**
>
> The owner decides what becomes authoritative or public. The payer decides what is funded. A citation creates an evidence link; money becomes payable only through an accepted, funded allocation and a valid beneficiary claim.

<a id="page-80"></a>

## Why a knowledge service layer?

<sub>PDF page 80 · section key `problem`</sub>

An autonomous consumer needs more than content retrieval: it needs an accountable path from an external claim to a local decision.

### The three tensions

First, a producer may want to sell the application of specialized knowledge while retaining its source material. Bulk copying makes later attribution, licensing and correction difficult to enforce operationally. WWAA offers consultation as the primary interface, with an explicit disclosure and commercial contract.

Second, an agent may treat retrieved text as if it were current authority. A plausible answer can be outdated, adversarial, outside the consumer's operating scope or contradicted by local evidence. Persisting it in a vector index does not resolve any of those questions. The architecture makes origin, admission and promotion distinct.

Third, organizations need collaboration without collapsing their administrative boundaries. Research, operations and legal teams can expose governed services while retaining separate credentials, datasets and approval rules. Shared service discovery does not require a shared unrestricted corpus.

| Participant | Value offered | Obligation retained |
|---|---|---|
| Knowledge publisher | Metered access, versioned attribution and optional royalties. | Maintain evidence, disclosure controls and correction feeds. |
| Consumer / agent owner | Reusable expertise with traceable dependencies. | Apply local policy, validate suitability and handle withdrawals. |
| Upstream creator | A defined place in a licensed allocation graph. | Establish identity, rights and the commercial terms of reuse. |
| Organization / consortium | Cross-boundary collaboration with chargeback and audit. | Operate identity, budget authority, dispute rules and recovery. |

### Where the concept is most useful

Start with high-value, changing knowledge whose owners already have a reason to maintain it: scientific methods, operational procedures, curated technical datasets or specialist advisory services. Commodity public facts and low-value anonymous traffic may not justify the receipt, governance and payment overhead. The pilot should test that economic distinction.

<a id="page-81"></a>

## One ecosystem / separate authorities

<sub>PDF page 81 · section key `planes`</sub>

Memory, service execution, physical observations, trust and value share interfaces while retaining distinct decision authorities.

*Text in the figure:*

- **WWAAA / owner-controlled composition**: Disclosure, purchasing and action mandates
- **ROUTE / scoped discovery, capability and rights hints**
- **SPINE / memory and policy**: Revisions, provenance, promotion; Evidence and egress boundaries
- **WWAP / accepted contract**: Usage, grants, price and supply; Required evaluation and assurance
- **Service authority**: Compute, work and resources; Trade, capacity and custody; Recovery and remedies
- **EigenVouch**: Scoped outcome evidence; Observer policy and coverage; No action authority
- **VOUCH**: Money, use and security; Per-asset accounting; CLEAR / optional Commons

*Figure 4. WWAAA composes the ecosystem. Accepted rights, scarce information, service capacity, evaluation and money retain distinct authorities.*

ROUTE discovers eligible services. WWAP binds rights, price and evidence. SPINE governs memory and observations; Commerce owns orders, work, stewardship and migration state; Logistics owns handoff records. EigenVouch evaluates scoped evidence. VOUCH owns finite obligations, eligible-use allocations and selected economic profiles. WWAAA composes these authorities. CARE keeps private support decisions and delivery separate; VOUCH-CONTINUITY finances accepted service from its own budget.

A shared envelope provides correlation and verifiable linkage. It does not make a remote payment, an HTTP response, a database commit and another organization's promotion one atomic transaction. Each plane has its own state machine, timeout behavior and recovery obligations.

> **DESIGN PRINCIPLE**
>
> The protocol carries evidence across a boundary. The receiving authority still decides what that evidence permits inside its own boundary.

<a id="page-82"></a>

## One request across the complete ecosystem

<sub>PDF page 82 · section key `ecosystem_workflow`</sub>

The same identities connect knowledge, execution, origin evidence and money; each authority commits only its own decision.

| Step / owner | Contract and durable evidence |
|---|---|
| 1\. Capture / WWAAA + SPINE | Snapshot approved source bytes into Episodes. An optional SPINE-ORIGIN extractor attaches profile-bound evidence; approved memory and claim rights remain separate decisions. |
| 2\. Plan / local policy | Decide whether the task can run locally. Classify any proposed remote payload, including summaries, draft tokens, probabilities, activations and traces. A sealed/no-egress profile stays local. |
| 3\. Discover / WWAP-ROUTE | Find eligible services under namespace, audience, rights, freshness and assurance gates. A catalog/route hint grants no use, spending or capacity authority. |
| 4\. Accept / WWAP + VOUCH | Bind usage, exact license, supply/allocation terms, asset, amount, failure rules and mandate. Information reservations, service capacity and money holds remain separate. |
| 5\. Execute / profile authority | Deliver the accepted knowledge, compute, physical task or stewardship unit. Preserve installation/state epochs, observations, partial results and custody exceptions without claiming signatures prove physical truth. |
| 6\. Verify / consumer policy | Verify the declared evidence and observation boundary. A signature, execution proof, similarity match or custody scan does not itself establish truth, authorship, condition or liability. |
| 7\. Clear / VOUCH | Allocate accepted value once against eligible service/use. Security, carrying charges and custody duties retain their types. CLEAR discharges eligible debts; cycles do not manufacture new demand or royalty use. |
| 8\. Admit and repair / SPINE + WWAAA | Record the result as an Episode; locally adjudicate promotion. Origin challenges, factual withdrawals and economic recovery follow linked, distinct workflows. |

Link approved input/source evidence -> request/quote/mandate -> service object (job, order or itinerary) -> result/usage/custody observations -> economic operation/allocation -> evaluation and local admission. Optional records appear only where applicable. Access-controlled references preserve private fields.

> **ONE ECOSYSTEM, MULTIPLE CONTRACTS**
>
> Knowledge, compute, commerce and logistics retain service-specific contracts. RIGHTS/SCARCITY constrain permitted use and supply; domain evaluation adds outcome evidence; CLEAR discharges eligible obligations; Commons adds separately funded programs. Reuse shared identities and recovery patterns without merging authorities.

<a id="page-83"></a>

## Epistemic double-entry

<sub>PDF page 83 · section key `double_entry`</sub>

Every accepted exchange leaves accountable records on both sides: what was supplied and what the recipient decided to do with it.

| Publisher entry | Consumer entry | Shared binding |
|---|---|---|
| Question accepted under a quote and license. | Purpose, budget and requested assurance recorded. | Request digest, quote ID and policy digest. |
| Exact answer issued against a pinned snapshot. | Exact answer retained as an external Episode. | Answer digest, issuer and dependency manifest. |
| Economic claim and allocation committed. | Consumption debit or payment obligation recorded. | Intent, receipt and allocation digest. |
| Correction or withdrawal published. | Affected use marked stale and revalidated. | Revision ID, withdrawal ID and notification cursor. |

The term is an architectural analogy. Epistemic entries are paired evidence records; they do not obey a numerical conservation law. Monetary double-entry does: postings balance independently within an asset. A counterparty can fail to acknowledge an epistemic event, so the local record must distinguish sent, received, accepted and promoted states.

### Six invariants for the first implementation

- Ingress cannot promote. Remote principals may submit claims; they cannot advance the consumer's State or main Notes branch.
- Every effect is attributable. Record tenant, principal, request digest, policy revision and idempotency key.
- History is preserved. Corrections create new revisions or events; they do not rewrite evidence.
- Money is conserved. A posting balances by asset; allocations cannot exceed their explicitly defined pool.
- Use can be revalidated. Accepted outputs retain exact dependency versions and withdrawal status.
- Uncertainty is explicit. Pending indexes, unknown payment status, incomplete lineage and unverified proofs never masquerade as completion.

<a id="page-84"></a>

## Boundaries and interoperability

<sub>PDF page 84 · section key `scope`</sub>

WWAA adds memory-admission and economic semantics to existing application integrations.

MCP supplies tools, resources and prompts within a client-host-server architecture. A2A supplies agent discovery and task/message exchange. A WWAA adapter can use those interfaces to carry a consultation and its signed result. The proposed addition is a contract for admission, versioned provenance, correction and clearing. It is not a replacement for either protocol or their security models. \[[2](references.md#ref-2), [3](references.md#ref-3)\]

| Boundary | Permitted crossing | Enforcement point |
|---|---|---|
| Discovery -> publisher | A candidate endpoint and signed capability evidence. | Namespace delegation, egress, expiry and local trust policy. |
| Publisher corpus -> answer | A bounded result under the license and disclosure policy. | Retrieval scope, model input policy, egress review and query budget. |
| External answer -> local memory | Append-only Episode with verified envelope and origin. | Ingress identity, schema validator, quarantine and storage ACL. |
| Episode -> operational authority | A new approved revision with explicit supporting evidence. | Privileged promotion service and transactional invariants. |
| Accounting -> action permission | Budget or payment evidence only. | Action authorization remains a separate local decision. |
| Reputation -> acceptance | A scoped risk signal with current evidence. | Consumer policy; mandatory tests and restrictions still apply. |

### Threat model

Assume remote content can contain malicious instructions, a publisher can omit sources, consumers can collude, workers can crash, callbacks can repeat and indexes can lag. A host administrator or signing-key compromise is a separate trust failure that signatures alone cannot contain. Record those dependencies in the deployment assurance profile.

A sealed deployment controls corpus egress through models, embeddings, logs, backups and exports. Derived summaries, tokens, probabilities and activations can disclose private information. A no-egress profile stays local; remote compute requires explicit recipient/payload policy, even when raw documents remain on disk.

[← Master v5.3 shared contracts](00-shared-contracts.md) · [Contents](README.md) · [Chapter 2 — Memory and provenance →](02-memory-and-provenance.md)
