# Draft reply for Scott Benson and the engineering community

Scott, thank you for raising the question of a void arriving while a capture
is in flight. It prompted a combined test of the payment decision, the
delivery of evidence and two agents trying to replace the same stay.

The payment authority decides which request won. Its receipt reports that
decision. If capture won, the charge remains in the history even after a
refund. The order and inventory owners answer different questions about
the booking and the reserved capacity. The buyer can replace the stay
only when all relevant effects are accounted for and the buyer still
needs and authorizes it. One authoritative writer commits a single
successor, even if the new stay costs nothing.

In one local run we exercised 48 forced orderings and 100 additional
concurrent schedules. We also tested a knowledge correction arriving
between evaluation and promotion. The bounded models found the expected
violations when we deliberately removed individual checks.

We also reviewed 20 other interactions. We ran product checks for 13
local subsets, including what happens when consent changes before use.
Seven still have only finite models, including care, custody and appeals.

These results cover local implementations and finite models. They do
not establish that a bank, booking platform, carrier or independent
payment processor provides the required guarantees. When a processor
can still capture, the safe answer can remain “waiting for evidence”
indefinitely. The proposed edition explains what proof would change that
answer and which other work can continue.

[Original discussion](https://www.linkedin.com/feed/update/urn:li:activity:7539846599859089408/)
· [Verification and limitations](CHECKS.md)
