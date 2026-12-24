# Three shared rules for decisions that depend on others

**Proposed overview for the shared charter.** WWAA lets independent systems work together without a central coordinator, a compulsory payment rail or a universal registry. Whenever one participant relies on another, three rules say what has to survive.

| Rule | Question | Who answers | Text |
| --- | --- | --- | --- |
| CORE-101, composition | Do the guarantees of each part still hold when the parts act together? | Every implementation that claims the combination | [Page 37a](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-37a) |
| CORE-102, Temporal Standing | Does the earlier permission still support exactly this act, now? | The receiver that can still stop the act | [TS-01 to TS-08](../../proposals/temporal-standing/README.md) |
| CORE-103, evidence and reliance | What do I know, what do I accept on trust, and what is still open? | The participant that makes the next decision | [ER-01 to ER-08](../../proposals/evidence-reliance/README.md) |

## How they work together

1. **CORE-101 draws the boundary.** Name every owner, shared resource and kind of failure, and what must stay true in all of them. Tests of the single parts do not qualify the whole.
2. **CORE-102 guards the act.** Before each effect, also after a queue, a retry or a restore, the receiver finds one of three outcomes. PRESERVED permits the act if all other gates pass. DEFEATED refuses it. UNRESOLVED holds it and keeps recovery open. That nobody revoked the grant is not enough.
3. **CORE-103 limits the conclusion.** The next participant keeps apart what it observed, what follows from it, what it accepts on trust and what stays open. If two possible histories look the same to it, it does not claim to know which one happened.

## One example

A guest books a room while it is open, and the reply is lost. Under CORE-101 the booking, the room, the payment and the guest's choice keep separate owners, so nobody books again because of a timeout. Before a queued copy of the request arrives, the inn closes the room and does not revoke the guest's permission. Under CORE-102 the room's owner refuses, or holds if it cannot read the state of the room. Later the guest and the payment owner receive a signed receipt from the inn. Under CORE-103 both can check who signed it. Neither concludes from it that the room was open, or that the payment is free again. The guest may see a provisional notice. The payment waits for its own owner.

## What the rules do not promise

They cannot stop an owner that controls both its records and its signature from stating something false. They make visible who is trusted for what, so that a participant can ask for an independent observation, limit the amount at risk or decline.

**Contributions.** Tim Zlomke contributed Temporal Standing, the separation of outcomes from the receiver's enforcement, and the test in which conditions change while the grant stays unrevoked. Scott Benson raised the question of the lost booking reply. Naming them implies no endorsement of this text. WWAA is responsible for the text and the tests.
