# WWAP-RECONCILE/0.1-draft

Candidate sidecars and ten amendments for comment, extracted from [the 23 December study](WWAA-Reconciliation.md). No stable IDs assigned. [Corrections](CORRECTIONS.md) lists where this text now differs from the study.

## Proposed records and state transitions

Use existing AJ offline certificates, AK case records and AR packet, proof, royalty and receipt formats. Carry these six optional sidecars by digest in a negotiated application profile. Do not change an accepted packet or add self-referential hashes. The proposed label WWAP-RECONCILE/0.1-draft has no registered authority.

| Sidecar | Contents and state transitions |
| --- | --- |
| DecisionCut | Document and complete view per source, actual read set, dependency root, owner ranges, status, terms, grants, mandate, time bounds and notice. Missing → reconstructed → verified for the historical question. |
| RepairNotice | Issuer and scope, target, replacement, reason, valid/observed/recorded times, prior status and barrier. Received → gap or verified → review scheduled. |
| Impact | Exact unit, old and proposed BOM, rule version, scope, evidence and two allocation vectors. Pending → excluded, unresolved or review. No debit. |
| Finding | Common issue, accepted forum, evidence, population scope, exceptions and appeal. Alleged → heard → recognized locally, appealed, inconclusive or refused. |
| MemberDisposition | Finding, original obligation, unit, beneficiary, exact amount, version, rights to notice and appeal, local mandate and recovery group. Proposed → locally recognized or rejected → independently checked. |
| ObligationView | Source checkpoint, funding, asset, exponent, face, mutually exclusive positions, allocation and case references. A dated non-transferable statement. Refresh from the owner before relying. |

### Receiver contract

Bind domain, owner, epoch, sequence, predecessor, operation, policy, purpose, retention and issuer proof. References resolve to permitted canonical objects. One multi-document decision binds a closed set of DecisionCut records via its read-set root. Check envelope scope, authenticated issuers, status chain, missing ranges, grant applicability and exact sum equations before any interpretation.

**Machine-readable proposal.** [wire/records.schema.json](wire/records.schema.json) and [wire/examples.json](wire/examples.json) define six synthetic structural sketches. The validator accepts all six, rejects 21 malformed cases and exhibits two structurally valid but financially inconsistent records. Passing the schema is never acceptance: a receiver also checks that the five parts add up to the face amount and that nothing is open in a view with status SETTLED. The examples use symbolic references. Production encoding, key history and issuer verification require the underlying WWAP profiles. None of the six payloads is executable.

## Proposed normative amendments

These are candidate requirements for an optional composition profile. Capitalized MUST, SHOULD and MAY have BCP 14 meaning only if adopted. Existing profile owners retain their current responsibilities. REC numbers below are local proposal labels.

| Clause | Class | Part with a different class |
| --- | --- | --- |
| REC-01 | Profile, for histories that rejoin | An import gives no admission, payment or privilege: invariant |
| REC-02 | Profile | Missing evidence is no proof of absence: invariant |
| REC-03 | Profile | Which support is essential: agreement |
| REC-04 | Invariant at each effect owner | Which predicates are compulsory: agreement |
| REC-05 | Profile, for allocations to several beneficiaries | A recomputed difference is no authority to spend: invariant |
| REC-06 | Invariant within one order | A recovery group across orders: only where the parties agreed on it |
| REC-07 | Profile, for a recognized forum | An unrecognized ruling moves nothing: invariant. The right to file (DSP-005), notice and defenses are judged by the forum, not by a program |
| REC-08 | Agreement, for the operator of a program | Reviewed by people. No program can decide whether a path is affordable |
| REC-09 | Profile | A view is never money: invariant |
| REC-10 | Profile, for recovery | A restored copy does not write before its authority is established: invariant |

An invariant binds everybody who claims this optional profile, whatever the parties agreed. It is no duty for an implementation that does not claim the profile. In the [proposals for every implementation](../../docs/proposals/uncertainty/README.md) the word reaches further. An agreement clause binds only parties that accepted it. The programs in [this research folder](README.md) are reference and bind nobody.

### Replication, admission and authority

**REC-01 • RES-015 and IBC.** A receiver MUST verify domain, disclosure, authority, identity, predecessor and applicable coverage before it treats a history as complete up to a point, for example by advancing a contiguous cursor or a verified set of heads. It MUST retain permitted contradictory evidence as distinct records. The same identity with different content MUST enter conflict review. An import MUST NOT confer local admission, payment or new privilege.

**REC-02 • Decision evidence.** A relying implementation MUST bind the exact decision inputs, owner positions, temporal bounds and known gaps. If it decided on a derived, rendered or masked view of these inputs, it MUST also bind that view and the profile that produced it. It MUST distinguish receipt, visibility, consultation and enforceable notice. It MAY use a CRDT or another replayable representation. Missing evidence MUST NOT be interpreted as proof of absence.

**REC-03 • Repair.** A qualified withdrawal MUST block new automatic actions that depend on the withdrawn item at the responsible authority, without waiting until its dependents have been found. It MUST NOT by itself withhold an amount that was already earned under the accepted terms, or change the state of an instruction already sent. The admission owner MUST recheck essential dependencies, their expected versions or heads, support policy and freshness through commit. A repair MUST preserve witnesses on the exact revisions attested. An alternative support path SHOULD receive expedited review under a new admission decision.

**REC-04 • Scope.** This applies [CORE-102](../../docs/proposals/temporal-standing/README.md) after branches meet again. Each effect owner MUST evaluate the accepted action, revision, purpose, territory where applicable, delegation chain, expiry, revocation and permitted uncertainty. It MUST keep an earlier earned obligation distinct from permission to act again. A missing compulsory predicate MUST withhold the dependent action and SHOULD identify the evidence needed to resume.

### Use, money and remedy

**REC-05 • Attribution.** Each utilization MUST bind its original operation, delivered unit, terms and asset. If its amount is divided among several beneficiaries, it MUST also bind the graph and every field that [UNC-09](../../docs/proposals/uncertainty/README.md) requires for the allocation. A correction MUST preserve the original receipt and prior vector. A recomputed difference MUST NOT constitute spending authority.

**REC-06 • Exclusive recovery.** Within one order, or within a recovery group that the accepted terms name, the owner MUST serialize all competing routes and remedy draws against one authoritative slice or disjoint enforceable subrights. It MUST reject a reused identity with changed bytes. An ambiguous external result MUST remain reserved until authoritative execution or enforced non-use has been established. For one order these are the duties of CORE-04, CORE-09 and UNC-08. The recovery group extends them to several orders.

## Recognition, exit and rollout

**REC-07 • RECOGNITION.** A common finding MUST bind the forum, precise issue, evidence scope, exceptions and status. Each applied remedy MUST also bind the member's right to file, accepted terms, notice, defenses, recognition, appeal status, enforceable limits and recovery group. An unrecognized ruling MUST remain non-executable in that domain.

**REC-08 • ACCESS.** An adopting program MUST disclose review funding, conflict policy, affordable challenge path, accessible human escalation and care continuity. It SHOULD amortize common evidence, preserve private member exceptions and support assisted filing. An overturned ruling alone MUST NOT trigger forfeiture.

**REC-09 • PORTABILITY.** An obligation view MUST identify its as-of status, source authority, reference, funding, outstanding amount, conversion terms if any and verification limits. It MUST NOT function as an assignment, bearer asset, settlement receipt or new supply. An authorized custodian MAY provide privacy-scoped exports to a replacement operator.

**REC-10 • RECOVERY.** Restored writers MUST establish current authority by the recovery procedure that the accepted terms name, for example against a continuity witness, or remain read-only. A writer whose own record is intact and that the terms name as the only writer needs no second witness. Implementations MUST retain conflicting external effects, expose shortfalls and preserve protected services. Conformance reports MUST identify fault assumptions, untested boundaries and evidence per supported composition.

### Build sequence and exit gates

| Phase / owner | Deliver only after review | Required demonstration |
| --- | --- | --- |
| 0 • Specification | Agree on status vocabulary, fixtures, authority matrix, amendment IDs and exclusions. | Another team reproduces wire refusals and the rounding disagreement. |
| 1 • SDK and SPINE | Read-only cut importer, witness retention and dependency work queue. | Two stores, alternate support path, restore, retraction during commit, and [EC-01 and EC-04](challenges/README.md) in both orders. |
| 2 • WWAP and IBC | Negotiate optional sidecars, sparse checkpoint exchange, checkpoint continuity and scoped replay. | Two independently administered peers survive link loss, gaps, key rotation and asymmetric recognition. |
| 3 • VOUCH and DSP | Shadow obligations, recognized exceptions, per-loss caps and all-route reservation. | Competing source owners, simulated and real sandbox rail finality, no double discharge or care diversion. |
| 4 • OpenStay | Exercise booking, inventory, payment and author royalty as separate owners. | Lose an ACK, change a license, replay a withdrawal and migrate the client mid-dispute. Qualify the exact deployed combination only. |
