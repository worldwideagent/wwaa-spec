# Commerce recovery checks

Run these checks separately. They answer different questions. The [normative profile](../40-commerce-closure-and-replacement.md#page-731) sets the requirements. The [acceptance cases](../40-commerce-closure-and-replacement.md#page-744) still require adapter-specific evidence.

| Check | Reproduce | Expected result | Scope |
|---|---|---|---|
| Broker | [Pinned source and instructions](broker/README.md) | Seven outcomes and three binding controls | A local budget decision with a test verifier |
| Owner receipt | [Schema and fixtures](receipts/README.md) | 8 accepted and 45 rejected | Structure and selected encoding rules only |
| Event order | [Finite model](model/README.md) | 536 states, 3,296 transitions and zero violations in the constrained model. Six negative controls each exhibit a violation. | An abstract single-broker, three-owner workflow |

The examples run with synthetic data. They send no booking requests and move no funds. Real owner coverage, privacy, verification, recovery, durability and finality are integration obligations. A pending owner can prevent automatic rebooking indefinitely.
