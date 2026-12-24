# What evidence shows, for each consequence

**23 December 2026 · Review material for the integration candidate.** This page supports [proposed CORE-102](../docs/proposals/temporal-standing/README.md). It adds no requirement. The findings behind it are in the [review](REVIEW-2026-12-23.md).

A hotel receiver found that a room was closed, booked it anyway and signed the booking. The signature was valid. A guest who only checks signatures would have accepted a booking that nobody was allowed to make. This page says what else to ask, and when the answer can be good enough.

## Five questions that one signature does not answer

| Question | Can be answered by | Not answered by |
| --- | --- | --- |
| Who said it? | Signature and a key confirmed in advance | A name inside the message |
| Was the effect allowed when it happened? | The owner of the last step checks standing and commits in one inseparable step. An observer sees the condition and the effect in order | An earlier approval, or a signature on the result |
| Did it happen? | The owner's own record, and somebody who sees the effect without that owner | A confirmation from a queue, an HTTP status or silence |
| Was it the right one? | Comparison with the bound owner, unit, amount and terms | A count, or "done" |
| Is this enough to rely on? | The parties decide before they start, for each consequence | The protocol or the executing party alone |

## When WWAA can establish a correct consequence

An authorized consequence can be shown to have happened correctly, and only within its scope, when all of the following hold.

1. **It was bound beforehand.** The parties fixed who may cause what, to which unit, up to which amount, under which conditions and from which sources these are read (TS-01).
2. **One owner controls the last step.** That owner checks the conditions and commits the effect so that nothing can come between the two. Every other way to the same effect passes through that owner or is excluded (TS-03, TS-06, CLS-008).
3. **Somebody else can see the result.** This can be the party that relies on it, a second owner whose own record has to match, or an observer whom the relying party chose (TS-07, TS-08).
4. **That observer sees the condition as well as the effect, and in which order.** Otherwise only the effect is shown, and not that it was allowed.
5. **At least one of those who would have to lie together does not.** If the owner and every observer work together, no signature reveals it.

None of this needs trust in everybody. It names the few on whom the result depends and divides the trust among them. It needs no general disclosure either. An observer can answer one fixed question and keep the rest private ([RV-02 and RV-03](../docs/proposals/uncertainty/REVIEW.md)). And it needs no central authority, because the parties of each agreement choose their own owners, observers and reviewers (UNC-01).

If only the first two conditions hold, the correct statement is: this owner says so, and here is who that is. For a cheap room that is often enough. The parties may agree on it.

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

## Should this hold for the whole protocol?

Yes, as one shared duty, and without a new requirement for each area. TS-07 and TS-08 already apply to every implementation that signs a result or claims conformance. Most areas below have rules of their own that say the same for their subject. What differs is what counts as the effect and who can see it. A profile for an area should therefore name five things: the effect, the owner of the last step, the conditions and their source, who can see the result without that owner, and what stays reserved while it is unclear.

### The areas

The last owner is the last one that can still prevent the effect. Somebody who only reports it is not meant. Page numbers are folios of the [v5.6.2 master](../docs/v5.6.2/wwaa-master-specification-v5.6.2.md). "Profile" means that TS-07 and TS-08 apply with evidence that the area defines.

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
| Human Continuity Endowment | Money for care is reserved and paid. Trustees, the care service, the payer, each for its part | Custody, quality of care, final payment | Purpose of the funds, delivered unit, one payout under its original number | HCE-001 to HCE-024, CARE-001 onward | Profile / profile |
| Commons accounting | Restricted value moves. The owner of the instrument, then the reserve | Real backing, liquidity, older claims | All assets and claims at one time, separate reserves, exact division rule | 153–155, LIQ-003, LIQ-004, LIQ-010, LIQ-011 | Profile / profile |

The [assurance matrix](assurance.csv) gives for each area the claim, what is observed, what is concluded, what is accepted on trust, the exposure that remains and the strongest evidence so far.

## Seven joined scenarios that run

[test_scenarios.py](test_scenarios.py) plays each scenario across several profiles and checks the books after every step. In A and B the expected result follows from the order of the events. The recovery at the end of B also uses the rows that were checked before. C to G check selected observations against modelled inputs. [scenario_controls.py](scenario_controls.py) takes one rule away at a time, and each scenario then has to fail.

| Scenario | Histories | SDK code that runs | Modelled | What holds |
| --- | --- | --- | --- | --- |
| A. A source is withdrawn while a royalty is being cleared | All 5,040 orders of seven events | Source inbox, state journal, claims and clearing | The delay and the queued reply | No use after the withdrawal. The earlier use is paid once |
| B. The authority for a booking changes during execution | All 5,040 orders of seven events | Broker, three owner journals, standing and effect checks | Business rows, lease and network | No room after the closure. A charge in flight keeps its amount bound. One replacement at most |
| C. An authentic receipt is wrong | One history with a real and a false payment behind equal receipts | Broker, owner journals | Bank evidence and the panel | The deposit stays held. A signature or a vote does not release it |
| D. Reviewers depend on each other | Shared operator, model or pipeline, with and without reserves, and seven votes from one laboratory | None | Panel rules | Votes with one origin or missing evidence stay INCONCLUSIVE |
| E. Two communities are separated for a long time | One history with separation, contest and return | Two state journals and their projections | The reconciliation model and the common right | Each side keeps its history. A restored writer stays fenced. The right is spent once |
| F. A provider disappears during a dispute | One history with a stale and a current export | Broker, ledger receipts, export and handover | Contract, reviewer rights and lease | The amount stays held, the private note stays private. The first client is refused, and the successor closes under a modelled lease |
| G. Payment for care is contested | One history with a claim, an appeal and an urgent service | Holds and the state journal | Care agreement and loss limits | The delivered service and its amount stay on record. Urgent help has its own fund |

All owners run in one process on one machine. The scenarios show that these rules fit together in the cases tried. They are no evidence about a deployment, and Scenario B needs the SDK's opt-in checks for standing and effects.

## Correct parts with a wrong result

We looked for two parts that each keep all rules while their joined result breaks one. We found none. In each case below, the step that joins them already breaks a rule. That is what [CORE-101](../docs/v5.6.2/wwaa-master-specification-v5.6.2.md#page-37a) demands.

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
