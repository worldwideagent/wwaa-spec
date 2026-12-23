# Who can attest that a queued action happened?

**CORE-102 follow-up · 23 December 2026 · Review evidence**
[Proposed TS-06 through TS-08](../docs/proposals/temporal-standing/README.md) · [17 cases](../docs/proposals/temporal-standing/CONFORMANCE.md#downstream-and-queue-cases) · [Two-operator exercise](downstream/EXCHANGE.md)

Tim Zlomke's follow-up asked us to test the final receiver, the work a queue can cause and the possibility that an application callback produces a misleading success. The [first review](STANDING.md) covered one local owner and an undrained queue. In this experiment a worker actually sends the instruction. A second implementation decides whether to allocate inventory. We can kill it on either side of commit and observe the stored result independently of its HTTP response.

**The strongest counterexample came from a valid signature.** With the room already closed, a deliberately faulty receiver recorded DEFEATED, ignored that decision, allocated the room and signed an authentic inventory receipt. The SDK verified its origin and binding. A separate read of business rows against the controlled availability history detected the unauthorized allocation. TS-Q12 passes only when the observer detects this failure. The experiment provides no evidence that a production receiver behaved this way.

## What existing systems establish

| Source | Finding and consequence for WWAP |
| --- | --- |
| [RFC 9110 §15.3.3](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.3.3) and [RabbitMQ confirmations](https://www.rabbitmq.com/docs/confirms) | HTTP acceptance, broker custody and consumer acknowledgement cover different events. Identify exactly which one a receipt certifies. |
| [AWS transactional outbox](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html) and [Google Pub/Sub delivery semantics](https://docs.cloud.google.com/pubsub/docs/exactly-once-delivery) | A durable handoff resolves a local write problem. Delivery attempts and acknowledgement failures still need explicit recovery. Keep durable progress at the consumer and retain the original operation. |
| [Burrows, The Chubby lock service, OSDI 2006 §2.4](https://www.usenix.org/legacy/event/osdi06/tech/full_papers/burrows/burrows_html/) | A lock holder can send a request that arrives after authority has changed. The recipient needs an enforceable test at use. A coordinator that only stops future sends cannot retract an escaped copy. |
| [Lee et al., Implementing Linearizability at Large Scale and Low Latency, SOSP 2015](https://www.web.stanford.edu/~ouster/cgi-bin/papers/rifl.pdf) | Keeping a completion record with the mutation lets retries find the original result. Our receiver stores one inventory effect and its result together. We do not test migration or garbage collection of completion records. |
| [SQLite atomic commit](https://www.sqlite.org/atomiccommit.html) and [authorizer API](https://www.sqlite.org/c3ref/set_authorizer.html) | Local transactions can couple business state to the result. SQL authorization constrains statement preparation. It cannot assess business truth or isolate arbitrary callback code. |

These sources inform the design. None requires WWAA's three standing outcomes, determines the parties' contract or certifies this implementation.

## Evidence by consequence

| Decision point | What this experiment can establish | What remains open |
| --- | --- | --- |
| SDK broker | A signed command exists and eight of ten test units are encumbered. | The inventory owner may never see the request. |
| Executable queue | At most one active job for the bound action in this queue. The worker checks permission and the test writer epoch when it takes the instruction. | After that transfer of control, the queue cannot recall the copy. No real lease service was tested. |
| Delivery | A real worker process exchanges the signed instruction with a Node.js process over loopback HTTP. | A timeout or local queue deletion leaves prior use unresolved. |
| Inventory owner | A separate key and database bind the SDK action digest to one slot. EXECUTE and CLOSE serialize. A status lookup returns the stored outcome. | A genuine inventory receipt cannot settle the order and payment slots by itself. |
| Observer | A separate read-only connection counts actual allocations, decisions and result rows. The test operator controls the availability revisions. | A common host and operator can affect both the receiver and observer. A second administrative domain still needs its own trial. |

The queue's handoff permission covers surrender of an already scoped instruction to the worker. The test assumes the supplied writer epoch is valid through that handoff. The instruction remains subject to the inventory owner's independent condition. A later egress that requires new disclosure authority would need a further check. The fixture contains no private guest data or real purchase.

## Results that distinguish the failure modes

| Intervention | Observed result |
| --- | --- |
| Room closes after handoff | DEFEATED, zero allocations. The commerce slot remains PENDING. |
| Authoritative fact is missing | UNRESOLVED, zero allocations and PENDING. Restoring the fact and reauthorizing the original command permits a single allocation. |
| Fence wins against a leased copy | Two other owners closing leaves two units available. The inventory fence completes closure and restores ten. The escaped copy subsequently cannot allocate. |
| Execution wins against a close | One allocation. The old result survives. No automatic reversal occurs. |
| Receiver process dies before commit | After restart, no effect or terminal result. Defeated standing prevents a new effect. |
| Receiver process dies after commit, before response | After restart, one allocation and one terminal result. A status query and replay recover the original signed result. |
| Four concurrent posts including signed aliases, then a queued delivery | All five presentations map to one inventory slot and one allocation. The Node owner serializes requests. This does not exercise multiple concurrent database writers at that owner. |
| Delivery reply lost before broker reconciliation | Work remains in flight. Reading the original authoritative result ends the uncertainty at this owner. |
| Restored queue | TS-Q16 deliberately lets a stale sender transmit after closure. The receiver excludes it. TS-Q17 separately withholds sender handoff when the writer epoch is missing or superseded. |
| Callback makes no change or an allocation lacks a journal result | The receiver refuses to sign success or an unused fence for the orphaned allocation. The discrepancy requires reconciliation. |

These are controlled histories, not reliability percentages. Test names and the expected observations are in the [case catalogue](../docs/proposals/temporal-standing/CONFORMANCE.md#downstream-and-queue-cases). The [Python driver](test_downstream.py), [worker](downstream/worker.py) and [Node receiver](downstream/receiver.mjs) are disposable fixtures. They use one pre-enrolled synthetic plan, a fixed in-window clock, a bounded ASCII encoding, test keys, separate SQLite files and native commerce receipts. They implement only the cases shown. Do not deploy this listener as a service.

## Callback findings and implementation scope

The first review's historical negative control expected a faulty callback returning False to produce a receipt. Against [SDK PR 3](https://github.com/worldwideagent/wwaa/pull/3) that test itself failed because the proposed fix correctly refused. The revised harness selects the expected behavior in advance and exercises both execution and reversal. Running the wrong expectation must fail. Never count a reproduced erroneous success as implementation conformance.

| Evidence source | What was checked |
| --- | --- |
| [SDK evidence pin](https://github.com/worldwideagent/wwaa/tree/21efdfcf00b59dc00aa3a50173e64051cf3590e8) and [SDK main used in this study](https://github.com/worldwideagent/wwaa/tree/7dd2e9cc4989a974c050456dc452c5e6e566fde5) | Historical mode reproduces false successes on an explicit False. Both implicit no-op and omitted eligibility controls also demonstrate why a successful callback invocation is insufficient. |
| [Explicit veto proposal](https://github.com/worldwideagent/wwaa/tree/288de1253a1df76205ffda4a8c24e3157e4a15a7) | False aborts execution and reversal. A legacy callback can still return None without writing. None is also the usual return of a successful write-only callback. Rejecting all such callbacks would change the contract. |
| [Strict local evidence follow-up](https://github.com/worldwideagent/wwaa/blob/ca11e61d372b3a9f3337def87033251ab40537f6/COMMERCE.md#strict-local-effect-checks) | Opt-in readers check authoritative local business state before and after staging the decision. An explicit writer acknowledgement alone cannot replace the expected state change. A new unused fence requires an explicit absence result, including outstanding executable work in scope. |

The [26 strict tests](https://github.com/worldwideagent/wwaa/blob/ca11e61d372b3a9f3337def87033251ab40537f6/tests/test_commerce_effects.py) cover rollback, wrong units, no-op writers, downgrade, prior effects, reversal and unused fences. The application must query the correct rows, enforce standing, and cover all applicable local effects. A dishonest projection, an unrelated write or a side effect outside the transaction remains outside the SDK's guarantee. An old receipt does not identify which callback policy was installed. No wire field or signature scheme changes.

The strict SDK's full local run passed 347 tests. The real signer subprocess alone could not create its Unix-domain socket on this host. The same test failed on unchanged SDK main for the same reason. This was distinct from the working TCP loopback used by the downstream tests.

## Reproduction and independent review

Use Python 3.12, Node 24 with built-in SQLite and the SDK test dependencies. Use trusted checkouts of the four revisions above. The [review workflow template](../ci/composition.yml) checks the historical pin and the strict candidate separately. It does not establish a hosted CI run.

```sh
python -B composition/check.py fast
python -B composition/test_standing_sdk.py --sdk ../sdk-pin --false-hook historical
python -B composition/test_standing_sdk.py --sdk ../wwaa --false-hook historical
python -B composition/test_standing_sdk.py --sdk ../sdk-veto --false-hook veto
python -B composition/test_standing_sdk.py --sdk ../sdk-evidence --false-hook veto
for sdk in ../sdk-pin ../wwaa ../sdk-veto ../sdk-evidence
do
    python -B composition/test_downstream.py --sdk "$sdk" || exit 1
done
(cd ../sdk-evidence && python -B -m pytest -q -p no:cacheprovider tests/test_commerce_effects.py)
```

Each checkout ran 12 callback experiments and 17 downstream cases. The callback experiments intentionally exercise the legacy API, including on the strict candidate. The strict API is exercised in its own SDK suite. No release or production evidence flags changed.

**Next falsification.** Have a separate operator run the [portable exchange](downstream/EXCHANGE.md) with a fresh challenge and independently confirmed key. Reconcile the returned receipts with separately observed allocations and execution attempts. Then repeat against the actual queue, recipient deployment, backup path and delivery retention horizon. Record who controls each signing key, observer and restore path. Withhold any claim whose evidence depends on an unobserved or shared authority. The local round trip alone cannot establish operational independence.
