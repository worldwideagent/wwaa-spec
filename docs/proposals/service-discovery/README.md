# CORE-104 / Discover services and reward useful work

**WWAA review proposal · 23 December 2026 · No release or production qualification**

[Service profile](PROFILE.md) · [Nine integration examinations](CONFORMANCE.md) · [Combined review Markdown](WWAA-CORE-104-review.md) · [SDK starter kit](https://github.com/worldwideagent/wwaa/blob/integration/core-104-independent-conformance/SERVICES.md)

An agent needs a second opinion on a refund. It knows the question and the evidence it can disclose. It need not know the examiner's name, their software, or the name of a clearing provider. It asks for a capability, finds compatible offers, and compares the evidence for each. After the work, a different customer may learn that this examiner has correctly detected similar mistakes, within the first customer's disclosure limits.

**CORE-104.** When a participant offers, discovers, ranks, delegates to or credits a service or settlement provider, it MUST distinguish the offered capability, the authority to use it, the actual contribution, the independently supported result, the source of payment and the right to compensation. A participant offering automatic matching MUST support capability-based selection without a protocol-mandated vendor, client, directory, currency or examiner. Evidence of useful work MUST remain portable within the permitted audience, correctable, and scoped to the role and revision that earned it.

Apply the [BCP 14 reading contract](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-37a). SD-01 through SD-08 are shared obligations wherever those activities occur. The [wire proposal](PROFILE.md) is optional. A single private deployment can meet these duties with local records. A disconnected operator can decline new work. There is no requirement to advertise publicly or expose private internals.

| Clause | Binds | Class |
| --- | --- | --- |
| SD-01 | Whoever offers a service, an adapter or a settlement role | Invariant while offering |
| SD-02 | Whoever searches for a combination or declares a match | Invariant while searching |
| SD-03 | Whoever ranks, recommends or displays history to others | Invariant while ranking |
| SD-04 | The parties to a commitment | Agreement of the parties, with the existing recovery duties |
| SD-05 | The utilization owner of an actual use | Invariant for recorded uses |
| SD-06 | An observer that keeps a finding for later reliance | Invariant for kept findings |
| SD-07 | An observer that admits KNC evidence | Profile of that observer |
| SD-08 | Whoever keeps evidence, a ranking or an offer that a correction affects | Invariant for kept records |

A node that does none of these has no duty here. Local records are how a bound node meets a duty. They are no exemption. Sentences without a capitalized requirement word explain a duty and add none.

## The path from introduction to repeat use

### SD-01 / Publish by choice

An issuer MAY offer an existing API, a translator, a capability directory, a validator, or a settlement engine. It MUST identify the specific role, release, effect, permitted audience, applicable evidence and terms. A translator advertising compatibility on its own authority may advertise only its own service. Listing another party's endpoint cannot enroll, impersonate, obligate or claim endorsement from that party. Record delegation separately. Open and proprietary implementations have the same boundary duties.

### SD-02 / Discover compatible combinations

From a local need, search permitted local records and configured peers, registries or manifests under [WWAP-ROUTE](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-262). A match MUST satisfy every required predicate at once. Bind the actual service, any active adapter, evidence capability, terms, supported rail, separately authorized settlement owner and exposure. Separate factual examination, adjudication and execution. Never combine one offer's terms with another's proof or a different asset's precision. Before circulating a sensitive query establish permission for that disclosure. Return a scoped failure or uncertainty when compatibility cannot be established.

### SD-03 / Make entry and selection contestable

Filter hard requirements before ranking. Keep an inspectable alternative path for eligible unfamiliar providers, such as a scoped synthetic examination, a small funded tender or a customer-selected trial. A deployment MAY restrict that path to a private sandbox. Spending, disclosure and independent effects require their own mandates. Bound trial frequency, costs, audience and shared exposure across aliases. An unknown history MUST NOT be displayed as a failed history. Paid placement, sponsorship, affiliation, empirical performance and uncertainty MUST stay distinguishable through caching, forwarding and local re-ranking. Disclose selection criteria, exclusions and visibility limits to authorized reviewers. No entitlement to traffic follows from a listing, status or score.

### SD-04 / Pin the contract and recover at the original owner

Before commitment, the parties MUST agree on exact offers, terms, rights, outcome predicate, economic unit, maximum all-in exposure, evidence custody, correction route and fallback under [participant choice](../uncertainty/README.md). Identify the final owner for each effect. Recheck [Temporal Standing](../temporal-standing/README.md) at each consequential boundary, including queue admission and consumption. A route, a match, a favorable score or an assessment MUST NOT be treated as permission to execute, spend or disclose. A newly discovered alternative cannot replace an accepted obligation. On possible prior effect, reconcile the original operation across affected authorities. Preserve exposure through timeout, withdrawal, fork and owner change. Apply existing closure and atomic replacement rules before reassignment.

### SD-05 / Recognize contributors, including intermediaries

The utilization owner MUST record actual use under the preaccepted rule. Preserve separately the originator of the idea, the operator doing the work, the exact translator or verifier release actually used, and each settlement or distribution service. Link evidence of each contribution to the original unit, accepted grant and permitted attribution reference. Give authorized contributors a portable explanation of credited or excluded work and a correction path. Keep author credit for a withdrawn contribution where permitted. A beneficiary MUST NOT be inferred from a citation, dependency declaration, publisher name, discovery position or a successful downstream result alone.

Apply [existing utilization rules](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-170) and [FLW-025–028](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-450). A named contributor earns a share only for an eligible use, under agreed rights and funded terms. A participant MAY choose subscriptions, fiat, KNC, free use, a bounty or an agreed split. Deduplicate wrappers, aliases, retries and multiple paths to the same dependency. Conserve integer units per asset. Implementing or citing an open requirement MUST NOT create a compulsory royalty.

### SD-06 / Earn credibility from useful work

The relying observer MUST bind each finding to the subject, role, capability, release, domain, policy, cohort, evidence window and intended use. A finding kept for later reliance is an EigenVouch observation under [TRU-001](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-241) with the field groups of [Appendix N.1](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-547). Credibility is what an observer derives from those observations. It is no second score, ledger or propagation. Preserve favorable, adverse, unknown, censored and corrected observations with their coverage. A correctly reasoned refusal can be useful. A refusal for the wrong reason, blanket denial, absence of complaints or a self-issued success receipt cannot establish that finding. Check a preserving case as well. Require independent evidence of the claimed benefit under [CORE-103](../evidence-reliance/README.md). A program-funded or free service can demonstrate real quality. Eligibility, oversight and actual outcome remain separate.

### SD-07 / Use KNC to corroborate demand

Where an observer admits KNC evidence, it MUST be able to recognize qualified, independently funded, useful service after finality and maturity. Link the observed benefit to the eligible net fee for the same unit. Measure distinct effective funders and recurrence under a declared policy. Funders whose common control is known, or is not excluded as far as the observer's declared policy demands, MUST NOT be counted as independent of each other or of the provider. Records alone cannot exclude a hidden common control. A report about support MUST say so. Reserve history for the actual role. A million KNC in transit cannot be attributed to a two-KNC settlement fee. Wealth, staking, fee size, manufactured turnover and subsidized work MUST NOT establish an empirical result. Keep equivalent evidence from other rails available under the observer's declared policy. No currency or custody requirement follows.

Retain [EigenVouch admission and exposure limits](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-237), [source accounting](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-377) and [sale qualification](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-283a). Qualified support MUST NOT create money, a global score, consensus weight, automatic income, a public wallet graph, an input to monetary policy or a permission to write. It MUST NOT change the fixed Epoch-0 supply, rates or fees. The economic observatory stays read-only. Discovery MUST NOT add a tax or a mandatory fee to a transaction.

### SD-08 / Correct forward and allow exit

On a dispute, expiry, refund, reassignment or withdrawal, affected observers MUST recompute future use of the evidence. Preserve the prior basis and original liabilities under lawful retention. A refunded fee may remove funded support while independent evidence of useful work survives. A finding that the work never occurred removes both. A changed release or controller needs demonstrated continuity for any carryover. Support portable scoped records, challenge, local replay and a switch to another provider without transferring permissions. A correction to reputation alone MUST NOT seize collateral or extinguish an earned payable.

## Who each clause binds

The classes are those of the [uncertainty contract](../uncertainty/README.md). Whoever neither publishes, searches, credits nor pays under this proposal is bound by none of it.

| Clause | Class | Part with a different class |
| --- | --- | --- |
| CORE-104 | Invariant, for whoever publishes or uses an offer under this contract | Whether to publish, search or accept KNC at all: agreement |
| SD-01 | Invariant, for the issuer of an offer | Fields and signatures: profile |
| SD-02 | Invariant, for whoever reports a match | The required predicates and the sources: the local policy of the reader |
| SD-03 | Invariant: unknown never shows as failed, and paid placement stays visible | A path for newcomers, its budget and its bounds: agreement. No order of results is a rule |
| SD-04 | Invariant, before a commitment and for the owner of each effect | Terms, limits, custody of evidence and fallback: agreement |
| SD-05 | Invariant, for whoever records use or credits a contributor | Whether and how much a contributor earns: agreement |
| SD-06 | Invariant, for an observer that relies on a finding | Weights, thresholds and windows: the local policy of the observer |
| SD-07 | Profile, for an observer that admits KNC as evidence | No money, no global score, no permission and no fee follows from support: invariant |
| SD-08 | Invariant, for observers that hold the affected evidence | Retention within the law and the route of a challenge: agreement |

## An integrator's example

Tim Zlomke's Temporal Standing work and the [proposed WWAA–MCAI examination](https://github.com/worldwideagent/wwaa-spec/tree/36a109c4443510b8275c0baf1ed7506b93366453/docs/proposals/mcai-exchange) motivate this design. In a possible deployment a contracted examiner detects that the still-valid grant no longer covers a refund. A separate reader verifies the reason and the absence of postings through retry. The examiner can earn credit for a correct refusal. A translator can separately earn credit for faithfully preserving the evidence. The refund principal belongs to neither. A funded examination fee can count once after it becomes final. A later change to that fee does not rewrite the determination.

This is a hypothetical integration. The proposal grants no special standing and represents no affiliation, onboarding, commercial terms or joint result. A second implementation can supply the same capability using its own software and existing APIs.
