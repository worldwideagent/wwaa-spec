# WWAP Ledger

**Document** WWAP-LEDGER · **Version** 1, draft 1 · **Status** Proposed · 23 December 2026

This document defines a book: a list of entries about money that has one history and is kept by several independent members. No single computer, key or company can move its money, and its history can be rebuilt from any peers that hold copies. A record keeper of [WWAP Core](core.md) or [WWAP Trade](trade.md) uses it when one party alone should not be trusted. To build it, only Core is needed, and for payments between books also MSH-065 of [WWAP Mesh](mesh.md).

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

## 3. The book and its members

**LDG-001.** A `wwap.book` record, version 1, starts a book or a new term.

| Member | Rule |
| --- | --- |
| `book`, `previous` | null in the first record. Later, the name of the book and the digest of the `wwap.book` record before |
| `term` | Counter from `"0"`, one higher each time |
| `ledger_version` | Integer: the version of this document that the book follows until the term ends, here 1. Whoever does not implement it refuses the record with `UNSUPPORTED_RECORD` |
| `issuer`, `writers` | 2 to 16 different identities in order of preference, and at least `n - q + 1` (LDG-002). The first one writes in epoch `"0"` and is the `issuer` |
| `members` | 4 to 13 identities, sorted. A writer can also be a member |
| `quorum` | Integer, see LDG-002 |
| `gather_seconds` | Integer, 0 to 60: how long the writer gathers entries for one checkpoint (LDG-044) |
| `pulse_seconds` | Integer, 10 to 86,400: the longest time between two checkpoints when nothing is entered. A book that keeps holds under Trade SHOULD use at most 3,600 |
| `silent_seconds` | Integer, 300 to 7,776,000: how long a member waits for the writer before another may follow |
| `keep_seconds` | Integer, at least 34,560,000 (400 days): how long signed records are kept (LDG-043) |
| `rules` | Object, see LDG-052 |
| `carried` | null, or in a first record `{"last", "state", "keeper"}` under LDG-048 |
| `enter_by` | null in the first record. Later, the instant from which this change can no longer be entered |
| `nonce`, `issued_at`, `signatures` | Signed with the identity keys of the `issuer` |

The name of the book is the digest of its first record. Every other identity in `writers`, `members` and `carried` agrees with a `wwap.book-consent` record, version 1: `issuer`, `book_record` (the digest) and `issued_at`, signed with its identity keys. A book starts when all have agreed. A missing consent is refused with `NOT_AUTHORIZED`.

**LDG-002.** With *n* members and quorum *q*, `q <= n < 2q` MUST hold. A record that breaks this is refused with `MALFORMED`. Software that shows a book, or a quote that uses it, MUST show *n*, the number of writers, how many members can be lost before nobody can move money, `n - q`, and how many dishonest members the numbers tolerate, `2q - n - 1`. Lost and dishonest members together can be at most `n - q`.

| Members | Quorum | Can be lost | Can be dishonest |
| ---: | ---: | ---: | ---: |
| 4 | 3 | 1 | 1 |
| 7 | 5 | 2 | 2 |
| 10 | 7 | 3 | 3 |
| 13 | 9 | 4 | 4 |

Software MUST count members behind one owner, host or relay as one place. It MUST also show how many places can be lost and how many can be dishonest, when the places with the most members always fail first. A book SHOULD run at least two programs that were written independently.

**LDG-052.** `rules` has these members. Every member checks them for each entry. A list of money has at most one object for each `asset_id` and is sorted by it.

| Member | Rule |
| --- | --- |
| `entries_per_day` | Integer from 1: the most entries with one identity in `by` in 86,400 seconds |
| `accounts_per_day` | Integer from 0: the most accounts that these entries open |
| `opens_with` | List of money: the smallest credit that opens an account |
| `prices` | List of money: what the owner pays for the entry of a payment or a transfer |
| `compare_above` | List of money: a larger credit from another book waits for the comparison of LDG-046 |
| `witnesses` | 0 to 16 identities, sorted, none of them in `writers`: who can state that money came from outside (LDG-005) |
| `witnesses_needed` | Integer from 1: how many of them have to state the same payment |
| `limits` | 0 to 256 objects as in an entry of kind `limit`, sorted in the same way: the most that the writer can accept from another book (LDG-028) |
| `readers` | 0 to 256 identities, sorted: who can read everything (LDG-038) |
| `document` | Raw digest of a text for people with further rules, or null |

An entry opens an account when it credits an identity that has no row `balance`.

- The two daily numbers count this entry and those before it whose `recorded_at` is less than 86,400 seconds earlier. Entries whose `by` had no row `balance` before them count together as those of one identity. More is refused with `BUSY` and `retry_after_seconds`.
- An entry of kind `post` or `in` that opens an account credits at least the amount in `opens_with`.
- An entry that lowers the `free` part of an identity, and changes no `held` part of one, raises `own` by the price in the same asset.

An entry that lowers a `held` part of an identity is not counted and needs none of this. A breach of the last two points is refused with `BINDING_MISMATCH`. The owner of the account states in its signed record the highest `fee` that it pays (LDG-027, LDG-031). If the price is higher, the book refuses the record with `LIMIT_TOO_LOW`.

## 4. Entries and state

**LDG-003.** A `wwap.entry` record, version 1, has no `signatures`. The covered checkpoint above it gives it force. Its lists are sorted without duplicates: `records` as texts, `names` by `name`, and the others by their members up to `exponent` in the order below.

| Member | Rule |
| --- | --- |
| `book`, `position` | Name, and position as a counter |
| `kind` | A registered name from the table below. A member that does not implement a kind refuses it with `UNSUPPORTED_CRITICAL` |
| `records` | 0 to 64 digests of the signed records and covered entries that caused this entry |
| `names` | 0 to 64 objects `{"name", "last", "until"}` under LDG-041 |
| `spent` | 0 to 16 objects `{"identity", "key_id", "asset_id", "exponent", "delta", "until"}`: how the total of a working key under WIR-022 changes, and when the last of its delegations that the book knows ends |
| `by` | The identity whose signed record caused this entry. It is null only when the book acts by itself, for example after a date or for money from outside. Only the kinds `post` and `out` can have it, and one that lowers the `free` part of an identity always has it |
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
| `own` | The record keeper itself. Money from outside is booked against it | None for `free`, zero for `held` |
| `book:` and the name of another book | What this book owes the other one, or below zero what the other one owes it. `held` is on its way there and moves only under sections 10 and 11 | Minus the limit of LDG-028 for `free`, zero for `held` |
| `old:` and a name of 1 to 200 printable ASCII characters without spaces | An account of an older ledger (LDG-048) | Zero |

An entry that lowers an account below this is refused with `FUNDS_NOT_AVAILABLE`, and one after which a balance needs more than 38 digits with `BINDING_MISMATCH`.

**LDG-005.** An entry of kind `post` that lowers an account other than `own` MUST name in `records` the signed record in which the owner allowed it, or the event or decision that has this effect under agreed terms. Otherwise it is refused with `NOT_AUTHORIZED`. A repeated request gets the stored result and no new entry, also after its name has ended.

The writer alone MUST NOT create money. Who saw money come from outside signs a `wwap.paid-in` record, version 1, with the purpose `cosign`: `issuer`, `book`, `name` (`outside:` and the name of that payment, see LDG-041), `account` (an identity, or `book:` and a name), `amount` (money above zero) and `issued_at`. An entry of kind `post` that lowers the `free` part of `own` does nothing else than enter such payments. For each of them, `records` has the statements of at least `witnesses_needed` different `witnesses` from `rules`, which agree in `name`, `account` and `amount`. `names` has this `name`, and the postings move the `amount` once from `own` to `account`, both `free`. Everything else is refused with `NOT_AUTHORIZED`. Money that the record keeper gives away comes in the same way.

**LDG-041.** `names` makes sure that nothing takes effect twice, and leads to everything that belongs to one matter. An entry names every matter that it opens, continues or ends.

| Matter | `name` | `until` |
| --- | --- | --- |
| An acceptance with its hold, receipt and close, also a close without an acceptance (WIR-054) | `N(["wwap.acceptance", provider, caller, operation_key])` | null while an amount is set aside. Otherwise the end of the quote, and for a close without an acceptance 90 days and 600 seconds after `recorded_at` |
| The quote of a hold | Its digest | The end of the quote |
| Another record that counts once under its own rules, such as a payment, a transfer or an allowance | `N([type, signer, identifier])`, or the digest of the record when it has no identifier or its signer has no identity | null while money of an account is set aside under it, or when its rules state no end. Otherwise the instant after which it can no longer take effect. For a transfer this is `expires_at`, also while its money is in transit |
| A newer identity record or a revocation (LDG-051) | The name of the identity | null |
| Money that came from outside | `outside:` and a text of 1 to 200 printable ASCII characters that names that payment | null |
| A pause (LDG-019) | `pause` | null |

When an instant for `until` lies before `recorded_at`, the writer writes `recorded_at` instead. A name is in the state after the entry that writes it. It leaves with the first later entry whose `recorded_at` is not earlier than its `until`, and this entry already finds it gone.

`last` is null in the first entry with a name. Later it is the position of the last one before, and a name that has left the state is never used again. What is in `records` and lets an entry of kind `post` or `out` lower a `free` part begins its matter there, so its name has `last` null. An entry with `last` null for a name that any earlier entry has is refused with `NOT_CURRENT`. When a name has ended, the state no longer shows this. So a member that lacks earlier entries answers `EVIDENCE_MISSING` to an entry without postings, such as a refusal, that begins a name whose `until` is not null. A missing name, another `until` and any other wrong `last` are refused with `BINDING_MISMATCH`.

**LDG-006.** The root over a list of digests: cut the list into groups of 16 in order, where the last can be shorter. Join the digests of a group into a tile. The raw-bytes digests of the tiles are the next list. Repeat until one tile is left, also for a list of one. Its digest is the root. For an empty list it is the raw-bytes digest of no bytes. The leaves of a history are the record digests of its entries. A path is the tiles from bottom to top that lead from one entry to the root. A reader MUST take the number and the length of the tiles from the signed `size`, never from the data.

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

`ready_from` is `{"held", "checked"}` in a statement `ready`. From the position `held` on, the member has every entry. From the position `checked` on, it has computed the state itself from the entries. A record that was deleted under LDG-043 does not prevent this. In the other statements `ready_from` is null. A member MAY sign `seen` with a key of another suite than the others. Where statements that still count prove a turn or a checkpoint, the keys of its writer can have ended since.

**LDG-010.** A member gives the statement `seen` only when all of this holds.

1. The checkpoint has the term and epoch that are valid now, and the writer of this epoch signed it. The member has signed no `turn` for a higher epoch.
2. Its history extends the newest covered one that the member knows, every one that it has confirmed, and every one for which it gave `seen` in this epoch.
3. The member has stored every new entry, and has checked itself that each one obeys this document, `rules` and the documents of its records, with the signatures that these ask for. It MUST NOT leave a check to the writer.
4. `issued_at` is within 300 seconds of the clock of the member and keeps LDG-019. Each entry that the member checks for the first time keeps LDG-019, and its `recorded_at` is not later than this `issued_at` and not earlier than the one of the newest covered checkpoint. Entries up to this covered checkpoint and entries of a `start` (LDG-016) are exempt from this point. The member also refuses none of them for what it alone knows or lacks: a fork (WIR-020), a newer key state, a contradiction of another book, a comparison (LDG-046) or a suite. With each checkpoint the writer sends the statements that covered the one before.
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

**LDG-011.** A member MUST store what it is about to sign durably. Then it MUST write a note to a place that is neither in the same storage nor in the same backup. It replaces the note there only when the place still holds the note that it wrote or accepted last, or nothing before its first note, in one step or while it holds a lock at that place. If the place already holds the new note, that note is about the same record, whoever wrote it, and the member goes on. If it holds another note, the member MUST sign nothing, as when the note is newer. When the answer is lost, it reads the place again and goes by what it finds. While it cannot reach the place, it MUST sign nothing. Only then may the signature leave the machine. A statement `ready` needs no note, because it contradicts no other statement. The note has these members.

| Member | Meaning |
| --- | --- |
| `term`, `epoch` | The term, and the epoch whose writer the member follows |
| `promised` | The highest epoch for which it signed a `turn`, or `epoch` if that is higher |
| `confirmed`, `seen` | The history that it has confirmed, and the longest one that it has seen in this epoch or confirmed |
| `subject` | The `subject` of the statement `seen`, `checkpoint` or `turn` (LDG-009), or null |

The member also keeps the note that it wrote or accepted last. After each start it reads the note at the place, and the first of these that is true applies.

1. It is older than the one that the member wrote or accepted last. This is so when its `term` is lower. In the same term it is so when one of its numbers is lower and none is higher. These numbers are its two epochs and, only when `epoch` is the same, the lengths of its two histories. The place has lost notes, and this counts as no note.
2. It is the one that the member wrote or accepted last, or the note in storage. Nothing was forgotten, and the member writes the one in storage again.
3. Every other note is newer. A statement could be forgotten.

When the note is newer, the member MUST sign nothing until it holds one of these with all entries, from any peer.

- The history `confirmed` of the note. It goes on with the values of the note and can sign a `turn`. As soon as it holds the history `seen` too, it can sign everything.
- A covered checkpoint of a later term, or of an epoch higher than `promised`, or one of the epoch `promised` that is at least as long as `seen`. It takes this history as confirmed and seen. Its `promised` is then the highest of this epoch and of what the note and its storage have for this term, and it can sign everything.

When the note was newer, the member also drops a statement that it had stored and whose note never reached the place. It may make this statement again only with all checks and a new note. Without a note it MUST NOT sign again in this term. A new member writes its first one before it consents, with the new `term`, empty histories, both epochs `"0"` and `subject` null. A writer keeps its last checkpoint in the same way. When its note is newer, it writes nothing more in this epoch and asks for a turn.

**LDG-012.** A checkpoint is covered when the writer of its epoch signed it and at least `quorum` members of its term gave the statement `checkpoint` for it. A writer that is a member counts with its own `wwap.cosign`. An entry in it is covered and final. It binds every member and every service that acts on the book, in every later epoch and term, also those that have not heard of it.

**LDG-013.** The writer stores an entry with its postings, results and the new state in one durable step. It MUST NOT send a result before the entry is covered. Until then it answers `BUSY`.

**LDG-014.** A `wwap.certificate` record, version 1, without signatures, proves that entries are covered.

| Member | Rule |
| --- | --- |
| `book` | Name of the book |
| `terms` | 0 to 64 objects `{"record", "consents", "proof"}`, one for each term in order: the `wwap.book` record, its consents and the proof that it was entered |
| `head` | `{"turn", "checkpoint", "cosigns"}` with the statements `checkpoint`. `turn` is `{"record", "cosigns"}` for the epoch of the checkpoint, and null for epoch `"0"` |
| `entries` | 0 to 256 objects `{"entry", "tiles"}`: entries with their paths in the history of the head, each tile in base64url |

`proof` is `{"head", "entry", "tiles"}`: a head of the term before and its last entry, of kind `members`. It is null only for the first record, whose digest is the name of the book. A certificate starts with this one, or after the newest term that the reader has confirmed.

A reader MUST check every part. It refuses a statement by a stranger, one that fewer than `quorum` different members made, a writer that is not the one of this epoch, and a later `wwap.book` record without `proof`, with `NOT_AUTHORIZED`, a term whose predecessor is missing with `EVIDENCE_MISSING`, and parts that do not belong together with `BINDING_MISMATCH`. Two certificates of one entry can differ, so a reader compares entries and never certificates. The evidence of WIR-024 travels beside it. Of the statements `checkpoint` of members, a reader counts only those that it can accept now (WIR-021). Without another signature, a quorum of them proves the checkpoint, its writer and its epoch, but not the `wwap.turn` record. For the writer, the statements `turn`, a `wwap.book` record and a consent, any identity record of the signer is enough, also one that was replaced or forked, and their keys can have ended since. Of the statements `turn` of members, a reader counts only those whose signature it finds good, and leaves out the others, for example one in a signature suite that it does not know. Statements of a later term never prove the end of an earlier one, because anybody can invent such a group.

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
- Otherwise `since` is null, and also before the first covered checkpoint.
- From *c*, as it stands after the last entry of a checkpoint, to its `issued_at` at most `pulse_seconds + 300` seconds have passed. Otherwise the checkpoint is refused with `NOT_CURRENT`. If nothing else waits, the writer first enters the pause with an entry of kind `post` that contains nothing else. Only a checkpoint that ends its term can be later. In the next term, `recorded_at` of its last entry takes the place of its `issued_at` in *c*.
- A member also accepts what follows from the covered checkpoint before the newest one.

In a book, a date of WIR-057 passes only `2 * (n - q) * (silent_seconds + 300) + pulse_seconds + 300` seconds after its instant, and what is entered before the entry that lets it pass is in time. For a payment whose quote names an earlier term in `term_record` (LDG-031), the time of that term counts when it is longer than the time of the present one.

The pause lasts from `since` to `recorded_at`. A date gets the additional 3,600 seconds of WIR-057 only when it did not get them in the 86,400 seconds before, counted between the ends of the pauses. An entry that breaks this rule is refused with `BINDING_MISMATCH`.

## 7. Change of members

**LDG-020.** Members, quorum, writers and rules change only through an entry of kind `members` that names the `wwap.book` record of the next term in `records`. It competes with payments for its position. A member gives `seen` for it only when

1. `book`, `previous` and `term` fit, and `recorded_at` is earlier than `enter_by`,
2. every new writer and member has consented, and at least `quorum` present members too, with identity keys,
3. every new member gave the statement `ready` for exactly the history before this entry, after comparing the state, and
4. at least `quorum` new members, counted with the new `quorum`, have `held` `"0"` and `checked` `"0"` in it.

A wrong instant is refused with `NOT_CURRENT`, too few consents or members that have checked everything with `NOT_AUTHORIZED`, and a missing `ready` with `EVIDENCE_MISSING`. The writer takes no other entry while it collects `ready`. If one is missing after 300 seconds, it continues and tries again later.

**LDG-021.** Nothing follows this entry in the old term. When it is covered, the new term begins with the first of its `writers`, epoch `"0"` and the history including this entry as the one that every new member has confirmed. Old members MUST give its certificate to everyone who asks, and sign nothing more for this book except checkpoints and turns whose history ends exactly there.

The writer that brought this entry to a quorum, also a later one that completed the change, sends the new `wwap.book` record with Submit at once to every old member and to every writer and member of the new term. `with` has the certificate of this entry. A new writer that consented or a new member that gave `ready` asks old members with `wwap.book-read` when it hears nothing for `silent_seconds`.

Before the working keys of the old members end, each new member MUST ask all of them to sign their statements `checkpoint` for one covered checkpoint with this history again, with their identity keys alone. It sends each its statement with Submit. The old members MUST do this, because it is no new statement in the sense of LDG-040, and once more after a change of these keys when anybody shows them such a statement, as WIR-029 says for a quote.

**LDG-022.** The whole state passes unchanged to a new writer and to a new term.

## 8. Older entries and conflicts

**LDG-023.** A service that knows a newer term or epoch and meets an older certified entry for the first time MUST NOT drop or refuse it. It MUST obtain a covered checkpoint of the present term and epoch and check under LDG-006 that it extends the older history. Then it acts on the entry. If nobody answers, it keeps the entry and reports it as waiting.

**LDG-024.** Two covered checkpoints that contradict each other, two valid turns for one term and epoch, or two covered entries for one position are proof of a fault. Whoever holds such a pair MUST keep and show both, MUST refuse new statements of that book with `BOOK_CONFLICT`, and MUST tell its user. People decide what happens next. When a reader had already confirmed the end of a term, what comes from that term is kept and shown too, but stops no later term.

## 9. Copies, starts and older ledgers

**LDG-026.** Anyone who may read a book can keep a copy. A copy never authorises a payment and gives no right to write or confirm. Members SHOULD give entries and tiles to at least one keeper outside their group.

To rebuild a book from any peers, a reader starts from a name, or from the digest of a later `wwap.book` record, that it trusts, asks several holders for heads, and takes the covered checkpoint with the highest term, then epoch, then size. It fetches tiles from the top down and entries by name, checks each digest, computes the state and compares it. It reports the size and age of the checkpoint, every missing position and every conflict, and MUST NOT call the book complete beyond that size.

If more than `n - q` members are lost for good, the rest cannot replace them.

**LDG-042.** A reader or a new member can also start from the state of a covered checkpoint. It fetches the rows from any holder that may give them, computes `state` and compares it, takes the last entry with its path, and checks every later entry itself. It fetches the entries of every matter that is still open under LDG-041, and those of the last 86,400 seconds for the counts of LDG-052. It MUST keep and show the position from which it has checked the history. For the time before, it trusts the quorum of that checkpoint. In a book with `carried`, nobody starts from a checkpoint whose last entry has the kind `carry` or `turn`, because the older ledger could still be on its way (LDG-048). Such a start is refused with `EVIDENCE_MISSING`.

**LDG-043.** A holder MAY delete a signed record that an entry names in `records`, except a `wwap.book` or `wwap.turn` record, when the newest covered checkpoint is more than `keep_seconds` later than `recorded_at` of this entry, no name of the entry has a row with `until` null, and no payment of the entry is in transit. It MUST keep the entry with the digest. Software MUST tell the owner of an account to keep its own orders.

**LDG-047.** The `wwap.book`, `wwap.book-consent`, `wwap.turn`, `wwap.checkpoint` and `wwap.cosign` records of a book MAY be listed publicly under the name of the book, also when its entries are not public. A holder of such a list keeps only records whose signer the `wwap.book` record of that term names, as a writer for a checkpoint or turn and as a member for a statement. It keeps the newest covered checkpoint of the list together with the turn and the statements that prove it. A newer checkpoint takes the place of an older one only as MSH-065 of [WWAP Mesh](mesh.md) says. The holder never drops a pair that proves a fault under LDG-024, and returns it with the others. Of all other checkpoints and turns and of each kind of statement it keeps the newest of each signer, by term, then epoch, then size, then `issued_at`. A writer lists only its newest covered checkpoint and its turns.

**LDG-048.** An older ledger is ended and carried over, never rewritten. It gets a last entry under its own rules. In the first `wwap.book` record, `carried` has `last`, a text that names the older ledger and this entry, `state`, the state of the new book when everything has been taken over, and `keeper`, the identity that kept the older ledger. Nobody else agrees before checking this and holding the agreement of the `keeper`. Two books with the same `last` to which one `keeper` agreed prove that it is at fault. This stops neither book.

For the comparison with `state` the name `pause` is left out, and `position` is `"0"` in every row of a name.

The first entries have kind `carry`. They post every open balance against `own` and name every open matter, until the state equals `carried.state`. Before that no other kind occurs except `turn`, and afterwards there is no `carry`. Another order is refused with `BINDING_MISMATCH`. An account whose owner has not shown an identity is called `old:` and its name in the older ledger. Afterwards it receives nothing (`BINDING_MISMATCH`), and its money leaves only to an identity that proves under the older rules that the account is its own. This proof is named in `records`. Old records keep the meaning and the checks that they had, and are not translated.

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

A debt between two books is paid from outside. The book that receives the money enters it with a `wwap.paid-in` record whose `account` is `book:` and the name of the other one. The other one then lowers `book:` and raises `own` by this amount with an entry of kind `post`. This entry has the digest of the certified entry of the receiver as the only one in `records` and in `names`, and it counts as the consent of the receiver.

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

A book decides each payment of another book once, whatever its age, with `in`, `pass` or `refused`. `sequence` MUST be one of the numbers that are open. It refuses a payment only when its limit in this asset, `rules`, LDG-024 or LDG-046 does not allow it, or when it knows no limit of the next book that covers it. Another refusal gets `NOT_AUTHORIZED`. Every member MUST check the certificate of the other entry itself, and that the amount, the transfer and the books in it agree. For a book that never had a limit in any asset it enters nothing and answers `NOT_AUTHORIZED`.

When a book lacks a number, it asks the other book and at least two holders for it at once. It decides new numbers in order. It passes over a missing one only when the sending entry of the payment that it decides has a `recorded_at` more than 2,592,000 seconds (30 days) before its own. From then on the missing number stops nothing. It stays in `open` and can still be decided once. `open` has at most 257 numbers, so when it is full, no later number is decided. The `recorded_at` of `in` and `pass` is not earlier than that of the entry that sent the payment. A writer whose clock is behind waits. An entry that breaks this is refused with `BINDING_MISMATCH`.

**LDG-030.** Money returns only with an entry of kind `back`, for a certified entry of kind `refused` for this payment whose `from.refused` is `returned` + 1. A payment without a `transit` row cannot return. A timer, silence or the word of the owner MUST NOT return the money.

**LDG-049.** The book that sent payments enters `taken` when it holds a certified decision of any kind whose `from.refused` equals its own `returned`. The entry closes, as accepted, every payment in transit whose number is lower than the last one in `open` of this decision and is not in `open` itself. A book SHOULD do this at least once a day.

**LDG-046.** Before a book gives a limit, software MUST show the sum of all its limits and this sentence with the numbers: "If the members of this book are dishonest, you can lose the whole limit, and every other book can lose its own at the same time."

At least once in 24 hours a book MUST report the newest covered checkpoint on which it relied, for each book with a limit above zero, to at least two holders of the name of that book under MSH-065 of [WWAP Mesh](mesh.md), and compare it with those that they show. It SHOULD choose at least four, so that two can answer when others are gone. They stay the same, and that book MUST NOT choose them. A contradiction is a case of LDG-024. When nobody has answered for 24 hours, or the holders show only a shorter history, software tells the user and proposes the limit `"0"`.

This delays no payment, except that for a credit above the amount in `compare_above` every member makes this comparison itself before it gives `seen`. When fewer than two holders answer or one shows a contradiction, the payment waits or is refused.

Units of two issuers are two assets. Software MUST NOT add them or treat them as equal. It shows with each balance the books on whose debts it rests, up to the one that issues the asset, and shows it as not redeemable while the issuing book stands still or has a proven fault (LDG-024).

## 11. Clearing (optional profile)

**LDG-050.** A clearing book lets many books pay each other without a limit for each pair. It is an ordinary book whose name stands in `via`. It enters a payment that is not for itself with one entry of kind `pass`, which joins `in` and `out`: it contains `from`, `to`, and in `records` the transfer and the limit of the next book. `book:` before `free` goes down, `book:` next `held` goes up, and the counters and the `transit` row are those of both. `to.account` is the `issuer` of the transfer. `refused`, `back` and `taken` apply unchanged.

- A clearing book gives a book that pays through it the limit `"0"`. That book therefore pays in from outside first (LDG-028).
- Each next book gives the clearing book a limit under LDG-028. It is the most that this book can lose if the clearing book is dishonest. All books behind it together can lose the sum of the limits that they gave to it. Software MUST show this sum, as far as these limits are published.

## 12. A record keeper that uses a book

**LDG-031.** A quote whose payment is kept in a book carries the critical extension `book/1` with `{"book", "term_record", "fee"}`: the name, the digest of the present `wwap.book` record, and `"0"`. Its `record_keeper` is one of the `writers`, and it stands for the book. By accepting, the caller accepts this group. Before that, it MUST hold a certificate of the head, because a quote proves no term, and SHOULD keep a manifest of every writer and member.

Every other record that orders money at a record keeper and names one of the `writers` for this, such as a payment or an allowance, carries the same extension. `fee` is then the most that the signer pays for the entry, in the asset of the record, and counts under WIR-022. Such a record has effect in this book only. A book refuses with `BINDING_MISMATCH` a record that names one of its writers but not this book.

For a record with this extension, these rules of Core change.

| Rule | What applies instead |
| --- | --- |
| WIR-014, WIR-016 and WIR-036, signatures | A record that the book makes has no `signatures` (LDG-032) |
| WIR-041, another record keeper | Each writer of the book, also a later one, acts for the `record_keeper` that the record names |
| WIR-040, WIR-053 and WIR-054, whether an operation was decided before | What the entries say, also under a name that has ended (LDG-041) |
| WIR-053, how long records are kept, and the note | LDG-043 and LDG-011 |

**LDG-032.** The book makes a statement, such as a receipt, a hold, a refusal or the result of a payment, by having it in `results` of a covered entry. `issuer` is the `record_keeper` that the quote or the payment names, also when another writer or a later term makes the entry. The record then has no `signatures`. Its proof is a `wwap.certificate` with this entry, which travels in the same body: in `with`, or in the reply to Submit in `records`. A receiver MUST refuse such a record without this proof with `EVIDENCE_MISSING`, and a party MUST NOT free or spend money without it. A change of writer or members does not replace the record keeper in the sense of TRD-013.

**LDG-034.** An entry in the `limits` of a delegation (WIR-022) that names one of the `writers`, present or earlier, counts for the whole book. If several apply, the lowest `max_per_operation` and the lowest `max_total` count. Each book counts alone, so an identity that writes two books has the limit once in each.

**LDG-051.** A newer identity record or a revocation has effect in a book from the entry of kind `post` that names it in `records` and its identity in `names`. This entry has no postings. A member that received one gives no `seen` for a later entry that rests on the ended authority before it is entered.

This applies only to records that decide about an entry, such as the order of an owner, and there it takes the place of the instants in WIR-021 and WIR-023. For all other signatures these two apply, in a certificate as LDG-014 says.

**LDG-045.** When balances of an asset change with time without an entry, the `document` in `rules` states a factor for it: an exact function of the whole seconds since one fixed instant, with integer steps and rounding. The book posts shares, which do not change, and software shows shares multiplied by the factor.

## 13. Messages, codes and names

**LDG-036.** Signed records travel with the operation Submit of WIR-043. A writer sends a checkpoint in two rounds. In the first, `with` has the new entries, their records and certificates, and the statements that covered the checkpoint before, and the reply has the statement `seen`. Records and certificates that do not fit come in further copies (WIR-043). Until it has all, a member answers `EVIDENCE_MISSING` and keeps what came. In the second round, `with` has the collected statements `seen`, and the reply has the statement `checkpoint`. A turn, with the proof for its `start` in `with`, and a `wwap.book` record are sent in the same way, once. When a message comes again, the member repeats the statement that it made, signed with its present keys, also after a later turn, and adds the statements `seen` that it was shown. After the end of its term it repeats only what LDG-021 lets it sign.

**LDG-037.** A `wwap.book-read` record, version 1, asks for parts of a book.

| Member | Rule |
| --- | --- |
| `issuer`, `audience` | Who asks whom. Both null in an anonymous question, which has no `signatures` |
| `book`, `known_term` | The book, and the digest of the newest `wwap.book` record that the reader has confirmed, or null |
| `positions` | 0 to 256 positions, as counters, to be proven in the certificate |
| `names` | 0 to 1,024 sorted digests: entries, tiles, nodes, rows, records and names of LDG-041 |
| `nonce`, `issued_at`, `signatures` | Under WIR-038, with the purpose `ask` |

Over HTTPS it is `POST /wwap/v1/books/read` with `{"record", "evidence"}`, and over the frame operation 42 with at most 4,194,304 bytes. The reply is `{"certificate", "objects", "evidence"}`: the certificate of the newest head with the entries asked for, and the bytes of each name that the answering party has, as in WIR-043. What it does not have or may not give is left out. If the terms do not fit into the message, the certificate ends with the last covered checkpoint of an earlier term. The reader confirms it and asks again with the newest `known_term`, until a reply brings no further term. The reader finds a record by its record digest, and everything else by its raw-bytes digest. An object that nobody asked for is refused with `BINDING_MISMATCH`.

For a name of LDG-041 the certificate has the newest entry with it, also when the name has ended, so any member can show a party its result while the writer is silent. A reply without this entry proves nothing.

Only the present writer answers questions of Core, such as a lookup or the one of WIR-055, whose list it signs itself. Another writer refuses them with `EPOCH_ENDED`.

**LDG-038.** Writers and members MUST answer this question. Heads, tiles and entries of kind `limit`, `turn` and `members` say nothing about accounts of persons and are open to everyone. Another entry MUST be given only to the writers and members of the present term, to those that a `wwap.book` record of the next term names once at least `quorum` present members have consented to it with identity keys, to identities whose account or record it contains, to the book that it names in `from` or `to`, and to the `readers` in `rules`. Rows and nodes MUST be given only to all these writers and members and to `readers`, because whoever has the digest of a row can guess its account and balance.

An entry is at most 262,144 bytes and a message at most 4,194,304. The codes that this document adds:

| Code | HTTP | What the sender does |
| --- | --- | --- |
| `EVIDENCE_MISSING` | 422 | Send the records on which this one depends first, such as identity records, the delegation or earlier entries |
| `EPOCH_ENDED` | 409 | Fetch the newest certificate. A higher term or epoch is valid, or the term has ended |
| `BOOK_CONFLICT` | 409 | Stop. LDG-024 can apply, and a repeat does not help |

For the messages of this document, `EVIDENCE_MISSING` takes the place of the code in the last sentence of WIR-024.

The registries have the record types, purposes, entry kinds, codes and profiles of this document, the extension `book/1` and the frame operation 42.

## 14. Conformance

| Profile | An implementation does this |
| --- | --- |
| `wwap:book-reader/1` | Checks certificates, conflicts and older entries, reads and rebuilds |
| `wwap:book-member/1` | Reader, plus the duties of a member |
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

## 15. Security considerations

- **Too many dishonest members.** With more than `2q - n - 1`, two histories can be covered. This is not prevented. It is proven when the two meet, so parties and keepers should exchange heads.
- **Old terms.** A name leads newcomers to the present members only while a quorum of each earlier term has statements with keys that still count. Otherwise they need a `wwap.witness` record (MSH-014) that an issuer whom they accept made for these statements in time, or the digest of a later term from somebody whom they trust with the history. Whoever holds such keys of an old quorum can show them a false book, so they ask several holders. Readers that confirmed a later term are not affected.
- **Waiting for a member.** After several losses the longest history that a quorum stated can rest on statements of which too few can still be shown. The book then waits until a member that holds one is back. It loses no covered entry.
- **Limits.** Dishonest members of one book can use its whole limit at every other book at the same moment. Only the sum of the limits bounds this, also behind a clearing book. The daily comparison of LDG-046 ends a theft that lasts longer than a day and undoes none.
- **The issuer of an asset.** When its book is dishonest or stands still, everybody who holds claims on it is harmed, however many books there are.
- **Money from outside.** As many dishonest witnesses as `witnesses_needed` can enter money that nobody paid.
- **Dishonest writers.** One that holds a record back is replaced by the next. A dishonest one that follows can hold it back again, and one that asks for `turn` again and again can delay an honest one without end. The time in LDG-019 is long enough for the first, not for the second.
- **Instants.** The order of entries is proven. A writer that does not show the members that a checkpoint is covered can still date the next entries before it.
- **Silence.** When a book disappears, payments to it stay in transit. Nobody can tell from outside whether they were accepted, so no rule returns them.
- **Pressure.** A quorum can be ordered to sign. Choose members in different countries, trades and hosting companies.
- **Privacy.** Writers and members see every entry. A book on the way of a transfer sees its payer, payee and amount. Outsiders see how often a book changes.

## 16. Why it works this way

Two groups of *q* members share at least `2q - n`, so within the tolerated number they share an honest one. It confirms only histories that extend each other, so contradictory checkpoints of one epoch are never both covered. It accepts a turn only if `start` contains everything that it confirmed, so each covered entry is in every later start. A change of members ends its term, and only one such end can be covered.

For the same reason, all histories that a quorum has seen in one epoch extend each other, so within the numbers of LDG-002 a new writer always finds a `start` that enough members accept.

A member cannot compare the instants of old entries with its clock, and what it alone knows does not show whether the others confirmed them. If it refused a `start` for this, the book could stop for good. Of `2q - n` members at least one is honest and has checked the entries in time.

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

In `check_ledger.py votes`, 2 to 5 honest writers ask for a turn at once. One of them writes after at most 55 seconds in 400 runs. Without the random wait, 70 of these have no writer after 10 minutes.

In 24 random runs of `check_ledger.py payments`, 2 books pay 2 others through 1 to 3 clearing books in a row. One sending entry of ten comes 35 days late or never, and one payment of ten is refused. In some runs a book sends money that nobody has, or disappears. Of 2,134 decided payments none was closed wrongly or arrived twice, honest books kept every sum, and each book lost at most its limit. When `taken` ignores the list `open`, 128 payments are closed wrongly.

## 17. Scale

Each book works alone, so the number of nodes appears in no rule. `check_ledger.py scale` repeats these numbers.

| Question | What is known | How |
| --- | --- | --- |
| Head of a book with 4 members and `slh-dsa-shake-128s` | 45 kB | Calculated |
| Proof of one entry for a reader that knows the term | 54 kB among a million entries, 58 kB among a billion | Calculated |
| Longest wait of an entry with `gather_seconds` 1, 10 and 60 | 3.4, 12 and 24 seconds in each book on its way | Calculated |
| Payments through one clearing book | 24 a second. 82 when 23 share a certificate, and 140 when certificates come before the checkpoint | Calculated |
| One signature with `slh-dsa-shake-128s` | 0.4 seconds on a laptop, and several times as long on a small device | Measured on the laptop |
| Real members, disks and links between countries, books with millions of accounts, and how independent members truly are | Nobody knows | |

The waits and rates are those of a book with 7 members, quorum 5, this suite and 100,000 accounts with 10 payments a day each, 5 times as many at the peak and every fifth to another book. One clearing book then carries the peak of 2 to 12 such books, so payments between books are designed for about a million nodes. For more there is no design yet: a way through many clearing books without a few on which everybody depends.

## 18. Example

The first entry of a book credits a buyer with 5,000 millionths of a euro that came through a bank. Its canonical bytes are:

```
{"book":"shake256-512:7cb8a8153cd8f95bec594014d1918d1f1b3b1b3d8d1f4518e504004b4b380e175c863575c4b2d9e423e2ff8fbbf4294cf4abcf22078ed0ad226e34d82ee56a57","by":null,"from":null,"kind":"post","limits":[],"names":[{"last":null,"name":"outside:bank 2027-03-01 No. 17","until":null}],"nonce":"n0","position":"0","postings":[{"account":"own","asset_id":"fiat:EUR","delta":"-5000","exponent":6,"part":"free"},{"account":"shake256-512:c3c5a733c1b82fa5cb05f27e0eec9f5c2aa541988de08a18c1cfc04178e0f913cb2f49ab3ec5d43412dcd7eb463ae2c0170b4ca49d88916dd83558fa438ba686","asset_id":"fiat:EUR","delta":"5000","exponent":6,"part":"free"}],"recorded_at":"2027-03-01T09:00:00Z","records":["shake256-512:6fe329fd2d0980639469002ae2886acc645a151ff79c0f6761c36ae260035cea2ac204095bbbe3083180b19109b1b9e8de0eb58914611db818d6ff3833fbc34d"],"results":[],"since":null,"spent":[],"to":null,"type":"wwap.entry","version":1}
```

Its digest is `shake256-512:cb7726ee2e0ca884a4f3a3cc77b4685e7068b16dee8a9b17ab1747b16e86a23c944ebe2223a609ebcf725046a29bae3c5bf0c7c55b2f8772f13acbc228dce5bd`. The root of size 1 is `shake256-512:93f147a94d626807dab4c1219304e8fabbd4a002907c9cf7e4d23f01b05105eeb2e7bf09d7e5bfebd22a12aad9c615b3f3ea1ef2e134ae1f497ce6cd84ecf715`.

The second entry holds 1,200 of this for an order. The root of size 2 is `shake256-512:b1dadfdcd821cce9e38e32d3b829577f9a2e775c5bc1ec8bcd256a36f7db3c6536f068deb93fba5392ecbab40cd622795390d5c926670531c89bcf349004364f`. The file `vectors/ledger/books.json` has all entries, rows and states of this example.

## 19. References

Normative: [WWAP Core](core.md), RFC 2119, RFC 8174, and MSH-065 of [WWAP Mesh](mesh.md) for LDG-046 and LDG-047. Informative: [WWAP Trade](trade.md); RFC 9162; Castro and Liskov, *Practical Byzantine Fault Tolerance*, 1999; Ongaro and Ousterhout, *In Search of an Understandable Consensus Algorithm*, 2014.

The numbers 018, 025, 033 and 035 of earlier drafts are not used.
