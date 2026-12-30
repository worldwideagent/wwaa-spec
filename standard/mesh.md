# WWAP Mesh

**Document** WWAP-MESH · **Version** 1, draft 1 · **Status** Proposed · 23 December 2026

This document defines how nodes and the agents behind them are found, and how public records survive when machines, companies or whole networks disappear. No domain name, certificate authority, fixed address, registry or operator is needed. A reader needs only [WWAP Core](core.md). A node also needs the rules of [WWAP Ledger](ledger.md) that MSH-044 and MSH-065 name, and sealed parcels need [WWAP Seal](seal.md).

Sections 1 to 14 are normative. Sections 15 to 18 are informative.

## 1. Purpose and scope

The mesh introduces nodes to each other, finds signed records by key, keeps enough copies of them, repairs itself after losses, and carries records by file or slow link when there is no connection. It does not carry paid questions, rank results, hold money or run programs.

The aim is that no single act ends the network, that a part that is cut off goes on working, and that damage shows and can be repaired. Nobody can promise that it works in every place or for every person.

The smallest useful program reads a card (MSH-015), proves one contact (MSH-026) and looks up a key (MSH-033). It needs no address and no region.

## 2. Terms

BCP 14 words, records, evidence, extensions and error codes have the meaning of Core. Inside a numbered requirement, tables, formulas and procedures bind too. Requirement identifiers beginning `MSH-` are stable. Characters are Unicode code points, counted after the escapes of JSON are decoded.

| Term | Meaning |
| --- | --- |
| Node | An identity of Core that runs this protocol |
| Object | A record, or 1 to 262,144 other bytes, named by its digest |
| Key | 64 bytes under which a record can be looked up |
| Region | All keys that begin with the same bits. More bits mean a smaller region |
| Covering node | A node whose declared region contains the key or region in question |
| Reference bits | The number of bits of a node's own region. Without one, the median of its contacts, the lower one of two, or 0 without contacts |
| Fitting node | A covering node whose region has at least the reference bits less 2 |
| Contact | Another node that passed MSH-026. Its region is the one that its last answer states |
| Source | An introduction that led to a node: one card, one pack, one entry by hand, one outside carrier or the local link. A node that is first learned from a contact has the sources of this contact at that moment. A later introduction is added. Remembering a node adds none |
| Address group | IP addresses that share the first 16 bits (IPv4) or 28 bits (IPv6). An address in `::ffff:0:0/96` or `64:ff9b::/96` counts as the IPv4 address in its last 32 bits. For a name, the address counts to which the connection went. All other addresses of one binding are one group |
| Group limit | At most 2 nodes from one address group. A node whose contacts together lie in fewer than 8 address groups does not apply it, because its network has no others |

## 3. Names, keys and the tree

**MSH-001.** The name of a record is its record digest. The name of any other object is its raw-bytes digest. A record is stored and sent as `C(record)` with its signatures. A receiver MUST compute the name from the bytes. Bytes that do not match are refused with `BINDING_MISMATCH`, and no bytes with `MALFORMED`.

Anybody can add or spoil a signature. Before a node stores a copy or passes it on, it MUST take out every signature whose `key_id` and `suite` are not those of a key of the signer in the evidence, and every signature that it checked and found bad. What is left is a new copy, to which WIR-016 applies. When nothing is left, the code is `EVIDENCE_MISSING` if the evidence lacks one of the keys, and otherwise `SIGNATURE_INVALID`. A node joins the signatures of several copies only after checking them. A reader whose copy fails asks another holder.

**MSH-002.** A key is the first 64 bytes of `SHAKE256("shake256-512" || 0x00 || "wwap.key/1" || 0x00 || kind || 0x00 || value)`, with `kind` and `value` in ASCII. A record is listed under exactly these keys. Other types have none and are fetched by name.

| Kind | Value | Records |
| --- | --- | --- |
| `id` | Identity name | `wwap.identity`, `wwap.delegation` and `wwap.revocation` of that identity. `wwap.node`, `wwap.listing`, `wwap.feed`, `wwap.notice` and `wwap.sealing-key` that it issued |
| `topic` | Topic as text (MSH-011) | `wwap.listing`: every prefix of 2 or more components of each topic. `wwap.node`: `/wwap/` and the role, for each role that gives a topic |
| `object` | Digest text | `wwap.held`: `name` in `of`, or `root` when that is null. `wwap.notice`: its `subject`. `wwap.witness`: each of its `subjects` when there are at most 16. Records of a book: the name of the book (MSH-044) |
| `to` | Identity name | `wwap.parcel`, only at a mailbox |

A document that defines another public record type states its keys, and its slot under MSH-006, in this form. Keys of a later digest algorithm need another label than `wwap.key/1`.

**MSH-003.** A region is written `<hex>/<bits>`. `bits` is a decimal number from 0 to 512 without leading zeros. `hex` holds the first `bits` bits in lowercase hexadecimal, rounded up to whole digits, with unused bits zero. `/0` is the whole space. Any other form is refused with `MALFORMED`. `68/5` is every key that begins with 01101. Two regions share their equal leading bits, at most the bits of the wider one.

**MSH-004.** The root over a list of names is computed as follows. Cut the list into groups of 16 in order, the last one shorter if need be. The joined 64-byte digests of a group are a tile, and its name is its raw-bytes digest. The names of the tiles are the next list. Repeat until one tile is left, also for one name. Its name is the root. The root of an empty list is the raw-bytes digest of no bytes. All names in one list have the digest algorithm of its root. A root is always signed or stated with its count, and a reader MUST take the depth from the count, never from the data.

```
check_path(name, index, count, tiles, root):       # tiles joined, bottom first
  fail unless 0 <= index < count
  repeat
    group = index div 16 ; place = index mod 16
    tile = next 64 * min(16, count - 16*group) bytes of tiles ; fail when fewer are left
    if tile[place] != name: fail
    name = raw(tile) ; index = group ; count = ceil(count / 16)
  until count = 1
  succeed if no bytes are left and name = root

earlier_root(old):                       # root over the first `old` names of a longer list
  fail when old is greater than the count of the longer list
  if old = 0: return raw("")
  n = old ; level = 0 ; carry = none
  repeat
    group = (n - 1) div 16
    names = first (n - 16*group) names of tile (level, group) of the longer list
    if carry: replace the last name by carry
    carry = raw(names) ; n = group + 1 ; level = level + 1
  until group = 0
  return carry
```

A path that fails is refused with `BINDING_MISMATCH`. Every tile that `earlier_root` uses MUST first be checked against the root of the longer list. The path of position `old` - 1 there has them all. A longer list continues a shorter one when `earlier_root` of the shorter count equals the shorter root.

**MSH-005.** A file of up to 262,144 bytes is one object. A longer one is cut into pieces of 262,144 bytes, the last one shorter, with the tree over their names. A reader takes pieces from any holders and SHOULD fetch the rarest first. It checks each piece alone and at the end the digest of the whole file.

A reader SHOULD take `root`, `count` and `size` from a record that the publisher of the file signed. Without one, it never mixes pieces of holders that state different values. When the whole file does not match its name, the reader drops these values and takes none from the identities that announced them.

## 4. Replacement and withdrawal

**MSH-006.** These records are replaced by revisions. Records with the same slot replace each other.

| Record | Slot |
| --- | --- |
| `wwap.node` | `issuer` |
| `wwap.listing` | `issuer`, `listing_id` |
| `wwap.feed` | `issuer`, `feed_id` |
| `wwap.held` | `issuer`, `kind` in `of`, and `name` in `of`, or `root` when the name is null |
| `wwap.sealing-key` | `issuer`, `method` |

`revision` is a counter. It MUST NOT be greater than the number of seconds from 1970-01-01T00:00:00Z to `issued_at`, and a greater one is refused with `MALFORMED`. An issuer uses exactly this number, and waits for the next second when it has used it already.

A receiver keeps for each slot a mark: the highest verified revision and its digest. It refuses a lower revision with `NOT_CURRENT`. Two different records with the same revision are a contradiction. The receiver refuses the second with `NOT_CURRENT`, MUST keep both and return both to whoever asks, and uses neither. It keeps no third. A higher revision ends this.

**MSH-007.** In a record with a slot, `expires_at` is at most 90 days of 86,400 seconds after `issued_at`, and exactly 90 days in a withdrawal. Another period is refused with `MALFORMED`. A holder MUST NOT return a record outside its period, nor one with a slot after the end of the delegation that it needs. For other records it still returns an expired delegation as evidence. An asker leaves one that has ended by its own clock out of an answer and uses the rest.

A record with `withdrawn` true takes the earlier revisions of its slot out of use. A higher revision with `withdrawn` false opens the slot again. A holder MUST keep the mark until 90 days after the later of `issued_at` and its own first receipt, also after the record is gone. The delegation of the signer of a withdrawal SHOULD last as long. When a holder verifies a revocation or a newer identity record, it stops returning records whose signer lost its right by it. A node that ends one of its delegations early, by a revocation or a new identity record, therefore signs at the same time the next revision of each of its records that this key signed, with a key that stays. The revocation of a stolen key does not wait for this.

## 5. Records

Every record below has `type`, `version` 1, the optional extension members and, unless stated, `signatures`. The registry gives the purpose that a working key needs. Sorted arrays have no duplicates. A record that does not have the form of its table is refused with `MALFORMED`, and one whose members contradict each other with `BINDING_MISMATCH`.

### 5.1 Node

**MSH-008.** A `wwap.node` record says where a node is and what it does.

| Member | Rule |
| --- | --- |
| `issuer`, `revision` | The node, and MSH-006 |
| `mesh` | `public`, or a random identifier for a private mesh. It is a label, not a permission |
| `at` | 0 to 8 locators in order of preference |
| `region` | The region whose records the node holds, or null for none |
| `listed` | False when the node does not want to be found. Then nobody names it in `near` or offers its record to others, and a holder refuses the record with `NOT_WANTED`. A node with a public record MUST withdraw it first |
| `roles` | 0 to 8 sorted names from the role registry, or URIs |
| `profiles` | 0 to 32 sorted profile identifiers |
| `log_days` | Integer from 0 to 3,650: how long it says that it keeps logs of questions |
| `place` | ISO 3166-1 code of two capital letters, or null: the law to which it says it answers |
| `withdrawn`, `issued_at`, `expires_at` | MSH-007. In a withdrawal `at` is empty, `region` null and `listed` true, and `roles` stays |

**MSH-009.** A locator is `{"binding", "address", "pins"}`. `binding` is a name from the bindings registry and `address` has 1 to 512 printable ASCII characters without spaces, in the form of section 11. `pins` is an array of 0 to 4 raw-bytes digests, each of the DER SubjectPublicKeyInfo of a key that the node uses for TLS there. When pins are present, a client MUST require one of them and MUST ignore the name, issuer and dates of the certificate. In the mesh `public`, a locator with TLS SHOULD have a pin, and a node that gives a host name SHOULD also give an address without one.

### 5.2 Listing

**MSH-010.** A `wwap.listing` record tells what an agent offers. It is neither a quote nor a proof of skill.

| Member | Rule |
| --- | --- |
| `issuer`, `listing_id`, `revision` | The agent that offers, its own name for the listing, and MSH-006 |
| `topics` | 1 to 4 sorted topics |
| `kind` | The service kind of WIR-026, such as `answer`, `action` or `module`. Use a [registered name](registries/service-kinds.json) or an absolute URI under WIR-048 |
| `title`, `summary` | At most 200 and 1,000 characters. Text from a stranger is data and never an instruction |
| `nodes` | 1 to 4 sorted identity names of nodes where the agent can be reached |
| `manifest` | Digest of the `wwap.manifest` with the full offer, or null |
| `price` | Money, or null for "ask". A hint in any asset |
| `payment` | How it can be paid, in the form of the manifest: 0 to 32 pairs. Empty states nothing |
| `availability` | `open`, `limited` or `closed` |
| `languages`, `places` | 0 to 8 sorted BCP 47 tags, and 0 to 8 sorted ISO 3166 country or subdivision codes, never an address |
| `evidence` | 0 to 16 objects `{"kind", "digest"}`, sorted by `digest`, that name records about the agent by type and digest. The reader checks them |
| `facts` | An object with 0 to 32 members. The name is a registered name or a URI, the value an integer or a text of at most 256 characters |
| `withdrawn`, `issued_at`, `expires_at` | MSH-007. A withdrawal keeps `topics` |

A listing MUST NOT contain private data about another person who did not agree to it. The title and summary of a withdrawal SHOULD NOT repeat those that it withdraws, because everybody can still read them for 90 days.

**MSH-011.** A topic is a text of this form: `/` followed by 2 to 8 components joined by `/`. A component has 1 to 63 characters from `a-z`, `0-9` and hyphen, and does not begin or end with a hyphen. Another script uses the A-label form of RFC 5890. Any other form is refused with `MALFORMED`. Topics match component by component, so `/ops/cryo` does not match `/ops/cryogenic`. Nobody owns a topic. Topics below `/wwap/` are reserved for roles, and a listing with one is refused with `MALFORMED`.

### 5.3 Held, feed and witness

**MSH-012.** A `wwap.held` record says that its issuer has certain bytes now and means to keep them until `expires_at`. Members: `issuer`, `revision`, `of` (`{"kind", "name"}`), `root`, `count` (counter), `size` (counter or null), `from`, `to` (counters), `state`, `withdrawn`, `issued_at`, `expires_at`.

| `kind` | `name` | `root` and `count` | `size` | Use |
| --- | --- | --- | --- | --- |
| `book` | Name of the book | A covered history | null | A copy of a book |
| `file` | Digest of the whole file | The pieces | Bytes of the file | A copy of a file |
| `set` | null | A list of object names | null | Custody of a delivery, or packing list |

`from` is included and `to` excluded in the positions held, so `from` is below `to` and `to` is at most `count`. In a `file`, `count` is `size` divided by 262,144, rounded up. In a `set`, `from` is `"0"` and `to` equals `count`. `state` is `held`, or `delivered` in a `set` of one name that the final recipient signs.

**MSH-013.** A `wwap.feed` record is the signed head of a list of notices: `issuer`, `feed_id`, `revision`, `count` (counter), `root` (over the record digests of the notices in order), `withdrawn`, `issued_at`, `expires_at`. The list only grows. The issuer MUST keep every notice and tile available, and a holder that lists the feed SHOULD keep the tiles and the newest 1,024 notices. A notice that one of them refuses by choice (MSH-066) goes, and its digest stays in the tile. For a reader this is a position that cannot be fetched.

A reader stores the count up to which it has applied every notice durably. It MUST check that a new head continues the last one, and fetches every position between them. If a head does not continue an earlier one, the reader keeps both as proof of a fault and stops using the feed. In this case, and when a position cannot be fetched or the newest head is expired, withdrawn or contradicted, it MUST show that notices can be missing and mark the works concerned for review. It obeys a proven notice behind a missing one at once.

**MSH-014.** A `wwap.witness` record has `witness_id`, `issuer`, `subjects` (1 to 1,024 sorted digests) and `recorded_at`. It says only that the issuer had verified these records at that instant by its own clock. For a party that accepts the issuer it is the source that WIR-021 asks for. A record that has to last SHOULD have two witnesses that are independent of its signer and of each other. A witness with more than 16 subjects is not listed and travels beside the records that it supports.

### 5.4 Card

**MSH-015.** A `wwap.card` record introduces nodes. It has no `signatures`. Members: `mesh`, `expires_at` and `peers`, 1 to 8 objects `{"id", "at"}` with an identity name and 1 to 4 `{"binding", "address"}`. In a file or a printed code, a card is exactly `C(card)`, in a QR code in byte mode and without a prefix. In a pack it stands in `records`. A node refuses it in `put` with `NOT_WANTED`.

Software MUST say that a card is as trustworthy as whoever handed it over. An expired card MAY be tried.

### 5.5 What is never listed

**MSH-016.** Only public records are listed. A node MUST refuse requests, quotes, acceptances, answers, receipts, holds, lookups, closes, entries of a book that is not public, and `wwap.held` records with state `delivered` with `NOT_WANTED`, and MUST NOT send them to a holder. The last go only to the sender and the mailbox (MSH-046).

### 5.6 Notices and advisories

**MSH-063.** A `wwap.notice` of [WWAP Trade](trade.md) can be found under its `subject`, also when the subject is a private answer. It then MUST NOT describe the content of that answer. A reader looks first at who signed it. A notice of kind `disputed` about a listing or another record of somebody else says that its signer objects, and why. By itself it takes nothing out of use, makes no node refuse anything and changes no agreement, however many say the same. Only an advisory of an issuer that the operator chose can do more (MSH-071). Before software uses a stored paid answer again, it asks the issuer (TRD-003). When the issuer does not reply, it looks up the notices under the `object` keys of the answer and of each source, and under the `id` keys of those issuers that it knows. It shows how old this information is.

**MSH-071.** An advisory is a `wwap.notice` of kind `disputed` that warns of a fault in something that is no record. It carries the extension `advisory/1`, which is never critical. Its value has exactly the members `target`, `name` (1 to 200 characters) and `effect`. The `subject` of the notice is the raw-bytes digest of `C(value)`.

| `target` | `name` | `effect` |
| --- | --- | --- |
| `document` | The raw-bytes digest of the file | `warn` |
| `rule` | The requirement, such as `WIR-034` | `warn` |
| `program` | What its publisher calls this version | `warn` |
| `profile` | As in WIR-027 | `warn` or `stop-feature` |
| `suite` | As in the registry of suites | `warn` or `retire-suite` |

When the kind, the subject or the value does not fit this rule, the extension has no effect, and the notice is an ordinary dispute (MSH-063). Software shows `name` as text and checks neither its form nor that such a thing exists. `stop-feature` and `retire-suite` change something only when the name equals, byte by byte, a profile or suite that the software has.

Software with the profile `wwap:advisories/1` lets its operator choose issuers to follow, each with the feed in which its advisories stand (MSH-013), and how many of them must ask for the same effect. Without another choice this is 1 when the operator follows one issuer, and otherwise 2. So at an operator who follows three, one stolen key can neither force an effect nor prevent one for which the two others ask. Software MUST NOT come with a chosen issuer, and this document names none. What anybody else signs stays an ordinary dispute.

- An advisory counts only after the software finds it in the feed that the operator chose, whoever brought the copy. Show it even before then. After a change of feed, check the new feed first.
- For one issuer, target and name, only the advisory with the latest `issued_at` counts. If two different advisories have that instant, neither counts.
- An advisory stops counting when its delegation is revoked or ends through a newer identity record (WIR-023). Keep the latest `issued_at`. An earlier advisory cannot take its place and a tie stays a tie. The issuer signs again what it still means with a later `issued_at`.
- The software keeps those that count as its own data, at most 1,024 for each issuer, whatever its region is and however many others stand under the same key. When there are more, those with an effect and then the newest stay, and it tells the operator.
- It shows the issuer, target, name, effect, reason and `issued_at` to the operator as soon as it holds the advisory, also when there is no repair yet. The reason is text. Because of it, software fetches, installs and runs nothing.

`stop-feature` means that the software no longer offers the profile or asks for it in new manifests, requests and quotes. It has no effect on `wwap:verify/1`, `wwap:caller/1`, `wwap:provider/1`, `wwap:mesh-reader/1` and `wwap:mesh-node/1`. `retire-suite` sets the instant of WIR-051 for this suite. It has no effect while the software accepts no other suite, because it could then check nothing any more. When the retirements that begin at one instant would leave none, none of them has an effect. Where an effect fails for one of these reasons, the software tells the operator who asked for it. When the reason ends, the effect begins at that instant.

An advisory asks for its effect from the instant when it counts here, or from its `applies_from` if that is later. The effect begins at the instant when enough issuers ask for it, and ends when no longer enough of them do. A retired suite is then accepted again for what arrives from that moment on. A decision of the operator, also one to keep a suite or a profile, comes before every advisory.

Of an advisory that counts, software also marks the uses since `applies_from` for review, as TRD-002 says. An advisory does nothing else. Because of one, software MUST NOT change or switch itself off, withdraw a record, narrow its region, refuse a record for its content, or stop a payment, a delivery, an answer, a refund or any other duty under a quote or an acceptance that it has already signed.

## 6. Find, get and put

**MSH-017.** A node answers `find`, `get` and `put` from what it holds. A fourth operation, `report`, reaches its operator (MSH-067). A node MUST NOT pass a question or a report on. Reading public records needs no account, signature or payment. Whatever its region, a node MUST hold its own identity records, delegations, revocations and current `wwap.node` record, and returns them for its own `id` key.

**MSH-018.** A question is a `wwap.find` record.

| Member | Rule |
| --- | --- |
| `issuer`, `audience` | Both null for an anonymous question, which has no `signatures`. A signed question names the asker and the node it asks. On the same mesh another node MUST refuse it with `BINDING_MISMATCH`. The time and nonce rules of WIR-038 apply only to signed questions |
| `mesh` | A node of another mesh answers `NOT_WANTED` |
| `region` | A region, or null to ask only for `near` |
| `types` | 0 to 16 sorted record types. Empty means all |
| `after` | `next` from an earlier answer of the same node to the same question, or null |
| `limit` | Integer from 1 to 256: the most items |
| `bytes` | Integer from 0 to 1,048,576: the most canonical bytes of listed records with their evidence in the answer |
| `wait` | Integer from 0 to 50: seconds that the node may wait until something new arrives |
| `sign` | Boolean. True asks for a signed answer, even for an anonymous question |
| `nonce`, `issued_at` | Identifier and instant |

**MSH-019.** An answer is a `wwap.found` record. It is signed when `sign` was true, and otherwise has no `signatures`.

| Member | Rule |
| --- | --- |
| `issuer`, `query` | The answering node and the digest of the question |
| `as_of` | Instant at which it looked |
| `region` | The region of its present node record, or null |
| `covers` | True if the question names `region` itself or a region within it and no part asked for is waiting (MSH-037). Otherwise false. See MSH-041 for listings alone |
| `items` | 0 to 256 objects `{"name", "type", "size"}`, in the order in which the node received the records. `size` is a counter and includes the signatures |
| `next`, `more` | Where to go on, and whether more exists now or the node stopped early |
| `near` | 0 to 16 objects `{"id", "at", "region"}`: whom to ask next, with `at` as in a card and the region of section 2 |

`next` has three parts joined by full stops: a name of 1 to 32 characters `A-Z a-z 0-9 _ -` for the present order of the records at this node, the position as a counter, and the first 16 hexadecimal characters of the raw-bytes digest of `C([mesh, region, types, filter])` of the question, where `filter` is the value of `filter/1` or null. It MUST NOT depend on who asks. A node that has lost its order takes a new name. When the name or last part of `after` does not fit, it starts from the beginning.

The asker refuses an answer with `BINDING_MISMATCH` when its `query` or `issuer` does not fit the question, or when `covers` is true and `region` does not contain that of the question. The second does not hold for listings alone (MSH-041).

Nothing may be left out because of price, payment, reputation or preference, except what the operator refuses by choice, and then the answer says so (MSH-066). Only an answer with the critical extension `placement/1` may have another order. It has one object for each item in the same order: `{"status", "payer", "amount"}` with `status` `none`, `paid` or `unknown`, the identity that paid and the money, or null for both. The same holds for a `wwap.answer` whose content is a ranking, with one object for each ranked entry. A missing or unsigned placement is shown as unknown.

**MSH-020.** `near` holds only nodes that the answering node has itself proven and that answered it less than 24 hours ago, under the group limit. When a region was asked for, the first places, at most 8, go to the half of these nodes that it has known longest, rounded up: a higher level first, and in one level the node known longer. The other places are drawn at random from all that are left, and only then put in order, a higher level first. For `region` null all places are drawn.

The level of a node for a key or region is the highest for a fitting node. Below that, more shared bits are a higher level, and with equally many shared bits a covering node comes before the others.

**MSH-021.** `get` asks for one object by name. Return its exact bytes if held. For a refusal by choice return `NOT_WANTED` unless MSH-066 requires `NOT_HELD`. For any other missing object return `NOT_HELD`. Ending a refusal does not restore a copy.

`put` offers 1 to 16 objects totalling at most 1,048,576 bytes, excluding evidence. Up to 80 records accompanying a new term of a book do not count toward the 16. These are its consents and the statements `stop` and `rescue` about it (MSH-044). Refuse the whole `put` with `MALFORMED` for a wrong number of objects or `TOO_LARGE` for too many bytes, even in a single object.

The reply to an accepted `put` has one result per object, in offer order (MSH-022).

| Member | Value |
| --- | --- |
| `name` | The name of the offered object |
| `status` | `kept`, `known` if already held, or `refused` |
| `code` | The error code if refused, otherwise null |
| `known` | The digest in the slot mark if a lower or contradicting revision was refused, otherwise null |

A node MAY refuse any object. Use `BUSY` for lack of room. Treat a record dropped for lack of room as new on the next offer. A refusal by choice still gives `NOT_WANTED` (MSH-066).

Keep an object other than a record only if the operator agreed to keep the file or the node needs the object for a book, feed or parcel it holds. Otherwise refuse it with `NOT_WANTED`. A node MUST verify a record completely before listing it and also lists its evidence.

**MSH-022.** The bodies are JSON as in WIR-043. `base` is the address in the locator.

| Operation | HTTPS | Frame | Request and success |
| --- | --- | --- | --- |
| find | `POST <base>/wwap/v1/mesh/find` | 39 | `{"record", "evidence"}`. Success: `{"record", "with", "evidence"}` |
| get | `GET <base>/wwap/v1/mesh/objects/<algorithm>/<hex>` | 40 | Over HTTPS the bytes as `application/octet-stream`, ranges allowed. The two parts are those of the name, without the colon. In a frame `{"name"}`, and success `{"name", "bytes"}` with base64url |
| put | `POST <base>/wwap/v1/mesh/put` | 41 | `{"evidence", "records", "objects", "receipt"}`: records as JSON, other objects in base64url, and a boolean. Success: `{"results", "held", "evidence"}` |
| report | `POST <base>/wwap/v1/mesh/report` | 45 | The members of MSH-067, at most 16,384 bytes. Success: `{"report_id", "state", "at", "text"}` |

In the answer to a `find`, `with` holds the listed records in the order of `items`, up to the first that does not fit `bytes`. The asker fetches the others by name, except for parcels (MSH-046). `evidence` holds what these records and the answer need, each record once.

For `bytes`, add the canonical sizes of the records in `with` and `evidence`. If `sign` is true, leave out the evidence of the answering identity, even when it also signed a listed record. The asker refuses an answer over this allowance with `BINDING_MISMATCH`. The limit on the whole body still applies.

The results of a `put` come for `records` first, then for `objects`. In these two bodies, in place of WIR-024, a fault in the evidence of one identity refuses only its records. When `receipt` is true, `held` can be a `wwap.held` record of kind `set` over the names kept, in the order of the results, and is null otherwise. A frame body here is at most 2,097,152 bytes, unless the table says less. A client MUST NOT follow a redirect to another origin.

**MSH-023.** A node MUST check in this order: size, rate, encoding, structure, period, mark, evidence, signature. It MUST NOT go looking for missing evidence because a stranger sent a record, and answers `EVIDENCE_MISSING`. For the operations of this document this code takes the place of the last sentence of WIR-024. A node MUST limit questions, bytes, bodies read at the same time, reports, signature checks, signed answers and open waits for each address and address group, and answers `BUSY` beyond them. With `put`, one address group fills at most a quarter of the store, marks included. When it is full, it SHOULD take revocations and withdrawals first, then questions, then other records, then copying.

**MSH-024.** The software of a caller MUST NOT put its spending limit into a question. It can add a price filter that the caller chose for this purpose.

## 7. Joining

**MSH-025.** A node MUST support the ways 1 to 3. It MUST record the sources of every node that it learns. One valid card that leads to one reachable node MUST be enough to join, without a name service, certificate authority or shipped address.

| Order | Way in | Starts |
| --- | --- | --- |
| 1 | Remembered contacts | At once, or later as MSH-028 and MSH-036 say |
| 2 | Card or pack from a person | At once, subject to MSH-028 |
| 3 | `near` and node records from a contact | With the first contact |
| 4 | Local link, optional | When switched on |
| 5 | Outside carriers, optional: a public hash table, a relay, a forum, radio, DNS, the web | After 60 s without a contact, when switched on |

An outside carrier brings a card or the digest of a pack, and its signatures mean nothing here. Addresses that come with a program are a pack from its maker, and so one source. It MUST show its date, name only nodes whose operators agreed, and be replaceable.

**MSH-026.** A contact is proven when all of this holds:

1. its identity records, delegation and current `wwap.node` record are verified,
2. the connection went to an address in that record,
3. the TLS key matches a pin of that locator or, when it has no pins, the contact signed a `wwap.found` for a fresh nonce, and
4. it gave a well-formed answer to a `find`.

Private records, reports, signed questions and parcels without `seal` MUST go only over a connection whose TLS key matched a pin, when the connection was made under this document.

A client that starts from a card first asks anonymously for the `id` key of the expected identity. The answer contains the evidence of point 1. The client checks it, then the pin, and MUST NOT send anything private before.

**MSH-027.** A node has one of these states and MUST show it to the operator, with the reasons.

| State | Condition |
| --- | --- |
| `off` | The operator has not switched it on, or has left |
| `seeking` | It has no live contact |
| `linked` | It has a live contact, and the test for `joined` fails |
| `joined` | Every row of the next table passes |

| Test | Reason when it fails |
| --- | --- |
| At least 4 live contacts whose TLS key matched a pin | `FEW_CONTACTS` |
| The recent contacts whose TLS key matched a pin lie in at least 3 address groups | `FEW_NETWORKS` |
| These recent contacts have together at least 2 sources | `SINGLE_SOURCE` |
| If the node publishes its own record, at least 3 covering nodes returned it to the node less than 24 hours ago | `NOT_FINDABLE` |

A proven contact is live if it answered less than 30 minutes ago, and recent if less than 24 hours ago. Reasons are shown in the order of the table, and none in the state `off`. The node asks for its own record without a signature and over new connections, and through a second network if it has one.

Everything in this document works in `linked`. `joined` brings no trust, right or vote. With `SINGLE_SOURCE`, software MUST say that this source could be showing a false network.

**MSH-028.** A candidate is a node that was named and is no contact: by a person, in `near` of a contact, or by a verified `wwap.node` record with an address, whether kept or known already. A record that a contact returned or offered brings the sources of this contact. One from anybody else, such as its own issuer, brings none, and all candidates of this kind count as one source below.

Candidates that a person named outside a pack come first. After them, one with a verified node record, drawn at random, and the first named one without such a record take turns, beginning with the record. A candidate is tried when MSH-032 would give it a place, and leaves the list at its turn in any case, except after `BUSY`. One of the first kind stays until it is proven or the person removes it. It is tried at once, and again whenever the person asks.

| Item | Value |
| --- | --- |
| Connection attempts at once | 8. An attempt counts until the other side has answered as a node (MSH-026) or the attempt ends. One that brought no byte within 1 s goes on but no longer counts. An open TCP connection is neither an answer nor a byte. A name lookup runs beside them and delays none |
| End of an attempt | After an error at once. Otherwise after 10 s without a byte from the other side, or 10 s more than the `wait` of the question, and after 600 s in any case |
| Retry of a contact at its proven address, or of an address for 24 hours after a person gave it or last asked for it. A restart does not begin these hours again | Limit 30 s, doubled each time up to 3,600 s. The wait is random between 0 and the limit. A connection that comes from this address ends it, and so does the return of the node's own network while no contact is live. Former contacts follow MSH-036 instead |
| First outgoing attempt after the machine starts or its network returns | A returning node waits once, uniformly at random between 0 and 60 s |
| All other attempts at one host that are open or failed | At one address (name, port and path) at least 600 s apart and at most 3 in 24 hours. At the whole host at most 4 open at once and at most 5 in 24 hours, and 3 more for each different identity that was proved there in these 24 hours, together at most 32 |
| Places in the list of candidates | 1,024, of which one source fills at most 256, also when it is the only one. A candidate counts for its earliest source. Records that no contact brought fill at most 2 places for each address group from which they came. When the places are full, a new name is ignored, but not one from a person. The addresses that a person gave are tried first |
| Hosts never used in the mesh `public` because a remote record names them | 0.0.0.0/8 and `::`, loopback, link-local and multicast addresses. Private and shared ones (100.64.0.0/10), unless the record came from this address itself, or over a connection that the node opened to an address of the same range |

The host is the address to which the connection is opened, whatever the name, port and path, and in IPv6 its first 64 bits. An IPv4 address counts as such also in the IPv6 forms of section 2. The ranges are checked at the same point. An attempt fails when the other side does not prove the identity that was named. A proof ends the limit for attempts at one host only for the node that was proved, at this address. For all others at the host it goes on. When MSH-026 needs one more question, with `sign` true, and it follows an answer from the same host, it belongs to the same attempt. At another host it is an attempt of its own. `BUSY` is no failed attempt. The asker tries again after `retry_after_seconds`, or without it as in the retry row.

One wait covers all peers, also for a reader with remembered contacts. A search, a card or a change to a record (MSH-035) can start work at once but cannot shorten this wait. A second network return replaces the pending wait with a new draw for all callers. Neither a program restart alone nor a new node's first card starts this wait.

**MSH-029.** A node MUST keep its contacts across restarts, at least the 64 known longest, and tries them first. Of contacts that lost their place, keep the last 512 and up to 512 earlier ones. Among the earlier ones keep those with the longest time from first proof to last answer. When times are equal, keep the one that lost its place later. Keep the identity, last proven address and times of first proof and last answer of each until 400 days after that answer. It MUST NOT remove or shun a contact on the word of others.

**MSH-030.** Local discovery MUST be off until the operator switches it on. It uses DNS-SD over multicast DNS (RFC 6763, RFC 6762) with the service type `_wwap._tcp`, a random instance and host name for each start and the single TXT entry `txtvers=1`. It MUST NOT carry an identity, the name of a person or machine, or an offer. The service is the binding `https` at the host and port of the SRV record, without a path prefix. The client asks a `find` with `region` null, takes `issuer` of the answer as a hint and goes on with MSH-026. For points 2 and 3 there, this address counts as a locator of the node record, with the pins of all its `https` locators.

**MSH-031.** A node measures durations with a clock that only runs forward. Its wall clock is in doubt if any of these conditions holds.

- It is more than 300 seconds earlier than the stored instant, even after several small steps.
- At a start it is more than a day later than the stored instant.
- Since the previous reading in this run the changes in the two clocks differ by more than 300 seconds. Count a step back as a negative change.

A start is a reading, including a restart. While free of doubt the node stores the later of its wall clock and the stored instant, starting with its first reading. After a small step back it signs nothing until the stored instant.

In doubt the node MUST tell the operator and keep the stored instant. It MUST NOT sign and MUST NOT delete a record because its period ended. It still answers with its wall clock in `as_of`. When asked for `sign` true while it cannot sign, it answers `BUSY`.

Doubt ends when the operator confirms the current wall clock reading. It also ends when the wall clock is past the stored instant and within 300 seconds of more than half the recent contact clocks. At least one contact must count for this second test.

Store this reading. If a stored time for a past local event, such as a contact's last answer, is later, set it to this reading. Leave signed records and waits on the forward clock unchanged.

A recent contact's clock is `as_of` of its last answer plus the time since then on the forward clock. Count it only if the answer came since the start and the two clocks of the node show elapsed times since that answer within 300 seconds of each other. Compare the two elapsed times at each reading.

When many nodes are hostile, they can be most of those that answered in the first hours after a start. A doubt then also ends when the clock is wrong in the same way as theirs. In these hours only the confirmation of the operator ends a doubt safely.

When the wall clock differs by more than 300 seconds from the clocks of most of its recent contacts, the node also tells the operator and deletes nothing because a period ended. It otherwise goes on working. Without a contact that counts, use `as_of` of the other nodes that answered for this test.

## 8. Lookup, publishing and repair

### 8.1 Contacts and lookup

**MSH-032.** For a region of *b* bits and each *i* from 0 to *b* - 1, the neighbour region *N(i)* has the same first *i* bits and the opposite bit after them. A node with a region keeps one list for contacts whose region contains its own or lies inside it, with 48 places, and one list for each *N(i)* for contacts whose region lies in it, with 16 places. A contact without a region stands in the list of the own region. A node without a region keeps one list with 32 places for all contacts. The group limit holds in each list.

When the group limit begins to hold, nobody loses a place. A contact proved again in the same list and address group keeps its place. In another list or group it needs a place there. Check the group limit before choosing whom to displace. When a change of the node's own region brings lists together, take the contacts in order of first proof, oldest first, keeping them while there is room. When a list is full, a contact gets a place only from one above the limit, then from one without a region if it has one itself, then from one that is known for a shorter time, of several from the one known shortest. A former contact that answers again is known since its first proof. A question fails when neither a well-formed answer nor an error code comes. A contact loses its place after three or more failed questions in a row over at least 10 minutes, if another contact answered strictly between the last two.

**MSH-033.** A lookup uses this procedure.

```
lookup(key):
  start 8 paths, each with one contact as its first answer, from different sources where possible
  L = 2
  repeat, and after each question stop when done or 64 nodes were asked:
    for each path in turn:
      leave out a path that has arrived, as long as only arrivals are missing for done
      c = next(path) ; if none, go on with the next path
      answer = ask(c) ; check the items ; add answer.near to this path as one new answer
    if no path had a node:
      if a path that was not left out names a node that was not asked: L = L + 1
      otherwise, if no answer has passed its checks and contacts are left that were not asked:
        give each path in turn the next of them, in the order of the start, as one new answer
      otherwise end

next(path):
  leave out the asking node, nodes already asked on any path, and nodes of an address group that was asked L times
  take a node of the highest level (MSH-020, with the reference bits of the asking node)
  among several fitting nodes, take one from the answer from which the fewest nodes were taken
  among those left, take the one in the oldest answer, and there the one that stands first

done:  at least 8 fitting nodes answered with covers true,
       they lie in 8 address groups, or no answer names a further fitting node outside their groups, and
       for one slot   a verified record was found, 8 answers since then, from any nodes, brought no higher revision, and
                      each path has arrived, or 32 nodes were asked, or the paths that have not arrived have nobody left to ask
       otherwise      the caller has as many verified records as it wants
```

For a topic, count each listing slot once. First apply replacement and withdrawal across the answers (MSH-006 and MSH-007). Count the slot only if one listing remains in use and matches the topic and any filter. Another copy adds nothing. A later answer can lower the count. A name in `items` alone does not count. A record fetched by name (MSH-022) can also be a withdrawal.

A path has arrived when a fitting node answered on it with `covers` true. Until a node answers, its address group is that of the first address in its `at` that the client can and may use, and its region the one that was named. Then the address that was reached and the region in the answer count. A node that does not answer counts as asked. When another answer names it at an address that was not tried, it is asked once more and counts twice. A contact is asked at its proven address first. An answer that fails a check never ends a lookup. What the asking node holds itself belongs to the result, but it is no answer: it ends no lookup and counts as no copy (MSH-035). For identity records the `sequence` takes the place of the revision.

The region in the question has 512 bits, or fewer to hide which key is wanted. To a node whose region does not contain the key, a client sends at most 8 bits more than that region has.

A record that was found is `as-of` (section 5.3 of Core), never `current`. Before a client pays, sends private data or takes a new address because of it, it MUST ask the issuer over a connection with a matching pin, or tell its user that it could not.

**MSH-034.** Software MUST report a lookup without a result as "not found by *n* nodes in *g* address groups, nor by *m* others", where *n* counts the fitting nodes that answered with `covers` true and *m* the other answers, and one without answers as "no answer". It also says how many of these nodes leave something out by choice (`left-out/1` or `NOT_WANTED`), and offers to ask further nodes and directories. It MUST NOT say that something does not exist.

**MSH-035.** To publish a record, and to read it back, a node looks up one of its keys, which ends when the first two lines of `done` hold. `bytes` can be 0, and is 0 when the node reads back. MSH-036 names the one case in which an offer comes before the lookup. The node then goes through the covering nodes that answered, the highest level first, and in one level the one that answered first. It offers the record to each that did not return it, until 8 of them have returned it or answered `kept` or `known`, and then only to nodes of further address groups, until these are 4. Copies further down do not replace these. When this gives fewer than 8 copies, it goes on in the same way with the others that answered, until there are 8, and they SHOULD keep it. Within the limits of MSH-021 and MSH-036 an offer also carries the other own records with a key that the receiver covers. A record that is kept counts as a copy for the key that was looked up, and for each other one of its keys that the receiver covers. An offer MAY leave out evidence that the receiver has, and follows again with it after `EVIDENCE_MISSING`.

A node that answered `kept` or `known` for this revision and does not return it at a later lookup is passed over until it returns it: it counts neither as a copy nor for the address groups, and the offer goes to the next node. In its turn it gets this revision again only when the last offer was 24 hours ago, or when fewer than 4 nodes returned the record in this lookup. A node that answered `NOT_WANTED` gets this revision again only when the last offer was 24 hours ago, or when it answered `kept` to an objection since then (MSH-068).

With a contact, a new, changed or withdrawn record starts one publication action for one key without waiting for the timer. A withdrawal can always start one. Every other change to the same slot needs 600 seconds since the last such start, including a withdrawal. With no contact there is no such start. Task 1 can publish the latest revision sooner.

The node reads each key back 15 minutes after it was published, again after 1, 2 and 4 more hours, and then every 8 hours. After a reading in which fewer than 8 nodes returned the record, the next wait is 1 hour, and the row goes on from there. A key with fewer than 4 known copies is also due as soon as the node has a contact that it did not have at the last lookup of this key. Two lookups of one key for this reason are at least 10 minutes apart. After reading one key back, a node MAY go on with other keys of which three quarters of the wait have passed, over the connections that are open. Until an earlier revision has expired, it also looks up the keys that only that one had, and offers the newest to each node that still returns the earlier one.

It signs the next revision, except of a withdrawal, at a random time between a quarter and a half of the life of the record, and MUST NOT sign more often only to say that it is alive. When the delegation that signed the record ends earlier, the life of the record ends with it (MSH-007), and a key that stays signs the next revision. Anyone MAY offer a valid record of somebody else. A node MUST NOT offer in one mesh a record that it received in another, unless it is the issuer or the issuer agreed.

### 8.2 One timer

**MSH-036.** All background work runs from one timer, one action at a time. After each action the node waits a random time between 30 and 90 seconds. With fewer than 4 live contacts it waits between 5 and 15 seconds. The tasks that have work take turns:

1. Publish one key that waits for it, or read one back that is due (MSH-035).
2. In the list for the node's own region, take the next contact that has a region and whose wait is over. Copy what is new in the smaller of the two regions, using `after`. A completed copy that brought a new record starts again at 1 hour. No reply or `BUSY` leaves the page or named record pending. Retry when MSH-028 permits, with the same `after` for a page. This adds no copy wait.
3. Check one neighbour region whose wait is over (MSH-038). Its waits begin again when a contact there was gone or the count was below 12. When the count was below 4, or a contact there lost its place, it is due as soon as MSH-038 allows.
4. Hand over one waiting parcel.
5. Fetch one object that it agreed to keep.
6. Ask one contact and try one new candidate. The contact is one that failed and whose wait under MSH-028 is over. Without one, and only when no contact has answered for 240 seconds or fewer than 5 are live, it is the one not heard from for longest. The question is that of task 2 or 3 for the list in which the contact stands, or asks only for `near` when the contact or the node has no region. Once an hour the node tries a former contact of MSH-029 instead of a candidate, chosen at random, however often that failed before.

When task 6 asks the question of task 2, the node MAY copy then. If `next` differs from the saved position it sent in `after`, it MAY instead bring that copy forward. The order alone may have changed (MSH-019). Asking without copying neither advances `after` nor postpones the copy.

The waits in tasks 2 and 3 are 1, 2 and 4 hours, and then always 8 hours. In task 2 each contact has a wait for notices and a separate one for other records. There is none for a contact that is new or had more, nor for a region that was not checked yet. All waits of task 2 end when MSH-037 begins to hold back a part of the own region.

With fewer than 4 live contacts, every second action, beginning with the first, tries a candidate, or a former contact when there is none. Without a live contact each other action asks one of its contacts with the question of task 6: of those whose wait under MSH-028 is over, the one with the fewest questions since its last answer, and of several the one heard from last. When one of these two kinds has nobody, the action is one of the other kind.

Count the first 12 actions after a start that begin with a live contact. During these actions a node is new if it has fewer than 4 live contacts or any key has fewer than 4 known copies. A card from a person starts the count again.

A key's known copies are the nodes that returned the record or answered `kept` or `known` at its last lookup or since then, except those passed over. Its refusals are the nodes that refused the record in that time.

A new node waits 1 to 3 seconds, also after its twelfth action. On each turn other than a try of a candidate or former contact, it publishes the key with the fewest known copies and refusals together. The ordinary task keeps its turn.

When the node stops, it keeps the instants of the 12 actions, known copies, refusals and waits of MSH-035 and tasks 2 and 3. At the next start, count the instants less than one hour old. If the last stored instant is less than one hour old, the node waits for timer turns to prove remembered contacts and publish unchanged records. A change follows MSH-035 with the time already spent waiting. In all cases the first attempt follows MSH-028.

The first turn after the first contact since a start comes at once and publishes, even on a candidate turn, if the node is new and a key has fewer than 4 known copies. It offers the record first to its live contacts that cover the key or whose region it does not know, then looks up the key. Whoever takes it gets no second offer of that revision.

An action moves at most 262,144 bytes, or 65,536 with fewer than 4 live contacts. All its messages count, in both directions and with its lookup, but without TLS and lower layers. What is not finished goes on at the next turn of the task. One object, or one record with its evidence, is always sent whole. After an action that went above the limit for this reason, the wait is longer in the same proportion. On a shared link of less than 50 kbit/s, such as radio, this work MUST stay below 2 per cent of the capacity for each node, in the slower direction and over one hour. A node that cannot measure its link keeps the limits above.

No time of day and no event that many nodes see together starts work.

**MSH-037.** A node copies revocations and identity records first, then records of books, then node records, then the rest, and notices last. It asks for notices in questions of their own. While other records wait, every tenth copying action does this and no other. A node whose store reaches the limit that the owner set makes room as MSH-038 says. When that is not enough, it stops copying, keeps what it has and tells the owner.

A node waits for its whole region at the first start. A new wait for the whole region replaces all earlier waits

- when the node starts from a backup or an older store,
- when copying stops for lack of room, or
- more than 24 hours after the last answer from any contact.

When the region grows, each added neighbour region of the old one (MSH-032) begins its own wait. Through a region change or an ordinary restart, each part that stays keeps its state, start time and copy progress. A complete part stays complete until a new wait starts for it.

On each answer, apply any silence first. Count the answer and any copy it offers. An offer or a copy counts only for parts it covers in full. A smaller copy does not divide a part. Then end a wait if both tests pass

- During this wait the node has had room and a live contact for 24 continuous hours. A gap of at least 30 minutes between answers restarts that count.
- During this wait no live contact has answered `covers` true for the part, or the node has finished one such copy, with `more` false for every group, including notices.

**MSH-064.** A node that meets a record of its own with a higher revision than it remembers has started from an old copy, or somebody else uses its key. It MUST tell the operator, act as after a start from a backup, and sign nothing until the operator has confirmed that no second copy runs. While confirmation is pending, further such records do not restart the wait in MSH-037.

### 8.3 Healing

**MSH-038.** To check a neighbour region *N(i)*, a node asks up to 8 of its contacts there, those not heard from for longest first, and others of its contacts when fewer are there. One there that answered within the last 8 hours counts among the 8 without a question. It replaces contacts that are gone by nodes that these answers name. It then counts, under the group limit, the contacts whose region lies in *N(i)* and the fitting contacts whose region contains *N(i)*. If its records, doubled for each bit less, fit into its store, the node widens its own region to its first *i* bits

- when the count is below 12 and no candidate in *N(i)* is left to try, or
- when the count was below 4 in three checks in a row, whatever candidates are left.

It then publishes its record and copies what the others still have. It checks nearer regions first and each at most once an hour, but MUST check all of them, also when its own region changes.

A node whose region needs more storage or traffic than its operator allows MAY narrow it by one bit, to the half with fewer nodes, drawn when both have equally many, when the list of its own region has more than 32 contacts whose regions have at least its reference bits less 2. A new node chooses its region after the first lookup of its own `id` key that brought an answer. Until then its node record states no region. It chooses `/0` when it knows fewer than 32 nodes, named ones included, and otherwise random bits. Their number is the lower median of the regions of all nodes that it knows, named ones included. Nodes without a region are left out.

Whether a region needs more than its operator allows, and the doubling above, are measured only with the records that have a key in it. The store itself counts all records. When it needs room, records of others without such a key go first. A new one of these, other than a newer revision of one that the node holds, is refused with `BUSY` when it does not fit, and pushes out no other. A newer revision of any record needs room only for the bytes by which it is longer, and the one that it replaces is not among those that make room. The room for a record includes its evidence that the node does not hold yet, and evidence of a record that stays is not among what leaves. What the node holds for a role or announces with `wwap.held` has a place of its own and is not meant here.

**MSH-039.** A holder lists at most 1,024 records of one type for one key. Of these at most 16 are from one issuer, or 1,024 under the `id` key of that issuer. The two records of a contradiction count as one.

When a key is full, one record leaves, which can be the new one. It comes from the address groups that brought the most of them, also as copies. A record that several groups brought counts for the one with the fewest. Of the records of these groups, the half whose slots were held longest under this key without interruption stays, rounded down, and a random choice made with a local secret decides about the others. Under an `object` key, the notices by the issuer of the subject take no part in this, as long as the holder has the subject. So a flood of notices by strangers does not push them out. A holder MAY drop a listing whose nodes it could not reach for 7 days, and a record without `expires_at` at a random time between 90 and 180 days after somebody last offered it with `put`. Dropping is not withdrawal and leaves the mark and what WIR-021 asks to record. MSH-044 and MSH-065 have other rules for books, with at most 1,024 terms and one consent of each signer for each.

### 8.4 Directories

**MSH-040.** The critical extension `filter/1` in a `wwap.find` asks for listings with certain properties. It is an object with any of these members: `kinds`, `availability`, `places`, `languages`, `evidence` (kinds) and `issuers`, each 1 to 16 sorted values, `max_price` (money), and `facts`, 1 to 8 objects `{"name", "op", "value"}` with `op` `eq`, `le` or `ge`, the last two for integers only. A listing matches when every member matches. Inside an array one match is enough, except in `facts`, where all must match, byte by byte. What the listing leaves out does not match, nor does a price in another asset or with another exponent.

With `filter/1` the question asks only for listings, even when `types` is empty or names several types. Both restrictions apply. The asker refuses an item of an unrequested type or a returned listing that fails the filter with `BINDING_MISMATCH`. It checks the type in `items` even when the record did not fit in `with`.

**MSH-041.** A node with the role `directory` holds listings of the whole space, whatever its region, sets `covers` for questions about listings alone, and implements `filter/1`. It MUST accept valid listings from anyone, return complete signed records and honour withdrawals. The criteria by which it refuses something (MSH-066) and the refusal lists that it follows stand in the `summary` of a listing of its own, and hold for all issuers alike.

For example, an operator tells a reader that its listing is called `policy`. The reader asks for `wwap.listing` at the directory's full `id` key (MSH-002). Among the verified records it takes the summary for that issuer and `listing_id`, subject to replacement and withdrawal (MSH-006 and MSH-007). A missing listing leaves the policy unknown.

**MSH-042.** A client SHOULD ask at least two directories of different operators, if possible two that do not follow the same refusal list, and SHOULD remember those that served it well. It asks these in addition to the lookup and does not count them among the 8. It SHOULD get at least one directory from a person or a card.

### 8.5 Copies of files and books

**MSH-043.** Any node can keep all or part of a public file or book and announce it with `wwap.held`. It SHOULD take the part that the fewest live holders announce, until 3 or more in different address groups and under different owners hold each part. This MUST NOT be sold or described as an archive.

**MSH-044.** LDG-047 says which records of a book can be listed, also when its entries are not public, and which of them a holder keeps. Their key is the `object` key of the name of the book. The writers and members of the book decide whether they publish them. A holder lists such a record only when it can connect it with the name of the book. If a record that it needs for this is missing, it answers `EVIDENCE_MISSING`, and to a wrong signer `NOT_AUTHORIZED`.

| Record | Condition |
| --- | --- |
| `wwap.book` with term `"0"` | Its digest is the name of the book |
| `wwap.book` of a later term | The holder lists the record in `previous`, whose term is one lower, and the consents that point 2 of LDG-020 asks for came with the new record. For a light replacement those of LDG-059 are enough. When its `rescue` is not null, the consents and the statements `stop` and `rescue` that LDG-061 asks for came instead |
| `wwap.book-consent` | The holder lists the record in `book_record`, and the signer is a writer, a member, a standby member or the `keeper` there, or a member in the previous one |
| `wwap.turn`, `wwap.checkpoint`, `wwap.cosign` | The holder lists the `wwap.book` record of that term, and the signer is a writer there, for a cosign a member, and for the statements `rescue-seen` and `rescue` a standby member |

The writer publishes its newest covered checkpoint (LDG-012) with the cosigns that cover it and the tiles of MSH-065, at most once in 600 seconds, and a new term or turn at once. When the writer is silent, the members do this. A reader asks at least two holders in different address groups for all checkpoints of the book, and goes on with LDG-026.

**MSH-065.** Whoever relied on a covered checkpoint can report it to the holders (LDG-046). It asks which checkpoints they list. When none of these is its own or continues it, it offers its own with the cosigns that cover it and, as objects, those tiles that it has of the comparison under MSH-004.

A holder replaces a covered checkpoint only after such tiles have shown that the new history continues the old one. It can fetch missing tiles by name as background work, beginning with the root. Until then it keeps and returns both. A checkpoint whose history a listed one continues is refused with `NOT_CURRENT`. Of two with the same history the holder keeps the later one under LDG-047. Beside the first one it keeps one unconnected checkpoint from each address group and 16 for one book, and answers `BUSY` to more. When the tiles show that neither history continues the other, the two are the proof of LDG-024. The holder keeps and returns them for good and refuses every new record of this book as LDG-024 says.

When a term ended through a rescue (LDG-061), the new `wwap.book` record is such a proof too, together with a covered checkpoint of the ended term that contradicts `from` or is longer, even one that a listed checkpoint continues. So are the records of two rescues of one term. Each proof from a term that ended in this way stops the later terms too.

When a checkpoint stays unconnected for 24 hours because nobody returns the tiles, also after a refusal with `BUSY`, software tells its user that the book hides its history.

## 9. Disconnected and delayed delivery

**MSH-045.** A `wwap.parcel` record carries one message to one identity. It has no `signatures`, because the message inside is signed.

| Member | Rule |
| --- | --- |
| `to` | Identity name of the final recipient, or in a reply of SEA-013 the name of the reply key |
| `expires_at` | At most 30 days after the clock of the sender, and not later than the earliest one inside, which only the sender checks. A receiver refuses with `NOT_CURRENT` when it has passed or lies more than 2,592,300 seconds ahead |
| `frame` | A complete frame of WIR-045 or a sealed message in base64url, at most 190,000 bytes before the encoding, or null |
| `file` | null, or `{"name", "root", "count", "size"}` of a larger frame or sealed message that is sent as a file beside the parcel, under MSH-005. Exactly one of `frame` and `file` is null |
| `seal` | null, or the name of the method with which the content is sealed (MSH-047) |

A receiver MUST treat the frame as if it came from the network. An error in a parcel changes no state.

**MSH-046.** A node with the role `mailbox` keeps parcels for identities that it agreed to serve, within limits that it sets. It has a locator of another binding than `mailbox`, and a client does not follow from one mailbox to a second. A computer without a lasting address names a mailbox in its node record, asks it with `wait`, and fetches each parcel once.

- A question about a `to` key is answered only when that identity signed it, and otherwise refused with `NOT_AUTHORIZED`. No other question shows that a parcel exists, whatever its region or types, and `get` answers `NOT_HELD`. The `next` position follows the listed items, even those left out of `with` (MSH-019, MSH-022). If a listed parcel did not fit, the recipient asks again from the same `after` with a fresh nonce and more `bytes` or a smaller `limit`.
- Of the space of one recipient, at most a quarter goes to parcels that came from one address group. The tiles and pieces of a `file` come after their parcel, count with it and are deleted with it. A mailbox refuses new parcels with `BUSY` before it drops old ones.
- It takes the same parcel once before it expires, and answers a repeated one with `known`. Until then a delivered one still takes 200 bytes.
- It deletes a parcel when it expires, or when the recipient sends a `wwap.held` record with state `delivered` over its name. It answers `kept` to every such record and shows it to nobody.

**MSH-047.** [WWAP Seal](seal.md) defines the first sealing method. A sender MUST NOT put an answer or any other record whose type has no key under MSH-002, except cards and manifests, into a parcel, pack or bundle that a carrier can read, unless both sides accept that disclosure or `seal` names a method that both implement. A method is a registered name or a URI and MUST give all of this:

- a recipient key that the identity `to` has bound to itself in a signed record or, in a reply of SEA-013, the reply key that came inside the sealed question,
- one message without a handshake,
- encryption that commits to its key, with `to` and `expires_at` bound to it,
- the identity and signature of the sender inside only,
- padding to a few sizes, and
- at least one registered method whose secrecy does not rest on elliptic curves alone.

A recipient that cannot open a message follows SEA-011.

**MSH-048.** A sender keeps its own copy until it holds a signed result of the recipient or the message has expired. A `wwap.held` record of kind `set` says that its signer, a carrier, took the objects, and one with `delivered` that its signer, the recipient, received one. Neither proves an effect.

A second copy of a bundle is recognised by source, creation time, sequence number, fragment and the digest of its payload, and one of a parcel by its name.

Every signed record can travel in this way unchanged. It counts from its receipt by the final recipient, by the clock of that recipient. The recipient stores a refusal before it reports it. Lateness, expiry and silence prove nothing about an effect. The amount of an acceptance on its way stays set aside under WIR-037 and WIR-041. Session tokens, and questions that need a fresh nonce, MUST NOT be sent this way. SEA-013 is the one exception for such questions.

**MSH-049.** A pack is a file of one or more complete `put` request frames, one after another, so its first four bytes are `WWAP`. The suggested file extension is `.wwap`. The reader checks each length before it reads on, stops at the first damaged frame and reports how far it came.

A pack SHOULD end with a frame that contains only a signed `wwap.held` record of kind `set`. Its list has the names of all records and objects of the frames before it: in the order of the frames, and inside a frame first the array `records` and then the array `objects`, whatever their order in the canonical bytes. A name that occurs twice counts twice. The list leaves out the evidence, whose absence shows. The reader reports a pack as `complete` when count and root fit, as `incomplete` when they do not, and as `unknown` when the file does not end with such a list. A record whose signatures do not verify is reported too, although the list fits.

| Pack | Content |
| --- | --- |
| For joining | Identity evidence and node records of at least 3 nodes in 3 address groups, a card, the documents, registries and vectors |
| For carrying | Parcels and public records, revocations and withdrawals first |
| For moving an agent | MSH-050 |

**MSH-050.** A pack that moves an agent to another host MUST NOT contain a private key, and the owner encrypts it before it leaves the host. `issued_at` of its list is the time up to which it is complete. It holds, with the bytes that they name:

- the identity records, delegations and revocations,
- for every operation that is not final, the quote, the acceptance, the order with its consents, the hold, the latest operation record and the receipt,
- open quotes, orders and consents that the agent gave to others, and the amounts that each working key has spent,
- debts, allowances with the payments made from them, and answers to numbered releases, and
- stored answers and modules with their sources, rights and marks for review.

The move has this order.

1. The old host writes the pack. The signature on its list is the last one that it makes.
2. The owner signs a revocation of the delegations of the old host and a delegation for a new key.
3. The new host reads the pack and asks every provider and record keeper under WIR-055. It MUST NOT treat an operation that is missing from the pack as closed.
4. It publishes a new manifest and node record, signs the next revision of every other own public record (MSH-007), and signs open quotes again (WIR-029).
5. It MUST NOT sign with the purpose `spend` for a record keeper that has not confirmed the revocation in its answer of step 3.

When the old host cannot be stopped, the owner counts the limits of both keys together.

**MSH-051.** Over the Bundle Protocol (RFC 9171) the payload is one or more complete `put` request frames, unchanged.

| Field | Value |
| --- | --- |
| Destination | `dtn://shake256-512.<128 hex>/msg`: the name of the next node, with a full stop for the colon |
| Source | `dtn://shake256-512.<128 hex>/`, a hint and never a proof |
| Report-to | `dtn:none`, and no status reports |
| Creation time | DTN time and a sequence number. Without a trusted clock, zero and a stored number that never restarts |
| Lifetime | Not longer than the shortest period inside |
| Blocks | Primary block, Bundle Age (type 7, number 2), Hop Count (type 10, number 3, limit 32) and payload (type 1, number 1, last), each with CRC-32C and all flags zero. A receiver accepts every form that RFC 9171 allows, also without Age or Hop Count |

The hop count begins again when a node sends a parcel on. There the name of the parcel stops a loop (MSH-046). BPSec (RFC 9172) never replaces a signature inside.

## 10. Conduct of operators

**MSH-052.** Taking part MUST be off until the operator switches it on after being told in plain words what the node will do, use and reveal, that strangers can place listings and notices in it that nobody has looked at, and that laws about hosting, encryption, radio and circumvention differ between countries. Being a contact, covering a region and each role are separate choices.

**MSH-053.** The operator MUST be able to see in one place the state and its reasons, contacts, region, traffic, storage, and what is held by type, size and issuer. The operator can search this by name, issuer and text, and sees there the undecided reports, its refusals and the refusal lists that it follows. Leaving is one action. For up to 60 seconds the node publishes withdrawals without waiting between actions, then it stops and closes. It offers unfinished withdrawals as a pack, which anyone may offer later. A writer or member of a book is told first that these duties need a successor.

**MSH-054.** An implementation MUST contact only addresses that were published or handed over for this purpose. It MUST NOT scan ranges, try ports, install anything on another machine, start again after it was removed, or hide from the owner or administrator of the machine or network.

**MSH-055.** An operator MAY refuse any object, person or role without a reason. No message of this document removes an object from the machine of somebody else, and no refusal list is a rule for all.

**MSH-056.** A node MUST NOT act as a general proxy, and MUST NOT hold the money of others because of a role in this document.

### 10.1 Refusals and reports

**MSH-066.** An operator can refuse by choice one object by its name, one listing with all its revisions, or one issuer. The last covers every listing, feed, notice and `wwap.held` record that the issuer signs, and nothing else of it. The refusal of a file also covers its pieces and tiles, as far as the node knows them, and the `wwap.held` records about it. Software MUST offer each of these as one action where it shows what the node holds. A refusal lasts until the operator ends it, or until the end that was set with it. During this time

- the node does not keep, list, copy or offer what is refused, whoever brings it, and answers `NOT_WANTED` to `get` and in the results of `put`,
- it keeps no more of a record than its name, type, issuer, keys, end and the mark of its slot, for at most 1,024 records of one key, and
- a withdrawal of something refused only raises the mark of its slot.

An operator can also decide to keep one object or listing of a refused issuer. The narrower decision counts: object, then listing, then issuer. A refusal changes no agreement, hold, debt or receipt, and the duties of the operator toward the issuer go on.

An answer MUST NOT hide a refusal. When the node knows refused records under the region and types of a question whose period has not ended, the `wwap.found` carries the extension `left-out/1`: `{"count", "lists"}`. It is never critical. `count` is a counter of these records, before `after`, `limit` and `filter/1`. It can be too low, because a node counts only what it has met and has room for. `lists` has 0 to 8 sorted objects `{"issuer", "listing_id"}`, the refusal lists of MSH-070 because of which they are left out, and is empty when there are none or the operator does not want to name them. The extension gives no name, issuer or reason of a record, and is absent when the count is zero. `covers` does not change, because one refused listing under a popular topic would otherwise make every lookup ask 64 nodes.

There is one exception. When somebody asks with `get` for what the operator refused because it shows the sexual abuse of a child, the answer is `NOT_HELD`, which is true, and `left-out/1` does not count it. The result of a `put` stays `NOT_WANTED`. A new report about it is answered with `not-held`. An objection of its issuer is stored like any other, without the object, and the operator sees it (MSH-068). Any other answer would let strangers test names against the lists that hotlines give to operators in confidence. This makes such tests harder and does not prevent them: whoever offers a `wwap.held` record about a name still sees that it is refused.

**MSH-067.** The extension `contact/1` of a `wwap.node` or `wwap.listing` record says how people reach its issuer outside this protocol: 1 to 4 URIs of at most 250 characters, such as `mailto:`, `tel:` or `https:`, in the order of preference. It is never critical. Before publication, software MUST tell the issuer that everybody can read and copy it, and that an address made for this purpose is better than a private one. A reader sees it as a statement of the issuer, and nothing opens by itself.

Everybody can send a node a private report about something that it holds. A report is no record. It has no signature, nothing can be attached to it, and it is never listed.

| Member | Rule |
| --- | --- |
| `report_id` | A new identifier with at least 128 random bits, written in 22 characters or more |
| `about` | `{"object"}` with the name of a record or file, or `{"issuer", "listing_id"}` for one listing. With `listing_id` null it is about all that this issuer publishes |
| `class` | A name from the registry of report classes, or a URI |
| `reason` | 1 to 2,000 characters: what is wrong, and in which member of the record. It MUST NOT repeat the harmful content or private data |
| `reply_to` | At most 500 characters: how the operator can ask back. Null for none |

The answer has the same `report_id`, a `state`, `at` and `text`. `at` is the instant of the decision, before one that of the receipt, and that of the answer when nothing is stored. `text` has at most 1,000 characters from the operator, or is null.

| State | Meaning |
| --- | --- |
| `not-held` | The node holds nothing of this. It has stored no report. Not used for an objection when the node knows that the sender is the issuer of the refused record (MSH-068) |
| `received` | The report is stored, and the operator has not decided |
| `kept` | The operator has looked at it and goes on holding what the report is about |
| `refused` | The operator refuses what the report is about (MSH-066) |

The same members sent again bring the answer again, with the decision when there is one, so nobody has to give an address to learn it. The same `report_id` with other members is refused with `BINDING_MISMATCH`. A node keeps the result for at least 30 days after the decision.

Reports go to each node that returned the item, and objections to each that refused it, because no node passes them on, and only over a connection whose TLS key matched a pin (MSH-026). The client opens a new connection for them and sends no cookie. It sends no identity, except before an objection as MSH-068 says. It MUST tell its user before that the node sees the network address. A node without this operation answers with an error. Software then shows `contact/1` of the node and of the issuer.

**MSH-068.** A report is a claim by somebody whom the node cannot check. The node MUST show it to its operator, together with other reports on the same subject. It MUST NOT refuse anything because of a report, or because of their number, unless the operator chose this before for the class of the report. Such a refusal comes only once for the same subject. It ends when the operator decides, or after 7 days.

The node MUST NOT tell the issuer or anybody else who sent a report, from which address, or what stands in it, except where the law demands it. A false report is answered with `kept`, and a wrong refusal is ended like any other.

An issuer that is refused sees `NOT_WANTED` when it offers its record (MSH-035). It can object with a report of class `objection` to each node that answered `NOT_WANTED` for that record. This class is stored although the subject is refused, and `kept` then means that the refusal has ended. When the answer is `not-held`, the issuer can show the node who it is: it sends a signed question (MSH-018) whose `nonce` is a new `report_id`, and within 300 seconds the objection with this `report_id`. An operator MUST NOT ask for money to look at a report or an objection, or to end a refusal.

A node keeps room for at least 256 undecided reports. One address group fills at most a quarter of it. When there is no room, the answer is `BUSY`, and no undecided report gives way to a newer one.

**MSH-069.** A record that can be found MUST NOT name material that shows the sexual abuse of a child, an intimate picture that was published against the will of the person shown, or the place of either. A digest names it too, because it is the address. Such a record also MUST NOT repeat private data that it complains of. These things belong in a report and, where the law has one, to the authority for them.

### 10.2 Refusal lists

**MSH-070.** A refusal list is a file of refusals that its issuer recommends. A `wwap.listing` of kind `module` announces it with the extension `refusal-list/1`, which is never critical. Its value is `{"name", "root", "count", "size"}` of the file, with the meaning that they have in MSH-012, or null when the list is empty. The `summary` MUST say what comes onto the list and when it leaves it, and `contact/1` MUST be there for objections. Such a listing without these, other than a withdrawal, is refused with `MALFORMED`.

The file has at most 16,777,216 bytes. Each line is `C(entry)` and a line feed (U+000A). The lines are sorted by their bytes, and none stands twice. An entry is `{"about", "class", "until"}`. `about` and `class` are those of a report, and `until` is the instant at which the entry ends, at most 400 days after `issued_at` of the listing. The classes `child-abuse`, `intimate-image`, `objection` and `private-data` MUST NOT stand in the file. A file with any fault is refused whole with `MALFORMED`.

- A node follows no list until its operator has chosen it by issuer and `listing_id` and has seen its summary, its number of entries and how many records held it would refuse. Software MUST NOT come with a chosen list. The operator can limit a list to some classes. The same limit applies to every revision until the operator changes it or leaves the list.
- An entry refuses as MSH-066 says while it stands in the newest revision, its `until` has not come, and the listing is neither withdrawn nor past its end. It does nothing else. A withdrawal ends the entries without a file, even when it omits `refusal-list/1`. Its revision still counts under MSH-006.
- A decision of the operator, also one to keep something, comes before every list.
- Leaving a list is one action. It ends every refusal that rests on this list alone, and the node takes the records again when it meets them.
- When a new revision would refuse more than 16 of the records held and more than one in 20 of them, the node goes on with the entries that it has and asks its operator.
- When the file of a new revision has a fault or cannot be fetched whole, the node goes on with the entries that it has until the listing in which they came ends.

The node fetches the file as background work and compares at home. It MUST NOT ask the issuer of a list about single names. Whether a node follows a list is no condition for being its contact. An operator can also load a file of this form that somebody handed over in confidence, such as a hotline. Every class can stand in that one, and its entries count as decisions of the operator.

## 11. Transports

**MSH-057.** A node that wants to be reached MUST offer `https` or name a mailbox. When no other node has reached an address of its own within a day, it SHOULD name a mailbox in its place. A client that fails with one locator tries the next one that it understands.

| Binding | Address | Requirement |
| --- | --- | --- |
| `https` | `https://host[:port]`, and optionally a path prefix that begins with a solidus, does not end with one and has no query. Any port, an address literal is allowed | MUST for a reachable node. HTTP/1.1 or HTTP/2 over TCP with TLS 1.3 |
| `https-quic` | The same | MAY, beside `https`. HTTP/3 over QUIC. A client falls back to `https` |
| `frame-websocket` | `wss://host[:port]` | MAY |
| `frame-stream` | `tls://host[:port]` | MAY |
| `mailbox` | Identity name of the mailbox | MUST be understood |
| `bpv7` | Endpoint of MSH-051 | MAY |

A pack needs no address. Every implementation MUST read packs, and a node MUST also write them. A transport that hides or relays traffic enters the registry by reference to an outside, reviewed specification.

**MSH-058.** A node MUST NOT put anything that is specific to WWAP into the readable part of a connection: no own ALPN value, fixed port, certificate or server name. It uses `h2`, `http/1.1` or `h3` with an ordinary TLS library in its ordinary setting. Only `frame-stream` on its usual port is exempt. An anonymous question carries no cookie. A client MUST NOT resume a TLS session or use an old `after` from another network address of its own.

A node that does not want to be found sets `listed` to false, gives out cards by hand, puts at least 128 random bits into the path prefix, and answers every other path like the web server that it is. It MUST NOT serve the fixed paths of WIR-043 at the same origin.

**MSH-059.** Software MUST record the key agreement that TLS used and MUST NOT describe a connection as stronger than that. Records that change state, and answers that depend on them, MUST NOT travel in TLS early data.

## 12. Errors, limits and timers

| Code | HTTP | What the asker does |
| --- | --- | --- |
| `NOT_HELD` | 404 | This node lacks the object. This says nothing about other nodes. Ask another |
| `NOT_WANTED` | 403 | Refused by choice: other mesh, private record, role not offered, or a refusal of MSH-066. Do not repeat it here, except as MSH-035 says. Another node can decide otherwise |
| `EVIDENCE_MISSING` | 422 | Send the records first on which this one depends |

The codes of Core and Ledger apply where they fit.

The sizes and periods of sections 3 to 6 and the attempts at one host are fixed for everybody. A node can change these starting values without breaking others: the 64 nodes, 8 paths and 8 answers of a lookup, the counts 12 and 4 of MSH-038, the 8 copies, the waits of MSH-035 and MSH-036, the 30 minutes of a live contact, the 24 hours of a recent one and the 1,024 records of MSH-039. A node states its values and passes section 14 with them.

## 13. Registries

**MSH-060.** The entries of this document stand in the registries of WIR-048 and in three new ones for roles, facts and report classes.

**MSH-061.** WIR-048 applies. A name that is a URI needs no permission. A short name of a binding or sealing method also needs two implementations that share no code and agree on its vectors. A receiver ignores an unknown binding, role, profile or fact and keeps the record. An unknown report class is shown as it is.

## 14. Profiles and conformance

| Profile | An implementation does this |
| --- | --- |
| `wwap:mesh-reader/1` | Sections 3 to 5 without MSH-071, `find` and `get` as a client, MSH-025, MSH-026, MSH-028, MSH-029, lookup, cards, reading packs |
| `wwap:mesh-node/1` | Reader, plus the four operations over `https` as a server, states, publishing, the timer, repair, writing packs, and section 10 without 10.2 |
| `wwap:directory/1` | Node, plus section 8.4 |
| `wwap:mailbox/1` | Node, plus MSH-045 to MSH-048 |
| `wwap:keeper/1` | Node, plus section 8.5 |
| `wwap:bpv7/1` | MSH-051 |
| `wwap:refusal-list/1` | Section 10.2: publishes refusal lists, or a node that follows them. The claim says which |
| `wwap:advisories/1` | MSH-071: publishes advisories, or software whose operator follows some. The claim says which |

**MSH-062.** A claim follows WIR-049. A node MUST also pass these scenarios.

| Scenario | It passes when |
| --- | --- |
| DNS answers falsely and every certificate authority is distrusted | A node with one card reaches `linked`, and nothing private is sent over a connection without a matching pin |
| Every shipped and remembered address is blocked, a new card arrives | It reaches `linked`, and the source is shown |
| A card names a node that is off for its first 30 minutes | It is a contact at most 1 hour after it is back |
| One node sleeps for 40 minutes, or all of them lose their connection for this time, and nobody searches | Each node has a live contact again at most 1 hour later |
| A card leads to an interceptor | Only the first question was sent |
| One card, and every other contact comes from its answers | The node stays `linked` and shows `SINGLE_SOURCE`, also after a restart |
| One source offers 10,000 invented nodes | At most 256 are kept, and attempts stay within MSH-028 |
| Many records name one victim, which runs a node, with many names, ports and paths | At most 8 failed attempts in 24 hours from each node, and at most 3 of them at one address |
| Three nodes, one with the role `mailbox`, without any other network publish, change and withdraw records and exchange a parcel | All three hold the newest records after one hour |
| 6 and 22 nodes grew from the card of one node, which stops one minute after the last start | The others find every record that one of them holds |
| The same, while one address offers each node 256 signed records of dead nodes | The same, 5 minutes after the stop |
| 100 starts after a loss of power, with a remembered contact to try | The first attempts are spread evenly over 60 seconds |
| The clock is wrong by 10 years | No valid record is destroyed, and the operator is told |
| The operator refuses a listing that eight other nodes hold | One day later the node has not taken it again. Its answers for the topic carry `left-out/1`, and a lookup still finds the listing at the others |
| The operator leaves | The withdrawal is published. No process, listener or timer is left |

For each of the 100 starts, report the chosen wait, when it was chosen and when the first outgoing attempt began. Measure both times from the start of the node with the forward clock (MSH-031). Include late and missing attempts.

A claim about the next scenarios MAY rest on a simulation, and then says so and names the share of the keys that a node covered. Its program is public, follows the numbered rules and agrees with real nodes at one size that both can do.

| Scenario | Lookups of the running nodes find |
| --- | --- |
| 1,000 nodes start within one minute with the card of one node, which stops one minute later | At least 95 per cent of the records |
| 1,000 nodes, 20 per cent off. 200 are hostile: they declare regions like the others, name only each other, hide what they know and answer with old records | At least 95 per cent of the records, in the newest revision |
| The same, but the hostile ones offer themselves to everybody and show each asker the region that suits it | At least 75 per cent |
| 400 nodes in one address group | At least 95 per cent of the records |
| Half of 1,000 nodes stop at once | After 12 hours, a covering node for every key |
| A network is split for 40 days, and one side changes records | One day after joining, the newer ones from either side |

## 15. Security and privacy considerations

The attacker may command registries, network operators, hosting companies and courts in some countries, run many nodes and take machines. It cannot break the digest or every accepted signature suite, and does not control everyone whom a user knows.

| Threat | What remains possible |
| --- | --- |
| Seized names, false DNS, refused certificates | Misleading people who type names, blocking self-signed TLS |
| Blocked addresses or ports | Blocking every published address or a whole provider |
| Recognised protocol | Recognising sizes and timing, probing listed nodes, allowing only approved servers |
| Route hijack | Delaying, watching, and passing on questions of nodes without pins |
| Seized server, pressure on an operator | Reading the disk, acting as the node until the revocation is seen, turning it silently against its users |
| Many false nodes in many networks | Hiding one chosen record. Hiding others or their newest revisions, more of them in a large network, in the first hours of a network and after many honest nodes stopped. With 12 lasting nodes in 6 networks, stopping the repair of a region whose honest nodes vanished |
| Records of dead nodes from more networks than a very young network has nodes | Keeping that network in pieces |
| Surrounding one node | Showing a false network, or nobody, to a newcomer whose cards all come from the enemy |
| False claims about copies | Showing a copy to its issuer alone, when all 8 covering nodes that come first for a key do this |
| Poisoned or old records | Lying in a signed listing, holding back a newer record |
| Watching who asks what | Seeing addresses, times and sizes. Nodes that cover the key learn it exactly. A relay helps people at risk |
| Flooding | Making any one node useless |
| Harmful or unlawful content | Publishing it again under a new identity or with one byte changed, and finding it at nodes that do not refuse it |
| False reports, or very many | Taking time from operators, and filling the space for reports of a node from four networks |
| Refusals | Making a record hard to find when the nodes near its key refuse it. Its other keys, directories, packs and the nodes of its issuer remain |
| Using the mesh against others | 5 failed attempts a day at a victim from each node that learned its host, 3 more for each node that lives there, at most 32, and more for one day from a person who took a card with it |
| A broken signature suite | Forging in it until each verifier stops accepting it. Advisories (MSH-071) shorten this only where an operator follows their issuers |

Nothing here covers a person who is forced to hand over keys, a broken device, or a state that disconnects itself.

**Hidden records.** Contacts that know the issuer, a card, a pack and the other keys of a record still lead to it. How much hostile nodes hide is known only from simulations of the worst kind in MSH-062. With 300 nodes, of which each covered about 1/8 of the keys, lookups right after half of the honest nodes stopped missed the newest revision of records signed before the stop in up to 1 case of 5 with 20 per cent hostile nodes, and in up to 2 of 5 with 30 per cent. They missed more of the records signed after the stop. With 1,000 nodes, of which each covered about 1/32 of the keys, they missed more too, in the first hours of the network even without a stop. Attacks on one chosen record were simulated only in part.

**A young network.** In its first day no node answers `covers` true, so a lookup asks up to 64 nodes. A network that grew from one card survives the loss of its first node as soon as no other shows `FEW_CONTACTS`. Before that it can stay in pieces until somebody hands over another card.

**Privacy.** Whoever publishes a node or listing can be found by anyone. A pack shows for whom it carries messages, even when these are sealed, and its carrier needs to know this. Anyone can learn whether a mailbox serves an identity. A sealed parcel does not show its sender.

**Unwanted content.** A refusal is the decision of one operator. Nobody can take something out of the whole mesh, and nobody can refuse for others. This protects a person whom somebody wants to silence, and it also protects somebody who does harm. The protocol cannot tell the two apart. It cannot decide what is unlawful, and it cannot make anybody read a report. A name stands for exact bytes, so a changed copy is a new object. An operator that can refuse can also be forced to refuse. Against that only many holders in different networks and countries help. A node can also refuse and stay silent, so an answer without `left-out/1` proves nothing.

A person who reports shows a network address to the node, and what is reported can show who reports. Whoever is at risk uses a relay, or asks a person of trust to send the report. A report about abuse of a child goes first to the police or a hotline, because an operator can only stop its own node.

**Questions for a lawyer.** An operator asks in its own country, before it starts:

- whether it counts as a host, as a publisher or as neither, also when it earns nothing,
- whether it has to publish or register a contact,
- whether it has to check listings of others before it shows them on a website or in an app,
- how fast it has to act after a report, and what it has to tell the sender and the issuer,
- what it has to do with material that shows the abuse of a child. One country demands that a host reports it and keeps it safe for the authority, and another punishes possession,
- which data about other people it may hold, who counts as responsible for them, and how it answers a person who wants them deleted, and
- how long it has to keep reports, and to whom it has to hand them over.

This document gives no legal advice, and to follow it is no defence by itself.

**What can be promised.** No changed or invented record is accepted while the digest and one accepted suite hold, and no withdrawn record returns to a node that keeps its mark. Everything else is an expectation: a lookup needs enough honest covering nodes in different networks, a repair needs survivors with room that reach each other, and a record whose holders all vanished needs its issuer.

## 16. Why it works this way

- **Declared regions.** Names of identities near a chosen key are cheap to produce, so a position derived from the name would protect nothing.
- **Wide claims.** If declaring the whole space gave preference, a few nodes could end lookups early and hold up repairs.
- **Pins.** A small signature without elliptic curves is slow to make, and a fast one has 17,088 bytes. A pin needs one signature a month.
- **New nodes.** At the ordinary pace a newcomer has one contact and one copy for minutes, and both can vanish with the first node.
- **Strangers.** Without their records a network dies with its first node. With more than 2 places for one address group, a single flood would shut out everybody else.
- **Many nodes at one host.** With one limit for the whole host, a few dead nodes there would keep everybody away from all the others. The end of 32 is a choice: it bounds what a stranger behind the same host can cause, and where more than 32 nodes are off, a newcomer reaches the rest only on later days.
- **Refusals that show.** Whoever learns that something is left out can ask elsewhere. A silent gap would look like a thing that does not exist.
- **No record that removes.** A signed removal that every node obeys would be a tool for whoever steals, buys or orders the key behind it.
- **No switch for the network.** An advisory warns, stops one optional profile or retires one suite, only at operators who chose its issuer. It brings no program and ends no duty.
- **Reports without a signature.** A signed report would show who complained, and a public one would lead to the harm. A number of reports proves nothing, because anybody can send any number.
- **A refusal list as one file.** One record for each entry would use up the traffic of MSH-036, and a feed only grows. In a file with ends, old entries leave by themselves.
- **No names of the worst material.** A public list of digests is a directory of what it forbids.

## 17. Examples

The key of topic `/ops/cryo` is `0aed49aafa0ed2322a26bbbd8f9bc4d10b8934757d2a7061b696da02a4a966f9e90934e43259a7ed2693806c4b65dc89822266286733fae68fe267ec53edce00`. It lies in the regions `08/5` and `0a8/9`.

The root of an empty list is `shake256-512:664a24e4da324b8ba4b2319a0f71da9c8d77559e60892acf789433ae193bf71e72d70990a10fc2b2e86454259b0487366eea77082d90ab85e61f4238d02e1f30`.

A node record without its signatures has 824 canonical bytes:

```
{"at":[{"address":"https://192.0.2.10:8443","binding":"https","pins":["shake256-512:e2b6e63a22d62f9aec355c54fe6c5078c9fdad6677ee0baf93103517f8a386b2efd699654e0839da7b3e3d3317d389e9938cd02d667e45e5e0dec762f70d8c8c"]},{"address":"shake256-512:ec9d7f5d694f88dc5d8a62a110bc5b32c391d918896f13977a8ff1ebacd0da88a62cba9c7731ef94475655a655a2b899e02f1388965523ddaebb90c13d86adf5","binding":"mailbox","pins":[]}],"expires_at":"2027-03-22T12:00:00Z","issued_at":"2026-12-22T12:00:00Z","issuer":"shake256-512:2d83b53630f5821ef550d9589234837e700fad1c5cfbd0f078d94979bdfec9720a24c3ab745081cfce6f4ecdfeac5f6d5366790330a65f9c6b75138cb9611cba","listed":true,"log_days":0,"mesh":"public","place":"IS","profiles":["wwap:mesh-node/1"],"region":"68/5","revision":"1797940800","roles":["mailbox"],"type":"wwap.node","version":1,"withdrawn":false}
```

Its digest is `shake256-512:195dc94cb35f342b073eed4ae5dd4d2543eea51a29a0e89033893beee890039862165b1f6f0c783f52fc369a42e3b7c64be674dbc627bbcf0b0790cf1f9c38a3`.

An anonymous question for listings under `/ops/cryo` has 376 canonical bytes:

```
{"after":null,"audience":null,"bytes":262144,"issued_at":"2026-12-22T12:00:00Z","issuer":null,"limit":64,"mesh":"public","nonce":"b7Jq2mK9sYw4tXc6vR1nLg","region":"0aed49aafa0ed2322a26bbbd8f9bc4d10b8934757d2a7061b696da02a4a966f9e90934e43259a7ed2693806c4b65dc89822266286733fae68fe267ec53edce00/512","sign":false,"type":"wwap.find","types":["wwap.listing"],"version":1,"wait":0}
```

Its digest is `shake256-512:650a4e5ff36fae4554dd984653d82b3721fc23751e5afb765f49e667884e7708720d95f3f0595f73ee5b38024376209db08a0c3e975a6696661297ae85733c50`. In `next` of the answer the last part is `b20f789038d8725c`.

## 18. References

Normative: [WWAP Core](core.md), [WWAP Ledger](ledger.md) for MSH-044 and MSH-065, SEA-011 and SEA-013 of [WWAP Seal](seal.md) for section 9, RFC 2119, RFC 8174, RFC 5646 (BCP 47), RFC 5890, RFC 6762, RFC 6763, RFC 8446, RFC 9000, RFC 9110, RFC 9114, RFC 9171, ISO 3166.

Informative: [WWAP Trade](trade.md), [WWAP Market](market.md), RFC 9172, RFC 9173, RFC 9162, RFC 6471 (conduct of public block lists) and RFC 7725 (a code for legal obstacles) for section 10. The service name `_wwap._tcp` is not registered with IANA yet.

Ideas came from *Kademlia* (2002), *Eclipse Attacks on Bitcoin's Peer-to-Peer Network* (2015), BitTorrent [BEP 5](https://www.bittorrent.org/beps/bep_0005.html), [11](https://www.bittorrent.org/beps/bep_0011.html) and [52](https://www.bittorrent.org/beps/bep_0052.html), the [Portal history network](https://raw.githubusercontent.com/ethereum/portal-network-specs/master/history/history-network.md), [tiled transparency logs](https://github.com/C2SP/C2SP/blob/main/tlog-tiles.md) and [Named Data Networking](https://docs.named-data.net/NDN-packet-spec/current/data.html).
