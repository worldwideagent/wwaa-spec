# CORE-105 / Independent implementation and interoperability conformance

**WWAA review proposal · 23 December 2026 · No release or production qualification**

[Examination suite](../../../conformance/independent-implementation/README.md) · [Interface for any language](../../../conformance/independent-implementation/INTERFACE.md) · [Qualification matrix](../../../conformance/independent-implementation/QUALIFICATION-MATRIX.md) · [First examination: CORE-104 in Python and Go](../../../conformance/independent-implementation/reports/core-104/README.md)

A program that passes its author's tests shows that the author agrees with themselves. A protocol needs more. Somebody who never met the authors has to read the text, write a program, and exchange records with a program they have never seen. Where that fails, either a program is wrong or the text is not enough. Both are worth knowing before anyone relies on it.

**CORE-105.** A party that claims conformance, interoperability or qualification for a WWAA feature MUST state which implementations were examined, against which specification revision and negotiated profile, in which ways they are independent of each other, what was exchanged, what was observed, and what was not examined. A result obtained from one implementation alone, or only with tests written by its authors, MUST NOT be presented as independently demonstrated interoperability. A feature MAY be published as experimental before such a demonstration exists. No examiner, laboratory, registry or publisher holds an exclusive right to examine or to report.

The [BCP 14 reading contract](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-37a) applies. CORE-105 applies to every WWAA profile and extension. It collects duties that the master already states for single areas: the second implementation for signature and canonicalization vectors on [folio 362](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-362), CLI-020 for portable records on [folio 385](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-385), CLR-018 for clearing on [folio 546](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-546), and the cross-implementation checks for signing on [folios 466](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-466) and [486](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-486). Those rules keep their owners and their stricter terms. [CORE-101](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-37a) still governs what a conformance claim has to identify and when a composition is reassessed. [CORE-103](../evidence-reliance/README.md) still governs what an observer may conclude from a report.

## The ten examinations

### IIC-01 / The text is sufficient

An implementer MUST be able to determine every externally observable duty of a profile from its published normative text, its schemas and registries, its published vectors and the outside standards it names. A normative rule MUST NOT exist only in a program, a test, a comment or a private explanation. A profile MUST NOT name a program as the authority for its rules. Every place where an independent implementer had to guess goes into a public register with the sentence, the possible readings, the consequence and the disposition.

### IIC-02 / The implementation is independent

An implementation counts as independent of another only for the dimensions shown in its [independence declaration](../../../conformance/independent-implementation/independence-declaration.schema.json). Its authors MUST NOT import, translate, copy or consult the other implementation, its tests or its traces during the independent phase. The specification revision is fixed and its digest recorded before the work starts. The first result is preserved before any comparison. Later corrections are separate changes. Shared libraries, authors, tools and hosts are declared, since they can hide a common fault. A program MAY use a maintained library for a standard cryptographic primitive. That is no independent implementation of the algorithm.

### IIC-03 / Independent implementations interoperate

For every role that a profile defines, records produced by one implementation MUST be consumed by the other, in each direction, with compatible observable results. An examination that covers only one direction reports that direction. Canonical bytes, digests and signature inputs MUST agree exactly where the profile fixes them. Where a profile permits several encodings or a local choice, the examination compares the meaning and the permitted range.

### IIC-04 / They refuse alike

Independent implementations MUST agree on which malformed, unsupported, contradictory, incomplete, stale, withdrawn, expired and unauthentic inputs are not usable, within the negotiated profile. They need not use the same error text. Each profile SHOULD name the classes of refusal that another party can observe and act on.

### IIC-05 / An outside developer can integrate

Before an SDK, a template or an integration guide is reported as usable, a developer or coding agent without inside knowledge MUST have connected an existing application with the public material alone. The report records the time, the manual changes, the assumptions, and the integrations that looked valid and were wrong. This examines the SDK. It never replaces IIC-03.

### IIC-06 / Independent operators carry it out

Where a guarantee depends on separately controlled execution, evidence or authority, a program run by one operator in several processes MUST NOT be reported as having shown it. The examination has to cross the actual administrative boundary, with each side holding its own keys, records and business state.

### IIC-07 / Commitments survive a change of implementation

A compatible implementation MUST be able to take over the retained signed records, evidence, open obligations, withdrawals and recovery duties of another one, as far as the profile defines them, without weakening a prior refusal or releasing an unresolved exposure. A profile that keeps state MUST define what has to be handed over. Internal storage remains private.

### IIC-08 / They mean the same

Agreement on syntax is not enough. An examination MUST compare what each implementation concludes: who may act, what is still open, what counts as evidence, what it proves and what it does not prove. An unresolved case MUST remain unresolved in every implementation. Missing, unknown or contradictory information MUST NOT become execution, authorization, settlement or credibility.

### IIC-09 / Anyone can repeat it

An [examination result](../../../conformance/independent-implementation/examination-result.schema.json) MUST identify the implementations with versions, the specification revision, the negotiated profile, the environment, the inputs, the outputs, the skipped and unsupported cases, the limits and the examiner. Expected outcomes MUST cite the clause that requires them. Published cases can be copied into a program as a list of answers, and no public suite can exclude that. A claim of L3 therefore also needs a comparison with newly generated inputs after the last change of either program, and the result names their start values. The output of one implementation MUST NOT serve as the expected outcome for another. Proprietary programs MAY be examined as a black box. Participation MUST NOT depend on publishing source code.

### IIC-10 / Old and new versions meet

A change to a profile MUST be examined against an independent implementation of the previous version wherever both are allowed to meet. The examination covers negotiation, an unknown optional extension, an unknown mandatory extension, a refused downgrade and an obligation accepted under the older version. A new version MUST NOT reinterpret an accepted obligation.

## Who each clause binds

The classes are those of the [uncertainty contract](../uncertainty/README.md). Every clause here binds a claim or a text. None of them binds a participant that makes no claim: taking part never requires an examination, and a private deployment owes nobody a report.

| Clause | Class | Part with a different class |
| --- | --- | --- |
| CORE-105 | Only for a claim of conformance, interoperability or qualification | Which capabilities, environments and thresholds are examined: agreement |
| IIC-01 | Invariant, for the editors of a profile | An implementer who finds a gap has no duty. A gap in the text is not their fault |
| IIC-02 | Only for a claim of independence | Which dimensions a buyer or a partner asks for: agreement |
| IIC-03 | Only for a claim of interoperability | Which optional roles are examined: agreement |
| IIC-04 | Only for a claim of interoperability | Names for the classes of refusal: profile |
| IIC-05 | Only for whoever reports an SDK or a guide as usable | None |
| IIC-06 | Only for a claim about separate operators | None |
| IIC-07 | Profile, wherever a profile keeps state | No refusal gets weaker and no exposure is released: invariant |
| IIC-08 | Only for a claim of interoperability | An unknown outcome never becomes a permission or a payment: invariant under CORE-101 |
| IIC-09 | Only for a published result | Publishing source code: never required |
| IIC-10 | Invariant, for the editors of a change to a profile | How long both versions may meet: agreement |

## Dimensions of independence

Independence is reported for each dimension on its own. There is no total. An examination by two coding agents in one organization can show independent source and language. It shows no organizational or operator independence.

| Dimension | Question |
| --- | --- |
| Source | Was any code, test or trace of the other implementation seen or reused? |
| Language | Is it another programming language? |
| Runtime | Does it run on another runtime? |
| Library | Which protocol, serialization and cryptographic libraries are shared? |
| Test author | Did somebody other than the implementer write the expected outcomes? |
| Organization | Do the authors belong to separate organizations? |
| Infrastructure | Do they run on separately controlled machines and networks? |
| Administration | Does a separate party decide on configuration, keys and access? |
| Evidence custody | Does each side hold its own original records? |
| Economic | Does either side pay, own or depend on the other? |

Each dimension is reported as `demonstrated`, `partial`, `not_demonstrated` or `not_applicable`, with a reason. A missing answer is `not_demonstrated`.

## Qualification levels

A level applies to one capability of one profile, at one version, for named implementations. It never spreads to another capability, profile, product or operator. It describes maturity. It says nothing about the trustworthiness of a provider and grants no permission.

| Level | What has been shown | What may be said |
| --- | --- | --- |
| L0 concept | A described use of existing rules | "conceptually compatible" |
| L1 documented | Text, schema or mapping that another party can read and check | "documented" |
| L2 synthetic | Positive, negative and unresolved cases pass in at least one implementation | "synthetic conformance in implementation X" |
| L3 independent interoperability | IIC-01 to IIC-04, IIC-08 and IIC-09 hold for two implementations with demonstrated source independence, in every direction the profile defines. The programs also agree on newly generated inputs. No open discrepancy P0 or P1. | "interoperates between X and Y for capability C" |
| L4 independent operators | IIC-06 end to end, with separate keys, records and business state | "examined between operators A and B" |
| L5 production | Operational evidence over a stated period, with incidents, recovery and limits | "production evidence for the stated scope" |

A higher level needs the lower ones for the same scope. Work with a native library of another ecosystem is reported beside the level as `native_library`. It is useful evidence and no replacement for L3. The deployment stages on [folio 306](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-306) use similar labels for another purpose and stay as they are. The words `SUPPORTED`, `PARTIAL` and `OPEN` in the composition register describe evidence for an interaction. They do not translate into a level.

## Life of a qualification

| Step | Needs |
| --- | --- |
| Publish as experimental | The label `experimental`, a version and the known gaps. No examination. L0 to L2. |
| Promote to candidate | L2, a register of ambiguities without an open entry that lets two programs disagree about authority, value or finality, and at least one implementer from outside the authors |
| Report independent interoperability | L3 with published declarations, inputs and results |
| Promote to stable | L3 for every mandatory capability, IIC-10 against the previous version, and no open finding P0 or P1. Where IIC-06 applies, L4. |
| Examine again | After a change to a normative rule, a vector, a canonical form, a shared library that affects the result, or an assumption named in the report. Unaffected capabilities keep their level with a reason. |
| Withdraw | Any party can publish a contradicting result. The publisher of a claim MUST mark it `contested` while a reproducible contradiction is open, and `withdrawn` when it stands. |
| Dispute | The dispute names the case, both outputs and the clause. The text settles it. Where the text allows both readings, the text is corrected and neither implementation is at fault. |
| Keep history | Earlier results stay readable with their scope and later status. A withdrawal never deletes them and never rewrites accepted obligations. |

A feature that is experimental MUST NOT be described as qualified, certified or ready for production. A published edition that predates this requirement keeps its text and its claims. It gains no level from it.

## When two implementations disagree

Neither side is right by age. The cause is one of: a fault in the first implementation, a fault in the second, an ambiguity, a contradiction, an underspecified extension, a permitted local policy, an unsupported profile, a shared dependency, or a fault of the test. Correct that layer. Add a case to the suite that fails without the correction. Keep the first result.

## Severity of a finding

| Class | Meaning |
| --- | --- |
| P0 | An unauthorized consequence, lost or created value, false finality or lasting corruption |
| P1 | Two conforming programs cannot work together on a mandatory capability, false evidence, missing enforcement, economic manipulation or a contradiction in the text |
| P2 | An ambiguity, an incomplete recovery, a portability gap or a serious usability problem |
| P3 | Documentation, maintenance or wording |

## Open points

Nothing here is decided. Each point needs a decision of whoever maintains the standard, and no program or suite can make it.

| Point | Today |
| --- | --- |
| Who decides that a contradiction is reproducible, that a text is corrected or that a feature is promoted | This proposal names the conditions and no office. The [public matrix](../../../conformance/independent-implementation/QUALIFICATION-MATRIX.md) is kept in one repository. Any party can publish its own with the same schemas. |
| Whether a program still counts as independent in source after corrections that a comparison caused | The first version and its results stay published. The declaration of a corrected version says what its author saw. |

## Limits

An examination samples behavior. It cannot prove the absence of faults, and two programs can share a mistake that the text invites. A passing result shows neither the honesty of an operator nor the truth of an observation. It grants no authority, payment or credibility. An examiner who sees private records can disclose them, so an examination uses synthetic records unless their owner agrees to more under [RV-01 to RV-06](../uncertainty/REVIEW.md).
