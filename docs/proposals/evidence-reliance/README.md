# CORE-103 / Evidence and reliance

**Proposed shared requirement · 23 December 2026 · Integration review**

[Complete review Markdown](WWAA-CORE-103-review.md) · [Application across WWAA](MATRIX.md) · [Conformance](CONFORMANCE.md) · [Research](RESEARCH.md) · [Integration and compatibility](INTEGRATION.md)

A guest and a payment processor see the same signed message from an inn. The guest can establish *the inn reported a cancellation*. The processor needs to know *whether a charge can still land*. Both can agree on the entire message and reasonably make different decisions. If the guest needs a place to sleep, separately funded help can proceed while the processor reconciles the charge.

**Every participant must be able to distinguish what it observed, what follows from those observations, what it accepts on trust and what remains undecided. Before a decision affects someone else, the parties need an agreed response to each material gap.**

Tim Zlomke's [Temporal Standing](../temporal-standing/README.md) asks whether an earlier grant still supports this act. The [downstream experiment](../../../composition/DOWNSTREAM.md) showed why a relying party also needs to understand a valid receipt's limits. WWAA proposes the following rule for every enabled profile, including a solo node. It applies to statements made to people as well as decisions made by agents.

## Shared requirement

Apply the [BCP 14 reading contract](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-37a). The following requirement and ER-01 through ER-08 are normative within this proposal. Examples and model labels are illustrative. Existing signed records and edition identifiers retain their meanings.

**CORE-103.** Before relying on a claim for a consequential decision, the consuming owner MUST identify the exact proposition and proposed use, account for the available evidence and its limits, and show how the agreed rule permits that reliance. It MUST distinguish direct observations, derived conclusions, accepted trust assumptions, unresolved alternatives and the owner's authority to act. It MUST preserve that distinction across every transformation, handoff, retry and correction.

**No stronger conclusion without a basis.** If two histories allowed by the stated failure assumptions give the relying party the same permitted observations but different answers to the material question, the party MUST NOT claim to have independently established that answer. It MAY obtain distinguishing evidence, narrow the claim, or rely on a specifically accepted assumption where the profile permits. Otherwise it MUST withhold the dependent action, account for outstanding effects and invoke the agreed recovery procedure. No agreement between participants can waive a protection owed to another party.

## What must survive each handoff

### ER-01 / Bind the question and the use

The consumer MUST bind the relying role, affected party or scoped handle, operation, original intent, tenant or compartment, terms, authority, unit, version, time or causal cut, purpose, proposed consequence and permitted audience where material. State the proposition precisely enough to identify a counterexample. Distinguish an event, its current effect, and whether it complied with the rules. Establishing one MUST NOT silently establish another.

One observation can answer multiple authorized questions. Each reliance needs its own applicable decision. Changing the purpose, quantity, audience, authority, scope or consequence requires a fresh assessment. Preserve the original operation identity for recovery. A new assessment cannot mint a second entitlement.

### ER-02 / Agree on evidence and failure handling before commitment

For each decision, parties MUST be able to select or refuse a compatible policy. A local policy is sufficient for a local effect. For shared obligations bind the accepted version, required and alternative predicates, applicable priority or conflict rules, authority per predicate, permitted assumption and its risk bearer, maximum exposure, challenge rights and fallback. Bind material clock uncertainty, source coverage, independence requirements, retention, permitted disclosures, deadlines, appeal, remedy, exit and amendment rules under [UNC-01 through UNC-03](../uncertainty/README.md). Record inapplicability explicitly or by an unambiguous profile default.

A public, private, human or automated decision procedure MAY be chosen. A provider MUST reveal the powers, evidence limits and material dependencies the parties need to evaluate the bargain. It can keep implementation details private. If an opaque service cannot meet an obligatory check, refuse that use. No marketplace, client default, reputation score, majority or capital position confers an automatic exception. After acceptance, a party MUST NOT change shared criteria unilaterally or apply a new assumption retroactively.

### ER-03 / Preserve the basis of the conclusion

For each material premise retain, within permission, the source of authority, what was observed, by whom or by what method, scope, provenance, effective and observation order, inputs actually used, coverage, corrections and material limitations. Identify the rule and version that derive the conclusion. Identify separately any premise accepted on trust, who accepts the risk and what would invalidate that acceptance. A supported independent observation still depends on its stated measurement and failure assumptions.

A signature can establish authorship of a scoped statement. A proof can establish the relation it checks over the bound inputs. A successful callback can establish a return value. Each stronger claim, including input completeness, real execution, compliance, finality, or absence of another effect, requires its own basis. For absence across a set or a universal conclusion the verifier MUST establish the relevant population, time range, completeness and authority over all executable paths, or an equivalent enforceable exclusion. A single authoritative counterexample can refute a conjunction. A closed room defeats the claim that it was allocated while open, even when actual allocation remains unknown. A missing row, silent witness or single view of a log cannot alone establish non-use.

### ER-04 / Compose evidence without counting it twice

A verifier MUST evaluate admissibility, provenance, authority and independence for the exact question. Exclude unrelated or unauthenticated inputs from decisions. Preserve authorized reports of material contradictions for review. A bare allegation cannot block an unrelated action. Distinguish a supported negative from missing, stale, inaccessible, out-of-scope, contradictory and unobservable evidence. Failure of an assurance test MUST NOT be reported as failure of the underlying claim.

Derived facts MUST carry forward all material assumptions and limits of the premises they actually use. Every required premise needs support. Each alternative must be complete on its own under the agreed rule. Combining sources can yield a stronger conclusion only through an identified inference with sufficient joint coverage. Do not combine incompatible branches, revisions, units or times. Reports with overlapping dependencies MUST NOT count as independent for the shared failure. Unknown independence cannot fill a required seat. Circular reports need an external evidentiary basis. A relay, translation, summary, model vote, score or repeated signature cannot create one.

### ER-05 / Separate reliance, permission and result

Before a dependent effect, its owner MUST decide whether the evidence suffices under the applicable policy and record the reason. Establish current standing and every other required gate at the last controllable point under [CORE-102](../temporal-standing/README.md). Verify that assumptions remain valid through use. A positive appraisal alone grants no authority. A trusted assertion MAY support a bounded action specifically negotiated on that basis. It MUST remain labelled as an assumption wherever material and MUST NOT replace a mandatory observation, independently controlled reservation, final disposition or current authority.

Record the act actually attempted, its disposition and the residual exposure separately. If it may already have occurred, reconcile under the original identity before another attempt. Refusal of a new attempt cannot certify an earlier attempt unused. An adjudicator may issue a binding award under the contract even if the original fact remains disputed. Report the basis as an award. The adjudicator does not thereby acquire any other owner's power to execute it.

### ER-06 / Handle disagreement, silence and surprise

When a necessary premise fails, conflicts, becomes unverifiable or falls outside the accepted failure model, the owner MUST withhold the dependent irreversible step unless an independently sufficient authorized path exists. Apply the agreed conflict procedure and [bounded recovery rules](../uncertainty/README.md). Preserve unresolved exposure, reasons, available remedies and disjoint safe work. State which fact would change the outcome, who can obtain it and when the next permitted response is due. A party MAY decline a new risk. It MUST NOT use that choice to erase an existing duty.

A deadline can end a provisional restriction or trigger a separately agreed remedy. It cannot prove an unobserved event. Do not renew delay, evidence, disclosure or payout budgets by changing keys, providers or forums. Where recovery is impossible under current terms, report the specific unresolved obligation and permitted escalation. No finite completion promise follows from indefinite loss of an authority.

### ER-07 / Restrict disclosure and allow challenge

The relying owner MUST expose to authorized affected parties an intelligible basis for a material decision, its limits, the operative rule, remaining exposure and a meaningful challenge route, within the agreed visibility ceiling. Use scoped references, coarsened facts or authorized predicates where sufficient. A checkable process does not require a public identity, a public transaction graph or public raw evidence. Count overlapping disclosures. Access to a conclusion MUST NOT imply access to its inputs.

If a recipient cannot inspect a premise, identify the remaining trust dependency or provide a permitted substitute. Redaction that hides an essential qualification MUST narrow the claim or prevent its use. If adequate challenge is impossible, withhold the affected automatic adverse decision. Apply [RV-01 onward](../uncertainty/REVIEW.md) to private review and appeal. Never widen access or require human inspection solely because a private check failed.

### ER-08 / Correct forward and demonstrate the limit

Preserve the permitted basis at decision time and append linked corrections. Distinguish what existed, what was visible, what was read and what was later learned. Reassess affected dependent uses, including caches and exports, at their next consequential boundary or sooner where required. Preserve earned rights, actual past effects and explicitly disputed liabilities for the applicable remedy procedure. Rejoining histories does not compel agreement. A successor MUST be able to determine which predicates it can recheck, which require trust, and which are now unavailable. Follow lawful retention, erasure, and evidence limits. Expired evidence cannot certify a new claim.

For each enabled composition, the permitted review record MUST identify the actual operators and relevant control dependencies to the authorized reviewer. Include decision rules, covered failures, observation method, limits and recovery behavior. Demonstrate the [paired histories and negative controls](CONFORMANCE.md) or equivalent domain cases. Distinguish model tests, implementation tests, independently observed deployments and untested premises. An example or model does not qualify a service.

## Minimal implementation

A solo node might keep one local record saying which revision it read, which rule it applied, which authority it assumed, why it refused promotion and what would allow another attempt. A multi-party decision can reuse linked records held by separate owners. The duty concerns the recoverable meaning. It does not require another network request, a universal evidence store, a score, a new wire field or a permanent copy of private inputs.

The [application matrix](MATRIX.md) shows how the same rule changes across profiles. The [integration notes](INTEGRATION.md) specify placement, compatibility and how to build the combined master.
