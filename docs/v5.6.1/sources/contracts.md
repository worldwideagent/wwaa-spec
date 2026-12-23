# 0a | Edition guide | World Wide Agent Architecture
@ 1 3 37 748

## WWAA Master Specification

Engineering Draft 0.1  /  21 December 2026

## When independent decisions have to agree

A booking can close while its payment is still collectible. A document can be withdrawn while a worker is promoting an older revision. In each case a locally correct decision can leave another actor relying on a fact that no longer holds.

This proposed edition follows those dependencies through admission, effect, recovery and review. Start at folio 37a for CORE-COMPOSITION, 102a for the memory race, 553a for the audit and 735a for capture versus void.

> Proposed v5.6.1 reading copy. The public v5.6 manuscript remains authoritative for that edition. The added requirements need explicit adoption. Publisher incorporation and independent review remain open.

## Sources and terms

The public v5.6 PDF of 20 December 2026 and its matching Markdown supply the numbered leaves. Lettered leaves, cross-links, figures and the new audit trail are changes proposed on 21 December. Numeric references still address the original folios. Use the PDF bookmarks or the chapter index for the new leaves.

Original work © 2026 ryade76, publishing as The Higher Intelligence Agency. Text and figures under CC BY 4.0. Code boxes and their captions and contributed data examples also carry CC0 1.0. See the edition notes for attribution, source links and reproduction.

# 0b | Edition guide | Where decisions meet
@ 37a 38a 39a 42a 51a 93a 102a 105a 553a 558a 735a 745a

## Reading the proposed text

The printed number and section key on each original leaf remain stable. A letter after a number marks an insertion at that point. A link below an original footer opens the relevant proposed text. Page numbers in a viewer without labels count physical sheets instead. The Markdown PDF links use physical positions.

## Shared duties and worked paths

37a  /  CORE-101, the universal rule. 38a assigns each decision to its authority. 39a applies the duty to each enabled bundle. 42a records DEC-227 through DEC-230. 51a gives the common transition discipline. 93a traces an ordinary path through it.

102a and 105a  /  SPINE. Can a withdrawal invalidate a pending promotion? What happens to published derivatives, quarantined records and work already performed?

## Review and release

Each transition sheet identifies the chapters and contract appendices it applies. 475a covers assurance, 553a and 558a define the audit and release decision, and 668a defines the added vocabulary. The interaction register links these duties to implementation evidence.

## Commerce and recovery

735a  /  Locate the final payment writer. 736a serializes the exclusive choice. 738a tracks contradictory evidence. 742a follows an actual commit. 743a accounts for the fee. 745a and 745b specify CLS-T17. 747a defines the release boundary.

> The worked cases and diagrams explain the proposed rules. A reader can implement a different mechanism if the selected contract allows it and the same required invariants hold under the declared failures.

# 37a | Shared contracts | CORE-COMPOSITION
@ 37 38 39 42 51 93 553a 693

## CORE-101 / Preservation of guarantees across interacting systems

A conforming implementation MUST identify the state machines, authorities, shared resources and external dependencies involved in every supported operation. For every supported composition, it MUST preserve the applicable local invariants and the end-to-end invariants of the composed operation under the failures, concurrency and recovery conditions admitted by its declared profile.

A component relying on another component’s guarantee MUST identify the enforcing authority, scope, evidence, validity interval and recovery conditions. It MUST establish that the supplied guarantee satisfies the relying component’s assumptions at the point of use. Evidence of one effect MUST NOT authorize a different effect.

If a required guarantee cannot be established, the implementation MUST withhold the dependent automatic action, retain outstanding obligations and expose an actionable recovery state. It MUST preserve independent safe operations and previously accepted protected claims.

A conformance claim MUST identify the tested versions, capability combination, failure model, assumptions, exclusions and reproducible evidence. Passing component tests alone MUST NOT qualify their composition. A change to an assumption, dependency, state transition or recovery boundary MUST trigger reassessment of affected compositions.

## Reading contract

CORE-COMPOSITION is the stable alias of proposed CORE-101. Both identify this single rule under the charter. CORE-09 continues to own recoverable cross-authority work. Each effect stays with its established authority. The reconciliation decisions on 42a explain the scope.

BCP 14 as specified in RFC 2119 and RFC 8174 governs capitalized requirement words within these identified proposed requirements and their labelled applications. Examples, diagrams, choices of technology and the test parameters illustrate or exercise the duties. They grant no authority.

> Applicability begins with a claim under this proposed edition. Earlier signed terms and already accepted claims continue under their original versions. An adoption cannot silently redefine a command, receipt, resource or right.

# 38a | Shared contracts | Who can make a fact hold?
@ 38 51 93 97 102a 735a 553a

## Dependency graph / one private booking choice

! dependency

A line indicates reliance. Each owner answers a different question. Which service was accepted? Is capacity still assigned? Can the instruction still charge? Can another worker spend the same right? A gateway may report several answers only to the extent it controls or verifies each path.

## CORE-101 application / authority

The provider of each relied-on fact MUST identify the final writer, the exact effect and resource, the covered epoch, the time or causal bound, surviving obligations and recovery procedure. The relying owner MUST check the supplied evidence against its own transition conditions. Record the version of both sides, any delegated path and the failure of either side.

For a dependency cycle, identify the initial funded rights and the point where each claim becomes enforceable. A set of mutually conditional promises MUST NOT authorize an effect without a valid ordering, reservation or other mechanism that establishes its prerequisite.

> CHARTER owns the test of composition. The order, inventory, payment, SPINE admission and private choice owners each keep their own invariant. An audit record identifies the enforcing party. Recording the fact cannot confer that party's power.

# 39a | Shared contracts | Qualify the enabled combination
@ 37 39 95 365 366 475a 558a

## CORE-101 application / scope at negotiation

The claim MUST name the operations, versions, capabilities, failure assumptions and dependencies that can actually run together. The following examples identify review points. P0 through P4 retain their existing definitions and dependency choices on folio 39.

## P0 / Solo

Check policy, capture, revision, withdrawal and promotion together even with one user on one machine. If a local model or origin extractor runs, include its outputs and privileges. A deployment with neither incurs no duty to install them.

## P1 / Core and P2 / Mesh

P1 binds quote, terms, local ledger, external effects and recoverable status where enabled. P2 includes the selected route, forwarding and identity policies. A routable endpoint supplies no separate authority to disclose or spend.

## P3 / Cooperative services and P4 / Commons

For P3 test the enabled worker, clearing or combined path. For P4 include the instrument, funded programme, reserve and governance owners actually relied upon. Independently selected care, border, evidence, continuity, assurance and indexed funding profiles retain their own gates.

## Publication and wire versions

v5.6.1 identifies a proposed publication. WWAP-COMMERCE-CLOSE/1.0 retains its wire identifier and existing meaning. A party MUST establish support for the added duties separately before relying on them. Where that requires new critical semantics, negotiate a supported extension or new profile explicitly. Preserve the earlier version and decline the dependent action if agreement is absent.

> No universal coordinator, lock, rail, key, asset, identity, online registry, proof system or new mandatory service follows from CORE-101. A composition with an unqualified dependency stays outside the claim.

# 42a | Reconciliation register | Four decisions on interacting effects
@ 42 51 37a 728 729 730 735a 736a

## DEC-227 / One rule for supported compositions

Adopt CORE-COMPOSITION as CORE-101 for claims under this proposal. The shared rule belongs to the charter. Local transition owners supply enforceable facts. The relying owner decides whether they suffice now. The implementation audit owns evidence of that check. Keep CORE-07, CORE-09, CORE-10, CORE-12 and CORE-47 in their existing scopes.

## DEC-228 / Finality belongs to the payment path

Apply CORE-95 to CORE-99 and CLS-013 to CLS-015 at the last authority capable of capture, rejection, void or reversal. A service cancellation, local timeout, authorization release or pending refund cannot settle another writer's obligation. Retain independent charges, fees, refunds and funded duties.

## DEC-229 / Close each effect independently

Retain DEC-215 through DEC-222. The power to sign a request is separate from the power to refuse, execute or compensate it. Reconcile the actual service, capacity, delegation, access and payment consequences through every covered writer. A final statement from one issuer proves only its enforced scope.

## DEC-230 / One exclusive successor

Retain DEC-223 through DEC-226. Apply CORE-100 and CLS-016 to CLS-024 at the private choice owner. Serialize the predecessor and generation check with the reservation and dispatch intent even if funds cover both candidates or the replacement costs nothing. Preserve conflict history and all new exposure on recovery.

> These decisions specify how the existing owners meet. They neither amend accepted transactions nor assign a terminal result to unavailable actors. The scope of an earlier signed statement does not expand on upgrade.

# 51a | Shared contracts | What must still hold at commit?
@ 42 51 97 119 359 553a 742a

## CORE-101 application / transition guard

Before admission, bind the operation, actor, intent, asset and scope to permitted versions. Enumerate the state transitions it can cause, including retries, expiry, delayed jobs, restoration, human intervention and downstream effects. Identify resources shared with other operations and the inherited obligations that must survive each outcome.

## Check at the point of use

Acquire evidence outside a local transaction when obtaining it requires another authority. A local snapshot alone cannot stop concurrent change at a remote owner. The consumer MUST identify what keeps the fact true through its use. Examples include a durable refusal, an exclusive funded right, an owner-enforced conditional commit or a coordinated protocol with known failure semantics.

If a relied-on condition can change before the effect, recheck it at the last effective writer or withhold automation. A locally fresh timestamp cannot close an unbounded remote race. Separate clocks require declared uncertainty and expiry behavior.

## Commit, delivery and recovery

Record each local decision with the consumed right, evidence versions and durable work needed after commit. Discriminate a rejection before admission from an uncertain dispatch. Reconcile uncertain work by original identity. Check authority before any new effect, including a retry. Deduplicate the economic event even when transports or receipts differ.

At a gap, quarantine the dependent transition. Show the affected right, last verified decision, preserved exposure, responsible party, permitted next action and next check. If no safe automatic path remains, route to scoped review. Re-evaluate the dependency graph before resuming.

> Independent reads, protected payments and actions with disjoint rights continue on their own evidence. Logging a concern after dispatch cannot undo an irreversible disclosure or physical delivery.

# 93a | Worked path | One consultation, several decisions
@ 93 97 102a 117 125 142 171 447 553a

## Example / a licensed maintenance estimate

A tenant asks for an estimate. The broker binds the provider, procedure revision, permitted disclosure, quoted fee and budget reservation. The procedure cites a licensed source. The request now touches a grant, a memory revision, an execution record and a payment. One request ID correlates the work. Each owner retains its local key.

## Before the request leaves

The publisher permits local use but forbids forwarding the underlying record. The submitting broker checks the intended egress and the recipient. The worker receives only the permitted input. If that projection cannot satisfy the job, the broker declines that dispatch and keeps unrelated queries available.

## While work is in flight

A withdrawal reaches the memory owner after the computation starts. The owner closes the revision to new promotion under its policy. The worker's historical completion remains evidence of work already done. Anyone requesting a fresh disclosure has to satisfy current authority again. The accepted fee for performed work follows the original terms.

## After a lost posting reply

The ledger reports an existing posting for the licensed use. A second receipt with another transport identifier describes that same use. The royalty owner reuses the event and issues no duplicate accrual. If the ledger cannot establish the posting, the reviewer sees the unresolved reference and retained exposure.

> The audit links revision, use, reservation, delivery and settlement through scoped references. It records the denied new disclosure and the paid original service as separate correct outcomes. Public logs need neither the tenant's identity nor the licensed source.
