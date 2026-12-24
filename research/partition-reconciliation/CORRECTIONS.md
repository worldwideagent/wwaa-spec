# Corrections to the partition study

**23 December 2026 · Applies to the [study](WWAA-Reconciliation.md) and its [27-page PDF](WWAA-Reconciliation.pdf).** Both files keep their original bytes, so that existing references and digests stay valid. Where they differ from this page, this page and the current [proposal](PROPOSAL.md) apply.

## The study claims more than its programs show

| Row in the failure table | Read it as |
| --- | --- |
| Billion descendants | Exercised with 10,000 dependencies only. The barrier, bounded queues, resumable ranges and the larger scale are design. |
| Repeated reconnect, gap, duplicate | Exercised. The refusal of a missing source position had no test of its own. [One was added](challenges/test_ec_replay.py). |
| Cartel or inaccessible appeal | Two rows. Shared control of seats: exercised with a synthetic mapping. Cost and accessibility of an appeal: design, not exercised. |
| Foreign ruling rejected | Recognition and the missing debit were exercised apart. [A test now submits an unrecognized ruling to the book](model/test_reconcile.py), and nothing moves. |

## Wire examples

The schema accepted an `ObligationView` whose parts do not add up, and one with status `SETTLED` that still had open amounts. A schema of this kind cannot express either rule. The [schema](wire/records.schema.json) now says that it is structural and names the sums that a receiver checks. The [generator](wire/records.py) contains the check and both counterexamples. The six examples are unchanged.

## Proposed clauses

| Clause | Change | Reason |
| --- | --- | --- |
| All | [A class for each clause](PROPOSAL.md#proposed-normative-amendments) | Agreements of the parties and rules for an operator read like duties for every implementation. |
| REC-01 | A contiguous cursor is one example. A verified set of heads is another. | A receiver that keeps a graph of records has no cursor. |
| REC-02 | A view and its rendering or masking profile are bound when the decision used one | A receiver that decides on the signed records themselves has neither. |
| REC-03 | A withdrawal blocks new dependent actions. It does not withhold money that was already earned. Versions count as well as heads, and no deferred search is assumed. | The first wording also stopped the release of an amount that somebody had earned before the withdrawal. REC-04 keeps an earned obligation apart from permission to act again. |
| REC-05 | Graph, allocation rule, order and rounding are bound when an amount is divided | A payment to one beneficiary has none of them. The rule and its version count, not the program that computes it. |
| REC-06 | Limited to one order or to a recovery group named in the terms | No current record lets two unrelated owners see that they compensate the same loss. |
| REC-10 | A continuity witness is one possible procedure | A second condition could silence the only writer that the terms name, although its record is intact. |

## References and wording

- RGT-016 to RGT-018 are on folio 127 of v5.6.2. RGT-014, RGT-015 and RGT-019 are on folio 126.
- The reproduction table counts eleven tests in `model/`. There are sixteen now. Four came with the publication and one with these corrections.
- The questions for local-first implementers are addressed to everybody who works on such systems. The heading names a person. This does not mean that the person took part in the study or supports it.
- The rights line should read: © 2026 ryade76, publishing as The Higher Intelligence Agency, under CC BY 4.0.
