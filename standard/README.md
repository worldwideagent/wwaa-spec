# The WWAP standard

These documents define how agents of different owners find each other, make agreements, exchange work and money, and keep evidence. They describe messages and decisions, never a product. Anyone can build an implementation in any language without asking for permission and without using software from this project.

| Document | What it defines | Needs |
| --- | --- | --- |
| [WWAP Core](core.md) | Records, digests, signatures, identities, one purchase and its recovery | Nothing else |
| [WWAP Trade](trade.md) | Published work, orders with several payees, refunds, set-off, offline payment, first jobs, funding and assisted actions | Core |
| [WWAP Market](market.md) | Open calls for work, offers, fixed rules for choosing and shared budgets | Core and Trade |
| [WWAP Liquidity](liquidity.md) | What an observer that can only read may conclude about the liquidity of an asset | Core and Trade. For a book also Ledger |
| [WWAP Ledger](ledger.md) | Records of money with one history: several members, checkpoints, rebuilding, a change of writer and transfers between ledgers | Core. Transfers also need Mesh, and payments out also Trade |
| [WWAP Mesh](mesh.md) | Finding nodes without a central directory, repair after losses, copies of public records and carried bundles | Core |

**Unfinished draft of 28 December 2026, on a branch of its own.** It is public so that others can read it, criticize it and check programs against it. Bytes and rules will still change, so nobody should store records of value in these formats.

- A purchase from a book uses `clearing` with `book/1`. See [Ledger section 12](ledger.md#12-a-record-keeper-that-uses-a-book) and the [linked examples](vectors/ledger/quotes.json). The numbers for new searches in Mesh are still being measured.
- A seventh document, WWAP Seal, for private content, is not ready. Links to `seal.md` lead nowhere until then.
- Ledger covers the loss of several members (LDG-059 to LDG-061). Its recommended waits come from simulations. LDG-059 measures each member’s silence against the term’s fixed wait. In a simulation of a different rule, shortening the wait as more members fell silent let brief absences force early replacements. That proposal remains open.
- Run `python3 standard/check.py` from the repository root for the current counts. The reference in `tools/` reports unsupported cases separately. The same project made both the vectors and the reference. For Core and Trade the project also wrote programs from the text alone. An earlier state was compared with them, and most differences led to corrections in here. Mesh, Ledger, Market and Liquidity had no such check.
- No version is final, and nobody has certified an implementation.

## Start here

1. Read sections 1 to 5 of Core. They fit in one sitting.
2. Implement `parse`, canonical bytes, `digest` and one signature check. Run the groups `encoding`, `digests` and `signatures`.
3. Add identities and signers, then one free exchange with price zero.
4. Add the recovery rules of section 8 before you add a price. A lost reply is normal, and a second purchase is the most common mistake.

The files that a program can read are here.

| Folder | Content |
| --- | --- |
| [`schemas/`](schemas/) | JSON Schemas for the structure of each record |
| [`registries/`](registries/) | Names with fixed meanings: record types, suites, uses, errors and others |
| [`vectors/`](vectors/) | Test cases with exact bytes and expected results, including messages that must be refused |
| [`tools/`](tools/) | A readable reference in Python without dependencies. It made the vectors. It is an aid, and the text decides |

Run the reference with `python3 standard/check.py`. It reports unsupported cases separately and exits with an error for a mismatch. All commands here run from the repository root with Python 3.9 or later and its standard library.

The full run first checks [the vector index](vectors/index.json). To check just the index without writing files, run `python3 standard/tools/make_index.py --check`. After editing vectors, regenerate the index with `python3 standard/tools/make_index.py` before updating `SHA256SUMS` with `python3 standard/tools/checksums.py`.

## Test your own implementation

Start with the nine exact amount conversions in [WIR-042](core.md). The [example adapter](examples/conversions.py) reads JSON on standard input and writes JSON on standard output. It needs no SDK or reference code. Replace the middle command with a program in any language.

```sh
python3 standard/conformance.py export core/conversions > inputs.json
python3 standard/examples/conversions.py < inputs.json > answers.json
python3 standard/conformance.py score core/conversions < answers.json
```

The example gives 9 passes, 0 failures and 0 unsupported cases. Run `python3 standard/conformance.py list` to choose more groups. Use the same selection for export and score, such as `core/encoding trade/shares`, `core trade` or no arguments for all six documents.

To check signatures with another implementation, use the [OpenSSL example](examples/signatures.py). It needs an installed `openssl` with the SLH-DSA and ML-DSA suites in the inputs. This example also checks the two ML-DSA-65 cases that the Python reference leaves unsupported.

```sh
python3 standard/conformance.py export core/signatures > inputs.json
python3 standard/examples/signatures.py < inputs.json > answers.json
python3 standard/conformance.py score core/signatures < answers.json
```

Expect 9 passes, including the cases where a verifier must say the signature is invalid. The example stops if OpenSSL cannot run the check. It uses the nonempty messages in this group. For an empty message, the OpenSSL 3.6.5 command can fail before verification. A signature result alone says nothing about the signer's authority.

- **Input.** Each key is a group such as `core/conversions`. Its value is the [vector file](vectors/core/conversions.json) with every case and step's `expect` removed. Read `about` and use the group's optional `records` when a case names one. Start each case with fresh state. Within a case, apply the [steps](vectors/index.json) in order.
- **Names in Core exercises.** `algorithms` lists the digest algorithms the reader implements for that case. A case may enable `test-shake256-512` as a second name for a record. It is [reserved for tests](registries/digests.json). Under [WIR-013](core.md), if a refund names a previous receipt under another supported algorithm, compute that digest of the receipt to check the link. Count the receipt once.
- **Answer.** Return one object keyed by group, then by case ID. For example, `{"core/conversions":{"more-places":"2500000","a-part-of-a-cent":{"error":"ASSET_MISMATCH"}}}` answers two cases. For a case with steps, return an array of results in step order. Omit a case or group to report it as unsupported.
- **Score.** The report gives `pass`, `fail` and `unsupported` totals and lists the affected IDs per group. One wrong step fails its case. Use the exact JSON types, including integers for whole seconds. Object key order is immaterial. Only three lists allow any order. They are `key_ids` in `mesh/copies`, `listed` in `mesh/heads` and `before_the_lookup` in `mesh/timers`. Repeated entries still count. Keep all other arrays in order, including the steps and `after_the_lookup`. Exit 0 means every selected case agrees, 1 means a mismatch or omission, and 2 means invalid input or selection.

For a comparison from the text alone, give the implementer the documents, schemas, registries and exported inputs. Keep the original vectors and reference separate until answers are recorded. Passing selected groups says nothing about untested rules or exchange with a second program.

### Report the state of a Mesh node

Try the [state example](examples/states.py) with `mesh/states`. Its inputs
are observations of contacts already proven under [MSH-026](mesh.md).
Report `state` and a list of `reasons` in the order of MSH-027. Include
the failed tests even in `seeking`. Give an empty list in `off`.

```sh
python3 standard/conformance.py export mesh/states > inputs.json
python3 standard/examples/states.py < inputs.json > answers.json
python3 standard/conformance.py score mesh/states < answers.json
```

Expect 33 passes. For example, suppose four contacts with matching pins
answered exactly 30 minutes ago. They still count toward address groups
and sources. If the only live contact proved itself with a signed reply
without a pin, the node is `linked`. It still reports `FEW_CONTACTS`.

Suppose three covering nodes returned the node's own record 60, 3,500
and 86,400 seconds ago. Only two count, so report `NOT_FINDABLE`.
The examples give the count in `read_back` or the ages by node in
`returned`. If an observation lay ahead of the time an operator
confirmed, count from that confirmation.

### Reporting a Core check

For the groups below, return one object per case. If the check fails, return only `error` with the refusal code. For example, a reply that names another acceptance gives `{"error":"BINDING_MISMATCH"}`. If the check passes, use these fields.

| Group under `core/` | Result |
| --- | --- |
| `forms`, `signers`, `requests`, `quotes` | `{"accepted":true}` |
| `replies` | `{"accepted":true}` with the additions below |
| `identities` | `identity` and `sequence` as strings, `key_ids` in sorted order and `threshold` as a number |
| `manifests` | `identity` and `sequence` as strings |
| `bodies` | `{"body":"success"}` or, for a well-formed error message, `body` set to `"error"` and `code` set to the known code or null |

In `core/forms`, check the structure of one record. A purpose can have the right spelling without giving a key any authority. Compare `type` with `expected_type`. An unknown record type gives `UNSUPPORTED_RECORD` (WIR-003). A known type in the wrong place, such as a lookup in place of a close, gives `BINDING_MISMATCH` (WIR-011).

In `core/replies`, `accepted` says that the record passes the check. Even a provider's signed refusal can pass. Read `content` as hexadecimal when present.

- With `beside`, add the boolean `counts` from [WIR-050](core.md). Even an empty array calls for this field. An answer can pass on its own and still give `{"accepted":true,"counts":false}` while the caller lacks a matching decision.
- With `first`, add the boolean `late_charge` from WIR-034. Keep the field when its value is false.
- Otherwise return just `{"accepted":true}`. Never add either field to an object with `error`.

### Reporting a purchase step

In `core/operations` and `core/record-keepers`, return one object for each step, in order. These objects are for the scorer only. On error return only `error` with the code. A signed refusal gives a state, for example `{"state":"refused"}` at the provider.

| Step | Fields to report |
| --- | --- |
| `accept`, `store`, `finish`, `charge_refused`, `give_back`, or a provider's `lookup` or `close` | `state` of the operation at this time, including the effect of any delivery deadline (WIR-034) |
| `refund` | `returns` as a decimal string. If 3 has already been returned and `amount` is `"5"`, report `{"returns":"2"}` |
| `show_receipt` | `receipt`, the digest of the receipt in the reply, or null |
| `sign_again` | `digest` of the original record as a string |
| `open_operations` | Only `identity_sequence`, `revocations`, `operations`, `other`, `balances` and `more` from the list (WIR-055). Include empty arrays and false. |
| `copy` | `copies` as a number, including the first copy |
| `back_up`, `restore`, `rebuild`, `announce`, `crash`, `lose_note`, `start`, or `pause` without an acceptance | `operations` as a number, how many the responding copy holds |

For a separate record keeper's `reserve`, `charge`, `lookup`, `close` or `pause` naming an acceptance, report the following together.

- Give `state` as a string. Copy `charged` and `still_chargeable` from the current receipt as money objects. Give `payees` as an array of decimal strings, one amount per payee in quote order, including zeros. For example, two payees and an unused hold give `["0","0"]`.
- If nothing was ever set aside there is no receipt. Both money fields are null and `payees` is empty. A charge of zero is different. It leaves the state `accepted` and the receipt shows zero in both money fields.
- Include `charge_until` only while a pause has extended a hold that is still open. Use the instant from `charge-until/1` (WIR-057).

### Reporting a Ledger step

Use the exported inputs alone. The reference receives the same inputs and
uses the same comparison as `score`. The optional `also` field asks for an
extra observation in the test result. It is never a field of a signed
record. For example, `{"do":"enter","entry":"e0","also":"rows"}` asks to
see every row after entering the shared record named `e0`.

| Input | Result |
| --- | --- |
| `enter` | Return `size`, `root` and `state`. With `"also":"rows"`, include all `rows` sorted by their canonical bytes. |
| `enter-at` | Return the selected book's `rows` in the same order, omitting rows of kind `name`. Include `outside` whenever the group is `ledger/outside` or the step asks for `"also":"outside"`. Return an empty array when it has no items. |
| `propose` or `confirm` with `"also":"note"` | Include the standby member's `note` after the step, even on refusal. Report `rescue_round`, `rescue_seen` and `rescue_locked`, using null for an unset value. |
| A writer choosing from `replies` | Return `start`. If any item in `tried` includes `last_covered`, also return the newest `last_covered` even when `start` is null. |

A refused entry gives just `error`. A member that refuses a stale or
conflicting proposed history and sends evidence back reports both
`"error":"NOT_CURRENT"` and `sends` (LDG-016, LDG-060 and LDG-061).
An old timestamp alone does not call for `sends`.

- For the member's history, give `covered` and `confirmed` as a checkpoint
  and its `cosigns`, and `turn` as a record and its `cosigns`. Use null for
  each absent proof. Include the `entries` after the covered prefix through
  the confirmed one and the `papers` needed to check them. Use an empty
  array and an empty object when there are none.
- For a standby member returning its existing lock, give the locked
  `record` and its `cosigns` instead. When the member reports a later round,
  include `round` with the error.

## How the documents change

- **Three kinds of version.** Each document, each record type and each profile has its own version. The version of an implementation is a fourth number and has no meaning here.
- **Drafts can change. Finished versions cannot.** After version 1 of a document is declared final, a correction of its meaning needs a new version. A list of errata can point out mistakes.
- **Old records stay readable.** A new version of a record type never changes how an old one is checked. Retired algorithms stay in the registry with the status `retired`.
- **Add before removing.** A new algorithm or binding is added first and used beside the old one. A relying party decides when it stops accepting the old one.
- **Two implementations.** A document becomes final only when two implementations that share no code agree on every vector and have exchanged records with each other.
- **Extensions need no permission.** A name that is a URI belongs to its author. A short name needs a public proposal with text and vectors.

## How it survives its publisher

The standard has to work when a company, a website or this project no longer exists.

- The documents, registries, schemas and vectors are plain files. Anyone can copy and republish them under [CC BY 4.0](../LICENSE). The [licence table](../README.md#licence) lists what else applies to code examples.
- A copy is identified by its digest, so readers can check it without this website. `SHA256SUMS` in this folder lists every file.
- Nothing in the protocol looks up a schema, registry or document over the network.
- No domain name, account, token, registrar or root key has a special role. An identity is the digest of its own first record.
- If this project stops, others can continue from the last copy under a new publisher. They keep the existing names and add their own as URIs.

## Relation to the master specification

The [proposed v5.6.3 edition](../docs/v5.6.3/) explains the wider architecture, its reasons and its open questions. Where a chapter there and a document here describe the same message, the document here gives the exact form for new records. Records accepted under an earlier profile keep the meaning they had.

The [WWAA SDK](https://github.com/worldwideagent/wwaa) is one implementation. It has its own version numbers, and it has no authority over this text.
