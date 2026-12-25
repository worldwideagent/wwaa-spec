# First examination of CORE-104

**24 December 2026 · Two programs, one examiner, one computer · Synthetic records and public test keys**

**Result.** Two programs that share no code agree on all 926 cases, in every direction of signing and reading, and on 60,000 generated inputs. Recommendation: [ready with documented limitations](CORE-104-MERGE-READINESS.md), as a proposal and experimental code. No second operator took part, and nothing is qualified for production.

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

## The reports

| Question | Report |
| --- | --- |
| Does the architecture hold together? Which duty is enforced where? | [Architecture review](CORE-104-ARCHITECTURE-REVIEW.md) with the traceability matrix |
| What happens when several parts meet, fail or disagree? | [Composition matrix](CORE-104-COMPOSITION-MATRIX.md) |
| What would a real participant in nine areas still have to do? | [Vertical readiness](CORE-104-VERTICAL-READINESS.md) |
| Can useful work earn recognition without buying it? | [Economic review](CORE-104-ECONOMIC-REVIEW.md) |
| Can an outsider integrate? | [Developer experience](CORE-104-DEVELOPER-EXPERIENCE.md) |
| Can an outsider implement the text alone? | [Independent Go implementation](CORE-104-INDEPENDENT-GO-IMPLEMENTATION.md) |
| Where did the text leave room? | [Register of ambiguities](SPECIFICATION-AMBIGUITY-REGISTER.md) |
| Where did two programs differ? | [Discrepancies](CROSS-IMPLEMENTATION-DISCREPANCIES.md) |
| How far is each capability qualified? | [Qualification matrix](../../QUALIFICATION-MATRIX.md) |
| What remains for two operators and Temporal Standing? | [Temporal Standing delta](TEMPORAL-STANDING-DELTA.md) |
| What did strangers find in the end? | [Final review](FINAL-REVIEW.md) |
| Can this be merged? | [Merge readiness](CORE-104-MERGE-READINESS.md) |

## The data

| File | Content |
| --- | --- |
| [CROSS-IMPLEMENTATION-RESULTS.json](CROSS-IMPLEMENTATION-RESULTS.json) | Every case, direction and answer of the final examination |
| [core-104-conformance-results.json](core-104-conformance-results.json) | All commands of this review with commits, environments and results, and what was not run |
| [differential.json](differential.json) | Generated inputs without expected answers: the first run with its differences, and the final ones |
| [first-examination/](first-examination/README.md) | The first results, before any correction |
| [declarations/](declarations/go.json) | Independence of the Go program in its [first](declarations/go.json) and its [present](declarations/go-corrected.json) version, and of the [Python program](declarations/python.json) |
| [developer-experience/](developer-experience/first-run.json) | The commands of the outside developer |
| [economics/](economics/README.md) | The programs of the economic review |

The rules of an examination are in [CORE-105](../../../../docs/proposals/independent-implementation/README.md), the way to repeat it in the [suite](../../README.md). There is no separate conformance document, so that one rule has one place.
