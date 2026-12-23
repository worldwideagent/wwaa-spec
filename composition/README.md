# Composition checks for the WWAA v5.6.2 review

Start with the [review of the whole candidate](REVIEW-2026-12-23.md) and the [joint integration audit](INTEGRATION.md), the [participant choice and uncertainty proposal](../docs/proposals/uncertainty/README.md) and [per-interaction decisions](UNCERTAINTY.md). The [historical reply draft](PUBLIC-DRAFT.md) is preserved for context.

The [CORE-103 conformance method](../docs/proposals/evidence-reliance/CONFORMANCE.md) adds two controlled experiments to the fast check. Inspect the [paired cases](../docs/proposals/evidence-reliance/pairs.psv) and their [models](test_pairs.py) before selecting an adapter or making a deployment claim. The [final answer](ANSWER.md) says what two strangers can and cannot do with this today.

For [proposed CORE-102](../docs/proposals/temporal-standing/README.md), the fast check exercises [portable histories](../docs/proposals/temporal-standing/CONFORMANCE.md). The [separate receiver check](STANDING.md) uses the SDK as one implementation.

The [integrated master](../docs/v5.6.2/README.md) carries forward the composition
proposals from the v5.6.1 review. These tools trace the v5.6 baseline and check
selected combinations against those proposals. The [economic examples](../docs/v5.6.2/README.md#reproduce-the-economic-examples)
run separately. Printing an observation gives no authority to move funds.

Start with [the proposed universal requirement CORE-101](../docs/v5.6.2/wwaa-master-specification-v5.6.2.md#page-37a),
[baseline](BASELINE.md), [findings](FINDINGS.md), [clause index](REQUIREMENTS.md), [coverage](REPORT.md), [capability limits](CAPABILITIES.md)
and [reproduction](CHECKS.md). No public deployment or bundle has been certified.
The release command intentionally rejects a protocol-wide claim.

See [the current local checks](CANDIDATE.md) for the tested revisions and
limits. Earlier observations remain tied to their original commits.

## Which checks to run

Run `python3 -B composition/check.py peer --poc "$POC"` to test the
[receiver's admission rules](RECEIVERS.md) with the pinned protocol service
and its Docker test image. The separate job in the [workflow template](../ci/composition.yml) has no public SDK checkout.

Run `python3 -B composition/check.py observer --sdk "$SDK"` to check the
[offline liquidity reader and worker recovery](economic_checks.py). The
liquidity inventory tracks 25 proposals separately from the v5.6 index.

The [20 additional interactions](LOCAL.md) have [finite prefix and recovery checks](BOUNDARIES.md).
Thirteen include additional executable product cases. Seven still lack an adapter.
Read [the register](REPORT.md) for the scope of each result. Use
`python -B composition/check.py verify20 --sdk "$SDK" --poc "$POC"` on the two
pinned checkouts. A model pass counts only toward the specification review.

## How to read the register

The reviewed inputs are [interactions.psv](interactions.psv), the numbered
[manuscript index](inventory.json) and [test results](evidence.json).
The [compiled register](register.json) gives scope, decision, invariant,
adverse example, recovery, code and trace links for each combination.
A local pass applies only to the specified fixture and file revisions.
A test listed for a partial adapter is adjacent evidence. An empty product
test list means the fixture remains a requirement on future implementations.
A bundle label is an earliest review context, never a requirement to enable
that combination. Actual enabled profiles determine applicability.

[Dependency edges](graph.json) connect writers to readers and competing writers
of each scoped resource. For example a revision can invalidate a grant, which
can stop compute or delivery. A receipt feeds review, which can retain liability
and require more evidence. The absence of a graph edge does not prove independent
operation. Bidirectional impact includes recovery and compensation, including
removed edges. No process imports this register to authorize work.

[Seven multi-party fixtures](journeys.json) specify initial values and an
ordered sequence of expected changes. Empty changes require no effect at
that prefix. They describe a contract, not an observed deployed journey.
[Bounded results](model-results.json) have their own assumptions.
See [SDK product paths](PRODUCTS.md) for executable checks and explicit gaps.

## Required review

Reviewers must reconcile implementation manifests, discovery surfaces and
indirect calls against [candidate paths](candidate.json), [baseline](baseline.json)
and [changes](changed.json). A consumed guarantee must last through the final
effect and every alias. Ask what stays payable, private, disputed or executable
if a dependency disappears. Include outstanding operations under earlier terms.
An omitted or unsupported path cannot be inferred safe from a related one.
Record any new path or justified exclusion, add a prefix oracle and review
both ends of the edge. Keep automation disabled where an effect can still race.

The public scanner reads the tracked Python syntax tree and indexes selected
build, schema, migration, test and frontend inputs. Function names and call
categories are leads. They cannot determine real capability grants, dynamic
routing, SQL semantics, message reachability, external terms, storage topology,
live configuration or the contents of a private service. A changed file anywhere
in the candidate trees requires renewed review. The private operator maintains
a separate record and cannot inherit the public result.
