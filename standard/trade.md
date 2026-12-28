# WWAP Trade

**Document** WWAP-TRADE · **Version** 1, draft 1 · **Status** Proposed · 22 December 2026

This document adds the parts of trade that one question and one receipt do not need: work that others can reuse and correct, an order paid to several people as each part arrives, a way out when a seller goes quiet, refunds, set-off of debts, payments while offline, first jobs for newcomers, shared funding and help for a person who has no device. It uses the records, signatures, identities and error form of [WWAP Core](core.md). Each part is a separate profile. An implementation can support one and leave out the others.

Requirement identifiers begin with `TRD-`. Capitalised words have the meaning in section 2 of WWAP Core.

**TRD-040.** Where a record or its terms share an integer amount by integer weights, each share is `floor(amount * weight / sum of weights)`. The units left over go one each to the largest remainders. Equal remainders are decided by the order in which the terms list the shares, or by the byte order of the payee identities when they give no order. If the weights add up to zero, nothing is shared. A quote or order always states the resulting amounts, so a caller never has to repeat the calculation.

## 1. Published work

A publication can be read by people and used by agents. The page and the parts that an agent can check are different things, so they have different records.

**TRD-001.** A `wwap.module` record, version 1, describes one fixed version of a piece of work: `module_id`, `issuer`, `edition` (string counter), `previous` (digest of the edition before it, null in edition `"1"`), `title`, `summary`, `parts`, `sources`, `limits`, `review_by` (an instant, or null), `issued_at` and signatures. A part has `name`, `kind` (`text`, `claim`, `data`, `method` or `test`) and `content`. A source has `digest`, `title` and `role`.

**TRD-002.** An edition never changes. A correction is a new edition or a notice. A `wwap.notice` record, version 1, has `issuer`, `subject` (the digest of the record it is about, or of the value of `advisory/1`, MSH-071 of [WWAP Mesh](mesh.md)), `kind`, `replacement` (digest or null), `applies_from` (an instant or null), `reason`, `issued_at` and signatures. `applies_from` says since when the subject was already wrong. A user of the work marks its uses since then for review and MUST NOT rewrite their records.

| Kind | Who may issue it | What a user of the work does |
| --- | --- | --- |
| `corrected` | The issuer of the subject | Check again every use that depends on the subject |
| `withdrawn` | The issuer of the subject | Stop new use. Keep the old record as history |
| `reinstated` | The issuer of the subject | The subject is a `withdrawn` notice that was a mistake. New use is allowed again, and the marks that only this notice had set are removed |
| `disputed` | Anyone | Show the dispute and its issuer. Disputes by issuers that the reader does not rely on can be shown apart and as a number. It has no other automatic effect, except an advisory that the operator follows (MSH-071 of WWAP Mesh) |
| `confirmed` | Anyone | Shows that the issuer repeated the test or checked the claim. It adds no weight if the issuer is not independent |

**TRD-003.** A user that keeps an answer or module MUST keep its `sources` with it. When it learns of a `corrected` or `withdrawn` notice, it MUST mark every stored item that depends on the subject as needing review, through the whole chain of sources. The subject itself is marked only when it also depends on another corrected or withdrawn source. Until it has marked all of them, it MUST check the sources of a stored item before it uses it. A notice never deletes a paid answer or a receipt.

The issuer of a work or an answer keeps its notices about it for as long as WIR-053 keeps the operation. Whoever holds the answer or module sends it back to its issuer with Submit and gets in `records` every notice that the issuer knows about it, about the sources that it lists and about these notices, such as one of kind `reinstated`. Software MUST ask in this way before it relies again on a stored paid answer, unless it has asked as recently as its policy requires. A public feed of notices is in [WWAP Mesh](mesh.md).

**TRD-004.** The issuer of a work states what others may do with it in a signed `wwap.work-terms` record, version 1.

| Member | Rule |
| --- | --- |
| `terms_id`, `issuer`, `module_id` | The terms cover every edition of that module by the same issuer |
| `uses` | Registered uses that the terms allow, sorted |
| `share_ppm` | The part of the price of each sale that builds on the work, from 0 to 1,000,000 parts per million |
| `payees` | Who receives the share: `identity`, `role` and `weight` (a counter above zero), in the order that decides equal remainders. Empty when `share_ppm` is 0 |
| `record_keepers` | Sorted identities at which every payee accepts payment |
| `accept_until` | The last instant for a new agreement under these terms, or null. An agreement at `accept_until` itself is still allowed |
| `issued_at`, `signatures` | |

Without such terms a work asks for no share and allows no use beyond `read`. The end or the withdrawal of terms stops new agreements. It does not end a right that somebody already accepted or a payment that is already owed. A share pays for work that exists. It obliges nobody to maintain it. Upkeep is an order of its own, with a price and dates.

**TRD-005.** Work offered under the use `build-on` names in its `sources` each source whose terms ask for a share, and the quote names the payees of that share.

1. Every payee and amount is visible before acceptance, because the payees of a quote add up to its price. A quote names a payee only if that payee accepts the record keeper of the quote, in its terms or in a signed consent.
2. All editions and parts of one `module_id` by one issuer count as one source, so splitting a work does not raise its share.
3. The share is calculated on the running total of the sales under the same terms, because many small sales would otherwise pay nothing. It is `floor(total * share_ppm / 1000000)` less what was already paid, and never below zero. The payees of the terms divide it under TRD-040.
4. If the shares together are more than the seller wants to give, it makes no quote. It MUST NOT cut a share.
5. A share is charged only when the answer lists that source. A provider that leaves out a source sends the extension `charge/1` of WIR-041 with `"0"` for the payees of that source, and the receipt then shows a lower `charged`. The list is a statement by the provider, and it does not prove the use.
6. The issuer of a source pays its own sources out of its share, or names them in `payees`. The terms of a new work MUST NOT allow a use that a source does not allow.
7. A share without a payee is not allowed. When the provider takes a part that a tariff reserves for sources, the quote names it as the payee, and the answer states in `limits` that the provider knows of no source that is owed this part.

What a payee has not collected remains its money. The record keeper MUST NOT book it as its own.

## 2. Orders with several payees

A table can need a maker, a designer and a carrier. One order collects their terms, one party keeps the money, and each person is paid when their own part is done.

### 2.1 The order

**TRD-006.** A `wwap.order` record, version 1, has these members.

| Member | Rule |
| --- | --- |
| `order_id`, `issuer`, `caller` | The issuer coordinates the order. It can be one of the payees |
| `price`, `rail`, `record_keeper` | As in the quote. The record keeper holds the money and decides every change of the hold |
| `goods` | `{"media_type", "size", "digest"}` of the full description of what is delivered. The reply with the quote carries its bytes in `objects` |
| `slices` | 1 to 64 slices, sorted by `slice_id` |
| `confirm_by` | The record keeper accepts the seller's confirmation only before this instant |
| `object_within_seconds` | How long a stated event waits for an objection before money moves, from 0 to 31,622,400 |
| `arbiter` | The identity that decides a dispute, or null |
| `decide_within_seconds`, `if_undecided` | How long the arbiter has, from 1 to 31,536,000 and with an arbiter at least 86,400 (TRD-007), and `payee` or `caller` for a slice with an event whose dispute it does not decide (TRD-016). An order without an arbiter has both members too, and they then mean nothing |
| `issued_at`, `expires_at`, `signatures` | |

A slice has `slice_id`, `payee`, `role`, `amount`, `event` (a registered name), `event_by` (the identity that states the event), `deadline`, `if_silent` (`release` or `return`) and `depends_on` (slice names, sorted).

**TRD-007.** Every slice amount is greater than zero, and the amounts MUST add up to the price. Every `deadline` is later than `confirm_by`. `depends_on` MUST NOT contain a cycle or an unknown name. The arbiter MUST NOT be the caller or a payee of the order, so its pay is agreed apart from the order. An order with an arbiter has a `decide_within_seconds` of at least 86,400. Taxes, carriage and fees are slices too. An order that breaks one of these rules is refused with `BINDING_MISMATCH`.

**TRD-008.** Everyone to whom the order gives a payment or a duty agrees to it: every payee, every `event_by` and the arbiter. The issuer agrees by signing the order and the caller by signing the acceptance. Each of the others signs a `wwap.order-consent` record, version 1: `order_digest`, `issuer`, `slice_ids` (every slice that is paid to the issuer), `events` (every slice whose event the issuer states) and `issued_at`. Both lists are sorted and can be empty, for example for an arbiter. A list that differs from the order is refused with `BINDING_MISMATCH`. The owner of a source need not be asked again: for a payee with the role `source`, current `wwap.work-terms` that name this payee and this record keeper and still allow new agreements count as its consent, when somebody else states the event and the order pays the share. The payees of the terms together get at least `floor(price * share_ppm / 1000000)`, and each of them at least its part of that by weight, rounded down. The shares of several sources are added. The seller owes the payees the unit that the running total of TRD-005 can add. The caller then sends the terms in place of the consent. Terms that have ended, or that do not fit the order, do not count as consent, so the order is refused with `NOT_AUTHORIZED` when no consent of its own is there. A `wwap.notice` of kind `confirmed` about a call for work ([WWAP Market](market.md)), signed by an `event_by` or the arbiter, counts as its consent to every order that keeps the rules of that call. TRD-049 lets one notice count for many orders of one form. The seller asks the arbiter first, with the order and the signed request of the caller, and sends the consent of the arbiter in `with` when it asks the others. Before a payee signs its consent, and before the seller signs the quote, the software MUST show who states the event, whether that person is the caller or another payee, what silence leads to, on which other slices the payment depends, and that a decision can also say that a payee owes back what it received (TRD-017). It MUST show whether there is an arbiter, who chose it (TRD-051), what it stated (TRD-052), how long it has, and who gains when it says nothing. About an arbiter that the caller named it says in plain words that this can be the caller under another name and that nobody can check it. Before anyone else signs, the software MUST show the duty and its latest date. The issuer of a consent can withdraw it with a `wwap.notice` of kind `withdrawn` that it sends to the record keeper. The withdrawal counts only when the record keeper records it before it reserves the money. TRD-052 has an exception for the arbiter.

The quote for the order carries the critical extension `order/1` with `order_digest`. For every pair of identity and role, the slices MUST add up to what the payees of the quote show. A caller MUST NOT accept while one of these consents is missing, and a record keeper refuses such an order with `NOT_AUTHORIZED`. For such a quote the hold alone decides about the money, and the rules of this section replace `deliver_within_seconds`, the second and third point of WIR-054, the refund rule and the duty of the provider in WIR-034 and WIR-036 to return what others received. The people who did their part keep their pay. The operation of the seller stays `accepted` until the hold has ended. It becomes `failed` when nothing was released, and otherwise `ready`, and the content of its answer is the last hold in the form C(x) with the media type `application/json`.

**TRD-049.** Somebody who works for many orders of one form can agree to all of them at once. The person signs a `wwap.notice` of kind `confirmed` about one `wwap.order`, the model. This is its consent under TRD-008 to every order that the record keeper reserves before the `expires_at` of the model, and that differs from the model only in these points.

1. `order_id`, `goods`, `confirm_by`, `issued_at`, `expires_at`, the signatures and `caller`. A slice of the order names its own caller exactly where the slice of the model names the caller of the model.
2. The amount of the price is not higher.
3. The amounts of the slices differ, but none that is paid to this person is lower.
4. The deadlines differ, but none is later than the latest one in the model.

The caller sends the model and the notice in `with` in place of the consent. After the `expires_at` of the model, or when the order differs in anything else, the notice does not count as consent, so without a consent of its own the order is refused with `NOT_AUTHORIZED`. When a point of this list fails only for one person, such as point 3, only that person needs a consent of its own, and the model still counts for the others. An arbiter needs one for each order all the same, because its statement (TRD-052) names the people of that order. Before the person signs, its software MUST also show that these limits come from the model, and that the person learns of each order only with its hold.

**TRD-009.** Before the caller accepts, its software MUST show:

- the latest instant at which money can still be held: the latest `deadline`, plus `object_within_seconds`, plus `decide_within_seconds` once for each slice when there is an arbiter, plus the time that WIR-057 adds for every pause of the record keeper. A settlement can move a deadline, and this instant moves with it (TRD-038). With a latest deadline of 10 February 2027, two days for objections, seven days for the arbiter and three slices, this is 5 March 2027. The software shows beside it the same instant without any dispute, here 12 February 2027,
- what silence leads to, for the seller, for each person who states an event and for the arbiter. For the arbiter it shows the two results apart: a slice with an event follows `if_undecided`, and a slice without one follows its `if_silent` (TRD-016),
- whether the caller named the arbiter or only the seller chose it (TRD-051), what the arbiter stated (TRD-052), whether it is also the record keeper, and how long it has. About an arbiter that only the seller chose it says in plain words that this can be the seller under another name and that nobody can check it,
- how long the caller can object after an event. With an `object_within_seconds` of 0 it says that a part is paid as soon as its event is stated,
- that a decision divides the money in the hold and can say what a payee owes back, and that the way to a court stays open (TRD-055),
- how much can be paid although the slice with the latest deadline is never delivered: the price less that slice and every slice that depends on it,
- that nobody else can return the money, if the seller is its own record keeper, and that nobody can object, if there is no arbiter.

**TRD-051.** One person can have two identities, and no rule of this document can find that out. This rule therefore settles who names the arbiter. The caller names the arbiters that it accepts in the extension `arbiters/1` of its signed request, 1 to 16 identities, sorted. This extension is never critical. The seller takes one of them into the order, brings an arbiter of its own, or offers an order without one. When the arbiter stands in that list, the order says so in the critical extension `arbiter-from/1` with the value `caller`. Without this extension an order counts as one whose arbiter only the seller chose, also when the name stands in the list. An order that carries the extension is refused with `BINDING_MISMATCH` when it has no arbiter, and by the caller also when its request does not name this arbiter. The extension is critical because it allows what point 1 otherwise forbids. A caller or a record keeper that does not know this rule then refuses the order. After the acceptance both sides have signed who chose. Each name in the list can be the caller itself, and each name that the seller brings can be the seller.

1. The silence of an arbiter that only the seller chose never pays a seller. The caller and the record keeper refuse an order with such an arbiter with `BINDING_MISMATCH` when `if_undecided` is `payee`, or when a slice has `if_silent` `release` and an `event_by` other than the caller. In such a slice the caller could stop the payment only through this arbiter.
2. Beyond TRD-007, the arbiter is neither the `issuer` of the order nor an `event_by`. It can be the record keeper.
3. The software of the caller names only identities that it knows from somewhere else than this seller. It MUST NOT take one from a listing, a message or a document of the seller. It SHOULD name several with different owners, so that the seller has a choice.
4. In an order under a call ([WWAP Market](market.md)) the caller has named the arbiter in the call, and the worker chose by its offer. Such an order counts as one whose arbiter the caller named, and needs no extension.

An order without an arbiter stays possible. When no arbiter suits both sides, they can agree on such an order, pay without a hold, or not trade.

**TRD-052.** The arbiter states its ties before it is bound. Its consent carries the extension `arbiter-statement/1`, and so does its notice of kind `confirmed` about a call. The extension is never critical, because it informs and changes no right or duty.

| Member | Rule |
| --- | --- |
| `ties` | One entry for the record keeper and for each person whom the order names, except the arbiter itself, sorted by `identity`. In a notice about a call these are the issuer, the decider, the judge, the drawer and the record keeper that the call names. Others can have an entry too, such as the underwriter of a trial. An entry has `identity`, `relations` and `orders` |
| `relations` | What ties the arbiter to this person, with the registered names of TRD-028, sorted, at least one. `none-known` stands alone. Whoever pays the arbiter has an entry with `paid-by-subject`, also when the order does not name this person |
| `orders` | How many other orders with a `confirmed` hold in the last 365 days name both, as far as the arbiter knows |
| `decided_by` | `person` or `program` |
| `contact` | One URI at which the parties reach a person who answers for the arbiter, such as `mailto:` with an address. Software shows it as a statement of the arbiter |

A consent or notice of an arbiter without this extension counts as missing (TRD-008). It is refused with `BINDING_MISMATCH` when it leaves out one of these persons, when `none-known` stands beside another relation, or when it gives `same-owner` for a person whom the order or the call names, other than a record keeper who has no other part. Whoever asks an arbiter for its consent learns these ties. An arbiter MUST NOT sign a statement before it holds the request or the call with the signature of the caller. It can refuse without a reason.

The pay of the arbiter is agreed before its consent. It MUST NOT depend on the result, and a decision MUST NOT wait for a payment. Until the hold is finished, the arbiter MUST NOT begin other paid work for anyone whom the order names, except as an arbiter. Otherwise the side that gains by its silence could hire it. When `decided_by` is `program`, a person decides if the caller, the seller or a payee of a stopped slice asks for it at `contact` before the decision.

An arbiter that later learns that it has `same-owner`, `related-person` or `paid-by-subject` with a person of the order, and did not state it, MUST NOT decide. The same holds for such a tie to a worker whom the call could not name. It withdraws its consent, or its notice about the call, with a notice of kind `withdrawn` to the record keeper. This notice counts also after the money is reserved. The record keeper gives it to everyone whom the order names, and from then on refuses a decision of this arbiter with `NOT_AUTHORIZED`. An open or later dispute then runs and ends as if the arbiter stayed silent (TRD-016), and the parties can settle until then (TRD-038). Any other tie that it learns late stands in a notice of kind `corrected` about its consent, which changes nothing in the hold.

A statement can be false. This moves no money back, because the record keeper cannot judge it, and a decision keeps its effect. The signed statement is then evidence against the arbiter. Anyone can show the fault with a notice of kind `disputed` about the consent, and the person who lost money by it can claim it outside this protocol.

### 2.2 The hold

**TRD-010.** The caller sends the order with Submit first to the record keeper, and in `with` the quote, the acceptance and every consent. In one durable step the record keeper checks that the quote and the order name it, all signatures, the limits of a working key, and that every offer and consent is inside its period and not withdrawn by its own clock. Then it reserves every slice or nothing. It makes at most one hold for each quote. After that step, the expiry or withdrawal of an offer, a consent, terms or a working key changes nothing for this order. Only the withdrawal of an arbiter under TRD-052 does.

It returns a signed `wwap.hold` record, version 1: `hold_id`, `issuer`, `caller`, `subject`, `acceptance_digest` (or null), `revision`, `previous` (digest or null), `state`, `slices` and `recorded_at`. `subject` is the digest of the order. Each entry in `slices` has these members.

| Member | Rule |
| --- | --- |
| `slice_id`, `state` | The slice and its state under TRD-014 |
| `result` | `met`, `not-met`, or null while nothing is recorded. While a slice is stopped it can still change: an event that came after a deadline which no dispute had moved does not count in the end (TRD-016). For a final slice, what it counts as |
| `until` | For `waiting`, the deadline that applies now. For `stated`, the end of the time for objections. When silence stated the slice, its deadline, and when an undecided dispute did, the end of that dispute. For `stopped`, the end of the time of the arbiter for the dispute that names the slice. If no dispute names it, the latest such end among the disputes that stop it. For `final`, null |
| `held`, `released`, `returned` | Amounts. In every revision they MUST add up to the amount of the slice |

Another record can also need money on hold, for example a pledge or the cover of a trial. Then `subject` is the digest that its rules name, `acceptance_digest` is null, and the hold has one slice with the `slice_id` `all`. A hold with `acceptance_digest` null whose slices are not exactly one with the `slice_id` `all` is refused with `BINDING_MISMATCH`. Its `until` is the instant at which the money moves, or at which a later `until` follows, if nothing else happens. The rules of that record also say what moves the money, and whether a released amount can become held again. Such a hold is `confirmed` from its first revision, and each movement is one new revision. Its slice stays `waiting` while money is held or can become held again. After that the slice is `final`, and the hold is `finished`. The `result` is then `met` when money was released, and `not-met` when all of it was returned. No receipt is signed for such a hold, because there is no acceptance.

`revision` starts at `"1"` with `previous` null, and each later revision adds one and names the digest of the revision before it in `previous`. This applies to every hold, also one without an order. A hold with `previous` in revision `"1"`, or with `previous` null in a later revision, is refused with `BINDING_MISMATCH`. Two holds for one `subject` contradict each other when they have the same `revision` and different digests, when one names in `previous` another revision than the one that the reader holds, or when no rule of this section allows the change between them. The reader MUST keep both and tell its user. The issuer signed both histories. It therefore owes each person whom they name what the better of the two gives this person: to the caller, or the giver of a pledge or a cover, the one that releases less of the money, and to a payee the one that releases more to this payee. Whatever this costs beyond the amount on hold is money of the issuer, and never of anybody else.

| Hold state | Meaning | Next |
| --- | --- | --- |
| `reserved` | Money is set aside. The seller has not confirmed | `confirmed`, `lapsed`, `closed` |
| `confirmed` | The seller is bound and the caller is bound | `finished` |
| `lapsed` | `confirm_by` passed first. Everything is returned | Final |
| `closed` | The caller closed before the seller confirmed. Everything is returned | Final |
| `finished` | Every slice is final | Final |

A new revision can keep the same state. For example, when a pause moves the deadlines before confirmation (WIR-057), the hold stays `reserved`. Compare slices by `slice_id` even when they come in another order. A slice of an order that is `waiting` in both revisions cannot have an earlier deadline in the later one. A final slice never changes.

In a `lapsed` or `closed` hold every slice is `final`, is returned and counts as `not-met`.

With each revision of the hold of an order the record keeper signs a `wwap.receipt` for the same acceptance. `charged` is the sum of `released`, `still_chargeable` is the sum of `held`, and `returned` is the sum of the payments that were booked for this receipt under TRD-042. Money that comes back from a hold was never charged and does not count as `returned`. The caller frees money by this receipt under WIR-041.

Every later change is also one durable step. It contains the record that caused it, every slice, every balance and the new revision, and the record keeper replies only after it. A message that arrives again returns the current hold and receipt and changes nothing. Everyone whom the order names can ask with a `wwap.lookup` (WIR-038): the caller, the seller, each payee, each `event_by` and the arbiter. Whoever has only the order puts its `order_id` into `operation_key` and its digest into `acceptance_digest`. For an order, `with` in the reply holds the quote, the acceptance, the order, its consents, the current hold and every event, dispute, answer to a dispute, decision and settlement, and `objects` holds the bytes of `goods` and of the documents. What does not fit into one message (WIR-047) is left out, first from `objects` and then the consents. The reply to a close holds the current hold in `with`.

**TRD-011.** The seller confirms by giving the record keeper its signed `wwap.operation` in state `accepted` for the same acceptance. The record keeper gives every revision of the hold, with the record that caused it and the objects of that record, to everyone whom the order names. Nobody can object to a step that they do not know. When the seller checks the acceptance, the instant that counts for a working key of the caller is `recorded_at` of the first revision of the hold. A payee whose part consists of data sends it with Submit to the caller and to the `event_by` of its slice, as a signed `wwap.module` with the bytes of its parts in `objects`. The rights in the quote apply to it, and the event for the slice names the digest of this module in `evidence`. No payee may begin work or claim payment before it holds a `confirmed` hold, and an event or a dispute that arrives earlier is refused with `NOT_CURRENT`. The record keeper decides confirmation, a `wwap.close` from the caller and the passing of `confirm_by` in one order with its own clock. The first one wins. A later one gets the recorded state and changes nothing. It MUST NOT keep two copies of its records that can both decide.

This order removes the most common trap. If the seller never answers, the record keeper returns the money at `confirm_by`, and the caller can buy elsewhere without a risk of paying twice. If the seller did confirm and the message was lost, the caller learns it from the record keeper.

**TRD-012.** A caller may start a replacement for the same need when the record keeper has signed `lapsed` or `closed`, or when it accepts that the first purchase stays open and its limits cover both. A later claim by the first seller does not stop a replacement that has begun. It is a claim about the first order only.

**TRD-013.** The record keeper is a party that both sides chose, and it can fail. The `record_keeper` of an open hold is never replaced by another identity. One that stops its service MUST NOT accept a hold that can last longer than its service, and keeps working until every hold is final and every free balance is paid out. When it consists of several members, [WWAP Ledger](ledger.md) applies, so that no single member can move the money and members can be replaced. This document does not make a record keeper solvent.

An asset whose balance changes with time without a posting can be held only when the record keeper guarantees the full amount of every slice until the latest instant of TRD-009. The same applies to an allowance until `present_by`. The cost of that guarantee is a slice of the order. A record keeper that cannot give it MUST NOT sign the hold or the allowance.

### 2.3 Release, return and dispute

**TRD-014.** The record keeper decides each slice of a `confirmed` hold once, by its own clock. A slice has one of four states.

| Slice state | Meaning |
| --- | --- |
| `waiting` | No event is recorded and the deadline has not passed |
| `stated` | An event, silence, an undecided dispute or a return by the payee (TRD-038) is recorded. Objections or a slice that it depends on are still open |
| `stopped` | A dispute covers it or a slice that it depends on |
| `final` | Released, returned or divided. It never changes again |

A `wwap.event` record, version 1, has `event_id`, `issuer`, `order_digest`, `slice_id`, `event`, `result` (`met` or `not-met`), `evidence` (digests), `recorded_at` and signatures. The record keeper MUST refuse one that is not from the slice's `event_by`. When the caller is `event_by`, the result `met` pays out the caller's money. If a working key signed such a `met`, its delegation needs the purposes `serve` and `spend`, and an entry of WIR-022 whose `max_per_operation` is at least the amount of the slice. Otherwise the record keeper MUST refuse it with `NOT_AUTHORIZED`. WIR-021 applies to it as to a record with the purpose `spend`, so after a loss of records the answer is `BUSY`. It does not count again towards `max_total`. An event counts from the instant at which the record keeper receives it. The first one received before `deadline` counts, and no other. A later event, or one at or after `deadline`, is not refused and changes nothing. In this section a slice has an event only when such a record counts. Silence is no event, and neither is a slice that its payee gives back (TRD-038). After that no event for this slice counts any more. If there is none, the slice is `stated` at its deadline with `met` for `release` and `not-met` for `return`, and without a time for objections. These rules then apply in this order, for as long as they change something.

1. A slice returns to the caller as soon as a slice in its `depends_on` is final and counts as `not-met`.
2. A slice stated `not-met` returns when `object_within_seconds` have passed since the event was received or its payee gave it back.
3. A slice stated `met` is released when that time has passed and every slice in its `depends_on` is final.

A slice that returned under these rules counts as `not-met`, and one that was released counts as `met`. Every deadline and time in this section moves with a pause of the record keeper (WIR-057), before any of these rules is applied. For a slice that is stopped, such a pause moves only the time of the arbiter and the half of it under TRD-044, because the stop already moves its other dates. A pause that falls inside a time by which a stop moves a date counts only once. Where a dispute moves no date (TRD-016), the pause does.

**TRD-015.** The caller or a payee opens a dispute with a `wwap.dispute` record, version 1: `dispute_id`, `issuer`, `order_digest`, `slice_ids`, `claim`, `evidence`, `issued_at`. It can name every slice that is not final, that no open dispute names and that no undecided dispute has stated (TRD-016). A dispute that names any other slice is refused with `NOT_CURRENT`. A `dispute_id` is used once in an order. Another dispute with the same one is refused with `OPERATION_KEY_CONFLICT`, also after the first has ended. The record keeper stops these slices and all that depend on them, directly or through others, also when a slice in between is final. A stop ends when neither the slice itself nor a slice on which it depends in this way is still open in a dispute. A slice that is final is no longer open in a dispute, so the stop of the slices below it ends at once. The record keeper gives the dispute with the current hold to everyone whom the order names. It repeats this until each has confirmed or the time of the arbiter has ended. All other slices follow their own rules.

While a slice is stopped, the three rules of TRD-014 do not apply to it, and its deadline and its time for objections do not run. Each of these two that had not ended when the stop began moves by the time for which the slice was stopped, as far as TRD-016 counts it. The record keeper stores the first event that arrives meanwhile for a slice that no open dispute names. It shows the result in the stopped slice. When the stop ends, it checks the time of arrival against the deadline as moved under TRD-016. If the event was in time, the time for objections begins then. Otherwise silence counts at that deadline.

A deadline can pass during a stop that moves no date. The record keeper records silence as soon as no open dispute names the slice and no decision or settlement could still move its deadline past that instant. The three rules of TRD-014 still wait until the stop ends. A slice named in an open dispute is decided only by that dispute or by a settlement. An order without an arbiter cannot be disputed inside this protocol, a dispute about it is refused with `NOT_AUTHORIZED`, and TRD-008 and TRD-009 require that everyone sees this first.

**TRD-044.** A `wwap.dispute-answer` record, version 1, has `dispute_digest`, `issuer`, `statement`, `evidence` (digests) and `issued_at`. The record keeper passes the signed answer on like the dispute, without making a new revision of the hold.

1. The caller, seller and every payee of a stopped slice can answer. A payee who received money under this order can also answer. Anyone else gets `NOT_AUTHORIZED`. The issuer of the dispute follows point 3 even when it is a payee.
2. Until half of `decide_within_seconds` has passed in this hearing, the keeper MUST refuse a decision with `NOT_CURRENT` if it still lacks an answer from the caller, seller, any payee of a stopped slice or any payee who would owe a debt under this decision (TRD-017), with the exception in point 3. From halfway on it need not wait. It still takes answers until the dispute ends.
3. The issuer of the dispute can submit one answer with later evidence **before** halfway in each hearing. At or after halfway the keeper refuses this answer with `NOT_CURRENT`. In the first hearing a decision never waits for this answer. If an event for a named slice starts a new hearing (TRD-016), a decision must wait for the issuer too, under point 2.
4. Each person can answer once in each hearing. Whoever already answered in that hearing before the issuer's evidence can answer once more. A decision need not wait for this extra answer. The arbiter SHOULD NOT rely on evidence to which the other side had no time to answer.
5. A repeated answer counts only once. The keeper refuses a different answer beyond these limits or a new answer after the dispute ends with `NOT_CURRENT`. A new hearing needs fresh answers. A repeat from an older hearing does not count again.

**TRD-016.** Only the arbiter of the order can end the dispute, with a `wwap.decision` record, version 1: `dispute_id`, `issuer`, `order_digest`, `awards`, `owed`, `reason`, `issued_at`. It has one award for each named slice that is not final yet, with `slice_id`, `to_payee`, `to_caller` and `met`. The two amounts MUST add up to what is held in the slice. `met` is true when slices that depend on this one can still be paid, however the money was divided. A dispute has also ended when every slice that it names is final. A decision for a dispute that has ended is refused with `NOT_CURRENT`. The time of the arbiter is `decide_within_seconds` and begins when the record keeper receives the dispute. It begins again when an event for a named slice arrives, and so does the hearing under TRD-044, now also for the issuer of the dispute. Otherwise somebody could state a false event in the last second, before anyone can answer it. A decision whose `issued_at` lies before the record keeper received the dispute or this event is refused with `NOT_CURRENT`. If no decision arrives in this time, the dispute ends. Each named slice with an event is then `stated` `met` or `not-met` as `if_undecided` says, without a time for objections, and the rules of TRD-014 apply. One without an event goes on in the state that it had before the dispute. A waiting one can still get its event, and `if_silent` decides at its deadline. One that its payee gave back stays stated `not-met`.

A dispute moves the dates of all slices that it stops under TRD-015 from the first event for any slice that it names, or from its beginning when such an event is older, or when a decision or a settlement ended a named slice before any event. Without all of these it moves no date, and an event counts only before the deadline that the slice had without this dispute. Such a dispute brings nobody more than silence would have brought, and whoever works for a stopped slice goes on with the work.

**TRD-055.** A decision divides the money that is in the hold and names debts under TRD-017. It is no judgment and no award that a court enforces, and it takes nobody's right to go to a court. Software MUST NOT show it as the last word about who was right. Each dispute has one decision, and this document has no appeal. When a court later decides otherwise, the hold stays as it ended, and the person who has to pay does so under TRD-042. Whoever wants an award that a court enforces agrees on that outside this protocol.

**TRD-017.** `owed` lists what a payee has to give back after its slice was released: `from`, `to`, `amount`. `from` is a payee whose slice in this order was released, and `to` is the caller. All entries for one payee, in every decision about the order, MUST NOT exceed what was released to that payee before this decision. Each is a debt of that payee and not a debit from anyone else. Whoever opens a dispute to get such money back names these payees in `claim`. No payee answers for another unless it signed a guarantee. A guarantee for what is still missing is signed as an obligation only for the open amount, and only when that amount is certain. It is not certain while a payment for the same loss has no result yet. Such an obligation is a debt of its own and does not shrink when somebody else pays the same loss. A refund that is agreed later is a `wwap.obligation` of the payee who gives it. Such a debt is paid under TRD-042.

**TRD-038.** The people concerned can end or extend a slice without waiting, as long as it is not final and also during a dispute. A `wwap.settlement` record, version 1, has `settlement_id`, `issuer`, `order_digest`, `slice_id`, `to_payee`, `to_caller`, `deadline`, `issued_at`, `expires_at` and signatures. Either `deadline` is null and the two amounts add up to what is held, or both amounts are null and `deadline` is later than the one that applies now. A `deadline` that is not later, or for a slice that is not `waiting`, is refused with `NOT_CURRENT`. A settlement for a slice that is already final is refused with `NOT_CURRENT`. When several people have to sign, their records differ only in `settlement_id`, `issuer`, `issued_at`, `expires_at` and signatures, and the record keeper needs all of them before the first one expires. One whose issuer has no say in it under the table is refused with `NOT_AUTHORIZED`. One that still lacks others is stored and answered with the present hold. While an open dispute names the slice, such a record of the payee alone is stored like one half of a division and waits for the caller. Of one person and slice only the one with the latest `issued_at` waits, and an older one is refused with `NOT_CURRENT`. Nobody can therefore keep an old offer and use it when it suits them best.

| Who signs | What it can do | What it means for slices that depend on it |
| --- | --- | --- |
| The caller | Release the whole slice | It counts as `met` |
| The payee, unless an open dispute names the slice | Give the whole slice back | It counts as `met` if the slice was already stated `met`, by an event, by silence or by an undecided dispute. Otherwise the slice is stated `not-met` at this instant, and point 2 of TRD-014 applies |
| The caller and the payee | Divide the slice in any way | It counts as `met` |
| The caller, the payee and the payee of every slice that depends on it, directly or through others | Move the deadline to a later instant while the slice is `waiting` | The deadline of each of them that is still `waiting` moves by the same time |

The last column protects the others. A caller and one payee could otherwise agree between themselves at the cost of a third person whose work is done. Before a person signs a later `deadline`, its software MUST show the new latest instant at which money can still be held, worked out as in TRD-009.

**TRD-018.** The money paid to a payee and the money returned to the caller come only from the hold. The record keeper MUST NOT take a fee from a hold that is not a slice. In the hold of an order, the amount held for a slice does not change until the slice is final. Fees, interest, decay and losses of the record keeper MUST NOT reduce it, and a loss is a debt of the record keeper to the parties. A payment into a balance that a bank takes back later is such a loss, as far as the owner of that balance does not have to cover it (WIR-059). It changes no hold and no slice. A rebate or reward is paid from a hold that names who pays it and its limit. It MUST NOT depend on the volume of trade between the same parties.

A fork of the identity of a caller or payee (WIR-020) does not stop a hold. Records that the record keeper received before it learned of the fork keep their effect, and the deadlines go on. Money that becomes due to the forked identity stays in its account until its owner has repaired the trust, and goes to nobody else.

### 2.4 Paying a debt or a refund

**TRD-042.** A `wwap.payment` record, version 1, moves free money from one account to another at the same record keeper: `payment_id`, `issuer`, `record_keeper`, `payee`, `amount` (money), `for`, `issued_at`, `expires_at` and signatures. `for` is the digest of the receipt, the decision or the obligation that it pays, or null. The amount counts under WIR-022.

The record keeper books a payment at most once for each issuer and `payment_id`. The same name with another digest is refused with `OPERATION_KEY_CONFLICT`. It answers with a signed `wwap.payment-result` record, version 1: `payment_digest`, `issuer`, `result` (`booked` or `refused`) and `recorded_at`. The same payment sent again gets the same result. When it is `booked`, the record keeper also sends the payment, the result and the new receipt to `payee`. `refused` is final. It is given only when a payment that was not booked arrives at or after its `expires_at`, and then also when something else is wrong with the payment, except that a payment for another `record_keeper` is never decided here. Until the issuer holds a result, it treats the amount as spent. The error `FUNDS_NOT_AVAILABLE` decides nothing.

The issuer sends in `with` the record that `for` names, unless this record keeper signed it, and for an obligation every record that lowered it (TRD-019). `for` can name any revision of a receipt, and the newest one counts. A `for` that the record keeper cannot resolve, another payee, another `record_keeper` or an amount above the open part is refused with `BINDING_MISMATCH`, and another issuer with `NOT_AUTHORIZED`.

- If `for` is a receipt of this record keeper, `issuer` MUST be its `provider` and `payee` its `caller`. The amount MUST NOT exceed `charged` less `returned`. It is added to `returned` in the next revision of the receipt, which comes with the result. A provider returns money in this way when another party is the `record_keeper`, also when WIR-034 or WIR-035 obliges it to.
- If `for` is an obligation, `issuer` MUST be its `debtor` and `payee` its `creditor`, and the result `booked` lowers the open part of the debt like a change of kind `paid`. The amount MUST NOT exceed the open part.
- If `for` is a decision, the payment settles an entry of `owed` with the same two persons. The open part is the `amount` of the entry less the payments booked for it.

**TRD-050.** An owner takes free money out with a `wwap.payment` that has the critical extension `pay-out/1`. In it `payee` MUST be the `record_keeper` itself and `for` null. Another form is refused with `BINDING_MISMATCH`, and the extension without its name in `critical_extensions` with `MALFORMED`. Its value is the digest of a text that says where outside the money goes and which fees come off on the way. The text contains at least 128 random bits. It travels in `objects` to the record keeper alone and is in no record.

The rules of TRD-042 apply, except for what follows. When the payment arrives, the record keeper sets the amount aside and books nothing, and `records` in its reply is empty. It gives the text to whoever watches the account outside for it, and the money goes only where the text says. It signs the result `booked` when the money has left, and sends it with the `wwap.paid-out` that states this (WIR-059).

The result is `refused` when the record keeper has not sent the money and will not send it, also before `expires_at`. The amount is then free again and does not count in the total of a working key (WIR-022). The record keeper MUST NOT send money for a payment at or after `expires_at`, or after this result. While it does not know whether the money has left, it signs no result, and the amount stays set aside. The owner sees it in the list of WIR-055. At 864,000 seconds (10 days) after `expires_at` the result is `refused` in any case. This number is a choice and was not measured. When the money left all the same, the result does not change, and the loss is that of the record keeper.

Each payment ends once. A `wwap.paid-out` for one that has ended, or that never arrived, is refused with `NOT_CURRENT`. Money that comes back after it left is a new payment from outside. Money that waits under WIR-059 cannot be taken out.

### 2.5 Advice about disputes

Nothing in this section is a requirement.

**One default.** Set `if_undecided` to `caller`. A silent arbiter then costs the seller its pay, so the seller has a reason to want one that answers. Leave this default for `payee` when the caller itself states the event and the work cannot be given back, such as a ride, a translation or an hour of care. Otherwise a caller could take the work, state `not-met` and count on the silence. As a rule of thumb, the silence of the arbiter should help neither the person who states the event nor the side that named the arbiter. When both cannot be had, let somebody state the event who is not paid.

**When nobody says anything.** `if_silent` decides when nobody states an event, and also when an arbiter leaves such a slice undecided. Choose `return` when somebody other than the caller can state that the work was done. Choose `release` when only the caller can, because it could otherwise keep the work and stay silent.

**A dispute before the event.** It moves no date, and when nobody decides it, it brings nobody more than silence. An arbiter who finds that it comes too early leaves it undecided. The slice goes on, and after its event there can be another one.

**Whom to name.** Good names for the list are an association that both trades accept, a consumer body, or somebody who has decided an earlier dispute well. An identity with several keys and a threshold, such as two of three, needs more than one person to go wrong. In some places only a licensed person may decide the dispute of a consumer, and a permission under TRD-039 can show the licence.

**Without an arbiter.** An arbiter can cost more than a small order is worth. Small slices that are paid as each part arrives, and an event that somebody states who is not paid, also limit what a dishonest person can take.

**Evidence.** A code, a scan, a place or a picture shows that somebody was at the door. It does not show that the right thing arrived whole. Use it as `evidence`, and keep the time for objections. The software of a person asks that person before it opens or answers a dispute.

## 3. Set-off of debts

People who trade in a circle often owe each other. Cancelling what cancels out needs less money and creates none.

**TRD-019.** A `wwap.obligation` record, version 1, states one debt: `obligation_id`, `debtor`, `creditor`, `amount` (money), `matures_at`, `source` (digest of the agreement), `issued_at`, and the signature of the debtor. Only the open part of a debt that is due, undisputed and allowed to be set off can enter a proposal. A debt is due when `matures_at` is not later than the `issued_at` of the proposal, or when debtor and creditor agreed in writing to an earlier discharge at face value. A completed reduction stays in force when the agreement behind the debt is reversed later. The reversal creates a new debt. The open part of a debt is its amount less every change under TRD-036, every payment booked for it under TRD-042, every amount in `paid` under TRD-026 of an offline payment by the debtor to the creditor whose `pays` names it, and every reduction in a `committed` decision. Debtor and creditor MUST keep these records with the obligation. From the handover of such an offline payment until its settlement its whole `amount` counts as paid. A debt is passed on only in this way: the debtor signs a new obligation to the new creditor for the open part, with the digest of the old one in `source`, and the old creditor signs `released` for that part. It signs only after it holds the new obligation, and its `evidence` names the digest of that obligation. Until both exist, the debtor pays the old creditor.

**TRD-036.** Every other change of a debt is a `wwap.obligation-change` record, version 1: `obligation_digest`, `issuer`, `sequence` (from `"1"`), `previous` (digest or null), `kind` (`paid`, `released`, `written-off` or `expired`), `amount`, `open` (what remains), `evidence`, `recorded_at` and signatures. The creditor signs. `expired` is valid only when the agreement behind the debt states the expiry. Otherwise it is refused with `BINDING_MISMATCH`. `open` MUST equal the open part before the change less `amount`.

**TRD-020.** A `wwap.clearing-proposal` record, version 1, has `proposal_id`, `issuer`, `decider`, `entries`, `positions`, `decide_by`, `issued_at` and signatures. An entry has `obligation_digest`, `debtor`, `creditor`, `asset_id`, `exponent`, `open` and `reduce`, and entries are sorted by `obligation_digest`. A proposal is shown in full to all its parties, so a debt is used only with the earlier agreement of its debtor and creditor to that. The issuer MUST tell every party whether it or a related party is a debtor or creditor among the debts that it considered, and how it chose the entries when it had a choice. A position has `party` and `changes`, a list of `{"asset_id", "exponent", "delta"}`.

**TRD-021.** A verifier MUST check every point.

1. No obligation appears twice, and `0 < reduce <= open` for each entry. The same `obligation_digest` twice breaks the sorted order and is refused with `MALFORMED` under WIR-003. A `reduce` of zero is refused with `MALFORMED` (WIR-004), and any other fault in this list with `BINDING_MISMATCH`.
2. For each party and asset, `delta` equals the reductions of what the party owes less the reductions of what it is owed.
3. Every party in an entry has a position, and nobody else has one. A position lists each asset whose `delta` is not zero, sorted by `asset_id`, and no other.
4. For each asset the deltas of all parties add up to zero.

A circle of debts in one asset gives every party an empty list of changes. Two people who offset guild credits against energy credits each see the exact change they agree to. No exchange rate is implied for anyone else.

**TRD-022.** Each party agrees with a signed `wwap.clearing-consent` record, version 1: `proposal_digest`, `issuer`, `position` (its own), `issued_at`. Before it signs, a party MUST check that every entry that names it matches one of its own open debts or claims, and that `open` is not larger than its own books show. Its software MUST show the decider, `decide_by` and that the amounts stay reserved until the decider answers. By signing, it stops using the listed amounts for anything else until the decision. A party whose own debts and claims are in the batch MUST NOT be its only checker.

**TRD-023.** The `decider` signs exactly one `wwap.clearing-decision` record, version 1: `proposal_digest`, `issuer`, `result` (`committed` or `abandoned`), `recorded_at`. It MUST choose `abandoned` unless it holds the consent of every party before `decide_by`. All entries are reduced or none is. The decider sends the consents of all parties together with `committed`. A party MUST NOT apply it before it has verified one consent of every party for this proposal, and `committed` without them changes nothing and proves a fault of the decider. A party that does not know the decision keeps the amounts reserved and asks the decider. Its own clock does not end the reservation. If a decider has signed both results, the batch counts as `abandoned`, and every debt has the open part that it had before. This is safe because a set-off moves no money. A party that learns of it sends both records to all others as proof of the fault. The decider MUST sign without delay when `decide_by` has passed, and SHOULD be an identity with several keys and a threshold below their number.

**TRD-037.** If no decision can be obtained, the parties can end the reservations together with a signed `wwap.clearing-release` record, version 1: `proposal_digest`, `issuer`, `number`, `answer` (`agree` or `refuse`), `recorded_at`. Each party answers each `number` once, stores the answer before it sends it and never changes it. A party that has applied a `committed` decision MUST refuse. A party that agreed to a number MUST NOT apply a decision until it holds another party's refusal of that number. A decision that arrives while such an agreement is still open is kept and applied as soon as a refusal of that number arrives. The reservations end for a party that holds the agreement of all parties to one number. One refusal ends that number for good, and the parties can try the next. A party that may have lost answers, for example with an old backup, MUST NOT answer a number or apply a decision for this proposal until every other party has sent it the answers of this party that it holds. In this way no party reduces its debts while another one releases them, as long as each gives one answer. Two different answers of one party to one number are proof of its fault, and every party that holds both MUST pass them on. The agreement of all parties to one number then decides. The batch counts as `abandoned` for everyone, also for a party that had applied the decision after the refusal, and every debt has the open part that it had before, less what was paid since. This is safe because a set-off moves no money. The party that gave two answers owes the others what they lose by it. If a party does not answer, its reservation and those of the others stay, because nobody can end them alone safely. Agreeing on small sets of debts and a decider with several keys keeps this rare.

Set-off does not remove a debt in value that remains, pay a tax, or make a debtor able to pay.

## 4. Payments while offline

**TRD-024.** With an allowance a person or device can pay while neither side can reach the record keeper. A `wwap.allowance` record, version 1, has `allowance_id`, `issuer` (the record keeper), `holder` (a key object), `owner`, `payee` (an identity, or null for any), `ceiling` (money), `not_before`, `expires_at`, `present_by`, `overflow` (`share` or `first`), `issued_at` and the signatures of the owner and the record keeper. WIR-016 applies to each of the two separately. A working key of the owner needs the purpose `spend`, and the ceiling counts under WIR-022.

The owner signs first and sends the record to the record keeper with Submit. In one durable step the record keeper sets the whole ceiling aside and adds its signature, so allowances never exceed the owner's money. The same record sent again gets the same reply. A payee MUST refuse an allowance that lacks one of the two signatures. An allowance whose `present_by` is not later than its `expires_at` is refused with `BINDING_MISMATCH`. A delegation of a working key that signs an allowance MUST NOT end before `present_by`, because a payee that is cut off could otherwise no longer check it. An allowance signed under one that ends earlier is refused with `NOT_AUTHORIZED`, because this key cannot promise anything for the whole time. The holder hands over the evidence of WIR-024 with the allowance.

The owner cannot take the ceiling back before `present_by`, because a payee may already hold a payment. This is also so when the device is lost, so `present_by` SHOULD be close.

**TRD-025.** The holder pays with a `wwap.offline-payment` record, version 1.

| Member | Rule |
| --- | --- |
| `payment_id`, `allowance_digest`, `issued_at` | `issued_at` is inside the period of the allowance |
| `payee` | The one that the allowance names, if it names one |
| `amount` | Money in the asset and exponent of the ceiling, above zero and not above the ceiling |
| `sequence`, `previous` | `"1"` and null in the first payment, then one higher and the digest of the payment before it |
| `pays` | The digest of the acceptance or obligation that it pays, or null. For an obligation, `amount` is not above the part that is open at `issued_at`. An order needs a hold and is never paid in this way |
| `signatures` | One, by the key of the holder |

The payee and the record keeper MUST refuse a payment that breaks a rule of this table. An amount above the ceiling is refused with `BINDING_MISMATCH`, and an amount of zero or a payment with more than one signature with `MALFORMED`. A later payment is not refused only because the receiver does not hold the payment before it. The holder MUST NOT sign payments that together exceed the ceiling. A payee that the allowance names keeps all of them, and refuses with `BINDING_MISMATCH` one that exceeds the ceiling together with those before it. Before it takes the payment, the payee's software MUST show the ceiling, `sequence`, `present_by`, `overflow` and whether the allowance names this payee. When it does, the payee sees every payment that can use the ceiling and can count on it. In every other allowance a dishonest holder can sign more payments to others and reduce the part of an honest payee to almost nothing. Neither `share` nor `first` guarantees an amount.

By presenting the payment, the payee agrees that it pays what `pays` names. The software of the holder stores each payment durably before it hands it over. When it could have lost one, for example after it was restored from a backup, it MUST NOT pay with this allowance again, because an honest person would then look like a cheat.

**TRD-026.** The payee presents the payment to the record keeper before `present_by`. A payment presented exactly at `present_by` is late. Presenting it twice has no further effect. The record keeper answers with a signed `wwap.payment-presented` record, version 1: `payment_digest`, `issuer`, `presented_at`, `present_by` (the date that applies now), `total` and `paid`. The last two are null until the settlement. A pause of the record keeper moves that date for every payee (WIR-057). A payee therefore presents a payment also after the date that it knows.

The payee sends the record that `pays` names in `with`, and for an obligation every record that lowered it. The record keeper refuses with `BINDING_MISMATCH` a payment whose `pays` it cannot resolve, and one that names a debt whose debtor is not the `owner` or whose creditor is not the `payee`.

A payment for an acceptance takes the place of its charge. The allowance MUST name the provider as `payee`, its `owner` MUST be the caller, its `issuer` the `record_keeper` of the quote, and the `amount` equal to the price. Provider and caller check this before the payment is handed over. The provider presents it with the quote, the acceptance and its signed answer in `with`. The record keeper then charges at once under WIR-041, with the ceiling in place of an amount set aside and `present_by` in place of the end of the acceptance and of the delivery time, and returns the receipt. Only what it charges leaves the ceiling, also with `charge/1`. In the same step it frees what it had set aside for this acceptance. It refuses the payment with `BINDING_MISMATCH` when one of these conditions fails, when it has already charged for this acceptance, or when the rest of the ceiling is below the price. When these conditions hold and it still cannot charge this acceptance, because it has refused it, because it has taken another acceptance for the same quote or operation key, or because the key of the acceptance has ended or is above its limits, it settles the payment like one whose `pays` is null and never charges this acceptance. The provider could count on the payment. The amount that the caller sets aside for such a purchase is part of the ceiling.

After `present_by` the record keeper settles all valid payments presented in time. One that it has charged for an acceptance keeps what was charged, and the following applies to the other payments and the rest of the ceiling.

- If their sum is at most the ceiling, each is paid in full.
- Otherwise with `first`, they are paid in the order of `sequence`, then digest, until the ceiling is used, and the last one can be paid in part.
- Otherwise with `share`, each receives `floor(amount * ceiling / sum)`. The units left over go one each to the largest remainders, and equal remainders are ordered by digest, lowest first.

After the settlement the record keeper signs this record once more for each payment, with the sum of all valid payments presented in time in `total` and what this payment received in `paid`. `total` is the sum of the amounts of the payments, also when `charge/1` charged less. For a payment that came too late, `paid` is `"0"`. It gives each one to its payee and all of them to the owner, so that everybody can check the share. The rest of the ceiling returns to the owner. When nobody presented a payment at all, there is no such record. A complete list of WIR-055 with a `recorded_at` after `present_by`, in which the allowance no longer stands, shows the owner that it is settled, and its `balances` show what is free. It does not show that nobody was paid, because the record of a payment can be lost on its way.

The owner still owes a valid payment that was presented late, but in all, with what the record keeper paid, never more than the ceiling. If the payment names a debt or an acceptance, this is what remains to be paid of it and not a second debt. What goes beyond the ceiling is a claim against the person who used the key twice, and TRD-027 gives the proof. A stolen device therefore costs its owner the ceiling at most.

**TRD-027.** Two different payments with the same `sequence` or the same `previous`, or payments that together exceed the ceiling, prove that the holder used the allowance twice. The record keeper MUST keep them and give them to each affected payee.

## 5. First jobs and reputation

**TRD-028.** A `wwap.observation` record, version 1, reports one finished job: `observation_id`, `issuer`, `subject`, `acceptance_digest` or `order_digest` (the other is null, and a job under an order is always named by its `order_digest`), `criterion` (the digest of the test that was agreed before the work), `result` (`pass`, `fail` or `unresolved`), `relations` (known ties between issuer and subject, registered names), `evidence`, `issued_at` and signatures. The issuer gives it to its subject.

An observation reports something that has happened, so its issuer cannot take it back. Otherwise its subject would lose a true record when the relation ends. A notice of kind `withdrawn` about it has only the effect of `disputed`. The same holds for an attestation whose `period_end` is not later than its `issued_at`. Only the issuer of the observation or attestation can issue such a `withdrawn` notice, and one from anyone else is refused with `NOT_AUTHORIZED`. A notice of kind `corrected` about either of them needs a `replacement` by the same issuer about the same job or period, and a reader shows both. A notice without such a replacement is refused with `BINDING_MISMATCH`.

**TRD-029.** An observation is a statement by its issuer about one job. This protocol has no global score. A reader chooses the issuers it relies on and how much each one counts, and MUST be able to see which observations led to a decision. The number of independent observations is the largest number of them that can be chosen so that no two are about the same job and no two come from identities under one owner. One more observation never lowers it. Two observations are about one job when their `acceptance_digest` or `order_digest` is equal. A reader shows this number beside the number of jobs. A person without observations is unknown and not bad.

**TRD-039.** A `wwap.attestation` record, version 1, states totals over many jobs: `attestation_id`, `issuer`, `subject`, `criterion` (digest), `period_start`, `period_end`, `claims` (each with `name`, `unit`, `exponent`, `count` and `out_of`, which can be null), `unresolved` (how many jobs of the period have no result), `population` (the digest of the rule that says which jobs were counted), `issued_at`, `expires_at` (or null) and signatures. `unit` is `job`, `person`, `hour`, `item`, an absolute URI, or for money the `asset_id`. A claim is about money exactly when `exponent` is not null. Then `unit` is the `asset_id` and `exponent` is that of WIR-007. A claim whose `unit` and `exponent` do not fit each other, including an unknown word without an `exponent`, is refused with `BINDING_MISMATCH`. A reader that cannot tell whether two totals cover the same jobs relies on the larger one and never adds them.

An attestation can also state a permission or qualification that holds for a time, such as a licence to nurse. Then `criterion` is the digest of the rule that grants it, `period_start` and `period_end` are the time for which it holds, and `expires_at` equals `period_end`. `claims` has one entry with `unit` `person`, `count` `"1"` and `out_of` null, `unresolved` is `"0"`, and `population` equals `criterion`. An attestation that does not keep this form for a permission is refused with `BINDING_MISMATCH`. A reader decides by `issuer`, `criterion` and the period, never by the text in `name`, and reports the check as `current`, `as-of` or `refused` under section 5.3 of Core. The issuer ends it early with a notice of kind `withdrawn`. From then on a reader refuses it with `NOT_CURRENT`.

The subject shows such records to one reader with a `wwap.presentation` record, version 1: `issuer` (the subject), `audience`, `nonce` (an identifier that the reader chose, such as the `request_id` of its request or the `quote_id` of its quote), `records` (digests, sorted), `issued_at`, `expires_at` at most 600 seconds later, and signatures. A presentation that names another audience or nonce, or lists a record that is missing or about another subject, is refused with `BINDING_MISMATCH`. Without it, a reader knows only that the records exist, not that the person who sent them is their subject. The subject chooses what to show, and a reader MAY ask what is missing. A provider answers a request with the presentation and the shown records in `with` of its reply, and a caller sends them in `with` beside its acceptance. In every other case they travel with Submit.

**TRD-030.** A `wwap.trial` record, version 1, lets a newcomer prove skill on a paid first job. It has `trial_id`, `order_digest`, `worker`, `caller`, `underwriter`, `evaluator`, `max_loss` (money), `criterion`, `worker_pay_on_fail` (money), `worker_owes_on_fail` (money), `issued_at`, `expires_at`, and the signatures of the underwriter and the worker. WIR-016 applies to each of the two separately, and a signature by anyone else makes the record invalid. The evaluator MUST NOT be the worker, the caller or the underwriter.

*The work order* is the order that `order_digest` names. In it the worker's pay is two slices, and neither of them depends on another slice. The first is `worker_pay_on_fail`, is released when the work is `delivered` and has `if_silent` `release`. The second is the rest, is released when it is `approved` and has `if_silent` `return`. The evaluator states both events. The order has an arbiter who is none of the worker, the caller, the underwriter and the evaluator and whom the caller named (TRD-051), an `object_within_seconds` of at least 172,800 and `if_undecided` `payee`. In this way a silent or lying buyer alone cannot take the newcomer's sure pay. Two risks remain. A worker for whom the evaluator stated `not-met` is paid when it opens a dispute and the arbiter stays silent. The arbiter of a trial is therefore one that the caller knows to answer. A buyer that is its own arbiter can take the sure pay, and the cover too. Before the worker and the underwriter sign the trial, their software MUST show this and what the arbiter stated, also about the underwriter. `worker_pay_on_fail` MUST NOT be more than `max_loss`. A trial or a work order that breaks one of these rules is refused with `BINDING_MISMATCH`. The evaluator MUST have agreed to the order under TRD-008 before the caller accepts.

*The cover* is a hold of `max_loss` at the `record_keeper` of the work order. Its `subject` is the digest of the trial, and it supports this one trial. The signed trial is the order of the underwriter to set this money aside. The cover MUST exist before the caller accepts the work order, and one that is no longer `confirmed` is refused with `NOT_CURRENT`. When the second slice becomes final, the record keeper decides the cover in the same step. It is released to the caller when that slice ended as `not-met` by an event of the evaluator or a decision of an arbiter. It returns to the underwriter when the slice ended in any other way, such as silence, a settlement or a dispute that nobody decided, or when the order has no `confirmed` hold at its `confirm_by`. Its `until` is `confirm_by` of the work order until that order is confirmed, and afterwards the `until` of the second slice. An evaluator that has no result states no event for the second slice. The record keeper gives every dispute that stops the second slice to the underwriter too, who can answer it like the payee of a stopped slice (TRD-044).

After the last slice the evaluator MUST sign an observation about the order, for a failed trial in the same way as for a passed one.

`worker_owes_on_fail` is a debt of the worker to the underwriter, once, and never more than `worker_pay_on_fail`. It is the only claim that a failed trial creates.

## 6. Funding something together

**TRD-031.** A `wwap.funding-round` record, version 1, has `round_id`, `issuer` (the steward), `purpose` (content), `count_asset`, `rates`, `minimum` (string), `closes_at`, `decide_by`, `give_up_at`, `decider`, `record_keepers`, `issued_at` and signatures. The three instants follow each other in this order. A round whose three instants do not follow each other in this order is refused with `BINDING_MISMATCH`. `rates` lists every other asset that counts, sorted by `asset_id`: `asset_id`, `exponent`, `numerator` and `denominator`, which are counters above zero.

A `wwap.pledge` record, version 1, has `pledge_id`, `round_digest`, `issuer` (the giver), `amount` (money), `counted` (string, in the count asset), `hold_digest`, `issued_at` and signatures. `counted` MUST equal the amount when it is in the count asset, and otherwise `floor(amount * numerator / denominator)`. An asset without a rate does not count. The hold names the round in `subject`, supports one pledge and is `confirmed` from its first revision, so the giver cannot close it. Its `until` is `give_up_at`, which WIR-057 can move.

**TRD-032.** A pledge counts only when a listed record keeper holds the money before `closes_at` and `counted` follows the rule of TRD-031. Of the pledges that name the same hold, only the one with the lowest digest counts. The decider signs one `wwap.funding-result` record, version 1: `round_digest`, `issuer`, `result` (`met` or `not-met`), `counted_total`, `pledges` (digests, sorted) and `recorded_at`, which MUST be before `decide_by`. The result is `met` when the sum of the counted amounts is at least `minimum`. The decider sends the result to every listed record keeper. On `met`, each hold of a listed pledge is released to the steward under the purpose, and every other one is returned. On `not-met`, each record keeper returns the money in the original asset.

A record keeper that has no result at `decide_by` asks the decider and the other listed record keepers. If it still has none at `give_up_at`, it returns the money. A funding result that arrives after the money has returned changes nothing and is answered with the current hold. A record keeper that is cut off for so long can therefore return its part although others have released theirs. The software of a giver MUST show this when a round lists more than one record keeper. A pledge gives no interest, no vote and no refund after `met` unless the purpose says so.

Someone who wants to give a small part of idle money to a common fund again and again needs no record for it. The agent of the owner calculates the amount and buys it from the fund as an ordinary purchase whose payee has the role `commons`. The owner can change or stop this at any time, and no record keeper has to know the formula.

## 7. Help for a person who cannot sign

**TRD-033.** A `wwap.assisted-action` record, version 1, lets a person act without a device, an account or a key. It has `action_id`, `recorder`, `case_reference`, `action` (`request`, `choose`, `decline`, `acknowledge` or `complain`), `statement` (as it was read back), `language`, `channel` (`visit`, `phone`, `paper`, `video`, `message` or an absolute URI), `read_back` (boolean), `second_observer` (or null), `follow_up_by`, `objection_contact`, `recorded_at` and the signature of the recorder.

**TRD-034.** The recorder signs as the recorder and never as the person. The record MUST NOT spend the person's own money, give up a claim, appoint a representative or allow publication. A provider that is paid for a service MUST NOT be the only recorder of its delivery. A `second_observer` counts only with a notice of kind `confirmed` about this record, signed by that identity. The recorder sends it the record for this. Without such a notice, someone else follows up before `follow_up_by`, which is always set. The records are private to the case.

**TRD-048.** The recorder leaves the person a copy with the case reference, the name of the party that pays and the `objection_contact`, on paper if the person has no device. The objection contact is neither the recorder nor a payee of the order. The recorder of a `complain` sends it without delay to the caller of the order that was placed for the case. The caller keeps the case reference with the order, and MUST open a dispute under TRD-015 before the money moves or tell the objection contact why it does not. Such an order has an arbiter and an `object_within_seconds` of at least 172,800, and every slice has `if_silent` `return`, because a release by silence leaves no time for an objection. An order for such a case that breaks one of these rules is refused with `BINDING_MISMATCH`.

## 8. Profiles and conformance

| Profile | Sections |
| --- | --- |
| `wwap:publication/1` | 1 |
| `wwap:order-caller/1`, `wwap:order-seller/1`, `wwap:record-keeper/1` | 2 |
| `wwap:set-off/1` | 3 |
| `wwap:offline-payment/1` | 4 |
| `wwap:reputation/1` | 5 |
| `wwap:funding-round/1` | 6 |
| `wwap:assisted-action/1` | 7 |

**TRD-041.** Records of this document travel with the operation Submit of WIR-043 to the party that has to act on them. The reply contains the current record of that party, such as the hold with its receipt.

| Record | Goes to |
| --- | --- |
| An order without an acceptance, with the request and the consents that exist in `with` | Everyone whose consent is missing, the arbiter first. The reply is the consent |
| An order, with the quote, the acceptance and every consent in `with` | The record keeper |
| An event, a dispute, an answer to it, a decision, a settlement, a payment, an allowance signed by its owner, an offline payment | The record keeper |
| A trial, with the work order in `with` | The record keeper of the work order, the caller and the evaluator |
| A clearing proposal, a clearing decision | Each party |
| A consent to a clearing proposal, a pledge | The decider |
| An allowance with both signatures | Its owner and its holder |
| A funding result | Every listed record keeper |
| An observation, an attestation | Its subject |
| An assisted action | The second observer, and the caller of the order when the action is `complain` |
| A notice | Every party that the issuer knows to hold the subject |
| A payment from outside, taken back or sent out (WIR-059) | The owner of the balance |

Records of [WWAP Market](market.md) go where its section 6 says.

**TRD-035.** A claim follows WIR-049 with the version of this document and the digest of its vectors. Every money rule here also applies to units without value, so a new implementation SHOULD be tried with `test:credit` first.

## 9. Security considerations

- **The record keeper** can steal, fail or be forced to act. Choose it before buying, prefer several independent members under [WWAP Ledger](ledger.md) and keep single holds small. A fork of its identity stops every hold that it keeps, and no rule repairs that without a person.
- **The arbiter and the person who states an event** decide where money goes. A party MUST be told when the person who states an event is the caller or a payee.
- **A second name of one side as arbiter.** Nobody can see that two identities have one owner. A seller that brings its own arbiter can judge itself. So can a caller whose list holds only names of its own: with `if_undecided` `caller` it then keeps the goods and gets the money back by silence. An arbiter that works for one side cannot be made safe by any rule about the hold. The caller is protected by its own list (TRD-051), and the seller by its right to take no name that it does not know. The list protects only as much as the caller knows about the names in it. A list that many callers copy from one place gives the owner of that place the choice.
- **A true stranger can still favour one side.** An arbiter that wants the next order can lean towards whoever brings it work. `orders` and `relations` show this only when the arbiter tells the truth. A bribe is not visible at all. An honest arbiter that comes to belong to one side after the money is held has to stop, and its silence can help that side.
- **Silence of the arbiter** is worth as much as a decision to whoever gains by it. Before you accept, ask who gains when the arbiter says nothing, and who when nobody says anything.
- **Collusion.** A maker, a buyer and an evaluator can invent jobs together. Observations show who said what, so a reader can discount a closed group. They do not detect every such group.
- **Money from outside** can be taken back after it paid for something. Whoever is paid from a hold keeps the money, and the record keeper carries what its customer does not have to cover. Ask before you buy how it covers this. A record keeper that lends without a limit can fail, and then everybody who has money there loses. It can also refuse every payment out. The owner then keeps the balance and has a signed refusal, and nothing here forces the money out.
- **Offline payment** always carries the risk of double use. The ceiling limits the loss of the owner. A payee can count on it only when the allowance names that payee.
- **Clearing** reveals debts to the other members of the proposal. Use groups that already know each other, or a checker that all of them accept.
- **Law.** Holding money for others, lending, clearing, underwriting and deciding the disputes of consumers are regulated in many places. This document defines messages. It gives nobody a licence.
