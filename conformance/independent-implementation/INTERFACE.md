# Interface for an implementation in any language

**WWAA-IMPL-EXAM/0.1 · Test interface only. It is not part of the WWAP wire.**

The [runner](runners/run.py) starts your program and talks to it over standard input and standard output. One JSON object per line in each direction, UTF-8, no network. Your program needs no SDK and no source release. A small adapter around an existing product is enough.

The runner sends only requests that can be read under the rules of the profile. Where a case needs other text, the text stands as a JSON string in `raw` or `record`. A line can be 4 MiB long. The `id` is a name without meaning. A program returns it and concludes nothing from it.

Request: `{"id": "case-1", "op": "offer.check", "input": {...}}`

Answer: `{"id": "case-1", "status": "ok", "value": {...}}`

| Status | Meaning | Extra member |
| --- | --- | --- |
| `ok` | The operation was carried out | `value` |
| `refused` | The input is not usable under the profile | `class`, and `reason` in your own words |
| `unresolved` | The facts do not allow a decision | `class`, and `reason` in your own words |
| `unsupported` | This program does not offer the operation or option | `reason` |

`class` is one of `MALFORMED` (shape, type, limit, encoding), `UNSUPPORTED` (unknown profile, field or value that has to be understood), `UNAUTHENTIC`, `STALE` (older than what is held), `WITHDRAWN`, `EXPIRED`, `CONFLICT` (contradicting statements of one authority), `INCOMPATIBLE` (no match for a hard requirement), `INCOMPLETE` (a needed fact is missing). The program ends when its standard input closes. An unknown operation gets `unsupported`. Nothing may be written to standard output except answers. A program checks the name of the operation, and for `case.evaluate` the name of the case, before anything else in the request. After that, everything has exactly the form that this page gives, or it is `MALFORMED`: a request has the members `id`, `op` and `input`, an input, a step and an entry have the members named below with their types, and a name in them, such as `source` or the `issuer` of an entry of `trust`, is an identifier of the profile. `capabilities` needs no input and does not look at it. When the `id` is missing or is not text, the answer carries an empty one.

## The authentication profile of the suite

CORE-104 leaves the algorithm and the trust in keys to an agreed profile outside the record. For the suite this is `EXAM-ED25519/0.1`: Ed25519 over the signing input of the profile, the signature in lowercase hexadecimal (128 characters). Any other nonempty text is a signature that nobody accepts, so its record is `UNAUTHENTIC`. `trust` lists who may sign for whom:

`[{"issuer": "demo:a", "public_key": "<64 hex>", "roles": ["service"], "audiences": ["demo"]}]`

A public key has 64 lowercase hexadecimal digits. Anything else is `MALFORMED`. An entry can have a further member `capabilities`, a list of the capabilities that the key may sign for. Without it the key may sign for all. An issuer without an entry, another role, another audience, another capability or another key is `UNAUTHENTIC`. All keys in the suite are public test values. Never use them elsewhere.

## Operations

| Operation | Input | `value` |
| --- | --- | --- |
| `capabilities` | none | your [capability declaration](implementation-capabilities.schema.json) |
| `canonical` | `raw`: JSON text whose numbers follow the number rule of the profile | `bytes`: canonical bytes as lowercase hex |
| `offer.check` | `raw`: JSON text of an unsigned offer or withdrawal | `kind` (`offer` or `withdrawal`), `body` as parsed |
| `offer.signing_input` | `raw`: unsigned body | `bytes`: exact signing input as hex |
| `offer.sign` | `raw`: unsigned body, `secret_key`: 32-byte seed as hex | `record`: JSON text of the signed record |
| `offer.verify` | `record`: JSON text, `trust` | `kind`, `body` |
| `directory.run` | `now`, `trust`, `steps`, `query` | `candidates`, `complete` |
| `directory.export` | `now`, `trust`, `steps` | the state for a successor, see [below](#the-state-for-a-successor) |
| `evidence.assess` | `observer`, `scope`, `now`, and `rows` or `raw`: JSON text of the rows | one entry for each subject |
| `case.evaluate` | `slug` of one of the nine published cases, and `facts` or `raw`: JSON text of the facts | `result`: `MATCH`, `CONTRADICTION` or `INCONCLUSIVE` |

### `directory.run`

`steps` run in order: `{"ingest": "<record text>", "source": "mirror-a"}` gives one signed record from a source, `{"restart": true}` ends the process state and continues from what was saved, `{"now": 1900000100}` sets the clock, `{"trust": [...]}` replaces the list of `trust` from this step on, for example since a key was retired. When the new list accepts a key for an issuer, a role, an audience or a capability for which the old list did not accept it, a signing key was accepted later in the words of the profile. The order of the list, a repeated entry and an entry that is split in two change nothing. `{"handover": {...}}` makes the reader the successor of this state. It can only be the first step. `{"all_sources": ["<record text>", ...]}` says that every source was read again completely and that these records are all that they gave. The suite puts only text there that can be read. `now` is the time that the reader uses, after it has applied the rule for an uncertain clock. A refused record does not end the run.

`query` holds hard requirements: `role`, `capability`, `audience`, and optionally `effect`, `terms`, `proof`, `release`, `asset_id`, `rail_id`, `exponent`, `proof_policy`, `finality`, `operations`, `issuers`, `settlers`, `include_sponsored` (default false), `paid` (`free`, `paid` or absent for both). `issuers` and `settlers` list the only acceptable ones. An empty list of these accepts nobody. An empty list of `operations` asks for nothing. A query that breaks a rule of the profile for a need is `refused` with `MALFORMED`, also when it holds a requirement that your program cannot check. With the role `settlement`, `settlers` applies to the issuer of the offer itself. A requirement your program cannot check makes the answer `unsupported`. In the words of the profile the result is then unresolved, with the class `UNSUPPORTED`. Never ignore it.

`candidates` is a list without order: `{"issuer", "sequence", "release", "settler", "settler_sequence", "rail", "sponsored"}`. The list is never cut. A program that cannot return every candidate answers `unsupported`. `rail` is `null` for a free offer, otherwise an object with `rail_id`, `asset_id`, `exponent`, `proof_policy`, `finality`. `complete` is false when a known conflict, an authentic newer record that the program cannot use, or a gap of section 2 of the profile could hide a candidate for this query. An expired or withdrawn record does not make it false. A candidate is one offer with one of its rails, for a paid service or adapter joined with one settlement offer. With `role` `settlement` the entry stands for the offer and one of its rails, and `settler` and `settler_sequence` are `null`. `sponsored` is true when one of the joined offers is sponsored. Two settlement offers of one settler can give two entries that look the same here. Both are listed. Inside, a program keeps the exact records apart, since section 3 of the profile demands them before a commitment. The operation returns compatible candidates. It ranks nothing, contacts nobody and grants nothing. It does not examine what the profile asks of a whole search: names and states of sources, age, truncation, reasons and references to policies. 

### The state for a successor

`directory.export` returns it, and the step `handover` takes it. It has exactly these members:

| Member | Meaning |
| --- | --- |
| `records` | The held signed records as JSON text, one entry for each kept signature |
| `refused` | `true` when a key had to be refused, or a signing key was accepted later, and the sources were not read again since |
| `dropped` | A list of `{"issuer", "role", "capability", "audience", "sequence"}`, one entry for each key of which a signature was dropped |
| `floors` | A list of the same form, one entry for each key of which a sequence is known without its record |
| `unreadable` | `true` when a record of an earlier handover could not be read |

This form belongs to the examination. The profile says what a successor has to learn and defines no format for it. An entry below the sequence of the held record of its key says nothing, and an entry of `floors` with the same sequence neither. An entry of `dropped` above that sequence, or for a key without a held record, is a floor. A text in `records` that cannot be read does not refuse the step.

### `evidence.assess`

Each row is one observation that the observer already authenticated. It has exactly the members of this table. Every text in it, except `net`, is an identifier under the rule of the profile, and every number follows the number rule. `role`, `outcome` and `funding` have no other values than those named. Everything else is `MALFORMED`:

| Member | Meaning |
| --- | --- |
| `subject` | `issuer`, `role`, `capability`, `release`, `basis` (reference of the evidentiary basis) |
| `observer`, `scope` | for whom the row counts |
| `authority`, `operation`, `unit`, `series` | the economic unit, four identifiers. An observer that misses one of them holds the amount and passes no row. An empty one is `MALFORMED`. One unit counts once. `series` is the asset or funding series. For KNC it is `KNC-GENESIS`. |
| `revision`, `corrects` | identifiers as text. `corrects` names the revision of the same unit and subject that this row replaces, or `null`. An exact copy of a row is the same row. A name of the form `sha256:` with 64 lowercase hexadecimal digits identifies one row anywhere: a correction of it can lead to a row of another unit or role. When two different rows carry it, a correction of it leads nowhere. Every other name belongs to its unit and role |
| `observed`, `mature`, `expires` | integer seconds. The payment is mature from the second `mature` on. Expiry is exclusive. A row observed after `now` is not used. |
| `outcome` | `useful`, `adverse`, `unknown` or `censored`. A censored outcome counts as unknown |
| `independent` | the outcome was checked independently |
| `disputed`, `payment_disputed` | booleans |
| `funding` | `independent_knc`, `sponsored`, `related`, `free` or `other` |
| `funder` | effective funder or `null` |
| `net` | retained eligible fee in the smallest unit as decimal text, 0 to 9007199254740991, without sign, space or leading zero. Another JSON type is malformed |
| `final` | the payment is final |

The value is a list, one entry for each subject: `{"subject": {...}, "useful": 1, "adverse": 0, "unknown": 0, "expired": 0, "funders": 1, "net": "30"}`. `funders` and `net` count only qualified, independent, final and mature KNC support. The sum `net` can exceed the range of one row and stays exact. A row that is disputed or not independent counts as `unknown`, also when it says `adverse`. A unit whose history does not form one chain counts as `unknown` once and does not end the operation. The part “Counting” in section 4 of the profile gives the exact rules for corrections, circles, expired histories and several subjects. Two fees on one unit give no paid support, since the rows cannot express a partition.

### `case.evaluate`

The comparison rule in [CONFORMANCE.md](../../docs/proposals/service-discovery/CONFORMANCE.md) applies. The answer has no member for the missing fields that the rule asks to report, so the suite does not examine that report.

## Taking part with a new language

1. Read the profile and write your program from it. Record what you had to guess.
2. Keep that first version and its results.
3. Write the adapter, fill in the [independence declaration](independence-declaration.schema.json) and run `python3 runners/run.py --impl NAME=COMMAND`.
4. Add your program beside the others: `--impl py=... --impl go=... --impl rust=./target/release/wwap-exam`. The runner exchanges records in every direction.
5. Publish the result file. Nobody has to approve it.

A Rust, TypeScript, Java, C++ or closed program uses the same steps. For a closed program the declaration names the vendor and the version and leaves the source empty.
