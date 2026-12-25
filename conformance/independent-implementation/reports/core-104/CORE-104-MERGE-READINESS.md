# Merge readiness of CORE-104 and CORE-105

**State of 24 December 2026 · Merged into `main` as a proposal and as experimental code · Nothing here is released or activated**

## Recommendation

**READY WITH DOCUMENTED LIMITATIONS**, for a merge as proposed and experimental text and code. No finding of severity P0 or P1 is open. An earlier edition of this report said the same while the size limit of a record was still open. Two more readers found that, and it is corrected ([V-01](FINAL-REVIEW.md)).

| Question | Answer |
| --- | --- |
| Can the proposal and the SDK be merged as experimental? | Yes. The findings that changed a result are corrected, and each has a case that fails when it comes back |
| Is interoperability of the profile qualified? | For two programs of separate source, seven capabilities of `WWAP-SERVICE/0.1` and synthetic records: level L3. Nothing else is |
| Is it qualified between independent operators? | **No.** No examination with a second operator took place |
| Is anything qualified for production? | **No** |

A merge does not activate anything. The profile stays a proposal, KNC gets no new rule, and no deployment changes.

## What was examined

| Item | Version |
| --- | --- |
| Text at the start | [`wwaa-spec` 8ca5682](https://github.com/worldwideagent/wwaa-spec/tree/8ca5682532209a8e01df421c9897cc2ad97d373a), branch `review/core-104-service-discovery` |
| SDK at the start | [`wwaa` bf867c8](https://github.com/worldwideagent/wwaa/tree/bf867c81294f541ebd15d1507a0dda5fe8ea7c7c), branch `review/core-104-service-discovery` |
| Main branches brought in by merge | `wwaa-spec` `703755c`, `wwaa` `4536b6e`. They contain CORE-101 to CORE-103 |
| Result | `wwaa-spec` [`a1d8f8e`](https://github.com/worldwideagent/wwaa-spec/tree/a1d8f8e36e1c87e0cfcaa1a8a62dcd5f4fbcb3b7) and `wwaa` [`66ce7d6`](https://github.com/worldwideagent/wwaa/tree/66ce7d6b3b2667365584c875c47296d1d3df1057), both merged into `main` on 24 December 2026 as proposal and experimental code. The numbers below come from a run after the merge, with three corrections ([`4c53680`](https://github.com/worldwideagent/wwaa/tree/4c53680da198605ed551058a50bc0040b1f25da3)) and corrected links in the text |
| OpenStay | `wwaa-poc` `63d24e6`. Not changed by this work |

The review branches of the start stay as they are. The history of both integration branches contains them.

## What changed

| Area | Change |
| --- | --- |
| CORE-105 | New proposal: what a claim of independent implementation has to show, six levels, and rules for a result that others can repeat or contest |
| Profile of CORE-104 | One rule for every place where a reader was seen to guess: numbers, text, endpoints, limits, classes of refusal, arrival of records, incomplete answers, the reference of evidence, the counting of evidence |
| Suite | [926 cases](../../README.md) with the sentence of the text behind each one, a runner for any number of programs, generated inputs, schemas, a matrix that refuses a level without evidence |
| Python SDK | Follows the exact text. Adds completeness, hard filters, several signatures, the expired state, kits that read the records of their area |
| Go program | A new implementation from the text alone, frozen before the first comparison, corrected in separate commits |
| Reading copy | [Markdown](../../../../docs/proposals/service-discovery/WWAA-CORE-104-review.md) and [PDF](../../../../docs/proposals/service-discovery/WWAA-CORE-104-review.pdf), the edition 5.6.3 with CORE-104 and CORE-105, marked as a review copy |

## Findings

| Source | P0 | P1 | P2 | P3 | Open |
| --- | --- | --- | --- | --- | --- |
| [Differences between the programs](CROSS-IMPLEMENTATION-DISCREPANCIES.md) | 0 | 12 | 31 | 15 | none |
| [Architecture](CORE-104-ARCHITECTURE-REVIEW.md) | 0 | 5 | 1 | 1 | A-06, P2: a signed form for the checkpoint of a retired key |
| [Economics](CORE-104-ECONOMIC-REVIEW.md) | 0 | 5 | 1 | 0 | none |
| [Final review](FINAL-REVIEW.md) | 0 | 36 | 32 | 11 | R-09, P2: the suite does not examine names of sources, age and truncation. V-17, P2: three points that need a decision and not a correction. X-10, P2: an issuer cannot come back after a stolen key or a lost sequence. X-11 to X-13 were found after the merge and are corrected |
| [Developer experience](CORE-104-DEVELOPER-EXPERIENCE.md) | 0 | 0 | 6 | 5 | DX-001 and DX-002, P2: a check of a folder cannot read terms or compare an offer with a program. The output says so |

Some findings describe the same fault from two sides.

## Results

Corrections came after both parts had entered main: a signing key that is accepted later (AMB-054, `XD-057`), a reading that is interrupted, and the form of a public key (`XD-058`). The numbers below belong to the state with them.

| Examination | Result |
| --- | --- |
| Python SDK, all tests | 747 passed, none failed, none skipped, with the test of a real signer in its own process, at commit `763f9ca`. At `4c53680`, with the corrections after the merge, 685 passed and none failed. The other 70 need the post-quantum library or another package and have not run at that commit yet |
| Go program | `go vet`, `go test` and `go test -race` without a finding |
| Both programs, all four directions | 926 cases give 2558 right answers, none wrong, none unsupported, none open. Handovers of state between the programs: 1074 of 1074 right. Every case with an answer is handed over, also those with changed keys |
| Generated inputs | 60,000 in 12 runs with new seeds, no difference. The first run had 86 in 1,500 |
| Specification | `composition/check.py fast` and the checks of the edition 5.6.3 pass. The release check refuses, as it has to: there is no production evidence |
| Composition | 15 composed situations pass. The checks of CORE-101 to CORE-103 pass with the new SDK |
| Economics | 18 controlled cases as expected. Three of them stay open on purpose: an undeclared relation, a gross amount entered as a fee, and a change of control behind an unchanged name |
| Native libraries | Automerge 3.6.0 and x402 2.35.0 with synthetic data |
| OpenStay | 2901 passed, 1 failed. The failure existed before this work |

The [complete list](core-104-conformance-results.json) has every command, commit, environment and count, and what was not run.

### Failures and their kind

| Kind | What |
| --- | --- |
| Existed before this work | One test of OpenStay, `LEDGER-0`, waits a fixed time for a queue and fails on a loaded computer. It passes 100 of 100 times with a wait of 5 seconds. This work does not touch it |
| New | None |
| Limit of the environment | The network was closed. No hosted origin, no payment provider and no registry was contacted |
| Not supported | The Go program has no generator, no transport and no store for an application. It covers this profile only |
| Not qualified | Everything below L3 in the [matrix](../../QUALIFICATION-MATRIX.md) |

## Summary by area

| Area | Text | Python | Go | Compared | Separate operators | Level | Missing |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Records, numbers, signatures | complete for 0.1 | yes | yes | all four directions | no | L3 | Other authentication profiles, key distribution |
| Holding, conflicts, withdrawal, restart | complete for 0.1 | yes | yes | all four directions, state handed over | no | L3 | Checkpoint of retired keys |
| Search and joining rails | complete for 0.1 | yes | yes | all four directions | no | L3 | A hosted origin of another party |
| Counting of evidence | complete for 0.1 | yes | yes | same rows in both programs | no | L3 | Real observations, proof of separate funders |
| The nine comparisons | complete for 0.1 | yes | yes | same facts in both programs | no | L3 | Reported values only |
| Quote, reservation, payment, refund | other contracts | selected local paths | no | no | no | L0 to L2 | One settlement engine of another party |
| Temporal Standing at a receiver | CORE-102 | synthetic receivers | no | no | no | L2 | The two-operator experiment |
| Composition of several duties | CORE-101 | 28 selected interactions | no | no | no | L1 or L2 | Second implementation and operator |
| Evidence and reliance, uncertainty | CORE-103, UNC | synthetic cases | no | no | no | L2 | A real reviewer |
| Nine areas of use | adapters only | kit, comparison, two native libraries | comparison only | comparison only | no | L2 | A participant in each area |
| The other 40 chapters | specified | selected parts of 19 | no | no | no | L1 or L2 | See the matrix |

All nine areas (standing, memory, discovery, interoperability, payment, commerce, science, enterprise, economics) stay at **L2**. Their comparison is L3, their use is not.

## Eight questions

**1. Could somebody build a compatible service from the public text alone?** For this profile: yes, and it was done. The first Go program read every signed record and found the same candidates in all 104 searches that both programs supported. It needed 39 guesses. They are answered in the text now. Missing: a person outside this project who repeats it, and the same for any other part of the specification.

**2. Could a developer use the SDK without giving up code, customers or data?** Yes for discovery and local evidence. Two outside coding agents connected a small synthetic application, whose code, database and last word stayed where they were. No clause demands a transfer, an exclusive deal or a registration. An offer is public by nature, and a query tells its receiver what somebody looks for. Missing: a human developer from another organization, and a production system.

**3. Could an independent program take part completely?** In part. Discovery, compatible conditions and evidence of useful work: shown. Negotiating a quote, earning attribution and being paid: not shown by a second program. The profile has no message for a quote on purpose. Missing: an agreed quote or booking contract implemented twice, and one settlement engine of another party.

**4. Could a better service replace an affiliated one?** Yes by rule. No clause gives an issuer a privileged place, and a name proves nothing. In practice a ranking that puts known providers first keeps newcomers out: in the simulation a better newcomer got no trial at all without a reserved share of trials. The text asks for an inspectable path for unfamiliar providers (SD-03) and leaves its size to each reader. Missing: field data on real selection.

**5. Could somebody add a new area without changing the core?** Yes for description, search and evidence. An area is a capability name, a terms document and an examination. All nine areas work that way. An area with a new kind of irreversible effect needs its own profile and its own examination. Missing: a tenth area made by somebody else.

**6. Would it survive the end of WWAA?** For the examined profile: yes in design. There is no central registry, no key and no service of WWAA in the path. The text, two programs and the suite are public, and each works offline. Missing: a mirror of the publications under another owner, and the checkpoint that a successor needs when old keys are gone. Open obligations and settlements depend on their own contracts, which this examination did not test after such an end.

**7. Could programs cooperate when their owners disagree?** Yes where they agree on the record and differ on the judgment. Two observers may rank and trust in different ways, and conflicting statements stay visible instead of being merged. They cannot act together without an agreed profile, and a partition ends in a hold, not in a common decision. Missing: a run between operators with conflicting policies.

**8. Is it clear what is guaranteed, what has to be shown and what cannot be known?** For CORE-104 and CORE-105: yes. Each clause names whom it binds, each report has a section on its limits, and a level needs evidence. It is less clear in older chapters, where only the matrix marks the difference. What records can never show: hidden common control, an effect outside every observed path, and who really holds a key.

## Before a stronger claim

| Gate | State |
| --- | --- |
| Two operators with separate administration, keys, records and business state (L4) | Not started. [Plan](TEMPORAL-STANDING-DELTA.md). The check of the matrix refuses L4 and L5 until the first evidence brings a format for it |
| A participant in one area who runs its own adapter | None asked |
| A signed form for the checkpoint of retired keys (A-06) | Open, P2 |
| A way back for an issuer after a stolen key or a lost sequence (X-10) | Open, P2 |
| One sequence for an offer and a `WWAP-ROUTE` advertisement of the same capability (profile, section 1) | Text only. Neither program reads a route |
| Withdrawals are kept without an end (profile, section 5) | Open. The space for them has no limit in the text, and a full reader refuses new keys and says so |
| Comparison of the reference of evidence between programs | Published vectors only. The interface has no operation for it |
| Release checks of the edition: evidence of production interactions | Fail on purpose until such evidence exists |
| Who may correct the text or promote a feature (CORE-105, open points) | Not settled. The people who run this project have to decide it |
| What a directory leaves out, and a first chance for a newcomer (profile, section 5) | Open. The profile has no rule for either |
| A power cut while the Go command saves | Not tested |
| Rules without a case ([open points](../../OPEN-POINTS.md)) | Listed one by one |
| Independence after corrections that somebody guided (CORE-105, open points) | Not settled. Only the first Go version shows what the text alone gives |
| A second reader of the last corrections who has not seen the first comparison | Done with outside coding agents, see the [final review](FINAL-REVIEW.md). A person from another organization has not read it |

## For the maintainers

- This work does not touch `docs/v5.6.3`. Its `reconciliation.csv` does not have these rows yet:

```csv
wwaa-spec,integration/core-104-independent-conformance,8ca5682532209a8e01df421c9897cc2ad97d373a,703755c2ab14f1f88b860fb66d530f550f443388,4,"CORE-104 corrected, CORE-105, examination suite and reports",wwaa integration/core-104-independent-conformance,none,replaces review/core-104-service-discovery,entered main as a proposal
wwaa,integration/core-104-independent-conformance,bf867c81294f541ebd15d1507a0dda5fe8ea7c7c,4536b6e55bbb68708eede58f4a6040ca6dfe6c9e,6,Service SDK for the corrected CORE-104 and an independent Go implementation,none,none,replaces review/core-104-service-discovery,entered main as experimental code
```

- The workflow [independent-implementation.yml](../../../../ci/independent-implementation.yml) is a template, like the others in `ci/`. It names the SDK revision of this result.
- The SDK was merged first, then the specification, since the specification links to a commit of the SDK. A later change that names a new SDK commit needs the same order.

## Next steps, in this order

1. Ask one organization outside this project to run its own program against the suite, starting from the text.
2. Run the two-operator experiment of Temporal Standing with synthetic data.
3. Choose one quote and settlement contract and implement it twice.
4. Specify the checkpoint for retired keys together with a second implementer.
