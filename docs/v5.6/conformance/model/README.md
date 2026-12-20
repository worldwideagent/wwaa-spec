# WWAA commerce recovery · finite model

A guest has signed for one stay. The broker has reserved the budget. Replies are missing and original requests can still arrive. Can the broker release that reservation and accept a replacement for the same stay?

## Reproduce

Use Python 3.10+ with the standard library. The saved results were generated with CPython 3.12.16.

```sh
python booking_model.py > reproduced.json
cmp booking_results.json reproduced.json
```

The script fails if any fenced property is violated, either positive path is unreachable, a negative control lacks its expected witness or a selected scenario changes outcome. JSON includes counts, shortest witnesses and three ordered scenarios. No network, SDK or credentials are used.

## State and transitions

The host, inventory owner and payment authority each serialize the first effect against an unused closure for one operation. An open owner has no record yet. A closure wins by persisting a durable refusal to execute, even when the create request has yet to arrive. A successful create instead requires a separate, final contractual undo. Payment capture can win the race against void. In that case this model blocks automatic release and leaves settlement to a separate accounting process.

Each owner's evidence arrives independently. An unset bit means unknown to the broker. Host, inventory and payment have masks 1, 2 and 4 respectively. The broker needs all three receipts in the fenced variant. A journal allows one release per reservation. A distinct replacement can then be accepted once. Expiry stops new host acceptance. Previously dispatched inventory and payment work may still complete.

Breadth-first search runs to a fixed point. Each labelled outgoing event counts once per reachable state, including duplicate events with no state change. The six checks cover release and replacement before full closure, simultaneous bookings, old payment exposure after replacement, duplicate credit, and live effects contradicting evidence the broker counted as terminal.

## Results

| Rule under test | States | Transitions | Selected violation | States exhibiting it |
|---|---:|---:|---|---:|
| All owners fenced | 536 | 3,296 | Any of six checks | 0 |
| Signed absence accepted | 1,600 | 11,520 | Simultaneous bookings | 40 |
| Expiry alone | 1,008 | 6,804 | Simultaneous bookings | 42 |
| Inventory omitted | 600 | 3,840 | Premature release | 32 |
| Payment omitted | 616 | 3,976 | Old payment exposure after replacement | 16 |
| A stale host writer bypasses closure | 636 | 3,936 | Simultaneous bookings | 8 |
| Journal permits a second release | 568 | 3,552 | Duplicate credit | 32 |

The fenced run includes 1,766 self-loops and 16 states with a replacement. Both complete non-use and complete final undo reach replacement. Violation categories overlap. Counts describe distinct abstract states and carry no probability interpretation.

**Delayed create.** All three owners truthfully report signed absence. The naive broker releases and accepts another stay. The delayed first request then reaches the host before the quote expires. Both stays are live.

**Lost response.** The original booking commits, its reply is lost and the quote expires. Releasing on expiry permits a duplicate despite strict enforcement of the original acceptance deadline.

**Payment race.** With host and inventory fenced, a delayed authorization can still be captured. The fenced broker keeps the reservation unresolved. If a final void wins instead, repeated delivery and repeated local application release the reservation once.

## Limits

This is exhaustive only for the finite transition system in the script. It assumes authenticated and correctly scoped evidence, a known complete owner set, serialized durable writes on every execution path and final zero-cost undo. The booking attempt and replacement are each one operation. The model abstracts away receipt formats, fees, partial execution, later refunds, multiple currencies, a second broker, database recovery, network timing and authority misconduct. One negative control deliberately relaxes host serialization. A silent owner can leave the original reservation pending indefinitely. No liveness claim, production conformance result or end-to-end guarantee follows.
