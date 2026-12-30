# WWAP Ledger

**Document** WWAP-LEDGER · **Version** 1, draft 1 · **Status** Proposed · 23 December 2026

This document defines a book: a list of entries about money that has one history and is kept by several independent members. No single computer, key or company can move its money, and its history can be rebuilt from any peers that hold copies. A record keeper of [WWAP Core](core.md) or [WWAP Trade](trade.md) uses it when one party alone should not be trusted. To build it, only Core is needed, for payments between books also MSH-065 of [WWAP Mesh](mesh.md), for payments out TRD-050 of Trade, and for refunds TRD-042 of Trade.

Sections 1 to 14 are normative. Sections 15 to 19 are informative.

## 1. Scope

Each record keeper has its own book, and nobody else has to store it or agree on it. An entry which shows that units were retired gives nobody a right to create units, and this document has no rule for creating them. A book proves what its members recorded. It does not prove that money lies in a bank or that a member is honest.

## 2. Terms

BCP 14 words, record members, extensions and error codes have the meaning of Core. Inside a numbered requirement, tables and formulas bind too. Requirement identifiers beginning `LDG-` are stable. `N(x)` is the raw-bytes digest of `C(x)`. Where digests are joined or hashed, each one stands for its 64 bytes without the name of the algorithm.

| Term | Meaning |
| --- | --- |
| Entry | One change of the book. Its position is the number of entries before it |
| Writer | The identity that puts entries in order. There is one at a time |
| Member | An identity that stores the book, checks every entry and confirms it |
| Quorum | How many members have to confirm |
| Covered | Confirmed by the writer and a quorum (LDG-012), and therefore final |
| Term | A period with one set of members and possible writers, from `"0"` |
| Epoch | A period with one writer inside a term, from `"0"` |
| History | All entries up to a size, written `{"size", "root"}`. It extends every history that it begins with, and itself. Two histories contradict each other when neither extends the other |
| Confirmed | A member has confirmed a history when it gave the statement `checkpoint` for it, or took it over with a turn (LDG-016) or a term (LDG-021) |
| Standby | An identity agreed in advance that keeps a copy of the book, can replace a silent member (LDG-059) and can join a rescue (LDG-060, LDG-061) |
| Rescue | A change to the next term when quorum is lost, confirmed by a person at each participating old member and standby member and agreed by at least `n - q + 1` old members and a quorum of standby members (LDG-060, LDG-061) |

## 3. The book and its members

**LDG-001.** A `wwap.book` record, version 1, starts a book or a new term.

| Member | Rule |
| --- | --- |
| `book`, `previous` | null in the first record. Later, the name of the book and the digest of the `wwap.book` record before |
| `term` | Counter from `"0"`, one higher each time |
| `ledger_version` | Integer: the version of this document that the book follows until the term ends, here 1. Whoever does not implement it refuses the record with `UNSUPPORTED_RECORD` |
| `issuer`, `writers` | 2 to 16 different identities in order of preference, and at least `n - q + 1` (LDG-002). The first one writes in epoch `"0"` and is the `issuer`. In a book with `standby` it is one of `members` (LDG-059) |
| `members` | 4 to 13 identities, sorted. A writer can also be a member |
| `quorum` | Integer, see LDG-002 |
| `gather_seconds` | Integer, 0 to 60: how long the writer gathers entries for one checkpoint (LDG-044) |
| `pulse_seconds` | Integer, 10 to 86,400: the longest time between two checkpoints when nothing is entered. A book that keeps holds under Trade SHOULD use at most 3,600 |
| `silent_seconds` | Integer, 300 to 7,776,000: how long a member waits for the writer before another may follow, and the length of one rescue round (LDG-061) |
| `keep_seconds` | Integer, at least 34,560,000 (400 days): how long signed records are kept (LDG-043) |
| `standby` | null, or 4 to 13 sorted identities, none of them in `members` (LDG-059) |
| `standby_quorum` | null, or integer, see LDG-002 and LDG-059 |
| `replace_seconds` | null, or integer: how long a member is silent before a standby replaces it (LDG-059) |
| `rescue_seconds` | null, or integer: lowest time quorum must be missing before a rescue may be confirmed (LDG-059, LDG-060) |
| `rescue` | null, or `{"from", "last_covered", "old_members"}` under LDG-061 |
| `rules` | Object, see LDG-052 |
| `carried` | null, or in a first record `{"last", "state", "keeper"}` under LDG-048 |
| `enter_by` | null in the first record and when `rescue` is not null. Later, the instant from which this change can no longer be entered |
| `nonce`, `issued_at`, `signatures` | Signed with the identity keys of the `issuer`, or as LDG-059 allows for replacing a silent member with a standby |

The name of the book is the digest of its first record. Every other identity in `writers`, `members`, `standby` and `carried` agrees with a `wwap.book-consent` record, version 1: `issuer`, `book_record` (the digest) and `issued_at`, signed with its identity keys, except as LDG-059 allows for replacing a silent member with a standby. A book starts when all have agreed. A missing consent is refused with `NOT_AUTHORIZED`.

**LDG-002.** With *n* members and quorum *q*, `q <= n < 2q` MUST hold. When `standby` is not null, with *n_s* standby members and `standby_quorum` *q_s*, `q_s <= n_s < 2 * q_s` and `q < n` MUST hold too. Where all members have to agree, the first silent one would stop every replacement, and one old member alone could rescue the book. A record that breaks one of these rules is refused with `MALFORMED`. Software that shows a book, or a quote that uses it, MUST show *n*, the number of writers, how many members can be lost before nobody can move money, `n - q`, and how many dishonest members the numbers tolerate, `2q - n - 1`. Lost and dishonest members together can be at most `n - q`. When `standby` is not null, software MUST also show *n_s*, how many standby members can be lost, `n_s - q_s`, how many dishonest standby members the numbers tolerate, `2 * q_s - n_s - 1`, and how many old members a rescue needs, `n - q + 1`. A term that started by rescue (LDG-061) is recognisable because `rescue` in its `wwap.book` record is not null or its `proof` in `wwap.certificate` is a rescue proof (LDG-014). Software that shows such a book, or a quote that uses it, MUST show that the term started by rescue, how many old members took part, *k*, and the smallest number of cheating old members that would have been enough for two histories, `k - (n - q)` of the halted term, and MUST warn openly when this number is smaller than `2q - n` of the halted term. Before software signs a payment or transfer (LDG-027, LDG-031) for the first time under a rescued term, or under a later term reached through a rescue that its user has not yet accepted, it MUST show this and ask its user once to confirm.

| Members | Quorum | Can be lost | Can be dishonest |
| ---: | ---: | ---: | ---: |
| 4 | 3 | 1 | 1 |
| 7 | 5 | 2 | 2 |
| 10 | 7 | 3 | 3 |
| 13 | 9 | 4 | 4 |

Software MUST count members behind one owner, host or relay as one place. It MUST also show how many places can be lost and how many can be dishonest, when the places with the most members always fail first. A book SHOULD run at least two programs that were written independently.

**LDG-052.** `rules` has these members. A `wwap.book` record that breaks this table is refused with `MALFORMED`. Every member checks each entry against them. A list of money has at most one object for each `asset_id` and is sorted by it.

| Member | Rule |
| --- | --- |
| `entries_per_day` | Integer from 1: the most entries with one identity in `by` in 86,400 seconds |
| `accounts_per_day` | Integer from 0: the most accounts that these entries open |
| `opens_with` | List of money: the smallest credit that opens an account |
| `prices` | List of money: what the owner pays for the entry of a payment or a transfer |
| `compare_above` | List of money: a larger credit from another book waits for the comparison of LDG-046 |
| `reversible` | List of money: how much can be used here before it is final outside (LDG-054). For an asset that is not listed, nothing. A new book SHOULD begin without any |
| `owed_for_seconds` | Integer, 3,600 to 34,560,000: how long another book may owe this one (LDG-057). A new book SHOULD begin with 2,592,000 (30 days) |
| `witnesses` | 0 to 16 objects `{"account", "identity"}`, sorted by `account` and then by `identity`, none twice: the accounts outside where the money of this book lies, each with the identities that can state what comes and leaves there (LDG-053). None of these is in `writers` or `standby`. `account` is a text as in WIR-059 |
| `witnesses_needed` | Integer from 1: how many witnesses of one account have to state the same payment when it comes in (LDG-053). Each account in `witnesses` has at least this many, and fewer than twice as many |
| `limits` | 0 to 256 objects as in an entry of kind `limit`, sorted in the same way: the most that the writer can accept from another book (LDG-028) |
| `readers` | 0 to 256 identities, sorted: who can read everything (LDG-038) |
| `document` | Raw digest of a text for people with further rules, or null |

An entry opens an account when it credits an identity that has no row `balance`.

- The two daily numbers count this entry and those before it whose `recorded_at` is less than 86,400 seconds earlier. Entries whose `by` had no row `balance` before them count together as those of one identity. More is refused with `BUSY` and `retry_after_seconds`.
- An entry of kind `post` or `in` that opens an account credits at least the amount in `opens_with`.
- An entry with `by` that lowers the `free` part of an identity, and changes no `held` part of one, raises `own` by the price in the same asset.

An entry that lowers a `held` part of an identity is not counted and needs none of this. An account that a refund for a receipt of this book (TRD-042) opens does not count in `accounts_per_day` and needs no `opens_with`. A breach of the last two points is refused with `BINDING_MISMATCH`. The owner of the account states in its signed record the highest `fee` that it pays (LDG-027, LDG-031). If the price is higher, the book refuses the record with `LIMIT_TOO_LOW`.

## 4. Entries and state

**LDG-003.** A `wwap.entry` record, version 1, has no `signatures`. The covered checkpoint above it gives it force. Its lists are sorted without duplicates: `records` as texts, `names` by `name`, and the others by their members up to `exponent` in the order below.

| Member | Rule |
| --- | --- |
| `book`, `position` | Name, and position as a counter |
| `kind` | A registered name from the table below. A member that does not implement a kind refuses it with `UNSUPPORTED_CRITICAL` |
| `records` | 0 to 64 digests of the signed records and covered entries that caused this entry |
| `names` | 0 to 64 objects `{"name", "last", "until"}` under LDG-041 |
| `spent` | 0 to 16 objects `{"identity", "key_id", "asset_id", "exponent", "delta", "until"}`: how the total of a working key under WIR-022 changes, and when the last of its delegations that the book knows ends |
| `by` | The identity whose signed record caused this entry. It is null only when the book acts by itself, for example after a date or for money from outside. Only the kinds `post` and `out` can have it. One that lowers the `free` part of an identity always has it, except under LDG-055 |
| `from`, `to` | null, or the other book under section 10 |
| `limits` | 0 to 16 objects `{"book", "asset_id", "exponent", "amount"}` under LDG-028 |
| `postings` | 0 to 256 objects `{"account", "part", "asset_id", "exponent", "delta"}` |
| `results` | 0 to 8 records that state the result, such as a receipt and a hold, without `signatures` |
| `since` | null, or the beginning of a pause under LDG-019 |
| `nonce`, `recorded_at` | Identifier, and an instant not earlier than in the entry before |

| `kind` | Use | Must contain | Can contain |
| --- | --- | --- | --- |
| `post` | Every change that has no kind of its own | | `records`, `names`, `spent`, `postings`, `results` |
| `carry` | Takes over an older ledger, LDG-048 | `postings` | `records`, `names` |
| `turn` | Begins an epoch, LDG-017 | The turn as the only one in `records` | |
| `members` | Ends a term, LDG-020 | The next `wwap.book` record as the only one in `records` | |
| `limit` | States what this book accepts from others, LDG-028 | `limits` | `records` |
| `out`, `in`, `refused`, `taken`, `back` | Payments between books, section 10 | See there | |
| `pass` | Clearing, section 11 | See there | |

Every other list is then empty and every other link null. In addition, an entry of any kind has `since` and the name `pause` when LDG-019 asks for them. An entry whose members do not fit its kind, its position or the entry before it is refused with `BINDING_MISMATCH`.

**LDG-004.** The deltas of an entry MUST add up to zero for each asset. `part` is `free` or `held`. `account` is one of these.

| `account` | Meaning | Lowest balance |
| --- | --- | --- |
| The name of an identity | What the book owes it | Zero |
| `own` | The record keeper itself. Money from outside that is final is booked against it | None for `free`, zero for `held` |
| `reversible` | Minus the money from outside that can still be taken back: in `held` while it waits, in `free` when it can be used (LDG-054) | None for `held`. For `free` see LDG-054 |
| `missing` | Minus the money that is gone outside, is still owed here, and that nobody has replaced (LDG-055) | None |
| `book:` and the name of another book | What this book owes the other one, or below zero what the other one owes it. `held` is on its way there and moves only under sections 10 and 11 | Minus the limit of LDG-028 for `free`, zero for `held` |
| `old:` and a name of 1 to 200 printable ASCII characters without spaces | An account of an older ledger (LDG-048) | Zero |

An entry that lowers an account below this is refused with `FUNDS_NOT_AVAILABLE`. One after which a balance needs more than 38 digits, or `reversible` or `missing` is above zero, is refused with `BINDING_MISMATCH`.

**LDG-005.** An entry of kind `post` that lowers an account other than `own` MUST name in `records` the signed record in which the owner allowed it, or the event or decision that has this effect under agreed terms. Otherwise it is refused with `NOT_AUTHORIZED`. A repeated request gets the stored result and no new entry, also after its name has ended.

The writer alone MUST NOT create money. Money comes from outside and leaves only by the steps of section 4.1, with signed records of the `witnesses` in `rules`. An entry of kind `post` that lowers the `free` part of `own`, changes `reversible` or `missing`, or has a name with `outside:` is exactly one of these steps. Everything else is refused with `NOT_AUTHORIZED`. Without witnesses a book takes no money from outside. Money that the record keeper gives away comes in the same way.

**LDG-041.** `names` makes sure that nothing takes effect twice, and leads to everything that belongs to one matter. An entry names every matter that it opens, continues or ends.

| Matter | `name` | `until` |
| --- | --- | --- |
| An acceptance with its hold, receipt and close, also a close without an acceptance (WIR-054) | `N(["wwap.acceptance", provider, caller, operation_key])` | null while an amount is set aside. Otherwise the end of the quote, and for a close without an acceptance 90 days and 600 seconds after `recorded_at` |
| The quote of a hold | Its digest | The end of the quote |
| Another record that counts once under its own rules, such as a payment, a transfer or an allowance | `N([type, signer, identifier])`, or the digest of the record when it has no identifier or its signer has no identity | null while money of an account is set aside under it, or when its rules state no end. Otherwise the instant after which it can no longer take effect. For a transfer this is `expires_at`, also while its money is in transit |
| A newer identity record or a revocation (LDG-051) | The name of the identity | null |
| A payment outside, in or out (LDG-053) | Its `name` from WIR-059 | null, for good |
| An order out (LDG-058) | `N(["wwap.payment", issuer, payment_id])` | null, for good |
| A pause (LDG-019) | `pause` | null |

When an instant for `until` lies before `recorded_at`, the writer writes `recorded_at` instead. A name is in the state after the entry that writes it. It leaves with the first later entry whose `recorded_at` is not earlier than its `until`, and this entry already finds it gone.

`last` is null in the first entry with a name. Later it is the position of the last one before, and a name that has left the state is never used again. What is in `records` and lets an entry of kind `post` or `out` lower a `free` part begins its matter there, so its name has `last` null. Only the later steps of section 4.1 go on with a matter. An entry with `last` null for a name that any earlier entry has is refused with `NOT_CURRENT`. When a name has ended, the state no longer shows this. So a member that lacks earlier entries answers `EVIDENCE_MISSING` to an entry without postings, such as a refusal, that begins a name whose `until` is not null. A missing name, another `until` and any other wrong `last` are refused with `BINDING_MISMATCH`.

**LDG-006.** The root over a list of digests: cut the list into groups of 16 in order, where the last can be shorter. Join the digests of a group into a tile. The raw-bytes digests of the tiles are the next list. Repeat until one tile is left, also for a list of one. Its digest is the root. For an empty list it is the raw-bytes digest of no bytes. The leaves of a history are the record digests of its entries. A path is the tiles from bottom to top that lead from one entry to the root. A reader MUST take the number and the length of the tiles from the signed `size`, never from the data.

Compare histories of the same size by their roots. No path is needed for this comparison. A reader that receives a path MUST still check it. For an empty prefix, the path MUST be empty.

To check that a longer history extends one of size *m*, take the path of entry *m* - 1 in the longer one and check it. In its first tile drop the digests after that entry, and hash the rest. One level up, drop the digests after the tile just used, replace the last one by the new hash, and hash again. After the first level at which this tile is the first of its level, the hash MUST equal the root of the shorter history.

**LDG-007.** The state of a book is the set of these rows. Each is a JSON object with the name in the first column in its member `row`.

| `row` | Key members | Other members | One row for |
| --- | --- | --- | --- |
| `balance` | `account`, `part`, `asset_id`, `exponent` | `delta` | Each sum of deltas that is not zero |
| `name` | `name` | `position`, `until` | Each name of LDG-041 that has not ended, with its last entry |
| `spent` | `identity`, `key_id`, `asset_id`, `exponent` | `delta`, `until` | The total of each working key, never below zero. It ends like a name |
| `limit` | `book`, `asset_id`, `exponent` | `amount` | The newest limit for each book and asset, also `"0"` |
| `book` | `book` | `sent`, `returned`, `refused`, `open` | What section 10 counts for each other book, from the first payment sent to it or decided from it. The first three begin with `"0"`, and the list `open` with `["0"]` |
| `transit` | `book`, `sequence` | `account`, `asset_id`, `exponent`, `amount` | Each payment that is on its way to another book |

The key of a row is `N` of the object with `row` and the key members. The rows form a tree over the hexadecimal digits of their keys. A node stands for all rows whose keys begin with the same digits, and the first node for all rows.

- A node with at most 16 rows is the byte `0x00` followed, for each row in the order of the keys, by the key and `N(row)`.
- A node with more rows is the byte `0x01` followed by the digests of the 16 nodes one digit longer, from `0` to `f`, with 64 zero bytes for one without rows.

The digest of a node is its raw-bytes digest. `state` is `{"count", "root"}`: the number of rows, and the digest of the first node, or `shake256-512:` with 128 zeros when there is no row. The nodes that lead to a key prove its row, and also that there is none.

### 4.1 Money from outside

A bank or another rail can take a payment back weeks after it came. No book can change that. This section fixes in advance who carries the loss: until the payment is final in the book, the account into which it came and then the record keeper, afterwards the record keeper alone, and nobody else in any book.

The record keeper of a book is the `issuer` of the `wwap.book` record of its present term. It signed this record, and so it owes what `missing` shows, also what was missing before this term. Another writer inside the term changes nothing here.

**LDG-053.** The `wwap.paid-in` and `wwap.paid-out` records of WIR-059 come from the witnesses of the book and have its name in `book`. The account outside in `name` MUST be one in `witnesses` of `rules`, and `issuer` one of its witnesses, when the book enters the record. Another record is refused with `NOT_AUTHORIZED`. A payment that comes in needs the `wwap.paid-in` records of at least `witnesses_needed` different witnesses of this account, which agree in `name`, `account`, `amount` and `reversible_until`. Otherwise it is refused with `NOT_AUTHORIZED`. For everything else one witness is enough. A payment that came in needs nothing more from its witnesses, so its later steps stay valid when `rules` changes. An account outside SHOULD serve one book, and stays in `witnesses` for as long as a payment into it can be taken back.

A payment outside counts in one book only. A witness signs for the book that the payer named in the payment, and for none when the payer named none. It MAY state several payments into one account of the book that are final in one record, with their sum and the reference of the last one.

Two `wwap.paid-in` records of one witness with the same `name` that differ in `book`, `account`, `amount` or `reversible_until`, or two `wwap.paid-out` records that differ in `book`, `account`, `amount` or `for`, prove that this witness contradicted itself. Whoever holds such a pair keeps both and shows them. A member that holds one refuses an entry that rests on a new statement of this witness with `NOT_AUTHORIZED`.

A `wwap.paid-in` with a mistake is undone with a `wwap.paid-out` for it. This record, and then the right one, get the reference of the payment with ` 2` and ` 3` behind it. In the same way a payment whose rule named no end gets a date when one becomes known.

**LDG-054.** Money from outside takes these steps. Each is an entry of kind `post` with `by` null and the `name` of the payment in `names`. `records` has the digests of the `wwap.paid-in` records under LDG-053 when the payment comes in, and later the digest of one of these alone. The amount is the payment less what was already taken back.

| Step | When | Goes down | Goes up |
| --- | --- | --- | --- |
| It comes in and is final | From `reversible_until` on | `own` `free` | `account` `free` |
| It comes in and waits | Before that | `reversible` `held` | `account` `held` |
| It comes in and can be used | Before that | `reversible` `free` | `account` `free` |
| It has waited and can be used now | Before that | `account` `held`, `reversible` `free` | `account` `free`, `reversible` `held` |
| It has waited and is final now | From `reversible_until` on | `account` `held`, `own` `free` | `account` `free`, `reversible` `held` |
| It could be used and is final now | From `reversible_until` on | `own` `free` | `reversible` `free` |

- Money that waits pays for nothing: no hold, no purchase, no payment, no transfer and no way out. Money that can be used is like any other, because the record keeper carries the risk from then on.
- An entry that lowers the `free` part of `reversible` is refused with `FUNDS_NOT_AVAILABLE` when the two numbers of LDG-056 would then add up to more than the amount in `reversible` of `rules`. This bounds the loss at one moment, not over time.
- Money waits and is used early only for an identity. For another book and for `missing` it comes in when it is final. For `missing` the book enters no more than is missing. The rest is money of the record keeper and no matter of the book.
- Payments that are final when they come in can stand together in one entry. Every other entry of this section is about one payment.
- Money whose rule names no end waits until the record keeper lets it be used, or until its owner has it sent back to where it came from. A witness states this like a payment that was taken back.

Every later step names a `wwap.paid-in` of the first one. Another record with the same `name` is refused with `NOT_AUTHORIZED`, whoever signed it. An entry that takes a last step too early is refused with `NOT_CURRENT`. Other postings are refused with `NOT_AUTHORIZED` when the payment comes in, and later with `BINDING_MISMATCH`. From `reversible_until` on the book has to enter the last step for everybody who sends it such a `wwap.paid-in`.

A return comes before every other step. While a member holds a `wwap.paid-out` for a payment to an identity that the book has to enter and has not entered, it refuses another step of this payment with `NOT_CURRENT`. A payment that comes in only now can then only wait, also from `reversible_until` on.

What became of a payment stands in the entries with its name. This name never ends, so a late return finds it when the purchase that it paid has long left the state. A member that lacks one of these entries refuses a further step with `EVIDENCE_MISSING` until it has it.

**LDG-055.** When a payment is taken back outside, in whole or in part, early or late, a witness signs a `wwap.paid-out` with the digest of a `wwap.paid-in` of the first step in `for`. The book enters it without delay, with one entry of kind `post`. `by` is null, `records` has the digests of both records, and `names` has both names. The postings of the amount follow from the state before, so the writer has no choice.

| The payment | Goes up | Goes down |
| --- | --- | --- |
| Still waits | `reversible` `held` | `account` `held` |
| Can be used | `reversible` `free` | `account` `free`, whatever the source of that money, but not below zero. The rest `missing` |
| Is final here | `own` `free` | `missing` |

The first two rows apply to what is left of the payment. A part above that, for example when a bank takes back what was already sent back, follows the last row. So after the last step no return lowers the account of anybody but the record keeper, also when the date was wrong.

Nothing else changes, here or in another book. A hold, a receipt, a result, a payment to somebody else, a transfer and what another book owes stay as they are. Because of such a return a book MUST NOT take money from a payee or ask another book to give money back.

The same return has the same name, so a second entry for it is refused with `NOT_CURRENT`. A return of a payment that has not come in is refused with `EVIDENCE_MISSING`: the payment comes in first. A payment that was won back comes in again under a new name.

Money can also be lost outside in another way: a theft, a seizure, a fee, or a return of a payment that an older ledger had entered as final. A witness then signs a `wwap.paid-out` with `account` `missing` and `for` null, as far as the accounts outside hold less than the book counts there. What the book counts there is minus the sum of all parts of `own` and `reversible`. The entry has this record and its name alone, and its postings are those of the last row.

The owner of the account owes the record keeper what went to `missing` because its `free` part was too small. When its account has free money later, the book MAY move it to `missing`, up to this amount, with an entry that has `by` null, a `wwap.paid-in` of the first step in `records` and its name in `names`. What is above the present need of `missing` goes up in the `free` part of `own` instead, because the record keeper has replaced it before. The record keeper replaces what is missing with its own money, which its witnesses state with the account `missing`. What it earned in the book counts for this when it has been taken out and comes in again. A member does not owe it because it signed.

**LDG-056.** Everybody can see the risk before relying on it. A checkpoint has the extension `outside/1` when one of these two numbers is above zero for an asset. It is a list of `{"asset_id", "exponent", "reversible", "missing"}`, sorted by `asset_id` and `exponent`, and never critical. A reader that implements this extension refuses a checkpoint that marks it critical with `MALFORMED` (WIR-005).

- `reversible` is the money that can be used here and can still be taken back: minus the balance of the `free` part of `reversible`.
- `missing` is minus the balance of `missing`. What other books owe is in neither number (LDG-046).

A member computes both from the state. A wrong value and an extension that is missing or not needed are refused with `BINDING_MISMATCH`. The extension names no person.

Before its user accepts a quote or an order, gives a limit or pays in, software MUST show who the record keeper is, both numbers and the amount in `reversible` of `rules`, as far as they are above zero, with this sentence: "The record keeper owes this money if it is taken back. The book cannot force it to pay." The book tells the owner of an account at once when a payment waits, can be used, becomes final or was taken back, and gives the owner the signed record with its `rule`.

**LDG-058.** An owner orders money out with a `wwap.payment` that carries `pay-out/1` (TRD-050 in WWAP Trade) and `book/1` (LDG-031). An order takes these steps. Each is an entry of kind `post` about the whole amount, with the digest of the order in `records` and its name in `names`. `until` of this name is always null, so one signature moves money out once.

| Step | When | `by` | Goes down | Goes up | `results` |
| --- | --- | --- | --- | --- | --- |
| It is set aside | Once, before `expires_at` | The owner | Its `free` part | Its `held` part | None |
| It has left | After the first step | null | Its `held` part | `own` `free` | `booked` |
| It is not sent | After the first step | null | Its `held` part | Its `free` part | `refused` |
| It has left all the same | Once, after the third step | null | `missing` | `own` `free` | None |

Every other step is refused with `NOT_CURRENT`. The second and the fourth also have the `wwap.paid-out` of a witness, with the digest of the order in `for`, in `records` and `names`. By signing it, the witness says that the money went where the text of the owner says. It gets this text from the record keeper.

- The third step is right when the record keeper has not sent the money and will not send it, also before `expires_at`. From 864,000 seconds (10 days) after `expires_at` on, the book has to enter it for everybody who sends it the order. Until then the amount stays in `held` while nobody knows what became of the money, and the certificate of the first step shows it.
- A member that holds a `wwap.paid-out` for the order refuses the third step with `NOT_CURRENT`.
- The third step lowers the total of a working key in `spent` by the amount, while the state has its row.
- When a payment of the owner is taken back, the record keeper SHOULD first enter the third step for each order of this owner that it has not sent. The return then finds this money in the `free` part.
- Money that comes back after it left is a new payment from outside.

## 5. Checkpoints and finality

**LDG-008.** A `wwap.checkpoint` record, version 1, states the head of a book: `book`, `term`, `epoch`, `writer`, `size`, `root`, `state`, `issued_at` and signatures of the writer with the purpose `write-book`. The writer MUST NOT sign two in one epoch that contradict each other. One with a later `issued_at` is a new checkpoint, also when its size is the same.

**LDG-044.** The writer makes the next checkpoint when the one before is covered, an entry waits, and `gather_seconds` have passed since the one before or 256 entries wait. It makes one at the latest `pulse_seconds` after the one before. When it makes no other within `gather_seconds` after one was covered, it sends this one again to all members at once, with the statements that covered it, and repeats this to each that does not answer until the next one is out. One that is not covered 240 seconds after its `issued_at` is made again with a new `issued_at` and the same history or a longer one. It SHOULD add at most 256 entries, which get their `recorded_at` only then, and the checkpoint MUST fit into one message with them. Only the newest covered checkpoint, those that end a term or an epoch, and those that somebody holds as proof have to be kept.

**LDG-009.** A member makes a statement with a `wwap.cosign` record, version 1: `issuer`, `book`, `term`, `epoch`, `statement`, `subject` (a digest), `size`, `root`, `ready_from`, `issued_at` and signatures with the purpose `cosign`.

| `statement` | `subject` | What the member says |
| --- | --- | --- |
| `seen` | The checkpoint | I hold and checked this history, and in this epoch I have seen none that contradicts it |
| `checkpoint` | The checkpoint | I confirm this history and none that contradicts it |
| `turn` | The `wwap.turn` record, with its `start` as `size` and `root` | I accept this writer and sign nothing more for a lower epoch |
| `ready` | The `wwap.book` record of the next term, with that term and epoch `"0"` | I can continue from this history |
| `stop` | The proposed rescued `wwap.book` record of the next term, with the halted term, the highest valid epoch that the member knows in it, and `from` as `size` and `root` | I sign nothing more for this term except as LDG-021 and LDG-060 allow, and accept this rescue record from this history |
| `rescue-seen` | The rescued `wwap.book` record of the next term, with the halted term, the rescue round as `epoch`, and `from` as `size` and `root` | I hold and checked this history and rescue record, and in this round I have seen no other |
| `rescue` | The rescued `wwap.book` record of the next term, with the halted term, the rescue round as `epoch`, and `from` as `size` and `root` | I confirm this rescued `wwap.book` record and no other for this term |

`ready_from` is `{"held", "checked"}` in a statement `ready`. From the position `held` on, the member has every entry. From the position `checked` on, it has computed the state itself from the entries. A record that was deleted under LDG-043 does not prevent this. In the other statements `ready_from` is null. A member MAY sign `seen` with a key of another suite than the others. The statements `stop` and `rescue` MUST be signed with identity keys; a working key is refused with `NOT_AUTHORIZED`. Where statements that still count prove a turn or a checkpoint, the keys of its writer can have ended since.

**LDG-010.** A member gives the statement `seen` only when all of this holds.

1. The checkpoint has the term and epoch that are valid now, and the writer of this epoch signed it. The member has signed no `turn` for a higher epoch.
2. Its history extends the newest covered one that the member knows, every one that it has confirmed, and every one for which it gave `seen` in this epoch.
3. The member has stored every new entry, and has checked itself that each one obeys this document, `rules` and the documents of its records, with the signatures that these ask for. It MUST NOT leave a check to the writer.
4. `issued_at` is within 300 seconds of the clock of the member, except for a sign of life under LDG-059, and keeps LDG-019. Each entry that the member checks for the first time keeps LDG-019, and its `recorded_at` is not later than this `issued_at` and not earlier than the one of the newest covered checkpoint. Entries up to this covered checkpoint and entries of a `start` (LDG-016) are exempt from this point. The member also refuses none of them for what it alone knows or lacks: a fork (WIR-020), a newer key state, a contradiction or a newer limit of another book, a comparison (LDG-046), a `wwap.paid-out` or a contradiction of a witness (section 4.1), or a suite. With each checkpoint the writer sends the statements that covered the one before.
5. The computed state equals `state`, and in this term no entry follows one of kind `members`.

When its clock jumps by more than 300 seconds against a clock that only runs forward, a member MUST sign nothing until its operator has confirmed the time.

**LDG-040.** The writer collects `seen` from at least `quorum` members and shows these statements to all. A member MUST give the statement `checkpoint` only when it has given `seen` for this checkpoint, still may under point 1 and LDG-021, and holds `seen` for it from at least `quorum` members, itself included. `seen` alone binds a member to nothing in a later epoch.

A member refuses with these codes under LDG-010, LDG-040 and LDG-016.

| What is wrong | Code |
| --- | --- |
| The term or epoch is lower than the valid one or than that of a `turn` it signed, or a new turn is not higher. An entry follows one of kind `members` | `EPOCH_ENDED` |
| The term or epoch is higher, and what makes it valid was not shown. Entries, records or statements that this one depends on are missing, such as the proof for a `start` | `EVIDENCE_MISSING` |
| Another identity signed than the writer. A new writer is not one of `writers`, or its reason is not true for this member | `NOT_AUTHORIZED` |
| The history ends before one that the member has seen or confirmed or knows to be covered, the start of a turn leaves out what it confirmed, or an instant does not fit | `NOT_CURRENT` |
| The history of a checkpoint contradicts one that the member has seen in this epoch or confirmed or knows to be covered | `BOOK_CONFLICT` |
| The entries do not give `root` or `state` | `BINDING_MISMATCH` |
| The new writer asks too often (point 6 of LDG-016) | `BUSY` with `retry_after_seconds`. Unlike in WIR-046, the new writer then asks with a new turn and does not repeat the same bytes |

**LDG-011.** A member MUST durably store what it will sign. Before the signature leaves the machine it MUST also write a note outside both that storage and its backup. A statement `ready` needs no note because it contradicts no other statement.

| Member | Meaning |
| --- | --- |
| `term`, `epoch` | The term, and the epoch whose writer the member follows |
| `promised` | The highest epoch for which it signed a `turn`, or `epoch` if that is higher |
| `confirmed`, `seen` | The history that it has confirmed, and the longest one that it has seen in this epoch or confirmed |
| `subject` | The `subject` of the statement `seen`, `checkpoint`, `turn`, `stop`, `rescue-seen` or `rescue` (LDG-009), or null |
| `stopped` | null, or the history `{"size", "root"}` for which this member signed `stop` or learned that the term ended by rescue (LDG-060) |
| `rescue_round` | null, or the highest rescue round in which this standby member signed `rescue-seen` or `rescue` (LDG-061) |
| `rescue_seen` | null, or the digest of the `wwap.book` record for which this standby member signed `rescue-seen` in `rescue_round` |
| `rescue_locked` | null, or `{"round", "book_record"}`: the highest round in which this standby member signed `rescue` |

A new member or standby member writes its first note before it consents, with the new `term`, empty histories, both epochs `"0"` and `subject`, `stopped`, `rescue_round`, `rescue_seen` and `rescue_locked` null. In a book without `standby`, these four rescue members are always null.

Consent alone does not start the new term (LDG-021). A member or standby member that may still sign in the current term MUST keep that term’s note separate from the proposed term’s first note. Use the current term’s note for its votes, including after a restart.

**Writing a note.** Keep the last note written or accepted. Compare and replace in one step or under a lock at the place that keeps the note. After a lost answer read the place again and apply the same rules. If the place cannot confirm that the note is durable, treat it as unreachable, even if the new text is visible.

- If the place already holds the new note, the write succeeded, whoever wrote it.
- If it holds the last note written or accepted, or is empty before the first note, replace it with the new one.
- If it holds anything else or cannot be reached, the member MUST sign nothing. Only a successful write lets the signature leave.

**After a start.** Read the note at the place. While the place is unreachable the member MUST sign nothing. Take the first case that applies.

1. **Missing or older.** An older note counts as missing. Without a note the member MUST NOT sign again in this term.
2. **Equal to the last note written or accepted, or to the note in storage.** Write the note in storage again. Once this succeeds, use the term, stop and rescue round **in storage**.
3. **Any other note.** Treat it as newer. Drop any stored statement whose note never reached the place. Making it again requires all checks and a new note.

Compare age with the last note written or accepted. A lower term is older. In the same term, older means at least one value is lower and none higher. Compare `epoch`, `promised`, `stopped`, `rescue_round` and the round of `rescue_locked`. Null is below any value. Compare the lengths of `confirmed`, `seen` and two non-null stops only in the same epoch.

**Newer note.** Until one of the following applies the member MUST sign nothing. The histories may come from any peer and require all their entries.

- A covered checkpoint or a valid rescue certificate of a later term lets the member continue in that term.
- With `stopped` set, it MUST NOT sign `seen`, `checkpoint` or `turn` in this term, even with a later epoch. Once it holds `confirmed`, it MAY only re-sign under LDG-021 or sign a later `stop` under LDG-060. A later stop also requires all of `stopped` and a person’s confirmation of the new rescue record.
- A standby member of a halted term whose `rescue_round` or `rescue_locked` is newer than storage takes both from the note. It MUST follow LDG-061 for `rescue-seen` and `rescue`.
- Otherwise a covered checkpoint in this term suffices if its epoch is higher than `promised`, or equal with length at least that of `seen`.
- Otherwise holding `confirmed` lets it sign only a `turn` with the values of the note. Holding `seen` as well lifts this restriction.

On continuing from a checkpoint or rescue certificate, take its history as confirmed and seen. Set `promised` to the highest of its epoch and the values in the note and storage for that term. All other signing rules still apply.

A writer keeps its last checkpoint in the same way. When its note is newer, it writes nothing more in this epoch and asks for a turn.

**LDG-012.** A checkpoint is covered when the writer of its epoch signed it and at least `quorum` members of its term gave the statement `checkpoint` for it. A writer that is a member counts with its own `wwap.cosign`. An entry in it is covered and final. It binds every member and every service that acts on the book, in every later epoch and term, also those that have not heard of it, subject to the rescue limit below.

A rescued `wwap.book` record (LDG-061) starts the next term without a covered entry of kind `members` when every identity in `rescue.old_members` (or at least `n - q + 1` distinct members of the halted term when completing an entry of kind `members`) gave `stop` for this record and `from`, and at least `standby_quorum` standby members of the halted term gave `rescue` for it in one round. Covered entries up to `from` remain final, and with honest old members no covered entry of the halted term is lost. However, when *k* old members take part in a rescue and at least `k - (n - q)` of them cheat (which is 1 when `k = n - q + 1`), the halted term can still reach its quorum and cover a second history. A rescue does not settle such a conflict; LDG-024 keeps and reports it and stops the rescued term.

**LDG-013.** The writer stores an entry with its postings, results and the new state in one durable step. It MUST NOT send a result before the entry is covered. Until then it answers `BUSY`.

**LDG-014.** A `wwap.certificate` record, version 1, without signatures, proves that entries are covered.

| Member | Rule |
| --- | --- |
| `book` | Name of the book |
| `terms` | 0 to 64 objects `{"record", "consents", "proof"}`, one for each term in order: the `wwap.book` record, its consents and the proof that it was entered |
| `head` | `{"turn", "checkpoint", "cosigns"}` with the statements `checkpoint`. `turn` is `{"record", "cosigns"}` for the epoch of the checkpoint, and null for epoch `"0"`. The head belongs to the last term in `terms`, or to the newest one that the reader has confirmed when `terms` is empty |
| `entries` | 0 to 256 objects `{"entry", "tiles"}`: entries with their paths in the history of the head, each tile in base64url |

`proof` is null only for the first record, whose digest is the name of the book. For an ordinary term change it is `{"head", "entry", "tiles"}`: a head of the term before and its last entry, of kind `members`. For a rescue (LDG-061) it is `{"old_cosigns", "standby_cosigns", "entry", "tiles"}`: `old_cosigns` has statements `stop` for this `wwap.book` record and `from` from every identity in `rescue.old_members` (at least `n - q + 1` distinct `members` of the term before) when `rescue` is not null, or from at least `n - q + 1` distinct `members` of the term before otherwise; `standby_cosigns` has statements `rescue` for this `wwap.book` record and `from` in one round from at least `standby_quorum` distinct `standby` members of the term before; `entry` and `tiles` are null when `rescue` is not null, and otherwise prove the entry of kind `members` at the end of `from` naming this `wwap.book` record. A certificate starts with the first record, or after the newest term that the reader has confirmed.

A reader MUST check every part. It refuses a statement by a stranger, one that fewer than the required number of different members or standby members made, a writer that is not the one of this epoch, and a later `wwap.book` record without `proof`, with `NOT_AUTHORIZED`, a term whose predecessor is missing with `EVIDENCE_MISSING`, and parts that do not belong together with `BINDING_MISMATCH`. Two certificates of one entry can differ, so a reader compares entries and never certificates. The evidence of WIR-024 travels beside it. Of the statements `checkpoint` of members, and of the statements `stop` and `rescue` in a rescue `proof`, a reader counts only those that it can accept now (WIR-021), and for `stop` and `rescue` only signatures of identity keys. Without another signature, a quorum of `checkpoint` statements proves the checkpoint, its writer and its epoch, but not the `wwap.turn` record, and enough `stop` and `rescue` statements prove the rescued `wwap.book` record and `from`. For the writer, the statements `turn`, a `wwap.book` record and a consent, any identity record of the signer is enough, also one that was replaced or forked, and their keys can have ended since. In a light replacement under LDG-059 the promoted member and at least `quorum` present members agree, the `issuer` by its signature and the others in `consents`. `record` and `consents` MAY then carry working-key signatures under LDG-059. Of the statements `turn` of members, a reader counts only those whose signature it finds good, and leaves out the others, for example one in a signature suite that it does not know. Statements of a later term never prove the end of an earlier one, because anybody can invent such a group.

## 6. Change of writer

**LDG-015.** A `wwap.turn` record, version 1, names the next writer.

| Member | Rule |
| --- | --- |
| `book`, `term` | The present ones |
| `epoch` | Higher than every earlier one of the term. Numbers can be skipped, but it is not greater than the number of seconds from 1970-01-01T00:00:00Z to `issued_at`. A greater one is refused with `MALFORMED` |
| `writer` | One of `writers`, also the present one |
| `start` | The history with which the epoch begins |
| `last_covered` | `issued_at` of the newest covered checkpoint of this book that the new writer knows, or null when there is none |
| `reason` | `planned`, `silent` or `fault` |
| `issued_at`, `signatures` | Signed by the new writer with the purpose `write-book`. A `planned` turn to another writer has the signatures of the present writer too, with the same purpose, and WIR-016 applies to each of the two separately |

It is valid when at least `quorum` members gave the statement `turn` for it, and the highest valid epoch counts. Nothing else makes a writer.

**LDG-016.** A member MUST give the statement `turn` only when all of this holds, and MUST sign nothing for a lower epoch afterwards.

1. The epoch is higher than every one for which it signed a `turn` or holds a valid one.
2. `start` extends the history that the member has confirmed. The member holds all of it and has checked it under points 3 and 4 of LDG-010. If `start` is longer than what the member has confirmed, the new writer shows statements `seen`, `checkpoint` or `turn` of this term about exactly this history from at least `2q - n` members.
3. `issued_at` is within 300 seconds of its clock, `epoch` is not greater than the number of seconds up to its clock, and `last_covered` belongs to the newest covered checkpoint that the member knows, or to a newer one whose history `start` extends and for which the new writer shows `checkpoint` from at least `2q - n` members.
4. The reason is true as far as the member can tell.
5. For `silent` and `fault`, new writer number *k* waited *k* - 1 further quarters of `silent_seconds` after the reason became true. The count goes through `writers` in a circle. It begins after the writer that was the last to begin without a `planned` turn, and ends with it.
6. In the last `silent_seconds` / 4 seconds of its clock the member gave the same new writer at most two other statements `turn` with this `start` and this `last_covered`. When any turn becomes valid, this count begins anew. A statement that the member only repeats under LDG-036 is neither counted nor refused.

Point 3 takes the place of WIR-009 for a turn. When a member whose clock is behind answers `NOT_CURRENT`, the new writer sends the same record again until 300 seconds after its `issued_at`.

| `reason` | True when |
| --- | --- |
| `planned` | The present writer signed this record, or is itself the new writer, and the member knows neither of the other two reasons |
| `silent` | One of three. The member knows no covered checkpoint that was issued in the last `pulse_seconds` and `silent_seconds` together, and the `wwap.book` record and the newest valid turn that is not `planned` are older than that too. Or it sent a complete signed record to the writer itself, the book has to enter it, and `silent_seconds` later no covered checkpoint contains it. Or entries state more than 21,600 seconds of pauses, each longer than `pulse_seconds`, that began in this term and after its newest valid turn that is not `planned`, and ended in the last 86,400 seconds |
| `fault` | The member holds two checkpoints of the writer in this epoch that contradict each other |

A `planned` turn restarts none of these times and ends neither of the other reasons. A party whose record the writer does not enter sends it to other members. Each member passes a record that is new to it to the writer and to all other members, and what still waits to each later writer. A writer that gets `EPOCH_ENDED` although there is no valid turn asks for a `planned` turn for itself. When members refuse this with `NOT_AUTHORIZED`, another reason is true for them, and it asks with the reason `silent` like every other possible writer. As a member, this writer itself takes this reason as true since that first `EPOCH_ENDED`, for every turn except its own `planned` one. The other members go by what they know themselves. This ends as soon as any turn is valid, also a `planned` one, or a later checkpoint of its own is covered. Whoever gave the statement `turn` to another new writer asks for none itself in the next quarter of `silent_seconds`, whatever its reason or `start`. It waits like this only once until a turn is valid. Whoever asked for a turn and got no quorum waits a random time of up to a quarter of `silent_seconds` before it asks with a higher epoch, unless it has a `start` or a `last_covered` that it has not tried.

A member that refuses a turn of one of the `writers` with `NOT_CURRENT` because of `start` or `last_covered` MUST also send this turn back to that writer with Submit. `with` has the certificate of the newest covered checkpoint, the entries that it confirmed after it with all that their checks need, such as consents and statements `ready`, the valid turn of its epoch with the statements `turn`, and the statements `seen` on which it confirmed last. Of the histories for which a quorum gave the same statement, also with keys that have ended since, the new writer tries those of the highest epoch first, and of these the longest first, each with what it was sent for it.

When a member holds a valid turn with a higher epoch than its own, it takes over `start` as the history that it has confirmed, even if it had confirmed another one in a lower epoch. A `turn` that the member signed for a still higher epoch keeps its force.

**LDG-017.** The new writer MUST hold and check every entry of `start` before it writes. Its first entry has kind `turn` and names the turn in `records`. It makes its first checkpoint at once, without waiting for `pulse_seconds`, and so does the first writer of a new term. If `start` ends the term of this turn with an entry of kind `members`, it adds nothing and only brings a checkpoint of exactly `start` to a quorum. Every other checkpoint of its epoch without the entry of kind `turn` is refused with `BINDING_MISMATCH`. The new writer SHOULD enter the records of later entries of the old writer again when it holds them. Otherwise the parties send the same signed bytes again under WIR-037 to WIR-041. The silence of a writer releases no money.

**LDG-019.** When the book could not enter anything for more than 300 seconds, WIR-057 applies to every date that it decides, and the entries of the book state the pause in place of the notes. Let *c* be `issued_at` of the newest covered checkpoint, for the first entry of an epoch as the turn states it in `last_covered`, or the end of the last pause if that is later.

- `since` is *c* when more than 300 seconds have passed from *c* to `recorded_at`, and more than `pulse_seconds` too or the entry has the kind `turn`. The entry then has the name `pause` in `names`.
- Otherwise `since` is null, and also before the first covered checkpoint except in a term that began with a rescue.
- From *c*, as it stands after the last entry of a checkpoint, to its `issued_at` at most `pulse_seconds + 300` seconds have passed. Otherwise the checkpoint is refused with `NOT_CURRENT`. If nothing else waits, the writer first enters the pause with an entry of kind `post` that contains nothing else. Only a checkpoint that ends its term can be later. In the next term, `recorded_at` of its last entry takes the place of its `issued_at` in *c*. In a term that began with a rescue (`rescue` not null), `last_covered` of `rescue` takes the place of `issued_at` of the checkpoint before in *c*, or `issued_at` of the halted `wwap.book` record when `last_covered` of `rescue` is null. When the rescue completed an entry of kind `members`, *c* is `recorded_at` of this entry.
- A member also accepts what follows from the covered checkpoint before the newest one.

In a book, a date of WIR-057 passes only `2 * (n - q) * (silent_seconds + 300) + pulse_seconds + 300` seconds after its instant, and what is entered before the entry that lets it pass is in time. For a payment whose quote names an earlier term in `term_record` (LDG-031), the time of that term counts when it is longer than the time of the present one.

The pause lasts from `since` to `recorded_at`. An entry that breaks this rule is refused with `BINDING_MISMATCH`.

## 7. Change of members

**LDG-020.** Members, quorum, writers and rules change through an entry of kind `members` that names the `wwap.book` record of the next term in `records`, or through a rescue under LDG-060 and LDG-061 when quorum is lost in a book with `standby`. An entry of kind `members` competes with payments for its position. A member gives `seen` for it only when

1. `book`, `previous` and `term` fit, `rescue` is null, and `recorded_at` is earlier than `enter_by`,
2. every writer, member and standby of the new term and at least `quorum` present members have agreed with identity keys, the `issuer` by its signature, except as LDG-059 allows for replacing a silent member with an agreed standby,
3. every new member gave the statement `ready` for exactly the history before this entry, after comparing the state, with the same exception, and
4. at least `quorum` new members, counted with the new `quorum`, have `held` `"0"` and `checked` `"0"` in it.

A wrong instant is refused with `NOT_CURRENT`, too few consents or members that have checked everything with `NOT_AUTHORIZED`, and a missing `ready` with `EVIDENCE_MISSING`. The writer takes no other entry while it collects `ready`. If one is missing after 300 seconds, it continues and tries again later.

**LDG-021.** Nothing follows an entry of kind `members` in the old term. When it is covered, the new term begins with the first of its `writers`, epoch `"0"` and the history including this entry as the one that every new member has confirmed. Old members MUST give its certificate to everyone who asks, and sign nothing more for this book except checkpoints and turns whose history ends exactly there.

When a rescue is valid under LDG-061, the new term begins with the first of its `writers`, epoch `"0"` and `from` as the history that every new member has confirmed. Every old member that gave `stop`, and every returning old member once it holds a valid rescue certificate without a conflict under LDG-024, MUST record the end of the halted term in its note (LDG-011), MUST give the rescue certificate to everyone who asks, and MUST sign nothing more for the halted term except re-signing under this rule (and, for a `stop` signer before the rescue is valid, a later `stop` under LDG-060). Once a valid rescue exists, an ordinary message of the halted term without a conflict under LDG-024 gets `EPOCH_ENDED`, while a covered checkpoint of the halted term whose history contradicts `from` or is longer than `from` is a fault pair and gets `BOOK_CONFLICT` under LDG-024.

The writer that brought a `members` entry to a quorum, also a later one that completed the change, or the proposer and first writer of a rescued term, sends the new `wwap.book` record with Submit at once to every old member, standby, writer and member of the new term. `with` has the certificate of this change. A new writer that consented, a new member that gave `ready`, or a returning old member that hears nothing for `silent_seconds` asks other old members, standbys, new members or holders with `wwap.book-read`.

Before the working keys of the old members end, each new member MUST ask all of them to sign their statements `checkpoint` for one covered checkpoint with this history again, with their identity keys alone. It sends each its statement with Submit. The old members MUST do this, because it is no new statement in the sense of LDG-040, and once more after a change of these keys when anybody shows them such a statement, as WIR-029 says for a quote. In the same way, after a change of identity keys, an old member MUST sign its statement `stop` again and a standby member MUST sign its statement `rescue` again when anybody shows it that statement with Submit.

**LDG-022.** The whole state passes unchanged to a new writer and to a new term.

**LDG-059.** A `wwap.book` record MAY include standby members for early replacement and rescue. In a term without standby members, `standby`, `standby_quorum`, `replace_seconds` and `rescue_seconds` MUST all be null, and so MUST `rescue`, except in a record that a rescue made (LDG-061). Such a term has no standby or rescue rules. Otherwise the first four MUST NOT be null. Any other combination is refused with `MALFORMED`.

- `standby` has 4 to 13 sorted identities, none of them in `members`, with `standby_quorum` under LDG-002. The first of `writers` MUST be in `members` (`MALFORMED` otherwise), so that it can be replaced too. A book with `standby` SHOULD list every member in `writers`, and every standby SHOULD keep a live copy (LDG-026) in an independent place (LDG-002). A 13-member public money book with quorum 9 SHOULD have 13 standby members with `standby_quorum` 9, and people SHOULD fill the places of lost and promoted ones at least every 90 days, better every 30.
- `replace_seconds` MUST be at least 86,400, greater than `2 * (n - q) * (silent_seconds + 300) + pulse_seconds + 300`, and at most 31,536,000 (`MALFORMED` otherwise). A 13-member public money book SHOULD use 604,800 (7 days).
- `rescue_seconds` MUST be at least 259,200 (3 days), at least `2 * (2 * (n - q) * (silent_seconds + 300) + pulse_seconds + 300)`, and at most 31,536,000 (`MALFORMED` otherwise). A 13-member public money book SHOULD use 259,200 (3 days). It is only a lowest waiting time; a rescue never starts by itself (LDG-060).

To prevent one writer from hiding a live member's statements, every member SHOULD give `seen` or `checkpoint` for a covered checkpoint of the present term at least once every `min(replace_seconds / 4, 43200)` seconds, and send it directly to all other members if it was not among the covered statements. To show that it is alive, a member MAY give `seen` for the newest covered checkpoint that it knows, when this is of the present term and epoch and its `issued_at` is not more than `replace_seconds` ago. The 300 seconds of LDG-010 do not apply then. Each member forwards such a statement from another member to all other members. Software MUST warn the operators of the book when a member has been silent for `pulse_seconds` plus the shorter of `replace_seconds / 3` and 86,400 seconds (1 day), and at latest after `replace_seconds`. In a quiet book a living member can be silent for nearly `pulse_seconds`.

While a quorum exists, replacing one silent member with an agreed standby member runs without a person confirming at each member, within the rules of the quorum below. Measure silence separately for each member. Another member falling silent does not shorten `replace_seconds`. Replacing another member does not restart the wait. A member that is new in `members` in a term counts from `issued_at` of the `wwap.book` record that brought it into `members`. Thus a member is silent for `replace_seconds` when at least `replace_seconds` have passed since the latest of: `issued_at` of the newest covered checkpoint (of this term or an earlier term while it stayed in `members`) for which it gave `seen` or `checkpoint`, `issued_at` of the newest valid `turn` (while it stayed in `members`) for which it gave `turn`, or `issued_at` of the `wwap.book` record that most recently brought it into `members`.

When the present term began with a light replacement under this rule, the next light replacement MAY be proposed only after the member that was promoted last has itself given `seen` or `checkpoint` for a covered checkpoint of the present term. If that promoted member itself falls silent without doing so, this wait ends once `replace_seconds` have passed since `issued_at` of the present `wwap.book` record, so that the silent promoted member (or another silent member) can then be replaced by a light replacement; operators MAY also replace it earlier with an identity-key change under LDG-020.

When a member has been silent for at least `replace_seconds`, or at any time when its identity has forked (WIR-020), and the promoted-member wait above does not block, the writer MUST propose an entry of kind `members` (LDG-020) replacing one such member with the first identity in the sorted `standby` that gave `ready` for this exact record and history, provided a standby member can be spared under condition 3 below. When several are due and the first of `writers` is one of them, it goes first. Otherwise (when no standby member can be spared under condition 3, such as with 4 standby members and `standby_quorum` 3), the writer does not propose a light replacement; software MUST warn the operators that a silent or forked member cannot be replaced until a standby member is added, and that an ordinary change with identity keys (LDG-020) can replace the member and add standby members at once.

The present `quorum` consent rule MAY be made lighter for replacing a silent or forked member with an agreed standby member only when all of the following hold.

1. The change replaces exactly one present member with one identity from `standby` of the present term and adds no other identity. In `writers`, substitute that identity for the departing member wherever it occurs, then keep only the first occurrence of each writer in that order. For example, replacing D with S in `[A, D, B, S]` gives `[A, S, B]`. The list must still meet LDG-001.
2. The number of `members`, `quorum`, `standby_quorum`, `ledger_version`, `gather_seconds`, `pulse_seconds`, `silent_seconds`, `keep_seconds`, `replace_seconds`, `rescue_seconds` and `rules` are unchanged, and `rescue` is null.
3. The new `standby` is the present `standby` without the promoted identity, still has at least 4 identities, and still satisfies `standby_quorum <= |standby| < 2 * standby_quorum`.

Under these three conditions, `wwap.book` MAY be signed by `issuer` with the purpose `write-book`, `wwap.book-consent` of present members, writers and the promoted standby member MAY be signed with the purpose `cosign`. Nobody who stays in `writers`, `members` or `standby` needs to agree again or to give a new `ready`, so a second silent member does not block the change, except the first of `writers`. It signs the record as `issuer`, unless it is the one that is replaced. While it is silent and not yet due, no other member can be replaced in this way. People can replace both at once with identity keys (LDG-020). At least `quorum` present members and the promoted standby member MUST still agree, the promoted one MUST give `ready`, and point 4 of LDG-020 holds. Before giving a working-key consent to replace a member for silence, a present member MUST check that the target member has been silent for at least `replace_seconds` under the rule above (counting across terms, or from `issued_at` of the `wwap.book` record that brought it into `members` when new in this term), MUST check that the promoted-member wait above does not block (if the present term began with a light replacement, the member promoted last has given `seen` or `checkpoint` for a covered checkpoint of the present term, or `issued_at` of the present `wwap.book` record is at least `replace_seconds` ago), and MUST send the newest covered checkpoint to the target member and wait `silent_seconds` for a reply. If the member answers or is known alive, or if these waiting conditions do not hold, the present member MUST refuse consent with `NOT_AUTHORIZED`. Any change outside these three conditions MUST use identity keys under LDG-020; a working key is refused with `NOT_AUTHORIZED`. A member that was replaced for silence MUST NOT be placed into `standby` while it is silent. If its identity has not forked (WIR-020) and it returns alive, it MAY become a standby member again in a later identity-key change under LDG-020 with its own identity-key `wwap.book-consent`. Operators SHOULD replace a forked or unreachable standby and replenish `standby` with an identity-key change under LDG-020 before the standby pool runs low.

**LDG-060.** Rescue applies only in a term whose `standby` is not null; in any other term a rescue statement is refused with `NOT_AUTHORIZED`. A rescue MUST NOT start by itself. `rescue_seconds` is only a lowest waiting time after the loss of quorum. At every participating old member and every participating standby member, a person MUST confirm the exact rescue record before the member signs any statement of the rescue.

Without a person, a program MAY notice that no covered checkpoint of the present term was issued in the last `rescue_seconds` (and warn operators), collect histories and reachability from all old members, standby members and holders using `wwap.book-read` and already-signed checkpoints, entries, turns and `seen` statements, and prepare and propose an unsigned candidate rescued `wwap.book` record (whose record digest is fixed without signatures under WIR-012). The collector MUST ask every old member of the halted term. Collection ends when all old members of the halted term have answered, or after `silent_seconds`, whichever comes first, so that every reachable old member is included.

Without a person's confirmation for that exact rescue record, a program MUST NOT sign a rescued `wwap.book` record, a `wwap.book-consent` for it, or any statement `stop`, `rescue-seen` or `rescue`. It answers a request for one of them with `BUSY` when nothing else is wrong with it, also after a person has declined. A program MUST NOT offer a setting that confirms in advance or for all cases. One confirmation counts for exactly one `wwap.book` record, identified by its record digest. Any different rescue record MUST receive a new confirmation from a person. A person MAY withdraw confirmation until the member has sent its first signed statement for that record (`wwap.book`, `wwap.book-consent`, `stop`, `rescue-seen` or `rescue`). After that the statement stands and counts only for that record (also if retried in a later round). There is no record of a withdrawal. When a person declines, or withdraws before the first signed statement is sent, so that the proposed record cannot be completed, the other participants propose another `wwap.book` record, which needs new confirmations from a person at each participating old member and standby member.

Before a person confirms a rescue record at an old member or a standby member, software MUST show all of the following:

1. the book (`book`, the halted term, and the proposed `wwap.book` record with its digest, its member lists and its `issuer`, who becomes the record keeper and owes what `missing` shows, with this amount),
2. the time since the last covered checkpoint (`last_covered`, or `issued_at` of the halted `wwap.book` record when none exists) alongside `rescue_seconds`,
3. the point from which the rescue continues (`from`, and any entry of kind `members` at its end),
4. which old members of the halted term take part and which old members are missing,
5. how many cheating old members would be enough for two histories (`k - (n - q)` of the halted term, where *k* is the number of taking-part old members, alongside `2q - n` of the halted term), and
6. whether somebody has reached a missing old member another way (showing any recorded out-of-band contact, or that none is recorded).

An old member gives the statement `stop` (signed with its identity keys, `subject` the digest of the proposed rescued `wwap.book` record, `term` the halted term, `epoch` the highest valid epoch it knows in that term, and `size` and `root` equal to `from`) only when all of this holds.

1. Its clock is at least `rescue_seconds` after `issued_at` of the newest covered checkpoint it knows (or of the halted `wwap.book` record when none exists), and it knows no covered checkpoint issued within `rescue_seconds`.
2. `from` extends every history it has confirmed or knows covered in this term, after applying any valid higher-epoch `turn` shown to it (LDG-016), and extends every `stopped` history in its LDG-011 note (unless a valid higher-epoch `turn` replaces an uncovered history of a lower epoch). A covered checkpoint or confirmed history equal to `from` is no reason to refuse; refuse only a history that contradicts `from` or is longer than `from`.
3. If `from` is longer than what it has confirmed, it holds and has checked all entries of `from` under points 3 and 5 of LDG-010 (exempting instants and local checks as for `start` in LDG-016), and `from` is covered, is the start of the term, or is proven by statements `seen`, `checkpoint` or `turn` of the halted term from at least `2q - n` old members.
4. The proposed `wwap.book` record satisfies LDG-061 (including naming this member in `rescue.old_members` when `rescue` is not null), a person at this member has confirmed this exact `wwap.book` record after being shown the six items above (and has not withdrawn before sending), and before sending `stop` the member durably records `stopped` equal to `from` in its LDG-011 note. Afterwards it MUST sign no `seen`, `checkpoint` or `turn` for the halted term (`EPOCH_ENDED`, or `BOOK_CONFLICT` under LDG-024 once a valid rescue exists and a covered checkpoint of the halted term contradicts `from` or is longer than `from`), and MAY only sign a later `stop` for another proposed rescue record whose `from` extends `stopped`, or extends the `start` of a valid turn shown to it for a higher epoch than that of `stopped`, after a new confirmation from a person for that record, or re-sign under LDG-021.

Before a valid rescue exists, an old member that refuses a history check or proposed rescue record with `NOT_CURRENT` because a history that it confirmed or knows covered contradicts `from` or is longer than `from` MUST return its newest covered head, confirmed entries, records, valid turn and `seen` statements in `with`, as in LDG-016. This refusal signs nothing and needs no person. The collector applies the highest-epoch and longest proven history, forwards it to all reachable old members, and prepares a new candidate rescue record for that common `from`.

If fewer than `n - q + 1` old members take part for a common `from`, the rescue MUST NOT start. The book stops and people decide. Standby members alone MUST NOT continue the book.

If `from` ends with an entry of kind `members` naming a `wwap.book` record, the rescue MUST complete that `wwap.book` record (with its existing consents and `ready` statements) and MUST NOT create another `wwap.book` record (`BINDING_MISMATCH`). The consents, keys and `ready` statements that LDG-020 asks for are enough, and for a light replacement those of LDG-059. When the next term lacks its quorum too, it needs a rescue of its own.

**LDG-061.** Once `rescue_seconds` has passed and histories have been collected under LDG-060, rescue proceeds in rounds from `"0"`. Let `T_book` be `issued_at` of the halted `wwap.book` record. Round *r* begins at `T_book + r * silent_seconds` and ends when round `r + 1` begins. After that end, round *r* remains a round that has begun. A standby member's present round is the highest round that has begun by its own clock. The clock gives the number of the present round by the same calculation for everybody. It does not depend on `last_covered`, on what somebody heard, or on when the rescue began. Round *r* has proposer `standby[r mod |standby|]`. The proposer proposes only in a round of its own that has begun by its own clock, only after `rescue_seconds` and collection under LDG-060 have ended, and only when it holds no complete `rescue`. When it is not ready in its round, it waits for its next one. Nobody has to hear of earlier rounds, so a proposer that is gone costs one round. A proposer that knows a locked record proposes the locked record with the highest round again, together with its `standby_quorum` statements `rescue-seen`; otherwise, if it knows a record for which persons have already confirmed, it proposes that same record again. A proposer that receives a lock refusal forwards the locked record and its `rescue-seen` statements to the other standby members. When `from` ends with an entry of kind `members`, the proposer uses the `wwap.book` record named there (with its existing consents and `ready` statements). Otherwise the proposed rescued `wwap.book` record for `term + 1` has:

1. `book`, `previous` and `term` fitting the halted term, `enter_by` null, `carried` null, `ledger_version` and `rules` unchanged from the halted term,
2. `rescue` equal to `{"from", "last_covered", "old_members"}`, where `last_covered` is `issued_at` of the newest covered checkpoint up to `from` (or null when none exists) and `old_members` is the sorted list of distinct identities from `members` of the halted term that take part (`n - q + 1 <= |old_members| <= n`),
3. every identity in `writers`, `members` and (if not null) `standby` taken only from `members`, `writers` and `standby` of the halted term, `quorum` obeying LDG-002, and `standby`, `standby_quorum`, `replace_seconds` and `rescue_seconds` either all non-null obeying LDG-002 and LDG-059 or all null,
4. signatures of `issuer` (after a person at `issuer` confirmed this record), `wwap.book-consent` signed with identity keys from every other identity in `writers`, `members` and (if not null) `standby` (each after a person confirmed this exact record), `stop` signed with identity keys for this record and `from` from every identity in `old_members`, and `ready` for `from` from every new member (with at least `quorum` new members having `held` `"0"` and `checked` `"0"` as in LDG-020).

The proposer sends the record by Submit (WIR-043) to each standby member of the halted term. In `with` it sends the `stop` statements, consents, `ready` statements and the entries and records of `from` after the newest covered checkpoint. To complete a `members` entry, include that entry and its tiles.

For either vote, evidence for the same record, history and round can come in parts (LDG-036). Keep the evidence across copies. Count only statements that still hold when voting.

These round checks apply to both `rescue-seen` and `rescue` requests. A standby member answers `NOT_CURRENT` to a round that has not begun by its own clock. It writes nothing in its LDG-011 note and does not count the round as heard. The proposer MAY send the same message again. A round that has begun and is higher than `rescue_round` is accepted also when rounds were skipped. A message of a lower round than `rescue_round`, or of the same round with another record, still gets `EPOCH_ENDED`.

A standby member of the halted term gives `rescue-seen` for round *r* and `record` only when all of this holds.

1. The proposer is `standby[r mod |standby|]`, the receiver's clock is at least `rescue_seconds` after `last_covered` (when a `members` entry is completed, after `issued_at` of the newest covered checkpoint that the receiver knows; without either, after `issued_at` of the halted `wwap.book` record), it knows no covered checkpoint of the halted term issued within `rescue_seconds`, and round *r* has begun by the receiver's clock. Then *r* is higher than `rescue_round` in its LDG-011 note (also when rounds were skipped, or when `rescue_round` is null), or equal to `rescue_round` with the same `record`. A late message of a round lower than `rescue_round`, or a message of round `rescue_round` with another `record`, is refused with `EPOCH_ENDED` and the round (`rescue_round`) that the receiver knows.
2. If `rescue_locked` in its LDG-011 note is not null, either `record` equals `rescue_locked.book_record`, or the proposer shows `standby_quorum` statements `rescue-seen` for `record` from any round higher than `rescue_locked.round`. Otherwise it refuses with `NOT_CURRENT` and returns the locked record with its `standby_quorum` statements `rescue-seen`.
3. `from` extends every covered checkpoint of the halted term that it knows, it holds and has checked all entries of `from` under points 3 and 5 of LDG-010 (exempting instants and local checks as in LDG-016), and it holds valid identity-key `stop` statements for this `record` and `from` from every identity in `rescue.old_members` (or at least `n - q + 1` distinct old members when completing a `members` entry). A covered checkpoint or proven history equal to `from` is no reason to refuse. Before a valid rescue exists, if it knows a covered checkpoint or proven history of the halted term that contradicts `from` or is longer than `from`, it refuses with `NOT_CURRENT` and returns those statements and entries. Once a valid rescue exists, a covered checkpoint of the halted term whose history contradicts `from` or is longer than `from` is a fault pair and gets `BOOK_CONFLICT` under LDG-024.
4. All requirements for the rescued `wwap.book` record, consents and `ready` statements hold, or those of LDG-060 for a completed `members` entry.
5. A person at this standby member has confirmed this exact `wwap.book` record after being shown the six items of LDG-060 (and has not withdrawn before sending the first signed statement for it). Once sent, that statement stands and that confirmation covers signing `rescue-seen` and `rescue` for this exact `wwap.book` record (also if retried in a later round) and counts for no other record.
6. Before sending `rescue-seen`, it durably writes `rescue_round` equal to *r* and `rescue_seen` equal to the digest of `record` in its LDG-011 note.

When the proposer holds `rescue-seen` for round *r* and `record` from at least `standby_quorum` standby members, it shows them to all standby members. A standby member gives `rescue` (signed with its identity keys) only when it gave `rescue-seen` for round *r* and `record` under a person's confirmation for this exact `record`, its `rescue_round` is still *r*, and it holds `rescue-seen` for round *r* and `record` from at least `standby_quorum` distinct standby members, itself included. Before sending `rescue`, it durably writes `rescue_locked` equal to `{"round": r, "book_record": digest(record)}` in its LDG-011 note.

A rescued `wwap.book` record is valid when at least `standby_quorum` distinct standby members of the halted term gave `rescue` for it in one round, together with the required old-member `stop` statements for it, consents and `ready` statements.

Old members and standby members refuse rescue requests with these codes under LDG-060 and LDG-061.

| What is wrong | Code |
| --- | --- |
| The halted term has no `standby`, the signer is not an old member or standby, the round belongs to another proposer, a working key was used for `stop` or `rescue`, a rescue adds an outsider or changes `rules`, or fewer than `n - q + 1` old members or `standby_quorum` standby members agreed | `NOT_AUTHORIZED` |
| The term has already ended and the message carries no conflict under LDG-024 (including an ordinary `seen`, `checkpoint` or `turn` of the halted term received by a `stop` signer or after a valid rescue), or a standby receives `rescue-seen` or `rescue` for a round lower than `rescue_round` or for `rescue_round` with a different `record` (returning `rescue_round`) | `EPOCH_ENDED` |
| `rescue_seconds` has not passed, the rescue round has not begun by the receiver's clock, a standby holds a locked record, an instant is more than 300 seconds ahead of the receiver's clock, or before a valid rescue exists a member or standby knows a confirmed, covered or proven history of the halted term that contradicts `from` or is longer than `from` (which it returns) | `NOT_CURRENT` |
| Entries, records, `stop` proof, consents, `ready` statements or `standby_quorum` `rescue-seen` statements are missing | `EVIDENCE_MISSING` |
| No person has confirmed this record, or one declined | `BUSY` with `retry_after_seconds` |
| `from` ends with `members` and another `wwap.book` record is proposed, `stop` names another rescue record, `old_members` or `rescue` fields do not fit the statements, or entries do not give `root` or `state` | `BINDING_MISMATCH` |
| A `wwap.book` record breaks standby bounds or null-grouping rules | `MALFORMED` |
| After a valid rescue exists, a covered checkpoint of the halted term contradicts `from` or is longer than `from` (or a covered `members` entry names another `wwap.book` record), or two valid rescues exist for the same term (LDG-024) | `BOOK_CONFLICT` |

## 8. Older entries and conflicts

**LDG-023.** A service that knows a newer term or epoch and meets an older certified entry for the first time MUST NOT drop or refuse it. Before acting it MUST obtain a covered checkpoint of the present term and epoch of the same book. It refuses a checkpoint of another book with `BINDING_MISMATCH`.

An earlier term, or an earlier epoch of the same term, cannot serve as current. Until the current checkpoint is available and at least as long as the certified history, the service keeps the entry and reports it as waiting. It MUST check that the current history extends the certified one (LDG-006). If so it acts on the entry. LDG-024 applies to contradictions. A bad path alone proves no contradiction.

**LDG-024.** Two covered checkpoints that contradict each other, two valid turns for one term and epoch, two covered entries for one position, two valid rescued `wwap.book` records for one term, or a valid rescue of a term from `from` (the history in its `stop` statements) together with a covered checkpoint of that term whose history contradicts `from` or is longer than `from` (or a covered `members` entry naming another `wwap.book` record) are proof of a fault.

Whoever holds such a pair MUST keep and show both, MUST refuse new statements of that book with `BOOK_CONFLICT`, and MUST tell its user. People decide what happens next.

For two entries, take the term of each from the covered checkpoint that proves it. For a rescue, use the term it ended. A fault from a term whose end the reader already confirmed through a covered `members` entry is kept and shown too, but stops no later term. A fault from a term that ended through a rescue stops the rescued term and every later term too.

## 9. Copies, starts and older ledgers

**LDG-026.** Anyone who may read a book can keep a copy. A copy never authorises a payment and gives no right to write or confirm. Members SHOULD give entries and tiles to at least one keeper outside their group.

To rebuild a book from any peers, a reader starts from a name, or from the digest of a later `wwap.book` record, that it trusts, asks several holders for heads, and takes the covered checkpoint with the highest term, then epoch, then size, then `issued_at`. A checkpoint of another book is refused with `BINDING_MISMATCH`. It fetches tiles from the top down and entries by name, checks each digest, computes the state and compares it.

The reader reports the size and age of the checkpoint, every missing position and every conflict. It MUST NOT call the book complete beyond that size. Even with entries missing it can compare roots from the tiles. When checkpoints tie, the reader compares the state with each of them that has the root of the fetched tiles. It reports any different root as a conflict. For a longer history of an earlier term or epoch it reports that the comparison is pending and asks for the path in that history under LDG-006. Length alone proves no contradiction. A rescue has the separate rule of LDG-024.

In a book without `standby`, if more than `n - q` members are lost for good, the rest cannot replace them. In a book with `standby`, at least `n - q + 1` old members and `standby_quorum` standby members can start the next term under LDG-060 and LDG-061. With fewer than `n - q + 1` old members the book stops and people decide. Standby members alone MUST NOT continue the book.

**LDG-042.** A reader or a new member can also start from the state of a covered checkpoint. It fetches the rows from any holder that may give them, computes `state` and compares it, takes the last entry with its path, and checks every later entry itself. It fetches the entries of every matter that is still open under LDG-041, those of the last 86,400 seconds for the counts of LDG-052, and while another book owes this one, those of the last `owed_for_seconds`. It fetches the entries of a payment outside or an order out when a further step comes. It MUST keep and show the position from which it has checked the history. For the time before, it trusts the quorum of that checkpoint. In a book with `carried`, nobody starts from a checkpoint whose last entry has the kind `carry` or `turn`, because the older ledger could still be on its way (LDG-048). Such a start is refused with `EVIDENCE_MISSING`.

**LDG-043.** A holder MAY delete a signed record that an entry names in `records`, except a `wwap.book` or `wwap.turn` record, when the newest covered checkpoint is more than `keep_seconds` later than `recorded_at` of this entry, no name of the entry has a row with `until` null, and no payment of the entry is in transit. It MUST keep the entry with the digest. The name of a payment outside or of an order out never ends. Such a name does not keep the record when the last entry with this name is as old, nothing of the payment is in `reversible`, and the order has its result. Software MUST tell the owner of an account to keep its own orders.

**LDG-047.** The `wwap.book`, `wwap.book-consent`, `wwap.turn`, `wwap.checkpoint` and `wwap.cosign` records of a book MAY be listed publicly under the name of the book, also when its entries are not public. A holder of such a list keeps only records whose signer the `wwap.book` record of that term names, as a writer for a checkpoint or turn, as a member for `seen`, `checkpoint`, `turn`, `ready` or `stop`, as a standby member for `rescue-seen` or `rescue`, and as any of these, a member of the term before or the `keeper` in `carried` for a consent. It keeps the newest covered checkpoint of the list together with the turn, rescue proof and statements that prove it. A newer checkpoint takes the place of an older one only as MSH-065 of [WWAP Mesh](mesh.md) says. The holder never drops a pair that proves a fault under LDG-024, and returns it with the others. Of all other checkpoints and turns and of each kind of statement it keeps the newest of each signer, by term, then epoch, then size, then `issued_at`. A writer lists only its newest covered checkpoint and its turns.

**LDG-048.** An older ledger is ended and carried over, never rewritten. It gets a last entry under its own rules. In the first `wwap.book` record, `carried` has `last`, a text that names the older ledger and this entry, `state`, the state of the new book when everything has been taken over, and `keeper`, the identity that kept the older ledger. Nobody else agrees before checking this and holding the agreement of the `keeper`. Two books with the same `last` to which one `keeper` agreed prove that it is at fault. This stops neither book.

For the comparison with `state` the name `pause` is left out, and `position` is `"0"` in every row of a name.

The first entries have kind `carry`. They post every open balance against `own` and name every open matter, until the state equals `carried.state`. A payment from outside that can still be taken back is posted against `reversible`, as in the first step of LDG-054 and in an entry of its own, with its `wwap.paid-in` in `records` and its name in `names`. Later steps then find it. Before that no other kind occurs except `turn`, and afterwards there is no `carry`. Another order is refused with `BINDING_MISMATCH`. An account whose owner has not shown an identity is called `old:` and its name in the older ledger. Afterwards it receives nothing (`BINDING_MISMATCH`), and its money leaves only to an identity that proves under the older rules that the account is its own. This proof is named in `records`. Old records keep the meaning and the checks that they had, and are not translated.

## 10. Payments between two books

**LDG-027.** The owner signs a `wwap.transfer` record, version 1, with the purpose `spend`.

| Member | Rule |
| --- | --- |
| `transfer_id`, `issuer` | Name, and the owner whose account pays |
| `book`, `via`, `to_book` | The first book, 0 to 3 clearing books in order (section 11), and the last book. No book occurs twice |
| `to_account` | The identity that receives the money |
| `amount`, `for` | Money above zero, and the digest of what it pays, or null |
| `fee` | The most that the owner pays the first book for the entry, an amount in the same asset, or `"0"`. It counts with `amount` under WIR-022 |
| `issued_at`, `expires_at`, `signatures` | `expires_at` is at most 31 days after `issued_at`. A longer or an empty period and an amount of zero are refused with `MALFORMED` |

Before that, software MUST show that the amount stays in transit without end if a book on the way disappears, and in which books a returned amount can end. The first book enters it before `expires_at`. One that comes later and was not entered gets an entry of kind `post` with its digest and name and without postings. The first book alone checks the signature and the limits of a working key. Every later book relies on the certificate of the entry before, which names the transfer. That entry names one book that decides next and has no value at any other.

**LDG-028.** A book publishes how much it accepts from each other book with an entry of kind `limit`: `book:` with that name may fall to minus this amount. An amount above the one in `limits` of `rules`, or above zero when none is there, is refused with `NOT_AUTHORIZED`. A book MUST NOT send a payment unless it holds a covered entry in which the next book has given it a limit. It names this entry in `records`. It SHOULD send no more than the limit in this asset allows, counting what it owes there and what is in transit.

A debt between two books is paid from outside, and only with money that is final. The book that receives the money enters it with a `wwap.paid-in` record whose `account` is `book:` and the name of the other one. The other one then lowers `book:` and raises `own` by this amount with an entry of kind `post`. This entry has the digest of the certified entry of the receiver as the only one in `records` and in `names`, and it counts as the consent of the receiver.

A return that comes after that is the loss of the record keeper of the receiver (LDG-055), and the debt stays paid. Before a book gives a limit, software shows how the other one can pay it with final money within `owed_for_seconds`.

**LDG-057.** A debt between books does not last without end. What another book owes is overdue as far as it is older than `owed_for_seconds`: what it owed after the last entry whose `recorded_at` is at least this much earlier than that of the present entry, less everything that lowered the debt since then, and not below zero. While a part is overdue in any asset, the book enters no `in` and no `pass` for a payment of that book. It refuses such an entry with `FUNDS_NOT_AVAILABLE`, and it can refuse the payment itself under LDG-029. What is already accepted stays, and a lower limit does not shorten this time.

By sending on a limit, a book agrees that the other one tells its members, and every book that gave it a limit, how much is overdue and since when, without anything about persons. A signed way to say this is a `wwap.attestation` (TRD-039 in WWAP Trade). It is a claim. The book that is named in it answers with the certified entry in which its payment came in.

**LDG-029.** Both sides number the payments from one book to another from `"0"`. An entry has the other book in `to` when the money goes there, and in `from` when it comes from there.

| Member | In | Rule |
| --- | --- | --- |
| `book`, `sequence` | Both | The other book, and the number of the payment. In `taken`, both of the decision |
| `account` | `to` | The owner who gets the money when it returns. null in `taken` |
| `entry` | `to` | In `back` and `taken`, the digest of the decision of the other book. null in `out` and `pass` |
| `open` | `to` | In `taken`, the list `open` of this decision. Otherwise null |
| `entry` | `from` | The digest of the entry that sent the payment |
| `open` | `from` | The numbers of that book that this one has not decided after this entry, in order. The last one is always the next number, so all higher ones are open too |
| `refused` | `from` | How many payments of that book this one has refused, this one included |

| `kind` | At | Contains | Postings of the amount | Counters |
| --- | --- | --- | --- | --- |
| `out` | First book | `by`, `to`, `names`, perhaps `spent`, and in `records` the transfer and the limit | Owner `free` down, `book:` next `held` up, and the price from the owner to `own` | `sent` + 1, new `transit` row |
| `in` | Last book | `from`, and in `records` the transfer | `book:` before `free` down, `to_account` `free` up | `sequence` leaves `open` |
| `refused` | Any later book | `from`, and in `records` the transfer | None | `sequence` leaves `open`, `refused` + 1 |
| `back` | Book that sent | `to` | `book:` next `held` down, owner `free` up | `returned` + 1, the `transit` row ends |
| `taken` | Book that sent | `to` | `book:` next `held` down, `free` up, for all rows that it closes (LDG-049) | These `transit` rows end |

A book decides each payment of another book once, whatever its age, with `in`, `pass` or `refused`. `sequence` MUST be one of the numbers that are open. It refuses a payment only when its limit in this asset, `rules`, LDG-024, LDG-046 or LDG-057 does not allow it, or when it knows no limit of the next book that covers it. Another refusal gets `NOT_AUTHORIZED`. Every member MUST check the certificate of the other entry itself, and that the amount, the transfer and the books in it agree. For a book that never had a limit in any asset it enters nothing and answers `NOT_AUTHORIZED`.

When a book lacks a number, it asks the other book and at least two holders for it at once. It decides new numbers in order. It passes over a missing one only when the sending entry of the payment that it decides has a `recorded_at` more than 2,592,000 seconds (30 days) before its own. From then on the missing number stops nothing. It stays in `open` and can still be decided once. `open` has at most 257 numbers, so when it is full, no later number is decided. The `recorded_at` of `in` and `pass` is not earlier than that of the entry that sent the payment. A writer whose clock is behind waits. An entry that breaks this is refused with `BINDING_MISMATCH`.

**LDG-030.** Money returns only with an entry of kind `back`, for a certified entry of kind `refused` for this payment whose `from.refused` is `returned` + 1. A payment without a `transit` row cannot return. A timer, silence or the word of the owner MUST NOT return the money.

**LDG-062.** A transfer travels with Submit. `record` is the transfer. `with` is empty for the first book. For every other one it has the certificate of the entry that sent the payment there. The reply has in `records` the certificate of the entry with which this book decided. The same message again gets the certificate of every entry that this book has made for this payment, also `back`, and has no second effect. A book that cannot enter the payment yet answers `BUSY`: one that waits for a lower number (LDG-029), and a first book while the limit of the next one has no room left.

The writer MUST send each payment to the next book and repeat this until it holds the decision. The owner can send the same messages itself, also to a member, which passes them on.

`expires_at` concerns the first book only. Until then it can still enter a transfer that it answered with an error. When this book has not entered the transfer before a covered checkpoint that is issued at `expires_at` or later, it never will, and answers `NOT_CURRENT`. The list of WIR-055 shows the owner what happened. Either the amount is in `balances`, or it is in transit and stands in `other` with the type and the digest of the transfer. A book lists there each payment in transit whose `to.account` is the identity that asks, also when it has arrived and `taken` is still missing. So software counts an amount once, where the latest decision that it holds has put it.

**LDG-049.** The book that sent payments enters `taken` when it holds a certified decision of any kind whose `from.refused` equals its own `returned`. The entry closes, as accepted, every payment in transit whose number is lower than the last one in `open` of this decision and is not in `open` itself. A book SHOULD do this at least once a day.

**LDG-046.** The writers and members of its present term ask and act for a book. Whoever does not know the one that asks fetches the newest certificate of that book first.

Before a book gives a limit, software MUST show the sum of all its limits and this sentence with the numbers: "If the members of this book are dishonest, you can lose the whole limit, and every other book can lose its own at the same time."

At least once in 24 hours a book MUST report the newest covered checkpoint on which it relied, for each book with a limit above zero, to at least two holders of the name of that book under MSH-065 of [WWAP Mesh](mesh.md), and compare it with those that they show. It SHOULD choose at least four, so that two can answer when others are gone. They stay the same, and that book MUST NOT choose them. A contradiction is a case of LDG-024. When nobody has answered for 24 hours, or the holders show only a shorter history, software tells the user and proposes the limit `"0"`.

This delays no payment, except that for a credit above the amount in `compare_above` every member makes this comparison itself before it gives `seen`. Count each holder once and check every answer, also a later one from the same holder. A checkpoint of another book is refused with `BINDING_MISMATCH`. When fewer than two distinct holders answer or one shows a contradiction, the payment waits or is refused.

Units of two issuers are two assets. Software MUST NOT add them or treat them as equal. It shows with each balance the books on whose debts it rests, up to the one that issues the asset, and shows it as not redeemable while the issuing book stands still or has a proven fault (LDG-024).

**LDG-063.** The manifest of a writer states between which books money can move, in the extension `book-ways/1`, which is never critical. Its value is an array of 1 to 16 objects `{"book", "from", "to"}`, one for each book that it writes, sorted by `book`. An empty array is `MALFORMED`. A book with no known ways has an object with two empty lists. `from` lists the books from which this one takes payments, and `to` those that it can pay. An item is `{"book", "asset_id", "exponent", "position"}`. `position` is that of the newest entry of kind `limit` for this way: an entry of this book in `from`, and one of the book in the item in `to`. Everyone can ask for it (LDG-038) and check it. Both lists are sorted by the first three members, have no two items with the same three, and have 0 to 1,024 items. No item names the book of its own object (`BINDING_MISMATCH`). A writer with more leaves out those that it chooses.

The list `from` of the book that receives decides. The list `to` of the book that pays counts only when the other manifest is not at hand or its `from` has 1,024 items. The lists of the first and the last book show the direct way and every book that can stand alone between them. Those of the books in `to` of the first and in `from` of the last add every other way that LDG-027 allows. A book counts between two others only when the manifest of its writer names the profile `wwap:book-clearing/1`, because every other book takes payments for its own accounts alone. Software takes the shortest way whose books the owner accepts.

A way is a statement and not a promise. A limit can be used up, and every book can still refuse. When software finds no way, it says so and shows which manifests it has read and their `issued_at`. It MUST NOT say that there is none.

## 11. Clearing (optional profile)

**LDG-050.** A clearing book lets many books pay each other without a limit for each pair. It is an ordinary book whose name stands in `via`. It enters a payment that is not for itself with one entry of kind `pass`, which joins `in` and `out`: it contains `from`, `to`, and in `records` the transfer and the limit of the next book. `book:` before `free` goes down, `book:` next `held` goes up, and the counters and the `transit` row are those of both. `to.account` is the `issuer` of the transfer. `refused`, `back` and `taken` apply unchanged.

- A clearing book gives a book that pays through it the limit `"0"`. That book therefore pays in from outside first (LDG-028), and `book:` with its name never falls below zero. A promise of the clearing book itself is not a payment. The clearing book enters it when it is final (LDG-054).
- Before a book pays in, it gives the clearing book a limit that covers the new amount and what the clearing book still owes it. Otherwise LDG-004 refuses the entry with which it books the payment. It can lose this limit when the clearing book is dishonest (LDG-046). The same limit lets the clearing book send money back to it.
- Each next book gives the clearing book a limit under LDG-028. It is the most that this book can lose if the clearing book is dishonest. All books that pay or are paid through it can together lose the sum of the limits that they gave to it. These limits do not protect the payers. What payers send through a dishonest clearing book can be lost. Software MUST show this sum, as far as these limits are published.

## 12. A record keeper that uses a book

**LDG-031.** A quote whose payment is kept in a book carries the critical extension `book/1` with `{"book", "term_record", "fee"}`: the name, the digest of the present `wwap.book` record, and `"0"`. Its `record_keeper` is one of the `writers`, and it stands for the book. By accepting, the caller accepts this group. Before that, it MUST hold a certificate of the head, because a quote proves no term, and SHOULD keep a manifest of every writer and member. It compares `term_record` with the newest term that it knows, and accepts no quote that names another. The book never refuses a record because the term has changed since. LDG-056 says what its software shows.

The payment pair is `{"rail": "clearing", "record_keeper": writer}` (WIR-029). The writer MUST be different from the caller and the provider. The caller MUST hold its verified manifest with an endpoint (WIR-050). Another rail, a keeper outside the writers or a different book or term gives `BINDING_MISMATCH`. Unknown names still follow WIR-048. The acceptance binds the book, term and zero fee by `quote_digest` (WIR-031). A second `book/1` on the acceptance itself is `MALFORMED`. The provider still signs its quote, and the caller still signs its acceptance.

Every other record that orders money at a record keeper and names one of the `writers` for this, such as a payment or an allowance, carries the same extension. `fee` is then the most that the signer pays for the entry, in the asset of the record, and counts under WIR-022. Such a record has effect in this book only. A book refuses with `BINDING_MISMATCH` a record that names one of its writers but not this book.

For a record with this extension, these rules of Core change.

| Rule | What applies instead |
| --- | --- |
| WIR-014, WIR-016 and WIR-036, signatures | A record that the book makes has no `signatures` (LDG-032) |
| WIR-041, another record keeper | Each writer of the book, also a later one, acts for the `record_keeper` that the record names |
| WIR-040, WIR-053 and WIR-054, whether an operation was decided before | What the entries say, also under a name that has ended (LDG-041) |
| WIR-053, how long records are kept, and the note | LDG-043 and LDG-011 |
| WIR-059, money that can be taken back | LDG-053 to LDG-056 |
| TRD-050, a payment out | LDG-058 |

**LDG-064.** A caller whose money lies in another book moves it to an account of its own in the book of the quote, and then buys there as usual. The order is quote, transfer, acceptance. In the transfer, `to_account` is the `issuer` and `for` is null. The caller MUST NOT send the price to the provider instead, because then nobody holds it while the work is done.

Before it signs the transfer, the caller MUST

1. have made every check of the quote and its papers that it makes before an acceptance,
2. hold a certificate of the head and a manifest of a writer with an endpoint for each book in `via` and `to_book`,
3. find that the policy of its owner accepts each of these books for this amount. A provider can have founded the book itself, and no record shows that members are independent,
4. find that the key with which it goes on may spend this amount in `to_book` and in each book in `via`, because the money can end there (LDG-034),
5. store the transfer like an acceptance (WIR-032), and
6. show the amount, the price of the entry, the numbers of LDG-002 and LDG-056 for each book, the warning of LDG-027 and whether it knows a way back.

If the price is zero or the account already has enough free, the caller makes no transfer. Otherwise it moves the shortfall, and at least `opens_with` when it has no account there. It can move more and buy several times, which is better than one transfer for each small purchase. An empty account ends. So the caller leaves something in its account in the first book, or what comes home later has to reach `opens_with` there. The transfer SHOULD NOT expire later than the quote. A quote with `book/1` SHOULD last at least 900 seconds, so that the money can arrive. After a transfer the caller MUST hold the certificate of the entry `in` before it accepts. It checks the quote again, including its expiry and the latest term under LDG-031. If the term changed, the caller needs a fresh quote. If the quote expired or changed, the money that reached the caller's own account stays there. Neither event calls for another transfer. A change of term after the caller sent the acceptance does not cancel that acceptance.

| Newest entry that the caller holds | Where the money is | What the caller can do |
| --- | --- | --- |
| None | In the first book, or already in transit | Repeat the same transfer. After `expires_at`, ask under WIR-055 (LDG-062) |
| `out` or `pass` | In transit | Bring the certificate to the next book. Nothing else can return the money (LDG-030). When an earlier payment of somebody else is missing there, this one can wait for it for 30 days (LDG-029) |
| `refused` or `back` | In the account of the caller at the book that sent it, as soon as this one has entered `back` | Send it on by another way, or home |
| `in`, the quote is open | In the account of the caller in the last book | Accept |
| `in`, the quote has ended | The same | Ask for a new quote, send it home, or order it out there (LDG-058) |

A transfer is not an acceptance. While one is stuck, the caller can buy elsewhere and does not buy twice, but both amounts are then away. Software shows this first.

What a purchase returns, by a refund, a decision or a date, comes back in the book of the quote. The caller sends it home with a transfer of its own. A provider lists only books that the policy of its owner accepts, because its pay stays there until it moves it. If it has moved it, it brings back what a refund needs.

The caller's own software counts only the `fee` of a transfer to its own identity in the total of WIR-022. Each book counts the whole amount, also when the payment came back.

**LDG-032.** The book makes a statement, such as a receipt, a hold, a refusal or the result of a payment, by having it in `results` of a covered entry. `issuer` is the `record_keeper` that the quote or the payment names, also when another writer or a later term makes the entry. The record then has no `signatures`. Its proof is a `wwap.certificate` with this entry, which travels in the same body: in `with`, or in the reply to Submit in `records`. A receiver MUST refuse such a record without this proof with `EVIDENCE_MISSING`, and a party MUST NOT free or spend money without it. A change of writer or members does not replace the record keeper in the sense of TRD-013.

For each result of the book, find its digest in the `results` of a covered entry of that book. One certificate can prove several results. Several certificates can prove the same entry, which still counts once. Their order makes no difference. Ignore proofs for other books. Without a certificate of this book the proof is missing. If the supplied certificates of this book prove no entry with the result, refuse with `BINDING_MISMATCH`. A separate signature on a copy of the result changes neither its digest nor the need for this proof.

**LDG-034.** For a working key, take the entries in `limits` of its delegation with the asset and exponent of the amount (WIR-022). Any that name a present or earlier writer apply to the whole book. Take the lowest `max_per_operation` and the lowest `max_total` of those entries, even if they come from different writers. Only if none names such a writer does the entry with `record_keeper` null apply. An amount above zero without an applicable entry gives `NOT_AUTHORIZED`. Each book counts alone, so an identity that writes two books has the limit once in each.

**LDG-051.** A newer identity record or a revocation has effect in a book from the entry of kind `post` that names it in `records` and its identity in `names`. This entry has no postings. A member that received one gives no `seen` for a later entry that rests on the ended authority before it is entered.

This applies only to records that decide about an entry, such as the order of an owner, and there it takes the place of the instants in WIR-021 and WIR-023. For all other signatures these two apply, in a certificate as LDG-014 says.

**LDG-045.** When balances of an asset change with time without an entry, the `document` in `rules` states a factor for it: an exact function of the whole seconds since one fixed instant, with integer steps and rounding. The book posts shares, which do not change, and software shows shares multiplied by the factor.

## 13. Messages, codes and names

**LDG-036.** Signed records travel with the operation Submit of WIR-043. A writer sends a checkpoint in two rounds. In the first, `with` has the new entries, their records and certificates, and the statements that covered the checkpoint before, and the reply has the statement `seen`. Entries, records and certificates that do not fit come in further copies (WIR-043). Assemble entries for one history by position and check the resulting root. Until it has all, a member answers `EVIDENCE_MISSING` and keeps what came. In the second round, `with` has the collected statements `seen`, and the reply has the statement `checkpoint`. A turn, with the proof for its `start` in `with`, and a `wwap.book` record are sent in the same way, once. The entries, records and statements for the same turn can come in any order across copies. A member counts only statements that still hold when it gives the turn. When a message comes again, the member repeats the statement that it made, signed with its present keys, also after a later turn, and adds the statements `seen` that it was shown. For `rescue-seen` and `rescue`, LDG-061 decides the response instead, including `NOT_CURRENT` for a round that has not begun and `EPOCH_ENDED` for a late round. After the end of its term it repeats only what LDG-021 lets it sign.

**LDG-037.** A `wwap.book-read` record, version 1, asks for parts of a book.

| Member | Rule |
| --- | --- |
| `issuer`, `audience` | Who asks whom. Both null in an anonymous question, which has no `signatures` |
| `book`, `known_term` | The book, and the digest of the newest `wwap.book` record that the reader has confirmed, or null |
| `positions` | 0 to 256 positions, as counters, to be proven in the certificate |
| `names` | 0 to 1,024 sorted digests: entries, tiles, nodes, rows, records and names of LDG-041 |
| `nonce`, `issued_at`, `signatures` | Under WIR-038, with the purpose `ask` |

Over HTTPS it is `POST /wwap/v1/books/read` with `{"record", "evidence"}`, and over the frame operation 42 with at most 4,194,304 bytes. The reply is `{"certificate", "objects", "evidence"}`: the certificate of the newest head with the entries asked for, and the bytes of each name that the answering party has, as in WIR-043. What it does not have or may not give is left out. If the terms do not fit into the message, the certificate ends with the last covered checkpoint of an earlier term. The reader confirms it and asks again with the newest `known_term`, until a reply brings no further term. The reader finds a record by its record digest, and everything else by its raw-bytes digest. An object that nobody asked for is refused with `BINDING_MISMATCH`.

For a name of LDG-041 the certificate has the entry at the greatest position with it, also when the name has ended, so any member can show a party its result while the writer is silent. A reply without this entry proves nothing.

Only the present writer answers questions of Core, such as a lookup or the one of WIR-055, whose list it signs itself. Another writer refuses them with `EPOCH_ENDED`.

**LDG-038.** Writers and members MUST answer this question. A responder MUST give the items below only for the requested book and only to those shown. Use the present term of that book, also for earlier entries.

| Item | Who may receive it |
| --- | --- |
| Heads, tiles and entries of kind `limit`, `turn` or `members` | Everyone |
| Rows and nodes | The writers, members and standby members, those of the next term once agreed as below, and the `readers` in `rules` |
| Any other entry | Everyone entitled to rows, each identity whose account or record the entry contains, and the writers and members of a book it names in `from` or `to` |

Keep rows and nodes private because a digest of a row can let someone guess its account and balance.

For this decision, the writers, members and standby members named in the next `wwap.book` record qualify once at least `quorum` distinct present members have consented to that record with identity keys. Count the issuer's signature too if it meets this rule. A working key does not count here, even for LDG-059.

An entry is at most 262,144 bytes and a message at most 4,194,304. The codes that this document adds:

| Code | HTTP | What the sender does |
| --- | --- | --- |
| `EVIDENCE_MISSING` | 422 | Send the records on which this one depends first, such as identity records, the delegation or earlier entries |
| `EPOCH_ENDED` | 409 | Fetch the newest certificate. A higher term or epoch is valid, or the term has ended |
| `BOOK_CONFLICT` | 409 | Stop. LDG-024 can apply, and a repeat does not help |

For the messages of this document, `EVIDENCE_MISSING` takes the place of the code in the last sentence of WIR-024.

The registries have the record types, purposes, entry kinds, codes and profiles of this document, the extensions `book/1`, `outside/1` and `book-ways/1` and the frame operation 42.

## 14. Conformance

| Profile | An implementation does this |
| --- | --- |
| `wwap:book-reader/1` | Checks certificates, conflicts and older entries, reads and rebuilds |
| `wwap:book-caller/1` | Reader, plus the duties of a caller in LDG-031 and LDG-032, what LDG-063 says about software that looks for a way, and LDG-064 |
| `wwap:book-member/1` | Reader, plus the duties of a member, also in a book with standby members (LDG-059 to LDG-061) |
| `wwap:book-standby/1` | Reader, plus the duties of a standby member in LDG-011 and LDG-059 to LDG-061 |
| `wwap:book-writer/1` | Member, plus the duties of a writer and section 12 |
| `wwap:book-transfer/1` | Writer, plus section 10 |
| `wwap:book-clearing/1` | Transfer, plus section 11 |

**LDG-039.** A claim follows WIR-049. A member or writer MUST also pass these scenarios with its real storage.

1. Power fails at every point between storing, noting and sending. No contradictory signature appears, and the member goes on after the start.
2. One member starts from an old backup, and then all of them at once. None signs before LDG-011 allows it, and the book goes on.
3. The writer signs two histories and one of 4 members signs everything. No two contradictory checkpoints are covered, and a successor can continue.
4. The writer is destroyed with uncovered entries that one member has confirmed, and its keys are revoked. The next writer is no member and is destroyed during its takeover. A successor continues, no covered entry is missing, and parties succeed with the same bytes.
5. The writer sends empty checkpoints, leaves out one record, sends itself `planned` turns, or shows its checkpoints to one member only. A successor takes over.
6. The old writer returns and goes on signing. Members answer `EPOCH_ENDED`.
7. A payment and a change of members compete in every order of messages. The payment is covered and delivered once, or not entered, also by a service that learned of the new members first.
8. The writer is lost right after the change of members was confirmed. A turn completes the same change, and no second group exists.
9. One transfer certificate is shown twice, to a copy and to another book. There is one credit.
10. The next book is silent for a year, then refuses. The money returns once, and only then.
11. All members lose their machines. A reader rebuilds from a keeper up to the last covered checkpoint.
12. One entry of another book never arrives. After 30 days the later payments are decided, and the missing one is decided once when it comes after all.
13. No quorum can be reached for longer than the time in LDG-019, and nothing waits when it is back. The first checkpoint states the pause, and a party that was cut off is still in time.
14. A bank takes a payment back while the money is at a second book, and once more while it is behind a clearing book. The payees keep it, the book into which the payment came shows what is missing, and the debts between the books stay. The same message arrives twice and changes nothing more.
15. A bank takes a payment back 540 days after it came, when the purchase has left the state. The book enters it and shows it as missing. No account of an owner and no receipt changes.

A member or standby member of a book with standby members MUST also pass these.

16. More than `n - q` members are lost for good, and `rescue_seconds` pass. The programs prepare everything and sign nothing. A person at each old member and standby member that takes part sees the six items of LDG-060 and confirms. The book goes on with every covered entry, and its first entry states the pause.
17. The first proposers are gone, and one dies after some standby members gave `rescue`. A later one completes the same record, also when it became ready only near the end of its round. No second rescue is valid.
18. A person withdraws before the first statement was sent. This record is never completed, and nothing says that somebody withdrew. Another one needs a new confirmation everywhere. What was sent before counts only for the first record.
19. An old member that nobody could reach comes back after the rescue. It learns of it, signs nothing more for the halted term, and gives the certificate to everyone who asks.

## 15. Security considerations

- **Too many dishonest members.** With more than `2q - n - 1`, two histories can be covered. This is not prevented. It is proven when the two meet, so parties and keepers should exchange heads.
- **Cheating old members during a rescue.** When *k* old members take part in a rescue, the halted term can still reach its quorum and cover a second history if at least `k - (n - q)` of them cheat. With 13 members and quorum 9, a rescue with 5 old members needs only 1 cheating old member for two histories, and a rescue with 8 old members needs 4. Collecting all reachable old members raises this number, and software shows it openly (LDG-002), but the risk cannot be removed while fewer than `quorum` old members rescue the book. When the two histories meet, LDG-024 proves the fault and stops the rescued term.
- **Standby members, rival rescues and total loss.** Two rival rescues of the same term require at least `2 * q_s - n_s` dishonest standby members. If standby members lose their identity keys or fork over time without being replaced, or if fewer than `n - q + 1` old members survive, the book stops and people decide outside this protocol. Standby members alone never continue the book.
- **Human confirmation cannot be proven by the protocol.** LDG-060 and LDG-061 require a person to confirm each rescue record at every participating old member and standby member, and forbid settings that confirm in advance or for all cases. No protocol record can prove that a person reviewed the information and confirmed it, or that out-of-band contact with a missing member took place. No record member pretends to prove this; a modified program or an operator who automates signing produces the same valid signatures.
- **Early replacement with working keys.** Under LDG-059, `quorum` working keys can promote one listed standby at a time only without adding outsiders, placing silent members into `standby`, or weakening quorum, standby quorum or rules, and one writer cannot frame a live member because honest members check direct `seen` statements and probe the member first. However, `quorum` compromised working keys can already confirm arbitrary entries and can also promote a listed standby. When the first writer is replaced, by this rule or by a rescue, the new first writer becomes the record keeper and owes what `missing` shows (section 4.1). Whoever agrees to be a standby member should know this.
- **Old terms.** A name leads newcomers to the present members only while a quorum of each earlier term has statements with keys that still count. Otherwise they need a `wwap.witness` record (MSH-014) that an issuer whom they accept made for these statements in time, or the digest of a later term from somebody whom they trust with the history. Whoever holds such keys of an old quorum can show them a false book, so they ask several holders. Readers that confirmed a later term are not affected.
- **Waiting for a member.** After several losses the longest history that a quorum stated can rest on statements of which too few can still be shown. The book then waits until a member that holds one is back. It loses no covered entry.
- **Limits.** Dishonest members of one book can use its whole limit at every other book at the same moment. Only the sum of the limits bounds this, also behind a clearing book. No limit bounds what payers lose through a dishonest clearing book (LDG-050). The daily comparison of LDG-046 ends a theft that lasts longer than a day and undoes none.
- **The issuer of an asset.** When its book is dishonest or stands still, everybody who holds claims on it is harmed, however many books there are.
- **Money from outside.** As many dishonest witnesses of one account as `witnesses_needed` can enter money that nobody paid. One witness is enough to state a return or a loss that did not happen. A false return lowers an account only while its payment is not final, and everything else is charged to the record keeper. The rail sees all of it, so the owner and the record keeper compare the records with their statements of account. A witness that is wrong about `reversible_until` puts the risk on the record keeper without saying so.
- **One payment for two books.** Two statements of one witness prove a fault. When two books list one account outside with two witnesses, or under two spellings, both can count one payment, and no record shows it until they are compared. An account outside for each book prevents it. In one book the members compare the accounts in `witnesses` before they consent to a term, because two spellings of one account count a payment twice.
- **Small payments.** Each payment from outside costs an entry, a signature of each witness that it needs and a name that stays for good, whatever its amount. The smallest payment in the service `account` bounds this. Below it, the witness signs nothing until the sum is large enough or the money has been sent back.
- **Money that can be taken back.** `reversible` and `missing` show the risk and do not remove it. When the record keeper does not pay, somebody in the book gets less, and this document does not say who. That is a matter of law and of the text in `document`. After the money is final in the book, a court or a rail can still take it back, and then the record keeper lacks it. The amount in `reversible` of `rules` does not bound this, and over a year many losses below that amount can add up to more. Whoever is paid from outside into its own account carries this risk, also when somebody else sent the money. Whoever is paid from an account or a hold in the book does not.
- **Two returns of one payment.** A payer can ask for its money at the bank after the money has left the book again. The account then has nothing left, and the record keeper loses it. It can let such money wait, or pay it out only to where it came from.
- **Dishonest writers.** One that holds a record back is replaced by the next. A dishonest one that follows can hold it back again, and one that asks for `turn` again and again can delay an honest one without end. The time in LDG-019 is long enough for the first, not for the second.
- **Instants.** The order of entries is proven. A writer that does not show the members that a checkpoint is covered can still date the next entries before it.
- **A purchase with money from another book.** The caller can lose the amount once, to the book that has it at that moment, and the prices of the entries. The provider can lose its pay only to a book that it chose itself, never to the book of the caller or a clearing book, because it begins when the last book has the money. That book can lose the limit that it gave to the one before, and a book that paid in can lose the limit that it gave to the clearing book. Every book on the way learns the caller and the amount, but not the provider.
- **Silence.** When a book disappears, payments to it stay in transit. Nobody can tell from outside whether they were accepted, so no rule returns them.
- **Pressure.** A quorum can be ordered to sign. Choose members in different countries, trades and hosting companies.
- **Privacy.** Writers and members see every entry. A book on the way of a transfer sees its payer, payee and amount. Outsiders see how often a book changes, and with `outside/1` how much of its money can still be taken back or is missing. When few payments come in between two checkpoints, this shows the amount of one. A book that lets no money be used early shows only losses. The names of payments outside stay in the state, and whoever sees all rows can compare them with the statement of a bank.

## 16. Why it works this way

Two groups of *q* members share at least `2q - n`, so within the tolerated number they share an honest one. It confirms only histories that extend each other, so contradictory checkpoints of one epoch are never both covered. It accepts a turn only if `start` contains everything that it confirmed, so each covered entry is in every later start. A change of members ends its term, and only one such end can be covered.

For the same reason, all histories that a quorum has seen in one epoch extend each other, so within the numbers of LDG-002 a new writer always finds a `start` that enough members accept.

A member cannot compare the instants of old entries with its clock, and what it alone knows does not show whether the others confirmed them. If it refused a `start` for this, the book could stop for good. Of `2q - n` members at least one is honest and has checked the entries in time.

A return changes only the account into which the payment came, as long as the payment is not final, and accounts of the record keeper. So a payee needs to know nothing about the bank of the payer, and what is final in a book stays final. The other way would be to follow the money through later payments. Every entry could then change for years, a payee in good faith would pay for somebody unknown, and another book could not be asked at all. Rails work in the same way: a bank takes back its own credit to its customer, not the money of the shop where the customer spent it. The amount in `rules` bounds what can go missing at one moment by the ordinary rules of the rails. A return after `reversible_until` comes on top. The 30 days with which a new book begins to let others owe (LDG-052) and the 10 days after which an order out ends (LDG-058) are choices, and nobody has measured them.

Such a late return does not lower the account of the owner. Otherwise nothing that came through a bank would ever be final, one witness could empty any account years later, and the date that everybody saw would mean nothing. The record keeper chose the witness and the rail, and it can ask its customer for the money outside the book.

The writer cannot choose the postings of a return, so it cannot spare one owner or burden another. The money waits in the account of its owner and not with a witness, so that the owner sees it and the sums add up at each moment.

A purchase that two books decide together would need an answer from both. When one is silent, nobody can tell whether it has decided. Every rule with a timer then takes the money from somebody who did nothing wrong. So the money moves first, while it still belongs to the caller, and then one book alone decides about the purchase.

The program `python3 standard/tools/check_ledger.py model` visits every order of messages in a small book: 4 members with quorum 3, one of them dishonest, dishonest writers in two epochs, and two entries that exclude each other. In each state it asks whether the honest members still accept a `start` when the dishonest one falls silent.

| Rules | Result | States |
| --- | --- | ---: |
| As written | No contradiction, no covered entry lost, always a `start` | 7,299, all |
| One honest member also starts from an empty backup | The same, but no `start` in 8 of 21,603 states | 28,902, all |
| The same, and its note has one history or is missing | Contradictory histories are covered | Stops at the first fault |
| One honest member refuses an entry for what only it knows | No contradiction, always a `start` | 20,991, all |
| The same, also in a `start` | No `start` in 918 states | 17,669, all |
| Without the statement `seen` | Honest members confirm contradictory histories. No `start` in 55 states | 684, all |
| Without the proof for a `start` | A turn begins with an entry whose instant no honest member accepted | Stops at the first fault |
| A `start` can leave out what a member confirmed | A covered entry is lost | Stops at the first fault |
| Quorum 2 of 4, or 2 of 3 | Contradictory histories are covered | Stops at the first fault |

In the second row, more members have failed than LDG-002 allows. The model leaves out clocks, reasons, signed records, three epochs and larger groups.

In `check_ledger.py waits`, `n - q` dishonest writers hold back a record, one after another and each as late as it can, with `planned` turns in between. An honest writer follows after at most three quarters of the first part of the time in LDG-019. When a `planned` turn starts the times again, they stay for good.

In `check_ledger.py votes`, 2 to 5 honest writers ask for a turn at once. One of them writes after at most 55 seconds in 400 runs. Without the random wait, 65 of these have no writer after 10 minutes.

In 24 random runs of `check_ledger.py payments`, 2 books pay 2 others through 1 to 3 clearing books in a row. One sending entry of ten comes 35 days late or never, and one payment of ten is refused. In some runs a book sends money that nobody has, or disappears. Of 2,134 decided payments none was closed wrongly or arrived twice, honest books kept every sum, and each book lost at most its limit. When `taken` ignores the list `open`, 128 payments are closed wrongly.

The program `check_ledger.py returns` plays 40 random runs in one book with 6 people and 500 as the amount in the rules: 2,069 payments from outside, 1,854 returns, 587 orders out and 314 thefts. 919 returns came after the payment was final, 684 were above what was left of it, and 50 orders left after they were refused. After each of 8,900 entries, what the book owes less `missing` was what the bank held, apart from money that the record keeper had earned. No return changed the account of anybody else, and none after the last step changed the account of the owner. In 3,708 attempts to let another person pay or to spare whoever had to pay, the entry was refused. The most that was missing at one moment was 764, because late returns and thefts come on top of the amount in the rules. This tests one book with an honest witness and says nothing about how often banks take money back.

For a rescue under LDG-060 and LDG-061, any old quorum of size *q* and any old rescue group of size *k* (`k >= n - q + 1`) share at least `k - (n - q)` members. When all old members are honest, at least one shared member either confirmed the covered history before signing `stop` (and refuses any shorter or contradicting `from`), or durably recorded `stopped` in its LDG-011 note before signing `stop` (and refuses to sign later term checkpoints or turns). Two-phase standby agreement (`rescue-seen` then `rescue` with a durable lock) intersects in at least `2 * q_s - n_s` standbys across rounds, so with fewer than `2 * q_s - n_s` dishonest standbys no two different records can both complete, even across skipped rounds and higher-round unlock proofs. This does not mean nothing can block: a rescue stops when fewer than `n - q + 1` old members or `standby_quorum` standbys survive, when a person declines or withdraws confirmation so no record reaches the required signatures (including declining an already-locked record when no other standby quorum can unlock it), when messages are delayed indefinitely, or when LDG-024 stops the book on a proven conflict; and a light replacement cannot run when no standby can be spared under condition 3 of LDG-059 until operators add standbys with identity keys.

In a light replacement nobody who stays agrees again, because neither its duties nor the rules change and a quorum has checked the silence. Otherwise two members that fall silent together would block each other's replacement. The first writer can still hold up the others until it is due itself, because it signs the record.

Clock-based rounds need standby members' clocks to stay within 300 seconds of one another, and a `silent_seconds` that is longer than one exchange of messages with all standby members. A member whose clock is behind can answer `NOT_CURRENT` to an early copy and accept the same message when its clock reaches the round. A proposer that becomes ready near the end of its round can still finish after that end, because receivers ask only that the round has begun.

The numbers that LDG-059 recommends for 13 members come from simulations with assumed rates of loss, not from operation. The program for them is not part of this standard. One event decides the result: something in common that takes 3 to 6 of the 13 members away for 1 to 4 days. When it happens once in five years on average, the book stands still at least once in about 40 of 100 runs of five years. In these runs no other `replace_seconds` changed that. A worse event is a wave: within 14 days each of the 26 members and standby members is lost for good with a probability of 40%, one after another. When it happens once in five years on average, the book stops for ever in about 25 of 100 runs of five years, with a `replace_seconds` of 7 days and `standby` filled every 90 days.

The program `python3 standard/tools/check_rescue.py` covers:

- exhaustive two-epoch crossing and single-epoch equivocation message-order exploration for `n = 4, q = 3` (8,335 and 1,842 states) and `n = 7, q = 5` (545,598 and 44,672 states), including in-flight `checkpoint`, `turn` and `stop` statements, crashes between writing the LDG-011 note and sending the answer, monotonic network retention of earlier `stop` statements, returning old members after the rescue, and a negative control disabling the LDG-011 note across crashes (0 splits and 0 lost covered entries with honest members; split reproduced when the note is disabled);
- exhaustive two-round standby checks for `n_s = 4, q_s = 3` (884 states), `7/5` (11,418 states), `8/5` (27,563 states) and `8/6` (20,515 states), exhaustive three-round standby checks with round skipping and higher-round unlock proofs for `n_s = 4, q_s = 3` (216,353 honest states and 37,252 states with 1 dishonest standby, covering 4,272 skipped-round completions and 6,844 higher-round unlocks), plus fixed-seed sampled standby checks for `8/5`, `8/6` and `13/9` (0 rival rescues within fewer than `2 * q_s - n_s` dishonest standbys, and rival rescues from `2 * q_s - n_s` dishonest standbys);
- absolute clock-round advancement with up to `|standby| - standby_quorum` standby members gone for ever (including the first proposers and wrap-around skips), showing that rescue completes once a live proposer's own round begins and stops when more than `|standby| - standby_quorum` standbys are lost;
- exhaustive clock-round searches over every choice of 1 cheater for `4/3` and `5/4` (longest wait 2.5 `silent_seconds`) and every choice of 2 cheaters for `7/5` and `8/6` (longest wait 3.5 `silent_seconds`), with the old heard-based rule as a counterexample that can block for ever; directed checks of a far-future round (`NOT_CURRENT`, note unchanged, later completion), readiness near the end of a round, a clock 200 seconds behind, and a proposer's own begun round older than the present round;
- standby history admission when holding a covered checkpoint equal to `from` (accepted), shorter than `from` (accepted), or longer than or contradicting `from` (`NOT_CURRENT` before a valid rescue, `BOOK_CONFLICT` after a valid rescue, `EPOCH_ENDED` for ordinary old messages);
- the minimum `4/3` standby pool (light replacement not proposed, operator warned, identity-key change replacing and replenishing at once accepted), two silent members at once (silence kept across terms, promoted-member gate lifting on its first covered checkpoint of the new term, and expiry after `replace_seconds` if the promoted member itself falls silent), rescue with `last_covered = null` (`issued_at` of the halted `wwap.book` record used in `c` of LDG-019), earliest-ready selection, collection termination, per-record confirmation binding and withdrawal before the first signed statement;
- exact cheating-old-member thresholds `k - (n - q)` for every *k* (exhaustive for `4/3` and `7/5`, sampled plus adversarial for `13/9`), fixed-seed sampled message-order simulations for `13/9`, and a 5-year simulation of losses and replacements with a `replace_seconds` of 3 and of 7 days. With the numbers of LDG-059 for 13 members, the quorum was lost in 4 of 500 runs when people filled `standby` every 90 days, and in none when they did so every 30. Here each member is lost for good once in two years on average and for 5 days as often, one by one. Nothing takes several away together.

The model does not cover real clock behaviour or arbitrary clock skew and message timing, cryptographic signatures, identity-key rotation or working-key expiry, more than two epochs, exhaustive standby lock exploration beyond three rounds or larger groups than listed, histories longer than two entries, arbitrary permanent message loss at every crash point, human behaviour, or a running implementation of WWAP Ledger. The clock search uses a common exact clock and half-round message steps; its directed clock-skew check covers one member 200 seconds behind. Its bounded search does not prove a time bound for arbitrary rounds or configurations.

## 17. Scale

Each book works alone, so the number of nodes appears in no rule. `check_ledger.py scale` repeats these numbers.

| Question | What is known | How |
| --- | --- | --- |
| Head of a book with 4 members and `slh-dsa-shake-128s` | 45 kB | Calculated |
| Proof of one entry for a reader that knows the term | 54 kB among a million entries, 58 kB among a billion | Calculated |
| Longest wait of an entry with `gather_seconds` 1, 10 and 60 | 3.4, 12 and 24 seconds in each book on its way | Calculated |
| From the transfer to the confirmed hold of an order, with `gather_seconds` 1, 10 and 60 | 14, 48 and 96 seconds directly, 17, 60 and 120 through one clearing book, 24, 84 and 168 through three | Calculated |
| Payments through one clearing book | 24 a second. 82 when 23 share a certificate, and 140 when certificates come before the checkpoint | Calculated |
| One signature with `slh-dsa-shake-128s` | 0.4 seconds on a laptop, and several times as long on a small device | Measured on the laptop |
| Rows for payments from outside, in or out | One each, for good: 24 million in 10 years, when 100,000 accounts pay in or out twice a month | Calculated |
| Real members, disks and links between countries, books with millions of accounts, and how independent members truly are | Nobody knows | |

The waits and rates are those of a book with 7 members, quorum 5, this suite and 100,000 accounts with 10 payments a day each, 5 times as many at the peak and every fifth to another book. One clearing book then carries the peak of 2 to 12 such books, so payments between books are designed for about a million nodes.

For more there is only a candidate: every book clears, and two books are neighbours when their numbers differ in one digit. It was only simulated, with up to 10,648 books of equal size, every number in use, a limit between all neighbours and balanced payments. With 10,000 books of 100,000 accounts and 20% of the payments leaving, each book entered about 30 payments a second for others beside about 69 entries of its own. With 50% leaving, these books were overloaded. A dishonest book on the way can take more than all limits given to it, because the loss of the payers grows until somebody notices it. This document has no rule for this: not for a bound on a book that spends what it receives, for who pays in between two clearing books, for the numbers, or for books that join or leave.

## 18. Example

The first entry of a book credits a buyer with 5,000 millionths of a euro that came through a bank and were final when they came. `records` has the digest of the statement of the witness. Its canonical bytes are:

```
{"book":"shake256-512:a4112cd850192d668c4a344c208302ea513e0d6fc77ad31c40d1072a72a7980eb6e72b9d00eccc9e4bac48e763d3de6d26fdcfdfe641aaad751479bd9ca7ebff","by":null,"from":null,"kind":"post","limits":[],"names":[{"last":null,"name":"outside:bank/2027-03-01 No. 17","until":null}],"nonce":"n0","position":"0","postings":[{"account":"own","asset_id":"fiat:EUR","delta":"-5000","exponent":6,"part":"free"},{"account":"shake256-512:c3c5a733c1b82fa5cb05f27e0eec9f5c2aa541988de08a18c1cfc04178e0f913cb2f49ab3ec5d43412dcd7eb463ae2c0170b4ca49d88916dd83558fa438ba686","asset_id":"fiat:EUR","delta":"5000","exponent":6,"part":"free"}],"recorded_at":"2027-03-01T09:00:00Z","records":["shake256-512:78beab37820e245ac4b90fdac5ffedf1515c301424e02472d82c86ddff93ae109440d346b8ce6790d0b664dc364d4a18311c3fb08e054601f487f22e20244c3d"],"results":[],"since":null,"spent":[],"to":null,"type":"wwap.entry","version":1}
```

Its digest is `shake256-512:e655f6b4b3c65c53f40170dfd124ee03d9707cbc9c192d207e358176ddcdefe3d7267e3982327ba56ae771b177a912c18dbb560f406e8fdc0ebc8c19ce729332`. This is not yet the root of the history of size 1, which is `shake256-512:4f3272b1d412bc7f5e0d12287e92a94b4d488f4f61705f3b1a052ec8263957ae3a7b42d9b098f009bf8ce966df05d537a6931092ed0eaa3e07790b74af2e7ddd`. The state then has 3 rows: two balances and the name of the payment from outside.

The second entry holds 1,200 of this for an order. The root of size 2 is `shake256-512:1408ffd0e5fddf55cb3e02d2ffcab8b9dc885478dc36ea0675988859855767a56741fd3aa939315c9ccc73f192918c0cf25ad0e55eb90a5ddfed47bbcf784910`. The file `vectors/ledger/books.json` has all entries, rows and states of this example.

## 19. References

Normative: [WWAP Core](core.md), RFC 2119, RFC 8174, MSH-065 of [WWAP Mesh](mesh.md) for LDG-046 and LDG-047, and TRD-042 and TRD-050 of [WWAP Trade](trade.md) for LDG-052 and LDG-058. Informative: the rest of WWAP Trade; RFC 9162; Castro and Liskov, *Practical Byzantine Fault Tolerance*, 1999; Ongaro and Ousterhout, *In Search of an Understandable Consensus Algorithm*, 2014; CPSS and IOSCO, *Principles for Financial Market Infrastructures*, 2012, principle 8 on the moment when a payment is final.

The numbers 018, 025, 033 and 035 of earlier drafts are not used.
