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

**Unfinished draft of 24 December 2026, on a branch of its own.** It is public so that others can read it, criticize it and check programs against it. Bytes and rules will still change, so nobody should store records of value in these formats.

- The corrections that were collected until 24 December 2026 are in here. More are known: Core does not have the way to pay with a ledger yet that LDG-063 and LDG-064 use, and the numbers for new searches in Mesh are still being measured.
- A seventh document, WWAP Seal, for private content, is not ready. Links to `seal.md` lead nowhere until then.
- Ledger now has a rule for a ledger that lost too many members at once (LDG-059 to LDG-061). Its numbers come from simulations, not from operation. A second simulation found that the rule for replacing silent members needs one more limit against dishonest members, which is not in here yet.
- All test cases agree with the readable reference in `tools/`. The same project made both, so this is no independent proof. For Core and Trade the project also wrote programs from the text alone. An earlier state was compared with them, and most differences led to corrections in here. Mesh, Ledger, Market and Liquidity had no such check.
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

Run every vector with `python3 standard/check.py`. It needs Python 3.9 or later and nothing else.

To test another implementation, read the JSON files directly. Each file has `about`, optional `records` that the cases name, and `cases` with an `expect` member. A case that expects `{"error": "..."}` must be refused.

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
