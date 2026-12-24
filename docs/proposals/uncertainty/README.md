# Participant choice and bounded uncertainty

**Proposed application of CORE-101 for the next WWAA review, 23 December 2026.** This text is for incorporation across the charter, contract formation, recovery, clearing, disputes and conformance. The UNC labels are local review identifiers. Existing editions, signed agreements and wire formats keep their original meaning.

Read the companion [private evidence and independent review clauses](REVIEW.md). They specify how parties can choose a procedure without choosing the eventual panel, what reviewers may learn, and when even unanimous agreement is insufficient.

At the point of use apply [proposed CORE-102 on Temporal Standing](../temporal-standing/README.md) alongside UNC-02, UNC-04 and UNC-05. A refusal or hold for a new effect leaves any earlier uncertain execution under recovery. Every substituted provider and every new disclosure needs its own assessment.

Apply [proposed CORE-103](../evidence-reliance/README.md) to the decision to rely on an observation. Parties may select different evidence procedures. A recipient must preserve any material limitation and its own reason for acting.

## Why this belongs in the protocol

Connectivity, cooperation and agreement can all end. Two communities can exchange the same history after years apart and reach different decisions about a scientific withdrawal, a service or a debt. Neither community should have to adopt the other's software or tribunal to preserve what happened.

Participants choose who can decide, how to settle, how to contest a decision and what happens if that decision maker disappears. WWAA defines what must survive those choices. A participant should be able to say no before committing, see the limits of the promises being made, and take an unresolved case elsewhere when the accepted rules allow it.

Consider a guest who signs a booking and loses contact with the host. A payment provider could still capture the charge. The parties can arrange a second provider, a funded accommodation guarantee or independent review ahead of time. None of those choices makes a missing bank response evidence that the charge is dead. The guest can still obtain help while the original exposure stays visible.

## Proposed text

Capitalized requirements below apply to implementations claiming this proposed contract under CORE-101. All supported effects require an explicit failure posture. Simple operations can meet it with a local rule. An independent settlement engine, remote adjudicator or particular data structure is optional.

The [class of each clause](#who-each-clause-binds) says whom it binds. A clause of a negotiated profile binds only parties that agreed to this profile for the effect. A clause of the agreement lists what the parties decide for themselves.

### At negotiation and acceptance

**UNC-01. Participant choice.** An implementation MUST let a participant refuse an offered settlement procedure, decision authority, evidence policy, dispute forum or exit method. Where it supports more than one, it MUST let the participants choose among them. Supporting only one is allowed when this is disclosed. Candidates MAY be open source, proprietary, cooperative, manual, multi-party or entirely local. No client, directory, default provider, founder, SDK, ranking or economic observer gains authority by its position. Disclose fees, dependencies, operator conflicts, data access, review costs, supported alternatives and material exit restrictions before acceptance. A party MAY decline a candidate. If no acceptable method exists, stop before binding new work. A participant cannot force a counterparty to support every method.

**UNC-02. Portable terms.** For each effect, the accepting parties MUST bind the procedure and version, material configuration, decision scope, authoritative writer, testable result or adjudication rule, finality assumptions, evidence format, remedies and amendment process to the accepted terms. Identify mandatory protections inherited from other profiles, including third-party claims. Use the negotiated canonical representation and retain the permitted bytes. A mutable URL, brand name or hash without obtainable terms is insufficient. Reject unsupported critical behavior. Incompatible private procedures require a separately identified profile and explicit consent. They MUST NOT claim conformance with a profile whose requirements they omit.

The provider MAY keep its internals private. It MUST expose sufficient evidence and observable behavior for the agreed assurance level, including portable status and recovery. If a result depends on an opaque decision maker, say who must be trusted and what a successor can independently verify. A party can choose that trust assumption, subject to profile requirements. A provider cannot describe an unverifiable result as independently reproducible.

**UNC-03. Per-effect fallback.** Before accepting the effect, record the following fields or their profile equivalents. A field is compulsory when an enabled profile, a mandatory duty or the accepted terms use it. A missing compulsory field MUST withhold the dependent commitment. Explicitly mark the other fields as inapplicable. A simple purchase can name one profile that settles most of them.

| Contract decision | Minimum content |
| --- | --- |
| Scope and authority | Original operation, domain, unit, revision, affected rights, parties and delegates, final writer per effect, generation and downstream coverage |
| Evidence | Sources, authority, freshness and clock uncertainty, independence assumptions, acceptable alternatives, contradictions and correction rules |
| Exposure | Asset, precision, quantity, peak loss or capacity, existing reserves, independently controlled limits, funding owner and shortfall treatment |
| Deadlines | Acceptance, service, review, notice, outage, funded horizon, response and escalation clocks with separate consequences |
| Dispute | Standing, adjudicable predicate, scope of interim relief, review authority and cost, confidentiality, conflicts, challenge, appeal and accessible human route |
| Continuity | Allowed independent work, protection of earned rights, separately funded assistance, export scope and custody, refusal and provider exit |
| Surprise | Which automatic actions stop, who may investigate, next status time, maximum provisional restraint and amendment authority when no listed contingency applies |

### When facts are incomplete or contested

**UNC-04. Separate facts from powers.** For each relied-on fact distinguish at least satisfied, established negative, missing, stale or uncertain time, conflicting, and outside the authority's scope. Preserve the material reasons together. Reject malformed inputs at the trust boundary. An authenticated observation proves only the statement within its scope. Group corroboration by independently supported origin. Cloned reports, affiliated validators and aliases MUST NOT multiply evidence weight. Where independence is required but unproven, withhold that inference. A raw accusation has no unilateral power to freeze money or silence unrelated activity.

**UNC-05. Unanticipated conditions.** If an event fits no accepted rule, a required fact is unresolved or the declared fault model fails, the responsible owner MUST withhold the dependent irreversible action at its last controllable point. Record in-flight effects, including those already beyond that point. Preserve existing exposures, remedies, scoped status, authorized export and unrelated safe work. Supply a recovery record with original identifiers, affected units, known facts, gaps, remaining exposure, current owner, next review and permitted actions. A new event type cannot appoint a fallback, infer permission or silently turn a recommendation into a commit.

A review deadline triggers the agreed status, assistance or escalation step. A temporary restriction MUST end at its own bound unless independently renewed under valid, funded terms. A deadline MUST NOT establish a separate effect's non-use. An optimistic completion rule may decide only the predicate explicitly assigned to it, under the accepted notice and outage conditions. If the final owner never answers, the effect may remain unresolved indefinitely. Report that risk at acceptance. An operator unable to tolerate it must obtain an enforceable alternative or decline.

**UNC-06. Bound the cost of dissent.** Within one order, or within the scope of one agreed dispute profile, the authorized owner MUST aggregate provisional amount, elapsed restraint, review spend and retry limits over the same underlying exposure. Count review spend for each party. Keep the agreed appeal allowance of each party in a budget of its own. Use a canonical loss group grounded in the obligation, beneficiary, unit, protected interest and cause. Refiling, new keys, parallel forums, assignment, filing an appeal, migration and restore MUST NOT by themselves renew those budgets or extend a restraint. Only the independent authority named in the terms can extend a restraint under UNC-05. Each extension has its own end and funding and counts toward the maximum total restraint in the accepted terms. Reserve a funded route for good-faith challenges and protected reporting. Exhaustion triggers independent escalation and ends unsupported restraint. A party cannot spend another party's appeal allowance by flooding intake. Keep distinct harms and separately funded urgent help available. Provide correction and appeal of false grouping. Suspected affiliation alone is insufficient to impose sanctions.

**UNC-07. No gain from ambiguity.** Parties MUST NOT infer new authority, release, forfeiture, credit, standing, payout or trust from the absence of required evidence. An outcome that the parties signed in advance for this case is a term of their agreement and is not inferred. It can say, for example, what happens to the payment of one order when a named event or decision has not arrived by a stated time. It applies only to the amounts and rights that the agreement names. It MUST NOT be read as evidence that an independent effect did not occur. Record obstruction separately under the agreed proof and review rules. A party controlling missing evidence cannot appoint itself the sole judge or earn a delay premium for withholding it. Penalties require attributable conduct, a covered duty, notice, decision and bounded recourse. A reversed decision or honest disagreement alone is insufficient. Preserve confidential reporting and independent assistance even if an economic claim is denied.

### Money, rejoining and exit

**UNC-08. One loss and one recoverable amount.** Before an automatic compensating draw, an authoritative owner MUST reserve against the same loss across every source that it controls, can observe or has been told of. Consider refunds, chargebacks, insurance, warranties, awards, subrogation and pending external instructions. State before acceptance which of these sources the owner cannot observe. The accepted terms MUST say who reports a recovery from such a source and who returns an excess. Use an exclusive writer or enforceably disjoint sublimits. Link aliases and correlated receipts to the original fact. A copied journal or unsigned forecast cannot enforce exclusivity. Disclose any unenforceable cross-rail overlap. If the observable sources cannot be shown to be disjoint, withhold the draw or obtain independently funded, separately authorized assistance. A source that nobody disclosed and the owner could not observe does not by itself block a draw.

For one asset and one compensatory loss, let L be the adjudicated eligible loss, R verified net prior recoveries from all observed or reported sources, U pending draws from those sources that can still succeed and F independent available backing after settling prior payments and reserving U. The next additional automatic draw MUST obey

```text
0 <= additional_draw <= min(F, max(0, L - R - U))
```

Serialize this comparison with reservation and event identity. Count each payment once. A late independent credit MUST remain visible even when it creates excess. Report actual excess and potential overlap separately, stop further duplicative awards and open authorized reconciliation. Do not silently claw back, discard an external fact or finance the difference from protected reserves. Distinct contractual damages need a distinct basis and funding.

**UNC-09. Preserve allocation semantics.** Pin the asset, exponent, eligible pool, graph, beneficiary identities and ordering, weights, zero-weight policy, rounding boundary, tie rule, residual recipient and algorithm version at use. Verify accepted test vectors before claiming equivalent deterministic engines. Before an engine divides an amount automatically, it MUST check that it implements the complete rule that the accepted terms bind. If the rule is missing, unknown or different, the engine MUST NOT post any part of the division. The whole amount stays reserved, and the parties see why. Equal weights, or equal results for a round amount, do not show equal rules. A method permitting multiple valid outcomes MUST specify the admissible set and the binding selection event. Once selected, replay that event. If engines disagree, retain original earned claims and quarantine the disputed delta where safely separable. Prevent selection after observing the more favorable answer.

**UNC-10. Rejoin without compulsory agreement.** Exchange only permitted evidence. Preserve concurrent histories, exact view and write frontier, causal gaps, authority at decision time and later corrections. Record receipt, visibility, actual use, notice and local recognition separately. A converged document does not confer admission, retrospective consent, a collectible debt or authority to reverse an earlier payment. A recognized common finding still needs member-specific effect authority. See [REC-01 through REC-10](../../../research/partition-reconciliation/PROPOSAL.md). Automerge is one possible implementation.

**UNC-11. Exit and substitution.** Participants MUST be able to export permitted canonical state, pinned terms, operation and evidence references, outstanding rights, obligations, review budgets, accepted rulings and unresolved effects. Retain recoverable bytes or disclose availability dependencies before acceptance. A proprietary extension MUST NOT be the sole means of exercising a promised portable right. Test recovery with an independent reader. Protect privacy and third-party rights throughout.

A replacement requires the pre-authorized choice or a valid amendment by all required parties. Check scope, status, equivalent semantics, destination acceptance, unsettled effects, any required external approvals and exclusive writer cutover. Serialize the generation change with the owner and recheck before dispatch. If the incumbent is unavailable, a successor MAY reconstruct permitted history. It MUST NOT spend from a copied balance or reissue a live authorization. An unfenced writer leaves the affected operation read-only. New work can use a different contract and disjoint resources. No party acquires a unilateral right to abandon debt or rewrite settled terms.

**UNC-12. Evidence for a claim.** For each enabled composition, owners MUST demonstrate at least a permitted trace, denial, missing and conflicting evidence, unexpected input, and reordered and duplicated delivery. Where the composition has these functions, they MUST also demonstrate withdrawal before use, recovery across a writer change and an exit attempt. Otherwise the claim names the function that is absent. Include a refusal or counterexample when a necessary premise is removed. Name every remaining trusted party and excluded failure. A test of a helper, an observed signature or a model replay alone cannot qualify a deployment.

## A worked contract and the limits of the promise

In the [booking fixture](booking.json), the parties choose engine A, pre-approve B and name separate review and appeal procedures. A different provider requires an amendment. Choosing no backup is also valid. These are symbolic inputs to a narrow model, not executable permissions. The clock starts at tick 100, review ends at 110, and the terms give each party three review units, two units that only its own appeal can use, and a four-unit interim hold in total. An appeal is possible until 120. Refiling at 109 buys no extra time. These terms allow no extension, so the additional restraint ends at 110. An unresolved rail instruction remains reserved.

For a ten-unit recognized loss, six units of separately funded relief are in flight. A seven-unit bank refund arrives independently. Three units are now at risk of duplicate recovery. If the relief owner fences the six, at most three can be reserved again. If all six settle, the book shows thirteen received, three excess and zero new capacity. The protocol can prevent a second authorized draw under one writer. It cannot make two independent rails share a transaction by naming them in a contract.

For a second example see the [allocation comparison](../../../composition/INTEGRATION.md). At three units, two implementations of a nominal 70/28/2 split conserve the same total but disagree about one beneficiary. A provider change must preserve the accepted allocation rule even when the new provider would choose differently for new business.

## Who each clause binds

**Invariant** binds every implementation that claims this contract. **Profile** binds parties that negotiated the named capability. **Agreement** is decided by the parties in their terms. **Reference** describes the programs in this repository, which bind nobody. **Research** is not yet proposed as a requirement.

| Clause | Class | Part with a different class |
| --- | --- | --- |
| UNC-01 | Invariant | Which methods are offered, their fees and disclosures: agreement |
| UNC-02 | Profile, for terms that another party must be able to carry on | Rejecting unsupported critical behavior and claiming only what was met: invariant |
| UNC-03 | Agreement | Withholding when a compulsory field is missing: invariant |
| UNC-04 | Invariant | The list of reasons is a minimum for profiles with a diagnosis. Others need only satisfied, established negative and unresolved |
| UNC-05 | Invariant | Fields of the recovery record: profile. Deadlines and optimistic completion: agreement |
| UNC-06 | Profile, for provisional restraint and paid review | Amounts, times and routes: agreement |
| UNC-07 | Invariant | Assistance and the outcome of silence: agreement |
| UNC-08 | Profile, for automatic compensating draws | One exclusive writer for each reserve and never discarding a late credit: invariant |
| UNC-09 | Profile, for allocations to several beneficiaries | Keeping the accepted settlement rule after the result is known: invariant |
| UNC-10 | Profile, for histories that rejoin after a partition | A shared document creates no authority: invariant. REC-01 to REC-10 have their own classes |
| UNC-11 | Profile, for a portable service | No spending from a copied balance and no second writer: invariant |
| UNC-12 | Profile, only for the capabilities that a bundle enables | Naming trusted parties and excluded failures: invariant |

`uncertainty.py`, `review_policy.py` and the booking fixture are reference. The [review clauses](REVIEW.md#who-each-review-clause-binds) have their own table.

## Insertion map for the publisher

| Existing text | Proposed application |
| --- | --- |
| [CORE-101, 37a–39a](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-37a), [CORE-47, 65](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-65) | UNC-01–03 at negotiation and UNC-12 at conformance |
| [BDR-011, 192](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-192), [DSP-001–018, 392–395](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-392) | UNC-04–07 for unknown events, process abuse and independent clocks |
| [CLR-018, 546](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-546), [payment race, 735a](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-735a) | UNC-08–09 for competing recoveries and portable attribution |
| [Client exit, 385](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-385), [portability tests, 611](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-611) | UNC-10–11 for partitioned views, portability and substitution |
| [Audit and release, 553a and 558a](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-553a) | [28 interaction reviews](../../../composition/UNCERTAINTY.md) and [executable examples](../../../composition/test_uncertainty.py) |

No new consensus mechanism, central tribunal, compulsory engine, wire-version upgrade or change to fixed Epoch-0 supply is proposed.
