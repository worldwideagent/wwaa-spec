# EC-01 and EC-04 offline reproductions

From the package root with Python 3.10+ and its standard library, run

```sh
python -B -m unittest discover -s challenges -p test_ec_replay.py -v
python -B challenges/ec_replay.py
```

The 12 tests include an exact data comparison with [results.json](results.json).
[fixtures.json](fixtures.json) contains synthetic inputs. Only temporary SQLite
files are written. No live data, network, production authority or funds are used.

## EC-01 · Which claim did the witness confirm?

[Original question](https://github.com/worldwideagent/wwaa-spec/blob/c0a36a2627bf177e6e61332f23f67219e38b214c/challenges/01-corrections.md)

One source exports four events. A second database receives the supersession
edge first, then r2, w1 and r1. It receives r1 twice and is closed and reopened.
The Friday view returns `GAP` until every required position is present.
The tests also permute all 24 delivery orders, duplicating every event.

| Source cut | Monday's employer according to the evidence then recorded | Confirmation |
| --- | --- | --- |
| Tuesday, position 2 | Acme, r1 from Alice | w1 targets r1 |
| Friday, position 4 | Beta, r2 from the editor | None on r2 |
| Friday, position 5 | Beta, r2 from the editor | New w2 targets r2 |

The query reconstructs the **source** view. It cannot prove what the replica or
any individual knew on Tuesday. Record time, observation time and effective
date differ. IDs are local to one trusted source and one object. A supersession
edge selects a replacement for this historical view. Multiple remaining heads
require review. A correction can link to a prior note with its original target
and source. Reusing a witness, approval, license or payment requires separate
evidence for the new scope. A conflicting ID or position aborts the example.
A production adapter must also quarantine and retain permitted competing evidence.

## EC-04 · Which terms govern the quote?

[Original question](https://github.com/worldwideagent/wwaa-spec/blob/c0a36a2627bf177e6e61332f23f67219e38b214c/challenges/04-license-change.md)

At 11:59 UTC the editor retrieves R. At noon G2 replaces the catalog offer.
At 12:01 the editor requests quotation. Every case uses an independent copy
of G1 with a distinct digest. The checker validates source, work, revision,
recipient, purpose, permission, time, credit duty and the supplied status
snapshot. It treats the grant interval and allowed freshness as half-open.

| G1 terms | Retrieval | Quote | Earned in synthetic USD cents |
| --- | --- | --- | ---: |
| Both uses until 13:00 | Allow | Allow with credit | 10 |
| Retrieval only | Allow | Deny action | 3 |
| Both uses until noon | Allow | Deny window | 3 |

The fixture simulates successful performance of every allowed use exactly
once. A denied or indeterminate attempt never executes. A publisher can replay
the two usage records, supplied status and accepted policy to recompute fees
without prompts. Actual use, independent metering, funding, signatures,
acceptance and timely status delivery remain assumptions. An entitlement
calculation cannot certify payment or rule out omitted events. For a real
dispute, retain separately authorized execution receipts and owner decisions.

### Optional ODRL mapping

Use the [W3C ODRL Information Model](https://www.w3.org/TR/odrl-model/)
and [vocabulary](https://www.w3.org/TR/odrl-vocab/) to express the G2 offer
and the G1 agreement separately. Map the immutable work revision to the
permission target, issuer and holder to assigner and assignee, action and
purpose to agreed profile terms, and the effective interval to dateTime
constraints. Specify attribution and compensation duties per use. Bind the
agreement UID to its exact bytes in a separate acceptance record with
authenticated parties, acceptance time, version and status history. Each use
references its grant, editorial record and original operation. Keep fulfillment,
revocation and financial receipts independently addressable. This fixture uses
a small JSON policy evaluator. It does not implement general ODRL semantics.
