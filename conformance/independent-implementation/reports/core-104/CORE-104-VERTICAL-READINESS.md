# CORE-104 vertical readiness

**State of 24 December 2026 · Synthetic data only · No named project took part**

This report asks for nine areas what a real participant would still have to do. An outside coding agent took the published guide and the installed SDK, without reading its source, and built a small integration for each area. The two last columns of the first table come from the [examination](CROSS-IMPLEMENTATION-RESULTS.json) of both programs.

The names of projects say who could use such an integration. None of them was asked, took part, agreed or approved anything. All native records were made up.

## Overview

| Area | Capability | Kit of the SDK | Cases passed by `wwaa-sdk` | Cases passed by `wwap-go` | Native library | Separate operator |
| --- | --- | --- | --- | --- | --- | --- |
| [Standing and enforcement](#standing-and-enforcement) | `temporal-standing.examine` | generated, checked and adapted | 22 of 22 | 22 of 22 | none | none |
| [Shared memory](#shared-memory) | `memory.reconcile` | generated, checked and adapted | 3 of 3 | 3 of 3 | yes, synthetic data | none |
| [Agent discovery](#agent-discovery) | `registry.resolve` | generated, checked and adapted | 3 of 3 | 3 of 3 | none | none |
| [Agent interoperability](#agent-interoperability) | `message.examine` | generated, checked and adapted | 3 of 3 | 3 of 3 | none | none |
| [Payment](#payment) | `payment.examine` | generated, checked and adapted | 4 of 4 | 4 of 4 | yes, synthetic data | none |
| [Commerce and booking](#commerce-and-booking) | `commerce.reconcile` | generated, checked and adapted | 3 of 3 | 3 of 3 | none | none |
| [Research](#research) | `science.revalidate` | generated, checked and adapted | 3 of 3 | 3 of 3 | none | none |
| [IT operations](#it-operations) | `enterprise.examine` | generated, checked and adapted | 3 of 3 | 3 of 3 | none | none |
| [Economic accounting](#economic-accounting) | `economics.reconcile` | generated, checked and adapted | 3 of 3 | 3 of 3 | none | none |

The cases of an area compare a report with a published example. They test the comparison: missing facts, wrong types, contradictions. They show nothing about a service in that area. What two independent programs did exchange is the shared part of every area: offers, withdrawals, search, the reference of evidence and the count of useful history.

## What applies to every area

| Question | Answer |
| --- | --- |
| Readiness of the Python SDK | Offers, withdrawals, catalogs, search with completeness, local history and the nine comparisons. The caller supplies signing, current authority, storage, transport and terms. |
| Readiness of the Go program | The same records and decisions, with the same duties for the caller. It has no generator for kits and no example for an area. |
| Between both programs | Each reads what the other signs and reaches the same candidates. Nobody has examined an area between two operators. |
| Discovery | One offer for the service and one for the adapter, so that each earns its own history. An offer names a capability. It proves none. |
| Permission | An offer, a match, a payment and a good history permit nothing. The owner of an effect checks its mandate at the moment of the effect. |
| Replacement | Another provider, adapter, observer, settlement operator or directory can take each place without a change of the profile. |

## Standing and enforcement

| Question | Finding |
| --- | --- |
| Possible participant | Tim Zlomke with Temporal Standing, Moral Clarity AI and its Harmonic gateway. Not contacted, no endorsement |
| Least work | Read the grant, the policy at commitment, the reason of the receiver and the number of postings. Keep the receiver as it is. |
| What the native system already does | Grant and revocation records, the current policy, the refusal at the receiver, unique references for each operation. |
| Duties of the adapter | Translate PRESERVED, DEFEATED and UNRESOLVED without loss, keep the operation identity through a retry, and read postings from another source than the receipt. |
| Final word about the effect | The receiver at its own boundary. Discovery and examination cannot override it. |
| Evidence | State of the grant, limit at commitment, reason, postings at commitment and after the retry, read by an observer that the receiver does not control. |
| Settlement | Free, or a fee for the examination. The examined refund is a separate amount. |
| Discovery | `temporal-standing.examine` with effect `observe`. The adapter has its own offer |
| Privacy | Order, agent and policy data stay with the operator. Only the scoped observations leave. |
| Recovery | Repeat the original reference after a lost reply. A committed effect stays committed when standing is lost later. |
| Still missing | Two separate operators, live signing keys, a reader of postings outside the receiver, terms for the exchange of records. |

## Shared memory

| Question | Finding |
| --- | --- |
| Possible participant | Automerge, as a library that already merges replicas. Not contacted, no endorsement |
| Least work | Read two branch heads and the state that the owner accepted. |
| What the native system already does | Merge without coordination, complete change history, conflict values, stable change hashes. |
| Duties of the adapter | Keep both histories. Say that a clean merge is no permission to promote a claim. Give null for an unread promotion count. |
| Final word about the effect | The owner of the authoritative memory. |
| Evidence | Both heads, the retained history, the decision of the owner, an independent count of promotions. |
| Settlement | Free is simplest. A paid reconciliation needs its own evidence of use. |
| Discovery | `memory.reconcile` with effect `observe`. The adapter has its own offer |
| Privacy | Contents, claims in dispute and replica histories stay with the owners. Heads and counts are enough. |
| Recovery | Keep predecessors after a partition. A correction never deletes the earlier record. |
| Work with a native library | `@automerge/automerge` 3.6.0 ran the published [reconciliation experiment](../../../../research/partition-reconciliation/README.md) twice with the published answers. Two local replicas, no second operator. |
| Still missing | A reader for a real store, a proof that no change is missing, an owner who decides about meaning. |

## Agent discovery

| Question | Finding |
| --- | --- |
| Possible participant | MIT Project NANDA with AgentFacts. Not contacted, no endorsement |
| Least work | Read one registry entry, one current revision at the origin and the list of contacted endpoints. |
| What the native system already does | Names, signed facts, revisions, caching and lookup across registries. |
| Duties of the adapter | Bind an entry to the authority of its issuer. Treat a locator as a hint. Never fetch an address because a record names it. |
| Final word about the effect | The origin for its revision and withdrawal. The caller for its own network access. |
| Evidence | Entry, authorized current revision, audience, selected revision, contacts with outdated endpoints. |
| Settlement | Free, or a fee for the lookup. Payment does not improve freshness. |
| Discovery | `registry.resolve` with effect `observe`. The adapter has its own offer |
| Privacy | A query discloses names and intent. Decide about disclosure before asking a registry. |
| Recovery | Keep withdrawals and conflicts. When the origin cannot be read, the result is unresolved. |
| Still missing | A live resolver with authenticated delegation, limits for freshness, a durable store for withdrawals. |

## Agent interoperability

| Question | Finding |
| --- | --- |
| Possible participant | AGNTCY, and bridges to MCP or A2A. Not contacted, no endorsement |
| Least work | Read one native envelope, the audience after translation, the mandate and the writes at the receiver. |
| What the native system already does | Transport, envelopes, identity of the sender, schemas. |
| Duties of the adapter | Keep operation, audience, participant and critical conditions. Refuse a translation that would lose one of them. |
| Final word about the effect | The receiver, which checks the mandate. |
| Evidence | Requested operation, translated audience, mandate, admission and an independent count of writes. |
| Settlement | Free or a fee for the translation. A fee for a message is no right to execute. |
| Discovery | `message.examine` with effect `observe`. The adapter has its own offer |
| Privacy | Payloads stay between the two parties. The observer gets derived facts. |
| Recovery | Refuse a retry without authority. After an uncertain delivery ask the receiver. |
| Still missing | Codecs for real envelopes, authenticated delivery, a receiver that enforces the mandate. |

## Payment

| Question | Finding |
| --- | --- |
| Possible participant | x402, as an open payment protocol. Not contacted, no endorsement |
| Least work | Read the identity of the payment and the ledger of the rail. |
| What the native system already does | Payment requirements, signed payloads, verification and settlement by a facilitator. |
| Duties of the adapter | Bind scheme, network, asset, precision, amount, payee, request and replay identity. Keep UNKNOWN until the rail answers. |
| Final word about the effect | The rail and its owner. |
| Evidence | Number of deliveries, original and settled identity, payee, finality, debits after the retry. |
| Settlement | Any rail with an exact asset, precision and finality. The fee for the examination is another payment. |
| Discovery | `payment.examine` with effect `observe`. The adapter has its own offer |
| Privacy | Payer, payee and references are sensitive. They never belong in a catalog. |
| Recovery | Ask for the original payment after a lost reply. Never pay again because the answer is unknown. |
| Work with a native library | `@x402/core` 2.35.0 encoded, decoded and matched one synthetic requirement and payload in the [probe of the SDK](https://github.com/worldwideagent/wwaa/tree/integration/core-104-independent-conformance/examples/x402). No facilitator, no signature check, no funds. |
| Still missing | Verification on a live rail, a rule for finality, access to a ledger that the payee does not control. |

## Commerce and booking

| Question | Finding |
| --- | --- |
| Possible participant | An independent booking operator. Not contacted, no endorsement |
| Least work | Read the order, the inventory, the capture and the replacement grants. |
| What the native system already does | Orders, stock, captures and refunds, each with its owner. |
| Duties of the adapter | Follow one cancellation through all owners. Keep the budget reserved while the capture is unknown. |
| Final word about the effect | Each owner for its own part: booking, stock, payment, budget. |
| Evidence | Durable closure of the booking, state of the stock, final or unknown capture, reserved budget, replacements after the retry. |
| Settlement | Free or paid. Booking, refund, replacement and examination have separate identities. |
| Discovery | `commerce.reconcile` with effect `observe`. The adapter has its own offer |
| Privacy | Travel, order and payment data need limits for disclosure and storage. |
| Recovery | Close the original before a replacement. At most one replacement. |
| Still missing | A closure across separate owners, a proof for released stock, repeated requests without a second effect. |

## Research

| Question | Finding |
| --- | --- |
| Possible participant | Research institutions and publishers. Not contacted, no endorsement |
| Least work | Read the status of a claim and its record of origin. |
| What the native system already does | Versions, corrections, withdrawals and citations. |
| Duties of the adapter | Bind the exact version, the correction and the attribution. Keep history and block new reliance. |
| Final word about the effect | The publisher for the status, each reader for its own reliance. |
| Evidence | Status, correction, retained attribution, decision about reliance. |
| Settlement | Free or funded. A withdrawal does not cancel what was already earned. |
| Discovery | `science.revalidate` with effect `observe`. The adapter has its own offer |
| Privacy | Unpublished claims and the names of reviewers stay with their audience. |
| Recovery | Keep attribution and correction after a withdrawal. Examine again what depended on the claim. |
| Still missing | Authenticated status feeds, exact identity of versions, proof of rights and authorship. |

## IT operations

| Question | Finding |
| --- | --- |
| Possible participant | Operators of IT automation platforms. Not contacted, no endorsement |
| Least work | Read the history of the queue, the change window at commitment and the writes on the target. |
| What the native system already does | Queues, approvals, change windows, tickets and audit logs. |
| Duties of the adapter | Keep the identity of the action through delay and retry. Check standing again at the writer. |
| Final word about the effect | The last writer. Admission to the queue decides nothing. |
| Evidence | Admission, deliveries, window at commitment, reason, writes after the retry. |
| Settlement | Free or paid. A payment or an approved ticket is no right to write. |
| Discovery | `enterprise.examine` with effect `observe`. The adapter has its own offer |
| Privacy | Device names, tickets and commands stay in the company. |
| Recovery | Check current standing before each retry. Clear a lost reply with the original writer. |
| Still missing | A real queue and writer, a durable identity for actions, an observer on the device side. |

## Economic accounting

| Question | Finding |
| --- | --- |
| Possible participant | Academic economists. Not contacted, no endorsement |
| Least work | Read one closed sale and its division. |
| What the native system already does | Accounts, receipts, contracts about shares. |
| Duties of the adapter | Count each economic unit once. Keep whole units in balance. Keep the roles of service and adapter apart. |
| Final word about the effect | The owner of the settlement for postings, the owner of the use for its admission. |
| Evidence | Verified use, origin of the adapter, funded total, both shares, number of separate sales. |
| Settlement | Free, sponsored, fiat, KNC or an agreed division. Test units are no support for KNC. |
| Discovery | `economics.reconcile` with effect `observe`. The adapter has its own offer |
| Privacy | Funding relations and contracts can be confidential. Publish no wallet graph. |
| Recovery | A replay adds nothing. Refunds and disputes are corrected forward. |
| Still missing | Proof of rights and funding, detection of common control, refunds and disputes across owners. |

## Order of work

1. **Standing** has the smallest distance to a real examination. The four questions, the synthetic [exchange](../../../../composition/downstream/EXCHANGE.md) and a receiver in another language exist. Two operators are missing.
2. **Memory and payment** already run with a native library. Each needs an owner who decides and a ledger that the other side does not control.
3. **Discovery and interoperability** need a live partner, since their question is whether separate parties agree about current authority.
4. **Commerce and enterprise** need more than one owner of effects. They follow when the first two areas have been examined between operators.
5. **Research and economics** depend most on rights, control and disclosure. Their open questions are organizational more than technical.

An area moves up in the [qualification matrix](../../QUALIFICATION-MATRIX.md) only with an examination of that area.
