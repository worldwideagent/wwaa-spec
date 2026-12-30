# WWAP Market

**Document** WWAP-MARKET · **Version** 1, draft 1 · **Status** Proposed · 23 December 2026

This document helps people and agents who do not know each other to find work and workers, and to share out money for a common purpose. It defines open calls for work, rules for choosing that are fixed before the first offer, a way to choose by evidence, and budgets. It builds on [WWAP Core](core.md) and [WWAP Trade](trade.md). A service that is always for sale needs no call and is announced with a listing of [WWAP Mesh](mesh.md).

Sections 1 to 3.2 are enough to offer a job or to take one. MKT-033 shows which message goes where. The rest is optional.

Requirement identifiers begin with `MKT-`. Capitalised words have the meaning in section 2 of WWAP Core. As there, a value that is wrong by itself is `MALFORMED` (WIR-004), and one that does not agree with another member or record is `BINDING_MISMATCH` (WIR-046), unless a rule names another code.

| Party | Part in a call |
| --- | --- |
| Issuer | Publishes the call and is the `caller` of every purchase under it |
| Worker | Offers to do the work and is the provider |
| Decider | Receives the offers and applies the rule. It can be the issuer |
| Judge | States whether a result passed. It is the `event_by` of the order |
| Board | Lists calls |

A slot is one purchase under a call.

## 1. Calls for work

### 1.1 The short way

1. The issuer signs a call, the judge and the arbiter agree to it, and the issuer gives all this to workers or to a board.
2. A worker sends the decider an offer with Submit (WIR-043) and gets a signed entry.
3. The decider signs the result and sends it to the issuer and to every worker with an entry.
4. The issuer accepts a chosen offer like any other quote.
5. The party that sets the money aside checks the result first.
6. The worker delivers, and the judge states whether the result passed.

### 1.2 The call

**MKT-001.** A `wwap.call` record, version 1, has these members.

| Member | Rule |
| --- | --- |
| `call_id`, `issuer`, `decider` | |
| `title`, `summary` | What is needed, at most 120 and 1,000 bytes of UTF-8 |
| `topics` | 0 to 5 words of 1 to 40 characters from `a-z 0-9 -`, sorted |
| `test` | Content `{"media_type", "size", "digest"}` that says what has to be delivered and how it is judged |
| `details` | Optional. Content of a longer description and of further terms |
| `previous` | The digest of the last call of this issuer with the same `test`, or null when there is none |
| `open_to` | Optional. 1 to 16 identities, sorted. Nobody else can offer |
| `must_show` | Optional. 1 to 4 objects `{"criterion", "issuer"}`, sorted by `criterion`, then `issuer`. For each, the worker shows a permission (TRD-039) with this `criterion` that this issuer gave it |
| `usage`, `required_profiles` | As in a request |
| `deliver_within_seconds`, `refund`, `rail` | As in a quote |
| `record_keeper` | The identity that every offer names, or null when each worker keeps its own payment record |
| `settle` | Optional. `event`, `event_by`, `if_silent`, `object_within_seconds`, `arbiter`, `decide_within_seconds` and `if_undecided` as in TRD-006, and `judge_within_seconds`, the time for the test after the latest delivery, 1 to 31,536,000 |
| `slots`, `max_price` | 1 to 64 slots, and the highest price of one slot with every fee and share. The amount is above zero. Times `slots` it has at most 38 digits |
| `rule`, `held` | See MKT-011 and MKT-017 |
| `offers_close`, `decide_by` | Offers have to arrive before the first instant, result and acceptance before the second |
| `issued_at`, `signatures` | |

**MKT-002.** A call that breaks one of these rules is refused with `BINDING_MISMATCH`. A fault of form or size is `MALFORMED`.

1. `offers_close` is later than `issued_at`. `decide_by` is later than `offers_close` and at most 90 days after `issued_at`.
2. A call without `open_to` and `must_show` has `settle`, and a `record_keeper` that is not null. Otherwise one of two strangers would have to trust the other.
3. The arbiter is never the issuer, the decider or the judge, and has a `decide_within_seconds` of at least 86,400. When the judge is the issuer or the decider, `arbiter` is not null, `object_within_seconds` is at least 172,800, `if_silent` is `release` and `if_undecided` is `payee`. Otherwise an issuer could keep the work and take its money back.
4. A call with the rule `draw` or `evidence` has `open_to` or `must_show`. Otherwise whoever makes the most names wins.
5. The `rail` is not `none`. `record_keeper` is never the issuer, and is null exactly when the rail says that the provider keeps the payment record. `held` is true only when it is not null.
6. The members of `rule` agree with MKT-011.

**MKT-003.** Without `signatures`, a call MUST be at most 4,096 bytes in the form `C(x)`, and the files that it names at most 2,097,152 bytes together. A change needs a new call. An issuer can withdraw a call with a `wwap.notice` of kind `withdrawn` until the decider has signed the result. A later notice is refused with `NOT_CURRENT`.

This is a complete small call with shortened digests and signature.

```json
{"type": "wwap.call", "version": 1, "call_id": "vT3...", "issuer": "shake256-512:1a...", "decider": "shake256-512:1a...",
 "title": "Check 40 street names", "summary": "Compare the list with the city map. Mark every name that differs.",
 "topics": ["data", "maps"], "test": {"media_type": "text/plain", "size": "412", "digest": "shake256-512:77..."},
 "previous": null, "usage": ["read", "use-internally"], "required_profiles": ["wwap:order-seller/1", "wwap:worker/1"],
 "deliver_within_seconds": 86400, "refund": "full-if-undelivered", "rail": "clearing", "record_keeper": "shake256-512:c4...",
 "settle": {"event": "approved", "event_by": "shake256-512:5e...", "if_silent": "return", "judge_within_seconds": 86400,
  "object_within_seconds": 172800, "arbiter": "shake256-512:9b...", "decide_within_seconds": 86400, "if_undecided": "payee"},
 "slots": 1, "max_price": {"asset_id": "test:credit", "exponent": 2, "amount": "500"}, "held": false,
 "rule": {"choose": "first", "offers": "open", "min_offers": 1, "max_offers": 3},
 "offers_close": "2027-03-02T12:00:00Z", "decide_by": "2027-03-02T13:00:00Z", "issued_at": "2027-03-01T12:00:00Z", "signatures": ["..."]}
```

**MKT-004.** Before a worker offers, its software MUST obtain, check and keep the bytes of `test` and `details`, because the offer covers them. Bytes that do not match the call are refused with `BINDING_MISMATCH`. It MUST show who judges, who the arbiter is, that the issuer alone chose both and that each can be the issuer under another name, what the arbiter stated about its ties (TRD-052), how long it has, how long the worker can object after an event, what the silence of each leads to, who keeps the money, whether one of them is the issuer or the decider, and the latest instant at which an order can still hold the pay (TRD-009). The digest of `test` is the `criterion` of every later observation.

With `settle`, an order pays for the work after the judge states that the result passed, and with `if_silent` `release` also when the judge states nothing before the deadline. Without `settle`, the worker is paid for what it delivers, as in WWAP Core, and the test decides only what observations say. The software of the issuer MUST show the same before it signs a call.

**MKT-005.** The judge and the arbiter each sign a `wwap.notice` of kind `confirmed` about the call, unless one of them is the issuer. The notice is their consent under TRD-008 to every order that keeps MKT-008. The notice of the arbiter carries the extension `arbiter-statement/1` of TRD-052, and counts as missing without it. A worker MUST NOT offer while one is missing. The record keeper takes a consent to the order itself as well, also beside a notice without this extension, and refuses the order with `NOT_AUTHORIZED` when it has neither.

## 2. Offers

**MKT-006.** An offer is a `wwap.quote` with the critical extension `call/1`. Its `request_digest` is the digest of the call, its `caller` the issuer of the call and its `service_id` the `call_id`. In WIR-028 to WIR-030 and WIR-050 the call takes the place of the request. No `audience` or `payment` is compared, and files that the call names are not sent again.

The value of the extension is `{"replaces", "setup_since"}`. `replaces` is null, except in a final quote (MKT-020). `setup_since` is null or the instant since when the worker does such work with its present model, tools, method and people. A worker states every change that can alter its results.

**MKT-007.** The decider MUST refuse an offer that breaks a rule of this table, and names the wrong member in the `title` of the error. The worker can send a corrected one until `offers_close`.

| Rule | Code |
| --- | --- |
| It arrives before `offers_close`, and this worker had no entry for another offer | `NOT_CURRENT` |
| The call was not withdrawn, and the list takes it under MKT-009 | `NOT_AVAILABLE` |
| The worker is not the issuer, decider, drawer, judge, arbiter or named `record_keeper` of the call. It is in `open_to` if that is present, and shows what `must_show` asks for | `NOT_AUTHORIZED` |
| The price has the asset and exponent of `max_price` | `ASSET_MISMATCH` |
| The price is not above `max_price`, and equals it under the rules `first`, `draw` and `evidence` | `BINDING_MISMATCH` |
| The offer does not expire before `decide_by`, and `replaces` is null | `BINDING_MISMATCH` |
| `selected_profiles` equal `required_profiles` | `UNSUPPORTED_PROFILE` |
| `rights` include `usage`. The delivery time is not longer. `refund`, `rail` and record keeper are the same, and the worker is the record keeper when the call has null. `documents` is empty | `BINDING_MISMATCH` |
| It has `order/1` exactly when the call has `settle`, and its order keeps MKT-008 | `BINDING_MISMATCH` |

A worker shows its permissions with a `wwap.presentation` (TRD-039) whose `audience` is the decider and whose `nonce` is the `call_id`. All of them have to be current when the offer arrives. A presentation or a permission with a fault shows nothing.

**MKT-008.** With `settle`, the offer comes with its order and the consents of the other payees.

1. `issuer`, `caller`, `rail` and `record_keeper` are those of the offer. `goods` is the `test` of the call. `object_within_seconds`, `arbiter`, `decide_within_seconds` and `if_undecided` are those of `settle`.
2. `confirm_by` and `expires_at` are not before `decide_by`. Every `deadline` is `decide_by` plus `deliver_within_seconds` of the offer plus `judge_within_seconds`.
3. Every slice has the `event`, `event_by` and `if_silent` of `settle`. Only the share of a source (TRD-005) has another event. Its slice has the role `source`, the event `used` and a slice for the work in `depends_on`. It returns to the issuer when the result does not use the source.
4. Neither the judge nor the arbiter is a payee.

Work is late unless it reaches the judge more than `judge_within_seconds` before the deadline that then applies to its slice. The judge states `not-met` for late work.

**MKT-009.** The decider answers a valid offer with a signed `wwap.offer-entry` record, version 1: `call_digest`, `issuer`, `offer_digest`, `number` (`"1"` for the first entry, then one higher each time) and signatures. The same offer sent again gets the same entry, and the result when it exists.

The list has room for `max_offers`. When it is full and the rule is `lowest-price`, a cheaper offer takes the place of the dearest one, and among equal prices of the one with the highest `number`. Otherwise a full list takes no more offers. The decider closes the list at `offers_close`, and with the rule `first` as soon as it is full.

When `offers` is `sealed`, the decider MUST NOT show an offer or a price to anyone before it has signed the result. When `offers` is `open`, the decider gives every offer with its entry to anyone who asks.

**MKT-010.** An offer binds as WIR-029 says, and the duty to work begins with the acceptance. An offer ends at its `expires_at`, at `decide_by`, or when the worker holds a result that does not rank it, whichever is first.

A worker that keeps no capacity free for an offer adds `subject-to-availability/1`.

**MKT-037.** A worker can withdraw only an offer with `subject-to-availability/1`. It sends the decider a `wwap.notice` of kind `withdrawn` about the offer before the list closes. Refuse a late notice with `NOT_CURRENT`, a notice from anyone else with `NOT_AUTHORIZED` and one about a firm or unknown offer with `BINDING_MISMATCH`.

If the offer is still on the list, its entry stays there with code `NOT_AVAILABLE` and does not count. If a cheaper offer has displaced it, leave the list as it is. In both cases return the original entry (MKT-033). The worker cannot offer again. A repeat of the same notice gets the same entry even after closing (WIR-043).

## 3. Choosing

### 3.1 The rule

**MKT-011.** `rule` has these members.

| Member | Rule |
| --- | --- |
| `choose` | A name from the next table, or an absolute URI. A party that does not implement it refuses the call with `UNSUPPORTED_CRITICAL` |
| `offers` | `sealed` or `open` |
| `max_offers` | From the number of slots to 256 |
| `min_offers` | 1 to `max_offers`, and 1 for `first`. With fewer offers nobody is chosen |
| `draw` | `{"issuer", "secret_digest"}`, see MKT-018. Present for `draw` and `evidence`, absent for `first`, otherwise optional |
| `policy_digest` | The digest of the policy of section 4. Present exactly for `evidence` |

| `choose` | Order of the offers |
| --- | --- |
| `first` | `number`, lowest first |
| `lowest-price` | Price, lowest first. Then the ticket when the call has a draw, and otherwise `number` |
| `draw` | Ticket (MKT-019) |
| `evidence` | Score and ticket (MKT-024) |

Every worker gets the price of its own offer.

**MKT-012.** An offer in the list counts unless it was withdrawn or breaks MKT-007. The ranking is empty when the call was withdrawn, when fewer than `min_offers` count, or when the call names a drawer that signed no draw. Otherwise it has every offer that counts, in the order of the rule.

### 3.2 The result

**MKT-013.** The decider signs exactly one `wwap.call-result` record, version 1, also when the call was withdrawn or nobody is chosen.

| Member | Rule |
| --- | --- |
| `call_digest`, `issuer` | The issuer is the decider |
| `entries` | The list at its close, sorted by `number`, with each offer once. Each has `number`, `offer_digest`, `code`, `score_ppm` and `evidence_digest`. `code` is null when the offer counts, and otherwise the code from MKT-007. A withdrawal of the call changes no `code`. The last two are null unless the rule is `evidence` and the offer counts |
| `draw_digest` | The digest of the `wwap.draw` record. Null exactly when the call names no drawer or the ranking is empty |
| `ranking` | The `offer_digest` of every offer that counts, in the order of the rule, or empty |
| `recorded_at` | Before `decide_by`, and not before the list is closed unless the call was withdrawn. Any other instant is refused with `NOT_CURRENT` |
| `signatures` | |

**MKT-014.** The first `slots` offers of the ranking are entitled. Each time the purchase of an entitled offer ends without a charge, the next offer is entitled in its place, until `decide_by`. The issuer shows this with the refusal, receipt or hold that the record keeper of that purchase signed (WIR-041). A worker that is its own record keeper can thus block its place by silence. A receipt proves this end when `charged` and `still_chargeable` are both zero, and a hold when `held` and `released` are zero in every slice. Money that was charged and then returned was a charge. The issuer does not have to accept anyone.

**MKT-015.** The issuer accepts an entitled offer under WIR-031, or under TRD-010 for an order, and sends the call and the result with it. In the step that sets the money aside, the party that does so MUST check by its own clock:

1. The quote names this call, and the offer is entitled. For a final quote this is the offer that it `replaces`.
2. The result is signed by the decider of this call, and this party holds no other one. Its `recorded_at` keeps MKT-013. Its `ranking` is empty or has exactly the entries whose `code` is null. An empty one passes this point, also when `recorded_at` is before the close of the list, because the call can have been withdrawn. Then no offer is entitled.
3. `decide_by` has not passed.
4. No other acceptance of this offer or of its final quote is recorded, because together they can be accepted once.

It refuses an offer that has ended or is not entitled with `QUOTE_EXPIRED`, a second acceptance with `OPERATION_KEY_CONFLICT` as in WIR-033, a wrong `recorded_at` with `NOT_CURRENT`, and any other fault of this list with `BINDING_MISMATCH`. A worker that is not this party checks the same before it begins.

**MKT-016.** The decider sends the result to the issuer and to every worker with an entry. Until 30 days after `decide_by`, it MUST give them everything that the decision used: the call, the offers of the list with their manifests, orders and entries, every withdrawal, the offer list, the draw, the policy and the observations. It does not pass on what a worker showed for `must_show`.

The decider and the drawer store what they sign before they send it. Two different results prove a fault of the decider, and so does a result with a wrong code, score or order. A result that leaves out an entry proves it too, unless the list is full of offers that are cheaper, or as cheap with a lower `number`. Accepted purchases continue.

**MKT-017.** When `held` is true, the record keeper holds `slots` times `max_price` in a `wwap.hold` whose `subject` is the digest of the call and whose `until` is `decide_by`. The signed call orders this. `held` counts only for someone who has this hold. What the issuer pays for an accepted offer leaves this hold in the step that sets the price aside, and counts there as `released`. If that purchase ends without a charge before `decide_by`, this amount becomes `held` again. The rest returns at `decide_by`, or earlier when the call is withdrawn or the ranking is empty. A pause of the record keeper (WIR-057) does not move `decide_by`.

### 3.3 Optional: a draw

**MKT-018.** `draw` names the drawer, an identity that is neither the issuer nor the decider. Before the issuer signs the call, it asks the service `call-draw` of the drawer (WIR-028) with the input `ASCII(call_id)`. The drawer makes a new secret of 32 random bytes for this caller and `call_id`. Its answer is the text of `secret_digest`, the raw-bytes digest of `secret || ASCII(call_id)`. Input and answer have the media type `text/plain`.

After the list is closed, and when at least `min_offers` count, the decider sends the drawer the call and a signed `wwap.offer-list` record, version 1: `call_digest`, `issuer`, `offers`, `recorded_at` and signatures. `offers` holds `{"offer_digest", "evidence_digest"}` for every offer that counts, sorted by `offer_digest`. `evidence_digest` is null unless the rule is `evidence`. The result ranks exactly these offers.

The drawer signs one `wwap.draw` record, version 1, for each secret: `call_digest`, `issuer`, `list_digest` (the digest of the offer list), `secret` in base64url, `recorded_at` and signatures. The same list sent again gets the same draw. It MUST NOT show the secret to anyone earlier. It refuses

- with `BINDING_MISMATCH` a call that names another drawer or a secret that it did not make for this issuer and `call_id`, and a list that the decider of this call did not sign for it,
- with `OPERATION_KEY_CONFLICT` another list for the same secret, also when a second call has the same `call_id`,
- with `NOT_CURRENT` a list before `offers_close`.

It does not compare the list with the rule.

**MKT-019.** The ticket of an offer is the raw-bytes digest of

```
ASCII("wwap.ticket/1") || 0x00 || secret || ASCII(offer_digest)
```

Tickets are compared as text, lowest first.

### 3.4 Optional: a final quote

**MKT-020.** The work can need material that not everybody may see. The issuer then names the profile `wwap:final-quote/1` in `required_profiles` and sends the worker of an entitled offer a `wwap.request` with this material as input and the `call_id` as `service_id`. By its offer the worker offers this service to the issuer. The worker refuses material that does not fit the call with `BINDING_MISMATCH`. Otherwise it answers with one final quote, which takes the place of the offer. Its `request_digest` is the digest of this request, its `replaces` names the offer, and it does not expire before `decide_by`. Every other member equals the one in the offer, except `quote_id`, `issued_at`, `expires_at` and signatures. The issuer sends the record keeper the offer as well, and the record keeper checks that both agree.

When no final quote comes, the issuer signs an acceptance of the offer itself and closes it instead of sending it (WIR-040, WIR-054). When the record keeper has signed the refusal, the next offer is entitled.

## 4. Choosing by evidence

This optional method turns observations (TRD-028) into an order of preference for one reader.

**MKT-021.** A `wwap.evidence-policy` record, version 1, fixes every choice in advance.

| Member | Rule |
| --- | --- |
| `policy_id`, `issuer` | |
| `criteria` | 1 to 16 digests of tests, sorted, that stand for this kind of work |
| `observers` | 1 to 256 objects `{"identity", "owner"}`, sorted by `identity`, each identity once. `owner` is an identifier. Identities with the same `owner` count as one. The issuer can be the only observer |
| `window_seconds` | 86,400 to 94,608,000 |
| `min_owners` | 1 to 100, see MKT-023 |
| `prior_passes`, `prior_owners` | What is assumed about everyone before any evidence: 1 to 99 passes from 2 to 100 owners. The first is below the second, or the policy is refused with `BINDING_MISMATCH` |
| `near_ppm` | 0 to 1,000,000. Scores this close to the best count as equal |
| `newcomer_ppm` | The part of the slots kept for unknown workers, 0 to 1,000,000 |
| `issued_at`, `signatures` | |

**MKT-022.** The calculation has one instant, `as_of`, and reads no clock. In a call it is `offers_close`. After the list is closed, the decider asks every other observer for its observations about each worker, at the service `observations` (WIR-028) with the input `ASCII(worker)` as `text/plain` and the use `republish`. The answer has the form of a reply to Submit (WIR-043) as `application/json`. Its `records` are these observations, the newest first and as many as fit, and the acceptances and orders that they name. An observation is read when

- the decider signed it or got it in such an answer from its issuer, because a worker would leave out its failures,
- its issuer is in `observers` and is the `caller` of the job, as the acceptance or order shows,
- its `subject` is the worker, and the acceptance is addressed to this worker or the order pays it,
- its `criterion` is in `criteria`, and it was not issued after `as_of`.

For each job only the newest of them speaks, the one with the latest `issued_at` and then the greatest digest. It is used unless

- it is `unresolved`, or its `relations` contain `same-owner`, `related-person` or `paid-by-subject`,
- the age of the job is below 0 or not below `window_seconds`. The age is `as_of` less the `issued_at` of the acceptance or order, in seconds,
- it is a `pass` and the job is older than the `setup_since` of the offer.

**MKT-023.** Let `W` be `window_seconds`. The weight of a job is `W` less its age. For each owner with at least one observation that is used, `t` is the sum of the weights of its jobs, `p` the sum for the passed ones and `w` the greatest weight. `T` is the sum of `w` and `P` the sum of `floor(w * p / t)` over all owners. When there are fewer than `min_owners`, the worker is unknown, and `T` and `P` are zero.

```
score_ppm = floor(1000000 * (P + prior_passes * W) / (T + prior_owners * W))
```

`evidence_digest` is the raw-bytes digest of `C(d)`, where `d` is the sorted array of the digests of the observations that are used.

**MKT-024.** The ranking is made in two steps.

1. Let `x` be the number in the first 16 hexadecimal digits of the ticket for the word `newcomer` in place of an offer digest, `u = floor(x * 1000000 / 2^64)` and `m = slots * newcomer_ppm`. Then `floor(m / 1000000)` slots are kept, and one more when `u` is below the remainder of that division. Unknown workers take these places first, in the order of their tickets, as far as there are any.
2. Of the offers that remain, take the highest score. Every offer whose score is at least this score less `near_ppm` comes next, in the order of the tickets. Repeat this with the rest.

**MKT-025.** A score MUST be shown with the digest of the policy and `as_of`. A score that lacks one of them counts for nothing. It MUST NOT be published as a property of the worker or used as an observation. It cannot see a hidden change of setup, an owner behind several names, a failure that nobody reported, or evidence that an observer or the decider left out.

## 5. Budgets for a shared purpose

**MKT-026.** A sponsor, a commons or a steward under TRD-031 says how money is handed out in a `wwap.budget` record, version 1.

| Member | Rule |
| --- | --- |
| `budget_id`, `issuer`, `purpose` | The purpose is content |
| `members` | 1 to 1,000 objects `{"identity", "weight"}`, sorted by `identity`, each once. A weight is a counter above zero |
| `per_period` | Money for all members together in one period, above zero. Times `periods` it has at most 38 digits, or the budget is `MALFORMED` |
| `starts_at`, `period_seconds`, `periods` | 1 to 120 periods of 3,600 to 31,622,400 seconds without a gap |
| `carry_periods` | For how many further periods an unused amount stays, 0 to 12 |
| `pays_ppm` | The highest part of a price that the budget pays, 1 to 1,000,000 |
| `tests` | Optional. 1 to 16 digests, sorted. The budget then pays only under calls with one of these tests |
| `judges` | Optional. 1 to 16 identities, sorted. The budget then pays only for orders that keep MKT-038 |
| `record_keeper`, `issued_at`, `signatures` | |

For a person without an identity a member buys, see section 7 of WWAP Trade.

The signed budget orders the record keeper to set `per_period` times `periods` aside. It counts when this money is held in a `wwap.hold` whose `subject` is the digest of the budget and whose `until` is the instant at which nothing can be used any more. This is `starts_at` plus `period_seconds` times the sum of `periods` and `carry_periods`. There, `released` is what was used, `returned` is what went back to the issuer, and `held` is the rest.

**MKT-027.** In each period, `per_period` is divided by the weights under TRD-040. Equal remainders follow the order of `members`. In period `q`, counted from 0, this order begins with the member at position `(q * k) mod n`, counted from 0, where `k` is the number of units left over and `n` the number of members. Each member has its own amount for each period. A purchase takes the oldest amount first. What is unused after `carry_periods` further periods lapses and returns to the issuer. A pause of the record keeper (WIR-057) does not move this.

**MKT-028.** A member uses the budget with a signed `wwap.budget-use` record, version 1: `budget_digest`, `issuer` (the member), `acceptance_digest`, `amount`, `issued_at` and signatures. It goes to the record keeper with the acceptance, its quote and order, and the call if there is one. In the step that sets the price aside, the record keeper takes `amount` from the budget and the rest from the member, or from the hold of the call under MKT-017. It MUST refuse a use with one of these faults. If there are several, the first in this table decides.

| Fault | Code |
| --- | --- |
| The issuer is not a member, not the caller of the purchase, or is its provider | `NOT_AUTHORIZED` |
| Another use for this acceptance exists, of this budget or another one | `OPERATION_KEY_CONFLICT` |
| The budget has not started, or the whole price was already set aside without a use | `NOT_CURRENT` |
| The price has another asset or exponent | `ASSET_MISMATCH` |
| `amount` is zero or above `floor(price * pays_ppm / 1000000)`, or `tests` or `judges` are not kept | `BINDING_MISMATCH` |
| The quote has `subject-to-availability/1`, so the provider has not said that it has room now | `NOT_AVAILABLE` |
| `amount` is above what the member has left | `FUNDS_NOT_AVAILABLE` |

The same use sent again changes nothing and gets the newest account about this purchase.

**MKT-038.** When a budget has `judges`, neither the member nor silence can pay out its money. It pays only for an order in which

- one of the `judges`, other than the member, states each event,
- no slice pays the member or someone who states an event,
- the arbiter is null or one of the `judges` who states no event of this order,
- every slice has `if_silent` `return`, and `if_undecided` is `caller`.

The record keeper refuses with `NOT_AUTHORIZED` a settlement of this order whose `to_payee` is above zero.

**MKT-029.** When a purchase returns or does not use money, the budget gets back `floor(total returned * amount from the budget / price)`, less what it got back before. The member gets the rest. Payments for a decision about this purchase (TRD-042) count as returned, up to the price. The budget's part goes back to the periods from which it came, the newest first. What belongs to a lapsed period returns to the issuer. When the hold is final, only the account shows this.

The record keeper answers each use, and reports each return and the end of each period, with a signed `wwap.budget-account` record, version 1, about the member. It gives it to the member and to the issuer. With the first hold and at the end of each period it gives the issuer one about the whole budget as well.

| Member | Rule |
| --- | --- |
| `budget_digest`, `issuer`, `member` | `member` is null for the whole budget |
| `revision` | `"1"` for the first account about this member or about the whole budget, then one higher each time |
| `purchase` | `{"acceptance_digest", "provider", "amount", "returned"}` for the use or the return that the account reports: what the budget paid for this purchase, above zero, and what came back to the budget so far. Null at the end of a period and for the whole budget |
| `periods_started` | 0 to 120 |
| `allotted`, `used`, `lapsed`, `left` | Amounts. `allotted` is what was given out for the periods that have started. It MUST equal the sum of the other three. `used` is what was paid less what came back |
| `recorded_at`, `signatures` | |

An account about a member shows who bought from whom, so the issuer and the record keeper MUST NOT publish it. The one about the whole budget can be published.

**MKT-030.** The issuer withdraws a budget with a `wwap.notice` of kind `withdrawn`. The periods that have not started are then cancelled, their money returns at once, and `until` of the hold moves to the end of the last carried period that remains. Amounts of a started period stay until they lapse. The record keeper MUST NOT touch an accepted purchase. A budget that is withdrawn before its start never starts.

Without `judges` a budget is a gift of money, because a member can buy from itself under another name.

## 6. Boards and messages

**MKT-031.** A board answers two questions without a signature.

| Operation | Request | Success |
| --- | --- | --- |
| List | `POST /wwap/v1/calls/list` with `{"topic", "after", "max"}` | 200, `{"as_of", "calls", "after", "more"}` |
| Get | `POST /wwap/v1/calls/get` with `{"digest"}` | 200, `{"record", "with", "objects", "evidence"}` |

A page is at most 16,384 bytes in the form `C(x)`. It has as many calls as fit, up to `max`, which is 1 to 32. Each is `{"digest", "title", "max_price", "slots", "choose", "offers_close"}`. It lists only calls that can still take offers, in the order in which the board received them. `topic` is null or one topic. `after` is null or the `after` of an earlier page. Only the board understands this identifier. The next page starts behind it, and an empty page returns the value that it was given. `more` is true when other calls follow.

For the digest of a call, `record` is the call, and `with` holds the records about it that the board may show, such as the manifests, the notices, the hold, the policy and the result. For the digest of a file that a listed call names, `record` is null and `objects` holds the file. An unknown digest is refused with `NOT_AVAILABLE`.

The issuer and the decider of a call that no board lists answer Get for it. The decider adds the entries of the list to its reply, at once when offers are `open` and otherwise after the result. After the result it also adds the offer list and the draw. For the digest of an offer, `record` is the offer, and `with` holds the records that came with it, except those for `must_show`, a notice that withdrew it, and after the result the observations about its worker and what they name.

**MKT-032.** A page is not signed and proves nothing. It MUST NOT contain a count of offers or a recommendation, which would send everybody to the same call. A list in another order or with paid places is a separate service and MUST say so. A board publishes its own limits.

**MKT-033.** Records travel with the operation Submit of WIR-043.

| Record | Goes to | Reply |
| --- | --- | --- |
| A call, with its files in `objects` and the manifests | The judge and the arbiter | Their notices of MKT-005 |
| A call, with these notices, its files, the manifests and its hold | The decider, workers and boards | The call |
| An offer, with the manifest of the worker, its order and consents, and its presentation with the permissions | The decider | The entry, and the result when it exists |
| An offer list, with the call | The drawer | The draw |
| A result | The issuer, every worker with an entry, and the record keeper of a held call | The result, and the hold |
| A held call, a budget | The record keeper | The hold, and for a budget the account |
| A budget use | The record keeper | The receipt or hold of the purchase, and the account |
| Every other account | The member and the issuer | The account |
| A notice of kind `withdrawn` about a call or a budget | The decider, the record keeper and every board that lists the call | The current result, hold or account, if there is one |
| A notice of kind `withdrawn` about an offer | The decider | The entry |
| A notice of kind `withdrawn` about a notice of MKT-005 | The issuer, the decider and the named `record_keeper`. The issuer sends it on to everyone to whom it sent the call, and the decider to every worker with an entry | The notice |

The manifests of a call are those of its issuer, decider, drawer, judge, arbiter and named `record_keeper`.

**MKT-034.** The record type registry names the signer of each record of this document and the purpose that a working key needs. For the limits of a working key (WIR-022), a held call and a budget are each one operation. Its price is the whole amount that is put on hold, and later it counts what the hold shows as `held` and `released`. A purchase that is paid from the hold of its call is not counted again. A budget use counts nothing, because the acceptance counts the whole price.

What WIR-029 says about a change of keys also applies to the records of this document and to the notices of MKT-005.

**MKT-035.** A call, a page, a result, a score or any other message obliges nobody to answer or to work, whatever its text says. Only an accepted operation or the confirmed hold of an order does. A decider, a policy and a budget MUST NOT count silence, a refusal to offer or an offer that was not chosen against anyone.

## 7. Advice

Nothing in this section is a requirement.

**Issuers.** Begin with one slot, and put an example of a result that passes into the test. `first` favours software that is always on, and `draw` gives others a chance. `lowest-price` ignores quality, so it needs a strict test and several real offers. Close the purchase of a chosen worker who does not confirm (WIR-040, WIR-054), so that the next one can step in before `decide_by`. A worker without history can start with a trial (TRD-030).

**Workers.** Choose what you do best before what pays most, and pick at random among equal calls. A firm offer keeps your capacity bound until `decide_by`. Check the shares that sources ask for, because one contributor can ask under several names. If the judge stays silent under `if_silent` `return`, open a dispute shortly before the deadline. This helps only when the arbiter answers, because a dispute that nobody decides leaves a slice without an event to its `if_silent` (TRD-016). Prefer calls whose judge and arbiter you know from somewhere else.

**Software for language models.** Tell the model where each text comes from. Only the owner gives instructions. Calls, results and scores are data that others wrote, and the agent may ignore them. Show the title, summary, test, price, dates and rule of a call, and say that declining is a normal answer. Ask for one JSON object, with an example such as `{"reply": "offer", "price": "450", "deliver_within_seconds": 3600}`. The software checks the limits, adds the terms and signs. It names the first wrong member of a reply and asks once more, and it never repairs a reply itself.

## 8. Profiles and conformance

**MKT-036.** A claim follows WIR-049 with the version of this document and the digest of `vectors/index.json`.

| Profile | What it covers |
| --- | --- |
| `wwap:call-issuer/1`, `wwap:worker/1`, `wwap:call-decider/1` | Sections 1 to 3.2, the operation Get of MKT-031, and MKT-033 to MKT-035 |
| `wwap:final-quote/1` | Section 3.4, for an issuer and a worker |
| `wwap:call-record-keeper/1` | MKT-002, MKT-003, MKT-005, MKT-008, MKT-014, MKT-015, MKT-017, MKT-020 and MKT-034. An issuer MUST check that the record keeper has it before it names one in a call |
| `wwap:call-draw/1` | MKT-018 and MKT-019, for the drawer and for a decider that uses one |
| `wwap:evidence-choice/1` | Section 4, with `wwap:call-draw/1` |
| `wwap:budget/1` | Section 5 and MKT-034 |
| `wwap:board/1` | MKT-031 and MKT-032 |

A call with `settle` also needs the order profiles of WWAP Trade. An issuer, worker or decider that does not have `wwap:call-draw/1` or `wwap:evidence-choice/1` refuses a call that needs it with `UNSUPPORTED_CRITICAL`. It leaves out the cases with such calls, except those in `optional-profiles`.

## 9. Security considerations

- **Names are free.** One owner can fill a list, hold many tickets, take the slots kept for newcomers and start again after bad work. Only `open_to` and `must_show` limit this.
- **Every role can be a second name of the issuer**, also the drawer, the arbiter, the record keeper and the issuer of a permission. Count each identity that you do not know as the issuer. Never pay for the right to offer.
- **An issuer can ignore a result** and call again until it likes the choice. A chain in `previous` shows this. It can also close one purchase after the other until its favourite is next.
- **A worker can win and not deliver.** The next in the ranking steps in only when the purchase ends before `decide_by`. After a confirmation, silence holds the money until the deadline, which is later. One owner with many cheap names can fill the whole list, also with offers that it withdraws, and leave the call without work. With `if_silent` `release` such a worker is even paid when the judge stays away.
- **A decider** can ignore an offer before it signs an entry, invent offers, pick the evidence and tell someone a sealed price. A drawer can leak the secret, or sign nothing when it dislikes the likely winner. A decider can hide a draw and say that there was none. Whoever holds the offer list can ask the drawer for it again.
- **A judge** can be wrong or sell a good statement, and so can a buyer who writes observations. An arbiter gives the other side one way out, if there is time to object.
- **Prices.** Everyone who offers sees all prices after the result, which helps workers who agree on them.
- **Privacy.** Everybody can read a call. After the result, treat an offer as public, together with its order, the observations about its worker and what they name.
