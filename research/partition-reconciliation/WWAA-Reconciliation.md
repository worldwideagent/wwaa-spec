# Rejoining after a partition

**WWAA architecture research • 23 December 2026 • Review draft 01**

Reconstructing shared history, repairing dependent knowledge and honoring earned rights across independent authorities.

Based on the v5.6.2 proposal. Candidate amendments and disposable experiments only. No conformance claim, protocol release or monetary change.

## The decision

> Let histories converge where disclosure permits. Let every owner decide what to admit. Require exclusive authority only where two actions could consume the same right, overturn a protected commitment or produce an irreversible effect.

**Yes, conditionally.** Independently governed populations can exchange evidence and preserve obligations without a common judge. They cannot promise that every debt will be collected, every authority will agree or every isolated actor can safely keep spending. Convergence can end with two documented local decisions and one still-unpaid claim.

### What the experiments changed

| Observation | Design consequence |
| --- | --- |
| Six orders of real Automerge edits converged. None generated a conflicting map property. Three material inconsistencies remained. | Preserve the exact view and the external evidence a decision used. Check dependency status outside the document. |
| The same two heads showed different scientific status under different write frontiers. | Pin the rendering context. A heads-only receipt can misstate which evidence was visible. |
| One atomic unit went to A in the SDK and B in OpenStay for the same ordered weights. | Pin original allocation semantics per use. Conserving the total alone leaves attribution unresolved. |
| A copy of a ten-unit book and its original each reserved ten when both trusted their own freshness. | An offline right needs exclusive enforcement, disjoint allocation or provisional treatment. An evidence file cannot supply that exclusivity. |

### What to build first

Add a portable record of the decision inputs and a local repair queue. Reproduce the same adverse schedule in two independently restarted stores. Require both to preserve earned obligations and to refuse a stale new use. Then qualify one enforceable source reservation against competing payment routes. Defer claim transfer, discretionary financial automation and any global resolver.

**Reading guide.** Sections 01–04 establish the baseline. Sections 05–16 cover design, evidence and economics. Sections 17–19 quantify the work and failure modes. Sections 20–22 propose wire bindings, amendments and a staged implementation. The final sections collect open questions and reproducible source references.

## Branches, ownership and release status

**Scope.** Read-only snapshot of the three public repositories on 23 December 2026. The earlier working copies were absent from this session. Fresh clones and an independent GitHub branch and PR inventory establish the following baseline. The source register pins main. The package records all nine public tips. All references to folios use printed labels.

| Repository / visible ref | Tip | Evidence and disposition |
| --- | --- | --- |
| wwaa-spec / main | c0a36a2 | Ten engineering challenges on top of the 5.6.2 composition checks. Challenges invite experiments. They add no binding requirements. |
| hardening/v5.6.1-compositional-correctness | ce5f990 | Spec PR 1 open. Twenty commits unique to this branch at inspection. Do not infer absence of CORE-101 from PR status. Its text is already in the integrated review. |
| review/v5.6.2-liquidity-observer | 29fa7df | One commit above that hardening branch. Relative to main, differences inside docs/v5.6.2 are the README, checksums and verifier. The two master files match. |
| tools/5.6.2-composition-checks | 2c9e8bb | Merged through PR 2. The evidence index covers 28 combinations. |
| wwaa / main | 7dd2e9c | SDK includes PRs 1 and 2. Use this commit for current citation and transport behavior. |
| hardening/... and ops/guide-release | 21efdfc / 4ee57fa | Both are ancestors of SDK main. The first is the candidate pinned in the original composition report. |
| wwaa-poc / main and hardening/... | 63d24e6 / eb8b146 | OpenStay PR 1 merged. Its two refs have the same tree. The demo uses simulated effect owners. |

**Overlap decision.** Existing work already addresses retries, frozen allocation, admission, restore and authority scope. I found no visible end-to-end implementation joining historical document views, retraction repair, recognition of scoped findings and source-serialized remedies. The experiments here target that joint failure. Branch metadata cannot reveal an agent’s unpublished working directory. No upstream branch, issue, PR or service was modified.

**Release distinction.** The node manifest advertises the proposed 815-folio edition at a6e9373 and preserves older frame identifiers. It reports commerce execution and payment rails disabled. The HIA research page still links the 647-page v5.3 PDF. Negotiate capabilities and exact digests per peer. A homepage version string cannot qualify an adapter.

## What the protocol already settles

The proposed master already defines partition safety at several boundaries. Preserve these provisions and add evidence at the joins. S denotes the pinned master in the source register.

| Boundary | Existing rule | Missing joint evidence |
| --- | --- | --- |
| Purpose and composition | Manifesto p2, CORE-101 p37a and p51. Revalidate each relied-on guarantee at the actual effect. Withhold uncertain actions and preserve independent paths. | A portable record of exactly which versions, visible changes, dependencies, owner positions and grants justified an action. |
| SPINE and ORIGIN | pp101–106, 112–113. Distinct temporal axes, typed dependencies, publication barrier, factual withdrawal, provenance correction and claim review. | Receiver-side replay across multiple stores, partial disclosure, independent support and conflicting foreign decisions. |
| Rights and trust | RGT-014–019 p126, ch17 and MOD-009–012 p470. Accepted grant and action govern use. Uncertain freshness can be indeterminate. Trust depends on the observer. | Replay a historical permission alongside present permission. Demonstrate the same input under different recognition policies without privilege escalation. |
| Partition and disputes | RES-010–018 pp390–391a, DSP-001–018 pp392–395, AJ/AK pp613–615. Preserve contradictions and use bounded allocation, scoped holds, negotiated evidence and appeals. | Mass findings, affordable claimant exceptions, dual recognition and case-to-slice mapping across broken links. |
| Forks and IBC | FRK-015–019 p424, ClaimAndSpend p425, IBC-009–028 pp430–435, AR pp626–627. Source reservation, duplicate checks, scoped status, outbox and finality are explicit. | A destination enforcing the old right after restoration, subscriber gap recovery and one spend domain for every route. |
| VOUCH and liquidity | pp142–148, 178a–b, 347–348, 469, 505–505b, 531a–b. Earned amounts survive. Actual funds back suspense. A diagnostic cannot release money. | Reference bridges from admission to the original allocation, case evidence, carry and residual loss without minting. |

**Consequence.** RES-015 already answers whether a merge promotes truth. IBC-014–016 already separate the royalty outbox from destination credit. DSP-018 already bars duplicate recovery. The missing engineering artifact is a reproducible proof that all three still hold for the same operation after replay and policy divergence.

## Where implementation stops

| Checkpoint | Evidence in the pinned repositories | Limit |
| --- | --- | --- |
| Local memory | SDK spine_journal.py lines 104–168 and 191–249 checks admission under a writer and cascades withdrawal. CMP-SPINE-001 exercises projection recovery. | One tenant and trusted writer. An authoritative database rollback or simultaneous foreign withdrawal requires more evidence. |
| Delegation and trust | SDK mandate.py 71–124 checks supplied grants. eigenvouch_local.py 54–116 ranks a filtered local view. | No grant issuer, ubiquitous withdrawal service, legal identity or power to move assets. |
| Clearing | SDK vouch.py 76–103 and 279–380 handles integer splits and a local reserved ShareClaim. The liquidity observer is read-only. | No independently operated multilateral solver, partial cross-book net or proof of remote beneficiary consent. |
| OpenStay | status.py 12–63, store.py 946–1067 and spine_bom/manifest.py 66–110,166–204 cover as-of status, export, restoration and historical bindings. | Restoration into an empty log differs from joining two independently advanced authorities. The app is an illustrative implementation. |
| Measured composition | REPORT.md lines 3–5,25–43 describes 21 local subsets and 7 finite models. PRODUCTS.md records JNY-02, a paid derivative, and JNY-03, recovery of one provider operation. | Zero production combinations qualified in the register. Model-only branch and archive checks lack independent effect adapters. |

### Reproduced against this snapshot

The spec’s ten illustrative checks and 21 fast checker tests passed. The SDK passed 180 selected tests after building its pinned native dependency, and OpenStay passed four allocator properties. The JNY-02 replay covered 11 events with three partially measured transitions. Eight units paid, two stayed held, stale work was refused and a delayed settlement applied once. Two reviews and a projection were only partially observed. Independent entitlement and remote execution remain outside the fixture.

OpenStay’s separate signed-ledger integration case was inspected only. The Python oqs module was unavailable and the environment denied creation of the required Unix sockets. No production cross-branch settlement guarantee follows from these checks.

## Alternatives and the coordination boundary

A withdrawal notice and a payout can travel over the same wire. They need different consistency properties. Apply the invariant-confluence test to the operations being combined [R7]. If two individually permitted updates can merge to violate a protected invariant, change the operation, divide rights in advance or coordinate it.

| Approach | Good fit | Failure under isolation | Decision |
| --- | --- | --- | --- |
| Replicated CRDT documents | Offline edits, annotations, review branches and history inspection. | A valid join may preserve an invalid dependency. A replicated balance cannot decide which actor consumed the last unit. | Optional adapter for evidence. |
| Immutable event streams plus version vectors | Reproducible audit, efficient missing-range sync, per-owner causality and heterogeneous implementations. | Vectors grow with participating writers. Summaries cannot recover deleted inputs or exclude undisclosed events. | Default interchange with sparse per-scope frontiers. |
| Single globally ordered log | A common state machine for parties accepting one authority, visibility rule and finality model. | A disconnected minority loses progress. Ordering assertions cannot resolve evidentiary or jurisdictional disagreement. | Useful within an owner. Reject as a mesh prerequisite. |
| Disjoint escrow rights and local consensus | Offline expenditure inside preallocated rights. One consistent domain serializes conflicts on a resource. | Capacity strands behind a failed owner. Copyable credentials alone cannot enforce scarcity. | Apply only to bounded effects with enforceable fencing. |
| Hybrid | Replicated evidence, local admission, signed decisions and exclusive expenditure. | More states remain pending. Each resource owner must publish its failure and recovery contract. | Recommended. |

**Why a pending state is necessary.** In one execution the remote rail irrevocably consumed the unit and lost its reply. In another the request never arrived. The disconnected client sees the same bytes. Releasing the unit can double-spend in the first execution. Retaining it can delay progress indefinitely in the second. A timer cannot distinguish them. A durable cancellation enforced by all execution paths, a qualified finality witness or a disjoint reserved right changes the information available.

Escrow counters [R8] illustrate rights distribution under a particular fault model. They do not defend against cloned writers without enforcement. Bayou’s dependency checks [R9] motivate reconciliation at the application layer. Tentative revisions remain valuable even where an external transfer cannot be rolled back.

## Six decisions with separate owners

> A successful merge may end in a local refusal, a disputed foreign ruling, a valid historical entitlement and a temporarily blocked payout. All four outcomes can be correct at once.

| Plane | Input and decision authority | Local outcomes | Forbidden inference |
| --- | --- | --- | --- |
| Replication | Authorized evidence bytes, ancestry and disclosure scope. Receiving journal. | Missing, quarantined, verified Episode, conflicting. | A replica accepted bytes, therefore the source is reliable. |
| Knowledge | Exact revisions, witnesses, support policy and freshness. Local SPINE adjudicator. | Candidate, admitted, stale, withdrawn, superseded. | A supersession moves testimony to a new revision. |
| Authority | Mandate, accepted license, delegation chain, current fence and time. Grant and resource owners. | Allowed for this action, denied, indeterminate. | Reading yesterday authorizes publication today. |
| Obligation | Authenticated utilization, pinned contribution, maturity and original allocation. Contract book. | Contingent, earned, disputed portion, funded payable, residual debt. | A factual error automatically invalidates earned labor. |
| Adjudication | Accepted forum, evidence, notice, recognition and appeal. Scoped decision makers. | Pending, scoped finding, exception, final here, unrecognized elsewhere. | A majority can debit the losing party or bind every branch. |
| Settlement | Exact slice, spendable backing, route, writer and finality proof. Effect owner. | Reserved, prepared, in doubt, settled, fenced return. | Receipt delivery, authorization or an award means payment. |

### Composition rule

An operation records a tuple of these outcomes. Each owner can advance only its own part. Gate a new use on the required knowledge decision and action-specific authority. Gate a payout on the original obligation and settlement authority. A disputed reassignment also requires the recognized member decision. Do not require scientific readmission merely to pay a still-valid historical debt.

For every side effect, acquire evidence valid through commit or a conditional reservation enforceable by the relevant owner. A fresh-looking cache and a later local compare-and-set leave a race. If a remote predicate can change before commit, pause that effect unless the contract explicitly tolerates the bounded uncertainty.

## The ten-year reconnection

At the shared checkpoint, region A admits a paper r1. Region B derives procedure p1 under G1. Region C pays for uses of p1. The following schedule separates the region names from the beneficiary names used later.

| Stage | What happened | Recovery decision |
| --- | --- | --- |
| 0 • Before isolation | Snapshot the accepted revision, authority chain, reachability policy, beneficiary plan, allocator and individual use keys. | Issue only enforceable offline slices. A ten-year outage never implies ten years of authority. |
| 1 • A corrects | The laboratory withdraws r1, offers r2 and separately corrects contributor identity. A second issuer proposes r3. | Record three distinct events. Install the local release barrier now. Preserve the conflict and old attestations. |
| 2 • B works | B sees no correction. Some grants tolerate bounded offline use. Others need fresh status or expire. An independent study may also support p2. | Record actual uses even when disputed. Distinguish within-scope reliance from a prohibited action or an unprovable interval. Do not fabricate prior knowledge. |
| 3 • C pays | One amount is final, another is awaiting a rail result, others are funded or merely asserted. | Preserve each unit and original route. Stop only the affected new use or contested disposition. A missing beneficiary gets restricted suspense only where funds exist. |
| 4 • Partial contact | Corrections arrive before predecessors. Several routes send duplicates. B lacks one old evidence object. | Authenticate domain and scope. Flag the affected range as uncertain, request the missing interval, preserve old views and allow independently justified actions. |
| 5 • Rebuild | B walks dependents. C joins uses to allocation revisions. A and C recognize different forums. | Require a fresh local review of p2 using independent evidence. Reprice nothing automatically. Admit only scoped remedies recognized by the responsible owner. |
| 6 • Another outage | A response is lost after a payment instruction. A stale backup returns. | Fence the backup. Resolve the original operation. Keep ambiguous amounts reserved through reconnects. A later ruling adds a decision event. |

**End state.** A can accept r2 while B considers r3. C can pay a valid old invoice and refuse another execution of p1. A partially funded award can remain outstanding. No universal winner is necessary.

## What was knowable at the time

Record three time axes for the source assertion. Valid time describes when the fact purports to apply. Observation time describes when a specified observer encountered evidence. Record time describes when an owner durably accepted the event. Add a bounded clock interval, authenticated source cursor and the exact decision read set. Never order a population by wall-clock timestamps alone.

### Evidence strength

| Evidence | Narrow conclusion | Remaining uncertainty |
| --- | --- | --- |
| Source published r2 | Issuer made a statement at a recorded position. | Delivery to B, visibility to a delegated agent, truth. |
| B acknowledges receipt | A receiving authority accepted a referenced envelope. | Delivery to a particular policy engine or reader. |
| B’s authenticated cut includes r2 | That revision was available within the recorded view if dependencies are present. | Whether the decision process consulted it. |
| Decision binds r2 and a procedure trace | The signed execution account claims to have evaluated specified inputs. | Completeness, comprehension, intent, missing off-system context. |
| Mandatory barrier predates an act at the same enforcing owner | An offline act can be checked against actual accepted rules and binding sequence. | Fraud, damages and forfeiture still require their own evidence. |

**Two queries.** “What would this office have answered on Tuesday?” uses the office’s then-available cut. “What does the office now believe about Monday?” uses a later cut and Monday as valid time. The EC-01 fixture exports two revisions, a supersession and a witness into a second SQLite store. Across 24 delivery orders, Tuesday gives Acme with witness w1. Friday’s correction gives Beta without w1. Only new testimony can witness r2.

**Support is a predicate.** Store the qualifying alternatives, such as (r1 AND instrument check) OR independent study Y. A withdrawal marks every reachable use for triage. The intact second clause can justify a newly reviewed revision. Its independence, rights, evidence quality and procedure safety still require review. Background citations do not carry the same effect as essential execution edges.

## Automerge at the evidence boundary

The local-first work of Peter van Hardenberg and collaborators emphasizes ownership, offline operation and the ability to keep useful software after a service disappears [R1]. Pixelpusher demonstrates peer collaboration on a concrete document [R2]. Patchwork’s version-control experiments make branching and inspection accessible to users [R3]. These are valuable properties for a worker retaining proofs and disputing an institutional error.

### A reproducible negative result

The JavaScript experiment uses @automerge/automerge 3.6.0, fixed writer IDs and times, four changes and one document containing separate maps. A withdraws a source, changes attribution and revokes a grant. B concurrently adds a procedure. C consumes B’s procedure before receiving A. The edits touch different properties.

| Probe | Observed in this build |
| --- | --- |
| Six unique delivery orders, each repeated | Four unique changes, two final heads. Three orders temporarily lacked C’s predecessor. |
| Conflict scan | Zero native conflicts. A deliberate same-property control produced one. Two stale references and a payee mismatch survived. |
| Mask A after the common checkpoint | Identical heads showed WITHDRAWN in the complete view and ADMITTED in the masked view. Replaying bare heads retained the mask. |
| Request unavailable heads | hasHeads returned false. On this fixture an unguarded view rendered an empty object despite the documented error expectation. The guarded adapter returned MISSING_HEADS. |

**Interchange rule.** Bind document identity, heads, the entire write frontier including explicit empty maps, format and renderer, materialized read-set digest and dependency references. Verify presence of all heads and frontier hashes for each document. Cross-document cuts need their own dependency checks. An implicit current mask, successful render or empty object cannot certify completeness [R4–R6].

Keyhive can express document access and causal encryption. An author mask changes local visibility. The data and earned rights persist. The probe used the Automerge library and a simulated external gate. It did not run Keyhive, validate production authority or establish delivery to a human. Keep a plain event-stream adapter for non-Automerge participants.

## Reconnect without a global rewind

**Step 1 • Identify the peer.** Bind source and destination execution domains, owner, trust checkpoint, epoch, verifier profile, key history, allowed disclosure and retention. Refuse incompatible profiles. For a long-disconnected issuer require an independently accepted continuity path. A new key cannot attest its own predecessor without a recognized transition.

**Step 2 • Repair evidence.** Exchange sparse owner positions, segment summaries and missing ranges. Prioritize status barriers and surviving reservations before bulk artifacts. Authenticate and deduplicate packets by channel and epoch, then effects by original application identity. Store a conflicting payload under the same identity as evidence of equivocation. Never select it by arrival order.

**Step 3 • Install the barrier.** A credible withdrawal changes the affected owner’s eligibility fence before traversal. If the index cannot yet enumerate descendants, stop the smallest conservatively safe scope at access time. Every promotion, cached response, export, worker dispatch and derivative use checks its dependency frontier through commit. An offline peer cannot know about a remote barrier beyond its agreed freshness window.

**Step 4 • Rebuild locally.** Stage incoming statements as Episodes. Reconstruct original and current cuts independently. For each use emit separate support, permission, allocation and payment results. Preserve missingness. If evidence was rightfully deleted, record the limited proof still available, seek an authorized alternative or return inconclusive. A hash proves no absent bytes.

**Step 5 • Resolve by owner.** Run deterministic checks first. Route genuine disputes to the agreed forum. A local ruling carries its recognition limits across the boundary. Check current balances, claim version, pins, funding and writer fence at the posting owner. Store command, result, consumed slice and durable outbox together.

**Step 6 • Retry and compact.** Resume a lost response with the original invocation and provider reference. Preserve pending IDs and prior corrections through compaction, restore and migration. Require checkpoint continuity from an independent witness or accepted quorum before re-enabling writes. Snapshot retention must cover the appeal and recovery terms, with permitted access and deletion limits.

> A bounded lease can limit future use under its own assumptions. It cannot establish that an earlier execution never occurred. No timeout converts an unknown effect into free principal.

## An obligation is a history of one use

A source authority assigns a stable utilization identity to one economically distinct delivery. Store domain, origin authority, original operation, delivered unit and beneficiary slice. Bind term_cid, BOM, grant set, tariff, rounding engine, asset registry, exponent and proof as immutable content. If bytes change under an existing identity, stop for reconciliation. A corrected BOM, new channel, new wallet or altered request ID must not create a second debt. A genuine second use needs its own verified utilization.

### Exact allocation

Let G be the original funded pool in one asset’s integer units. For a DAG with nonnegative forwarding weights W[i,j] and each column sum at most one, let a[j] = 1 − Σᵢ W[i,j]. In the divisible analytical model q = r + Wq and p = diag(a)q. For a DAG of n vertices Wⁿ = 0. Summing the recurrence gives Σp = Σr. It gives no license to post fractional units.

At an actual split of x units with weights w and total D, allocate floor(x wᵢ / D), then place the remaining units by the accepted residue rule. Preserve every original node’s pooling boundary, sibling order, fees and residual collector. Process parents before children. Each split conserves its input, so induction over the DAG conserves the pool including suspense. Missing terms, prohibited cycles or an unknown implementation profile stop the replay.

### When the difference is useful

| Condition | Interpretation of Δᵢ = correctedᵢ − originalᵢ |
| --- | --- |
| One admitted use, common asset and original pool, replayable rules and authorized correction scope | A conservative comparison. ΣΔᵢ = 0. It can support a proposal for each still-available slice. |
| Old money paid, part reserved, appeal pending or debt insolvent | The difference omits collectability, prior discharges and authority. Reconstruct the source journal first. |
| A newer tariff, expired option, final non-adjustable contract, unsupported retraction or unauthorized disclosure | No operative reallocation. Retain the historical vector. Use prospective terms or a separate recognized remedy if one exists. |
| New service amount, currency, bundle, fee or refund | Reconcile those as separate typed events. A zero-sum comparison on mismatched pools can hide losses. |

## A corrected royalty, atom by atom

The master’s p142 example allocates 15,000 micro-USD for one consultation. Here A, B, C and D are creators, independent of the three regions. The scientific correction and the authorship finding are distinct. Assume a recognized attribution decision replaces C with D within its permitted scope. A factual withdrawal alone moves zero.

| Beneficiary | Original | Corrected comparison | Difference |
| --- | --- | --- | --- |
| Publisher | 10,500 | 10,500 | 0 |
| A retains 75% of 2,520 | 1,890 | 1,890 | 0 |
| B | 1,680 | 1,680 | 0 |
| C | 630 | 0 | −630 |
| D | 0 | 630 | +630 |
| Audit | 300 | 300 | 0 |
| Total | 15,000 | 15,000 | 0 |

**At reconnection.** C has received 210 finally. A further 120 is reserved under one IBC operation with only an acknowledgement. The remaining 300 is funded, free of conflicting reservations and subject to a recognized, enforceable reassignment. Reassign only those 300 to D. They remain payable until delivery. If B cannot be reached, keep B’s funded 1,680 in named suspense with its existing terms.

| Result for the uncertain 120 | Original 630 after resolution | Separate remedy if awarded |
| --- | --- | --- |
| Rail proves execution | 330 paid to C. 300 payable to D. | Award 330 to D. Bond 90 and insurance 80 fund 170. Debtor owes 160 unfunded. |
| Rail proves durable non-use | 210 paid to C. A second scoped disposition gives D 420 payable. | Award 210. Same distinct sources fund 170. Residual liability is 40. |
| No recognized terminal evidence | 210 paid to C, 120 restricted and 300 payable to D. | Preserve the unknown. A separately covered undisputed minimum may proceed only once. |

The example stipulates the remedy and coverage. A mathematical difference alone supplies neither. In the first branch D has 470 funded or payable and 160 still exposed. The 170 comes from other sources, so the original pool remains 15,000. If no remedy is authorized, no new liability follows from the comparison.

## Keep claims portable and non-spendable

**Recommendation.** Introduce a verifiable view of existing records. Reuse the source obligation, status and case references in AR and AK. A verifier can check what a recognized issuer attested at a particular checkpoint. Only the current source authority can establish whether the referenced balance is still free.

| Status or instrument | What survives the partition | Who carries the exposure |
| --- | --- | --- |
| Allegation | Case ID, evidence reference, notice and dispute venue. | Claimant bears uncertainty. Filing alone cannot freeze another account. |
| Contingent claim | Accepted condition, due window and missing predicates. | Contract allocates performance risk. No payable is assumed. |
| Adjudicated liability | Recognized decision, amount and surviving defenses. | Debtor owes the award. Creditor bears collection risk on an unsecured remainder. |
| Funded payable | Exact reserved lot, maturity, custody, carry and release terms. | Funder locks capital. Custodian or guarantor bears only accepted obligations. An unreachable payee retains its claim. |
| Transferable receivable | Separate optional legal and accounting profile, consent, priority and exclusive assignment record. | An assignee accepts disclosed risks. The proposed view cannot transfer them. |
| Settled payment | Original terminal evidence and discharge scope. | Any later recovery needs its own grounds. Innocent recipients face no automatic debit. |
| Currency | Issuance authority and unit registry outside this proposal. | No record above increases supply. |

### One source ledger per exclusive slice

For fixed nominal face P, track free funded balance F, restricted reservations R, funded suspense S, final paid D and separately evidenced lawful extinguishment X. For a fully funded lot, F + R + S + D + X = P. Keep unfunded debt separately. Partial payments split the lot once. Assignment changes ownership without increasing P. Contested is an overlay on identified units, never another amount to add.

For indexed assets reconcile source shares, checkpoint, carry and residuals separately from nominal promises. A funded extension must identify its payer. Expired cover records a shortfall and preserves the debt. An HCE reserve, buyer refund or expected future forfeiture cannot finance that shortfall.

## Settlement across branches and currencies

### The same loss must be recovered at most once

For recognized compensable loss L, use a remedy group shared across refunds, bond recoveries, insurer advances, assignment and alternate forums. Keep source-confirmed discharges d, unresolved reservations r and newly authorized draw x in the same unit. Admit x only if x ≤ min(available eligible backing, max(0, L − d − r)). Recheck atomically at the owner. Separate injuries require separately justified limits.

Example. A buyer has a recognized 400-unit refund. The original rail refunded 150. A chargeback for 100 is unresolved. The maximum additional recovery now is 150, even if a bond holds 500. If the chargeback fails with a durable fence, up to 100 more becomes eligible. If the insurer acquires recourse, preserve its distinct subrogation right and reduce the original claimant’s remaining recovery. Never silently relabel two independent payments as one.

### Clearing admission

| Situation | Disposition |
| --- | --- |
| X owes Y 80 and Y owes X 50 in the same accepted asset | With both consents, maturity, compatible forum, exclusivity and actual legal discharge, clear 50 each way. X still owes 30. If either side is in doubt, pause the affected pair. |
| X owes Y 80, Y owes Z 50, Z owes X 40 | A permitted equal cycle of 40 removes 120 gross. Remaining legs are 40, 10 and 0. Use the pinned CLR solver for competing cycles. This single-cycle example needs no optimizer. |
| Different issuers or collateral despite identical ticker | Maintain distinct namespaces. An FX route needs a separately funded quote, maximum debit, minimum receipt, expiry, provider reference and fees. Unavailable liquidity leaves debt outstanding. |
| Branch splits with 100 units of ancestor rights | Owner preallocates 70 and 30 or serializes against a common book. A descendant can inherit only its parent’s remaining authority. Unknown disposition consumes capacity. |

A prepared batch cannot silently dissolve on timeout. Reuse the original receipt chain and reconcile each involved owner. If two independent rails already settled, record both real transfers, quarantine the excess and open a separate recovery case. The controller or insurer liable under accepted terms bears the loss. Absent that cover, the party out of pocket remains exposed. Duplicate detection cannot reverse finality.

## Arbitration without a global court

**Deterministic first.** Resolve duplicate delivery, missing ancestry, exact grant scope, arithmetic, owner checkpoints and recognized terminal receipts before asking anyone to vote. A material disagreement about authorship, notice, breach, causation or negligence may then invoke the contract’s DSP forum.

| Stage | Scoped control |
| --- | --- |
| Intake • DSP-001–007 | Record the allegation, accepted predicate, recognized forum, claimant standing and accessible notice. Require distinct authority for a limited hold. Keep funded care and alternative providers available. |
| Evidence • DSP-008–009 | Open the minimum revision and claim evidence to approved reviewers. Use role limits, disclosure logs, retention, redaction and independent appeal access. Do not promise secrecy after plaintext is viewed. |
| Selection • DSP-010–014 | Freeze qualified pool and conflict evidence before selection. Record common treasuries, model and data dependencies, operators and funding. Unknown control is unresolved. Bind ballots to round and case. Cap retries. A missing reveal is no substantive vote. |
| Appeal • DSP-015–017 | Offer assisted, human-accessible appeal with cost waivers and accessible time windows. Exclude prior decision makers and correlated operators where required. If no qualified alternative exists, escalate by consent or stay inconclusive. Reversal alone establishes no misconduct. |
| Remedy • DSP-018 | A forum can determine an obligation within its authority. The resource owner separately checks recognition, finality, defenses, remaining backing and earlier recoveries. |

**One cause, many distinct outcomes.** Decide a shared proposition such as “the named source attributed revision r1 to the wrong contributor.” Commit the evidence class, scope, accepted forum, eligible-set reference and uncertainty. Each member retains exact use, terms, relied-on notice, local recognition, exception, appeal deadlines and individual disposition. A different branch can acknowledge the finding and refuse enforcement. A reversal propagates a linked review event, never a silent edit.

EigenVouch can help a participant find competent reviewers. It cannot establish jurisdiction, identity, scientific truth or financial authority. Do not turn a shared model provider into many independent votes by counting endpoints.

## Make small claims worth bringing

Imagine 100,000 validly identified one-atom candidate claims, a common record review, 10,000 individually excepted cases and only 50,000 atoms of dedicated backing. Replaying the member list twice must still leave 50,000 funded, 10,000 excepted and 40,000 eligible but unfunded. The test demonstrates accounting limits. Its simple processing order is unsuitable as a distribution policy.

### Fairness has a budget

**Pay for process separately.** Suppose common review costs 8,000 atoms, confidential checks cost 0.03 atom per candidate on average and 50 assisted appeals cost 100 each. Expected administration is 16,000 atoms, or 0.16 per candidate. These are hypothetical workload inputs. Pay in whole units at batch boundaries. A 100-atom filing fee would eliminate one-atom claims. Budget process costs from a disclosed operator assessment, voluntary mutual pool or sponsor appropriation. Record the actual contributor. Never assume free review labor.

**Allocate scarcity explicitly.** Preserve contractual priority, protected claims and appeal reserves. For divisible pro-rata awards use the accepted exact integer tie rule. For indivisible one-atom ties choose a pre-agreed independent draw or carry a fractional priority forward where allowed. Publish selection and abstention counts, including unpaid balances. A wealthy party must not purchase a better position through replay volume.

**Protect meaningful exit.** Let a claimant export private evidence and change representatives while preserving the original case, rights and payment destination checks. Provide a human-assisted channel, offline filing, fee waiver and accessible notice. Never force a public identity graph, speculative debt sale or high-cost advance. No exclusive claims operator should control history retrieval and review.

**Measure distribution.** Report claimant-paid cost divided by recovered value, admission by connection quality, time to first assistance, appeal affordability, reviewer concentration, protected-service interruption and unsecured shortfall. Publish distribution tails with privacy thresholds. If the small claimant cannot recover without surrendering most of the proceeds, change the process funding or suspend the program’s affordability claim.

> An unpaid claim may remain valid for years. Evidence portability prevents an intermediary from erasing it. It does not make an insolvent debtor able to pay.

## Repair only the affected allocation

The dependency graph answers “what needs review?” The allocation graph answers “which historical use actually traversed this rule?” Intersect their results only where the case requires both. A pure attribution correction can exist without any scientific withdrawal.

### Selective replay algorithm

**1. Pin the universe.** Verify the closed cohort, canonical utilization IDs, scoped owner positions, immutable terms and source traces. Maintain reverse dependency edges, revision-to-use and split-to-use lists, and original per-use node inputs and outputs. Dedupe retries and cross-branch mirrors before aggregation. No verified completeness means no assertion that other uses are unaffected.

**2. Discover.** Place the local withdrawal barrier first. Walk reverse edges with an explicit queue and visited set. Check mandatory inputs and qualifying independent alternatives. Produce work items by owner and revision. Keep contradictory corrections as distinct proposals. For a pure attribution case, start directly with affected allocation lists.

**3. Recompute.** Select eligible uses by recognized scope. For each use, schedule edited splits in topological order. Combine predecessor deltas once, recompute the full sibling vector at the original rounding boundary and compare with recorded outputs. Forward only changed amounts. Never round a signed difference independently. Preserve zero-valued destinations during comparison.

**4. Verify.** Acyclic order ensures every incoming difference arrives before a child is evaluated. An unchanged node with identical input, policy and ordered outputs contributes zero downstream difference. Induction yields the same leaf vector as full replay. Check nonnegative final legs, exact original pool and transaction identity. Emit only a proposal. Cycles, topology changes, unknown allocator or missing traces require fresh, separately authorized reconstruction.

**5. Bound the cost.** Discovery is O(Va + Ea + H + U) for affected nodes, edges, support tests and use references. Scan the declared scope and L affected posting-list entries. For M selected uses and K scheduled contexts, replay adds O(M log(M+1) + K log(K+1) + Σ d log(d+1)) for degrees d with sorted remainders. Validation, tracing and storage are separate. Worst case is full affected history. Persist cursors and stop at consistency boundaries, never after a partial debit.

## Cost at depth and at breadth

The supplied benchmark prebuilds exact traces and times a warm in-memory replay. Both updated beneficiary vectors matched full integer recomputation. The baseline includes all in-scope uses. These results measure local index work. They exclude network and payment latency.

| Linux x86-64, CPython 3.12.16 | Deep chain | Wide withdrawal |
| --- | --- | --- |
| Facts / distinct uses | 10,001 / 1 | 10,002 / 10,000 |
| Uses up for review / payout changes | 1 / 1 | 10,000 / 100 |
| Alternative supports | 0 | 2,500 |
| Split contexts recomputed | 1 | 100 |
| Build once / peak extra Python memory | 352.63 ms / 12.03 MB | 266.48 ms / 16.80 MB |
| Evidence walk, median of five | 14.18 ms | 18.26 ms |
| Selective proposal / full replay, median | 0.019 / 24.83 ms | 4.01 / 102.93 ms |

**Rounding sensitivity.** Two one-atom sales with equal weights in policy order B then A pay B twice. Pooling into two atoms pays one each. Even a single sale differs when an implementation sorts names instead. The SDK also routes residual shares to the audit account when present. OpenStay’s recursive helper accepted 500 nested single-child levels in an isolated probe and encountered the Python recursion limit at 1,100. Use iterative traversal and explicit depth and work limits.

### Hypothetical billion-edge incident

Assume a 64-byte reverse reference and 256-byte review item. One billion edges require at least 64 GB for those references and 256 GB if every item is emitted. At 100,000 reviewed items/s per worker, 100 perfectly balanced workers need at least 100 seconds. Crossing one 1 Gbit/s link with 256 GB takes at least 2,048 seconds. Neither estimate includes retries, signatures, skew, privacy review, disk or human time. Distribution to affected owners avoids one worldwide transfer.

A naïve 10¹² observations/day at 256 bytes adds 256 TB/day and roughly 934 PB in 3,650 days before replication. This is a hypothetical sizing assumption. Store owner-local evidence, partition manifests and sparse frontiers. Full trace storage can grow as uses times graph size. Checkpoint and share immutable structures without discarding rounding, effective terms or surviving claims.

## Failure and recovery register

**E** means exercised in the companion package, **B** means separately reproduced on the pinned baseline and **D** means a design test still requiring independent owners or larger scale. A simulated calendar or funding source is never a real-world proof.

| Failure | Correct outcome | Evidence |
| --- | --- | --- |
| Decade offline, grant expires | Preserve old work. Unknown fresh status blocks a new dependent use. | E • model time jump, EC-04 |
| Billion descendants | Barrier before traversal, bounded queues, retain resumable ranges. | E • 10k sample. D • billion |
| Two issuers disagree | Keep both, refuse automatic replacement in both orders. | E • join.py |
| Repeated reconnect, gap, duplicate | Dedupe evidence, wait for missing predecessor, retain uncertainty. | E • Automerge, EC-01 and 100 pending reports |
| Concurrent payment routes | One owner admits one reservation. Reversed results cannot create a second debit. | E • six route orders, 24 message schedules |
| Restart stale authority | External monotone fence rejects. Cloned authority without it accepts twice. | E • negative control. D • live independent fence |
| Lawful deletion | Minimize disclosure, seek substitutes or leave inconclusive. | E • missing input. D • retention authority |
| Actual duplicate final transfers | Preserve both, freeze further draw and open loss case. | D • independent rails |
| Permanently missing payee or debtor | Protect existing funds and disclose unfunded liability. | E • no coverage. D • succession |
| Cartel or inaccessible appeal | Reject shared control, leave review open. | E • synthetic seat mapping |
| Tiny claims | No duplicate allocation or exceptions bypass. | E • 100,000 members |
| Deliberate stale use | Deny known revoked mandate, preserve notice evidence. | E • permission. D • culpability |
| Foreign ruling rejected | Record non-recognition. No automatic debit. | E • synthetic forum |
| Historical receipt, later withdrawal | Preserve the earned amount once across handoff. | B • JNY-02. E • join.py |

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

**Machine-readable proposal.** wire/records.schema.json and examples.json define six synthetic structural sketches. The validator accepts all six, rejects 21 malformed cases and exhibits one structurally valid but financially inconsistent record. The examples use symbolic references. Production encoding, key history and issuer verification require the underlying WWAP profiles. None of the six payloads is executable.

## Proposed normative amendments

These are candidate requirements for an optional composition profile. Capitalized MUST, SHOULD and MAY have BCP 14 meaning only if adopted. Existing profile owners retain their current responsibilities. REC numbers below are local proposal labels.

### Replication, admission and authority

**REC-01 • RES-015 and IBC.** A receiver MUST verify domain, disclosure, authority, identity, predecessor and applicable coverage before advancing a contiguous cursor. It MUST retain permitted contradictory evidence as distinct records. The same identity with different content MUST enter conflict review. An import MUST NOT confer local admission, payment or new privilege.

**REC-02 • Decision evidence.** A relying implementation MUST bind the exact decision inputs, materialized view, rendering and masking profile, owner positions, temporal bounds and known gaps. It MUST distinguish receipt, visibility, consultation and enforceable notice. It MAY use a CRDT or another replayable representation. Missing evidence MUST NOT be interpreted as proof of absence.

**REC-03 • Repair.** A qualified withdrawal MUST block dependent automatic release at the responsible authority before deferred traversal. The admission owner MUST recheck essential dependencies, expected heads, support policy and freshness through commit. A repair MUST preserve witnesses on the exact revisions attested. An alternative support path SHOULD receive expedited review under a new admission decision.

**REC-04 • Scope.** Each effect owner MUST evaluate the accepted action, revision, purpose, territory where applicable, delegation chain, expiry, revocation and permitted uncertainty. It MUST keep an earlier earned obligation distinct from permission to act again. A missing compulsory predicate MUST withhold the dependent action and SHOULD identify the evidence needed to resume.

### Use, money and remedy

**REC-05 • Attribution.** Each utilization MUST bind its original operation, delivered unit, terms, graph, allocation engine, beneficiary order, rounding boundaries and asset. A correction MUST preserve the original receipt and prior vector. A recomputed difference MUST NOT constitute spending authority.

**REC-06 • Exclusive recovery.** The owner MUST serialize all competing routes and remedy draws against one authoritative slice or disjoint enforceable subrights. It MUST reject a reused identity with changed bytes. An ambiguous external result MUST remain reserved until authoritative execution or enforced non-use has been established.

## Recognition, exit and rollout

**REC-07 • RECOGNITION.** A common finding MUST bind the forum, precise issue, evidence scope, exceptions and status. Each applied remedy MUST also bind member-specific standing, accepted terms, notice, defenses, recognition, appeal status, enforceable limits and recovery group. An unrecognized ruling MUST remain non-executable in that domain.

**REC-08 • ACCESS.** An adopting program MUST disclose review funding, conflict policy, affordable challenge path, accessible human escalation and care continuity. It SHOULD amortize common evidence, preserve private member exceptions and support assisted filing. An overturned ruling alone MUST NOT trigger forfeiture.

**REC-09 • PORTABILITY.** An obligation view MUST identify its as-of status, source authority, reference, funding, outstanding amount, conversion terms if any and verification limits. It MUST NOT function as an assignment, bearer asset, settlement receipt or new supply. An authorized custodian MAY provide privacy-scoped exports to a replacement operator.

**REC-10 • RECOVERY.** Restored writers MUST establish current authority against an accepted continuity witness or remain read-only. Implementations MUST retain conflicting external effects, expose shortfalls and preserve protected services. Conformance reports MUST identify fault assumptions, untested boundaries and evidence per supported composition.

### Build sequence and exit gates

| Phase / owner | Deliver only after review | Required demonstration |
| --- | --- | --- |
| 0 • Specification | Agree on status vocabulary, fixtures, authority matrix, amendment IDs and exclusions. | Another team reproduces wire refusals and the rounding disagreement. |
| 1 • SDK and SPINE | Read-only cut importer, witness retention and dependency work queue. | Two stores, alternate support path, restore, retraction during commit and EC-01/04 in both orders. |
| 2 • WWAP and IBC | Negotiate optional sidecars, sparse checkpoint exchange, checkpoint continuity and scoped replay. | Two independently administered peers survive link loss, gaps, key rotation and asymmetric recognition. |
| 3 • VOUCH and DSP | Shadow obligations, recognized exceptions, per-loss caps and all-route reservation. | Competing source owners, simulated and real sandbox rail finality, no double discharge or care diversion. |
| 4 • OpenStay | Exercise booking, inventory, payment and author royalty as separate owners. | Lose an ACK, change a license, replay a withdrawal and migrate the client mid-dispute. Qualify the exact deployed combination only. |

## Questions for independent reviewers

### For Peter van Hardenberg and local-first implementers

**Historical portability.** Which exact subset of a ViewPoint is stable across JS, Rust, save/load and partial sync? Can a receiver establish completeness of masked history without obtaining data it lacks permission to read? Would a typed incomplete-view result make missing heads easier to handle across bindings?

**Write frontiers.** How should a client retain a historical render when some changes become unavailable or revocation policies differ? Can an implementation distinguish withheld changes from ordinary lag without disclosing protected membership? Which minimal snapshot is sufficient for a verifier to reproduce a prior cut after compaction?

**Cross-document evidence.** What is the smallest interoperable read-set manifest for a procedure, its source document and a license administered elsewhere? Can two independent adapters reproduce the same materialized evidence under concurrent edits and partial sync? The package’s six-order fixture is the proposed common starting point.

### For distributed systems and accounting reviewers

**Continuity after long isolation.** What failure model and independent witness make writer restoration safe when the parent ledger is gone? What fraction of stranded allocations can be released with enforceable non-use evidence, and at what availability cost?

**Integer contracts.** Can independent implementations reproduce every signed use when beneficiaries merge, split or change names, allocation order differs and downstream collateral is indexed? Which minimum retained trace permits exact recomputation after privacy-driven deletion?

**Dispute access.** What practical support lets a person pursue a one-atom claim without disclosing their dependency graph or paying a greater fee? Which costs should be pooled, how should priority be audited and how will a claimant change representatives mid-case?

**What would change the recommendation?** Demonstrate an alternative that survives the same two-copy expenditure counterexample, independent forum refusal and exact rounding vectors with lower coordination or disclosure. If a CRDT adapter cannot retain portable historical views after compaction, keep it as an editing tool and use an independent evidence journal for decision replay.

> The strongest test is whether a new operator with no access to the old platform can verify what the person earned, identify what remains uncertain and pursue a remedy without taking custody of anyone else’s money.

## Reproduction and negative controls

Run the package from a new directory. The Python 3.10+ reference suite uses only the standard library. The separate JavaScript test needs Node 22+ and one pinned dependency. The optional structural schema test requires jsonschema. Commands and expected outputs are in the package README.

| Artifact | What it demonstrates |
| --- | --- |
| challenges/ | 12 tests. Two actual SQLite histories. Closed and reopened stores, 24 permutations, retry and conflict checks. Retrieval at 11:59 earns three synthetic cents. Quoting at 12:01 earns seven more only for a still-valid G1. Replacing a catalog offer with G2 cannot amend G1. |
| automerge/ | Actual JavaScript change bytes, replay, author masks, missing heads and positive same-field conflict. Execution inputs outside the document are simulated. |
| graph/ | Seven tests. A deep chain, breadth, alternative support, 250 seeded diamonds with two uses each and exact integer reference comparisons. Both paths share the split helper. Direct vectors test its rounding. |
| model/ | Eleven tests. Single-writer abstract transitions, allocation caps, cross-route reservations, panel controls, poor coverage, mass claims and a deliberately unsafe cloned book. |
| join.py | Replays the challenge results with an independent 8+2 obligation patterned on JNY-02 and connects a 15,000-unit graph calculation to two rail outcomes. These are separate fixtures, never added together. |
| wire/ | Six structural example records. Invalid types and extra powers fail. Conservation requires a separate check. |

The joined example refused a new use in all three grant cases because its revised statement lacked required fresh testimony. Renewing the witness can clear only the case with a surviving grant, subject to other checks. In all cases the prior two-unit delayed payment completed once. Repeated confirmations left the original ten-unit obligation unchanged.

**Limit of the simulation.** The owner model uses an externally supplied generation and verified inputs. It serializes steps in memory. It does not provide a durable quorum, implement authentication, simulate a decade of real traffic, prove data was disclosed lawfully, test a live rail or demonstrate recognition by an external jurisdiction. Its unsafe control shows exactly which assumption would fail.

## Source register • WWAA

Pins below identify the 23 December snapshot. The public draft remains the publisher’s work. This independent analysis paraphrases it and proposes changes. WWAA draft text © 2026 ryade76, published as The Higher Intelligence Agency under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). No endorsement implied.

### S • Specification

[c0a36a2627bf177e6e61332f23f67219e38b214c](https://github.com/worldwideagent/wwaa-spec/tree/c0a36a2627bf177e6e61332f23f67219e38b214c) • [815-folio review](https://github.com/worldwideagent/wwaa-spec/tree/c0a36a2627bf177e6e61332f23f67219e38b214c/docs/v5.6.2) • [CORE-101](https://github.com/worldwideagent/wwaa-spec/blob/c0a36a2627bf177e6e61332f23f67219e38b214c/docs/v5.6.2/wwaa-master-specification-v5.6.2.md#page-37a) • [RES-015](https://github.com/worldwideagent/wwaa-spec/blob/c0a36a2627bf177e6e61332f23f67219e38b214c/docs/v5.6.2/wwaa-master-specification-v5.6.2.md#page-391)

[Composition boundaries](https://github.com/worldwideagent/wwaa-spec/blob/c0a36a2627bf177e6e61332f23f67219e38b214c/composition/REPORT.md) • [Product journeys](https://github.com/worldwideagent/wwaa-spec/blob/c0a36a2627bf177e6e61332f23f67219e38b214c/composition/PRODUCTS.md) • [Prior test pins](https://github.com/worldwideagent/wwaa-spec/blob/c0a36a2627bf177e6e61332f23f67219e38b214c/composition/CANDIDATE.md) • [EC-01](https://github.com/worldwideagent/wwaa-spec/blob/c0a36a2627bf177e6e61332f23f67219e38b214c/challenges/01-corrections.md) • [EC-04](https://github.com/worldwideagent/wwaa-spec/blob/c0a36a2627bf177e6e61332f23f67219e38b214c/challenges/04-license-change.md)

### K • SDK

[7dd2e9cc4989a974c050456dc452c5e6e566fde5](https://github.com/worldwideagent/wwaa/tree/7dd2e9cc4989a974c050456dc452c5e6e566fde5) • [Scope by chapter](https://github.com/worldwideagent/wwaa/blob/7dd2e9cc4989a974c050456dc452c5e6e566fde5/SCOPE.md) • [SPINE journal](https://github.com/worldwideagent/wwaa/blob/7dd2e9cc4989a974c050456dc452c5e6e566fde5/wwaa_core/spine_journal.py#L104-L168)

[Mandate checks](https://github.com/worldwideagent/wwaa/blob/7dd2e9cc4989a974c050456dc452c5e6e566fde5/wwaa_core/mandate.py#L71-L124) • [VOUCH allocation](https://github.com/worldwideagent/wwaa/blob/7dd2e9cc4989a974c050456dc452c5e6e566fde5/wwaa_core/vouch.py#L76-L103) • [CLEAR](https://github.com/worldwideagent/wwaa/blob/7dd2e9cc4989a974c050456dc452c5e6e566fde5/wwaa_core/vouch.py#L279-L380) • [EigenVouch](https://github.com/worldwideagent/wwaa/blob/7dd2e9cc4989a974c050456dc452c5e6e566fde5/register_0_client/eigenvouch_local.py#L54-L116) • [Observer](https://github.com/worldwideagent/wwaa/blob/7dd2e9cc4989a974c050456dc452c5e6e566fde5/ECONOMIC-OBSERVATORY.md)

### O • OpenStay

[63d24e6a594568a43a12de6efb7ef8940e8f17f4](https://github.com/worldwideagent/wwaa-poc/tree/63d24e6a594568a43a12de6efb7ef8940e8f17f4) • [Restoration](https://github.com/worldwideagent/wwaa-poc/blob/63d24e6a594568a43a12de6efb7ef8940e8f17f4/protocol/wwaa_core/spine/store.py#L946-L1067) • [BOM binding](https://github.com/worldwideagent/wwaa-poc/blob/63d24e6a594568a43a12de6efb7ef8940e8f17f4/protocol/wwaa_core/spine_bom/manifest.py#L66-L110)

[Royalty policy](https://github.com/worldwideagent/wwaa-poc/blob/63d24e6a594568a43a12de6efb7ef8940e8f17f4/protocol/wwaa_core/vouch/royalty.py#L74-L119) • [Use and settlement test](https://github.com/worldwideagent/wwaa-poc/blob/63d24e6a594568a43a12de6efb7ef8940e8f17f4/tests/protocol/ledger_service/test_act2_royalty.py#L167-L270) • [Implementation limitations](https://github.com/worldwideagent/wwaa-poc/blob/63d24e6a594568a43a12de6efb7ef8940e8f17f4/LIMITATIONS_AND_RECONCILIATION.md)

### Observed public surfaces

[WWAA node](https://worldwideagent.ai/) • [WWAP manifest](https://worldwideagent.ai/wwap/manifest) • [The Higher Intelligence Agency](https://thehigherintelligenceagency.com/) • [HIA research](https://thehigherintelligenceagency.com/research/)

The manifest identified specification revision a6e9373dbdadba383ea21aafdfb647f85a77ea82. These URLs are live and may change. A public read of the surface does not exercise the underlying service.

## Research sources and their limits

### Local-first computing and permissions

[R1 • Kleppmann, Wiggins, van Hardenberg and McGranaghan, Local-first software](https://www.inkandswitch.com/essay/local-first/) develops the ownership and offline design goals. [R2 • Pixelpusher](https://www.inkandswitch.com/pixelpusher/) explores client-held collaborative state. [R3 • Patchwork](https://www.inkandswitch.com/patchwork/notebook/2024-version-control/) motivates reviewable history and branches.

[R4 • Automerge glossary](https://automerge.org/docs/reference/glossary/) and [conflict semantics](https://automerge.org/docs/reference/documents/conflicts/) define changes and property-level conflicts. [R5 • November 2026 engineering notes](https://automerge.org/blog/2026-november/) cover masking, partial frontiers and Keyhive. [Keyhive project](https://www.inkandswitch.com/project/keyhive/) explains the access-control goal.

[R6 • Automerge JS view](https://automerge.org/automerge/api-docs/js/functions/view.html) and [hasHeads](https://automerge.org/automerge/api-docs/js/functions/hasHeads.html) supply the API contract compared to the pinned JS experiment. The observed missing-head behavior is version and fixture specific.

### Consistency and incremental work

[R7 • Bailis et al., Coordination avoidance](https://arxiv.org/abs/1402.2237) gives a criterion for invariant-preserving merges. [R8 • Balegas et al., Enforcing numeric invariants](https://arxiv.org/abs/1503.09052) shows bounded rights in eventually consistent systems. [R9 • Terry et al., Bayou](https://www.cs.princeton.edu/courses/archive/fall19/cos418/papers/bayou.pdf) examines dependency tests and application-specific repair.

[R10 • Gilbert and Lynch](https://cs.nyu.edu/~apanda/classes/sp25/papers/gilbert02brewers.pdf) formalize the availability and atomic consistency limit under partitions. [R11 • McSherry et al., Differential dataflow](https://www.microsoft.com/en-us/research/publication/differential-dataflow/) motivates incremental maintenance. The prototype uses a simpler explicit DAG and recorded integer splits.

### Evidence, obligations and review

[R12 • PROV-O](https://www.w3.org/TR/prov-o/) is useful for revision and derivation relations. [R13 • ODRL 2.2](https://www.w3.org/TR/odrl-model/) can express a policy structure. Neither supplies proof of acceptance, correct execution or legal recognition for this design.

[R14 • CPMI-IOSCO principles](https://www.bis.org/committees/cpmi/pfmi/overview) inform the separation of settlement finality, liquidity and default. [R15 • UNCITRAL technical notes on ODR](https://uncitral.un.org/en/texts/onlinedispute/explanatorytexts/technical_notes) inform impartial, accessible review. These are analogies for design. The package establishes no legal classification, enforceability, investment claim or regulatory compliance.
