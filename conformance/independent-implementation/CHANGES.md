# Changes to the Examination Suite

This file lists every case whose input, expected value, refusal class or status changed when bringing the suite to the corrected specification (`../../docs/proposals/service-discovery/PROFILE.md`, `README.md`, `CONFORMANCE.md` and `INTERFACE.md`). It also lists the new cases, the regression tags and the published basis vectors.

## 1. Changed existing cases

| Case(s) | Previous | New | Deciding sentence |
| --- | --- | --- | --- |
| `CAN-008` | Input included `"min":-9007199254740991` | Input is `{"max":9007199254740991,"zero":0}` (no negative number) | `PROFILE.md` section 2, Fields (Every number): "An integer written with digits only, without sign, fraction, exponent or leading zero, from 0 to 9007199254740991." `INTERFACE.md`, Operations: "`raw`: JSON text whose numbers follow the number rule of the profile" |
| `CAN-009` | Open (`ok` or `refused` `MALFORMED`) | `refused`, `MALFORMED` (OP-01) | `PROFILE.md` section 2, Fields (Every number): "An integer written with digits only, without sign, fraction, exponent or leading zero, from 0 to 9007199254740991. Any other number, a number in quotes, and a Boolean in place of a number MUST be refused." |
| `CAN-010`, `CAN-011`, `CAN-012`, `CAN-013` | Open (`ok` or `refused` `MALFORMED`) | `refused`, `MALFORMED` (OP-02) | `PROFILE.md` section 2, Fields (Every number): "An integer written with digits only, without sign, fraction, exponent or leading zero, from 0 to 9007199254740991. Any other number, a number in quotes, and a Boolean in place of a number MUST be refused." |
| `OFF-020` to `OFF-042`, `OFF-051`, `OFF-154` to `OFF-159` | `refused`, `MALFORMED` or `INCOMPLETE` | `refused`, `MALFORMED` | `PROFILE.md` section 3, Classes of refusal: "`MALFORMED`: Not JSON under the rules above, or a member is missing, extra, of the wrong type or outside its limits" |
| `OFF-056` | Open (`ok` or `refused` `MALFORMED`) | `ok`, free adapter (`role: "adapter"`, `rails: []`) (OP-03) | `PROFILE.md` section 2, Fields (Rails): "An empty list on a service or adapter means no fee for this offering. It cannot authorize a later charge." |
| `OFF-057` | Open (`refused` `MALFORMED` or `ok`) | `refused`, `MALFORMED` (OP-03) | `PROFILE.md` section 2, Fields (Rails): "A settlement offer has at least one rail." |
| `OFF-058` | Open (`refused` `MALFORMED` or `ok`) | `refused`, `MALFORMED` (OP-04) | `PROFILE.md` section 2, Fields (Operations and allowed issuers): "`operations` MUST contain `status` and `reconcile`." |
| `OFF-098` | Open (`ok` or `refused` `MALFORMED`) | `ok`, `expires: 0` (OP-05) | `PROFILE.md` section 2, Fields (Every number): "An integer written with digits only, without sign, fraction, exponent or leading zero, from 0 to 9007199254740991." |
| `OFF-100`, `OFF-101`, `OFF-102` | Open (`refused` `MALFORMED` or `ok`) | `refused`, `MALFORMED` (OP-06) | `PROFILE.md` section 2, Fields (Every number): "An integer written with digits only, without sign, fraction, exponent or leading zero, from 0 to 9007199254740991. Any other number, a number in quotes, and a Boolean in place of a number MUST be refused." |
| `OFF-124`, `OFF-125` | Open (`refused` `MALFORMED` or `ok`) | `refused`, `MALFORMED` (OP-07) | `PROFILE.md` section 2, Fields (Rails): "The five members `rail_id`, `asset_id`, `exponent`, `proof_policy` and `finality` identify a rail, and no two rails of one offer agree in all five." |
| `OFF-126`, `OFF-127` | Open (`refused` `MALFORMED` or `ok`) | `refused`, `MALFORMED` (OP-07) | `PROFILE.md` section 2, Fields (Operations and allowed issuers): "Lists of distinct identifiers, at most 32 each." |
| `OFF-130`, `OFF-131`, `OFF-132` | Open (`ok` or `refused` `MALFORMED`) | `refused`, `MALFORMED` (OP-08) | `PROFILE.md` section 2, Fields (Endpoint): "Begins with the lowercase text `https://`, followed by a host, optionally a colon and a port from 1 to 65535, and optionally a path that begins with `/`. It contains none of the characters `@`, `?`, `#` and `\`, and no `%` before the path." |
| `OFF-133` | Open (`refused` `MALFORMED` or `ok`) | `refused`, `MALFORMED` (OP-08) | `PROFILE.md` section 2, Fields (Every text value): "An identifier: 1 to 256 characters, each from U+0021 to U+007E." |
| `OFF-147` | Open (`ok` or `refused` `MALFORMED`) | `ok`, withdrawal with `sequence: 1` (OP-09) | `PROFILE.md` section 2, Updates and withdrawal: "It is valid state even when the consumer never saw an earlier offer." Section 2, Fields (Sequence): "At least 1." |
| `SIG-040` | `refused`, `MALFORMED`, `UNAUTHENTIC` or `INCOMPLETE` | `refused`, `MALFORMED` or `UNAUTHENTIC` | `PROFILE.md` section 2: "A record is one JSON object: the body below and exactly one more member, `signature`, a nonempty string." |
| `SIG-042` | Open (`refused` `MALFORMED`/`UNAUTHENTIC` or `ok`) | `refused`, `UNAUTHENTIC` (OP-10) | `INTERFACE.md`, The authentication profile of the suite: "the signature in lowercase hexadecimal (128 characters)." `PROFILE.md` section 2: "The agreed authentication profile lies outside the record and is chosen before the record is read. It binds the algorithm, the text encoding of `signature`..." |
| `DIR-012` | Open (seq 2 `complete: true`, seq 2 `complete: false`, or empty `complete: false`) | `ok`, candidate with `sequence: 2`, `complete: true` (OP-11) | `PROFILE.md` section 2, Updates and withdrawal: "The same sequence and another body is a conflict. None of these bodies is usable until an authentic higher sequence arrives." |
| `DIR-017` | Open (candidate with `sequence: 3` or empty) | `ok`, candidate with `sequence: 3`, `complete: true` (OP-12) | `PROFILE.md` section 2, Updates and withdrawal: "A higher sequence replaces what is held, also when the new record is a withdrawal..." |
| `DIR-019` | Open (empty with `complete: false` or `complete: true`); seq 2 used `$sign` | `ok`, `candidates: []`, `complete: false` (OP-13); seq 2 pre-signed with RFC 8032 so strict 0.1 signers do not skip it | `PROFILE.md` section 2, Updates and withdrawal: "A record that this profile cannot use offers nothing and still suppresses its predecessor." `INTERFACE.md`: "`complete` is false when a known conflict, or an authentic newer record that the program cannot use, could hide a candidate for this query." |
| `DIR-050` | Open (empty or candidate with `sponsored: false`) | `ok`, `candidates: []`, `complete: true` (OP-14) | `PROFILE.md` section 3, step 6: "A candidate that joins two offers is sponsored when one of them is." `INTERFACE.md`: "`include_sponsored` (default false)" |
| `DIR-064` | Open (`settler: null`, `settler: "demo:settlement"`, or `rail: null`) | `ok`, one entry per rail with `settler: null`, `settler_sequence: null` (OP-15) | `INTERFACE.md`, `directory.run`: "With `role` `settlement` the entry stands for the offer and one of its rails, and `settler` and `settler_sequence` are `null`." |
| `EVD-006`, `EVD-007` | Open (split credit, withheld, or `CONFLICT`) | `ok`, both rows `useful: 1`, `funders: 0`, `net: "0"` (OP-16) | `PROFILE.md` section 4: "If a unit has more than one fee and no explicit partition that sums to the total, a reader MUST withhold independent paid support for it and MUST NOT invent a split." `INTERFACE.md`: "Two fees on one unit give no paid support, since the rows cannot express a partition." |
| `EVD-012`, `EVD-013`, `EVD-014`, `EVD-040`, `EVD-041`, `EVD-042` | Open (refusal, unresolved, `unknown: 1`, zero entry, or omitted) | `ok`, single unit counts once as `unknown: 1` (OP-17) | `PROFILE.md` section 4: "A correction of an unknown revision, a loop, two corrections of one revision and two different rows with one revision hold that unit. It is unresolved, and other units are not affected." `INTERFACE.md`: "A unit whose history does not form one chain counts as `unknown` once and does not end the operation." |
| `EVD-017`, `EVD-018` | Open (`unknown: 1`, `adverse: 1`, zero, or omitted) | `ok`, `unknown: 1` for both `useful` and `adverse` (OP-18) | `INTERFACE.md`, `evidence.assess`: "A row that is disputed or not independent counts as `unknown`, also when it says `adverse`." |
| `EVD-021` | Open (mature or not yet mature at `mature == now`) | `ok`, `useful: 1`, `funders: 1`, `net: "30"` (OP-19) | `PROFILE.md` section 4: "Paid support also needs the time of finality and the time of maturity, and counts from that second on." `INTERFACE.md`: "The payment is mature from the second `mature` on." |
| `EVD-030` | Open (`useful: 1`, `funders: 0`, `net: "0"` or refused) | `ok`, `useful: 1`, `funders: 0`, `net: "0"` (OP-20) | `README.md` SD-07: "Measure distinct effective funders and recurrence under a declared policy." `INTERFACE.md`: "`funders` and `net` count only qualified, independent, final and mature KNC support." |
| `EVD-033`, `EVD-034` | Open (`unknown: 1`, `adverse: 1`, zero, or omitted) | `ok`, `unknown: 1` for both `useful` and `adverse` (OP-21) | `INTERFACE.md`, `evidence.assess`: "A row that is disputed or not independent counts as `unknown`, also when it says `adverse`." |
| `EVD-043` | Rows had `4611686018427387903` and `4611686018427387904` (above row limit) | Rows changed to `4503599627370495` and `4503599627370496`, exact sum `"9007199254740991"` | `INTERFACE.md`, `evidence.assess`: "retained eligible fee in the smallest unit as decimal text, 0 to 9007199254740991" |
| `EVD-044` | Open (`9223372036854775807 + 1`, bigint or overflow refusal) | Two rows with `9007199254740991`, `ok`, exact sum `"18014398509481982"` (OP-22) | `INTERFACE.md`, `evidence.assess`: "The sum `net` can exceed the range of one row and stays exact." |
| `CAS-028`, `CAS-029`, `CAS-030`, `CAS-031` | Open (`CONTRADICTION` or `refused` `MALFORMED`) | `refused`, `MALFORMED` (OP-23) | `CONFORMANCE.md`, Comparison rule: "Any other field, or a value of another JSON type than the expected one, MUST be refused as malformed. Numbers are integers from 0 to 9007199254740991. `true` is not 1, and `"800"` is not 800." |
| `CAS-032` | Open (`INCONCLUSIVE` or refused/unresolved) | `ok`, `INCONCLUSIVE` (OP-24) | `CONFORMANCE.md`, Comparison rule: "A field that is absent or `null` is missing. It is never zero, false or empty." |
| `CAS-033` | Open (`MATCH` or refused) | `refused`, `MALFORMED` (OP-24) | `CONFORMANCE.md`, Comparison rule: "Only the fields listed under `required` are observations. Any other field, or a value of another JSON type than the expected one, MUST be refused as malformed." |
| `CAS-034` | Open (`CONTRADICTION` or `INCONCLUSIVE`) | `ok`, `CONTRADICTION` (OP-25) | `CONFORMANCE.md`, Comparison rule: "One established field that differs from the expected value gives `CONTRADICTION`, also when others are missing. No later fact can repair it." |
| `CAS-035` | Open (`refused` `UNSUPPORTED`/`MALFORMED` or `unsupported`) | `refused`, `UNSUPPORTED` (OP-26) | `INTERFACE.md`, `case.evaluate`: "`slug`, `facts` for one of the nine published cases"; `PROFILE.md` section 3: `UNSUPPORTED`. |

All case quotes in `fixtures/*.json` were updated to verbatim words from the corrected files and are verified by `fixtures/make.py`.

## 2. New cases and vectors

- `canonical.json` (`CAN-021` to `CAN-024`): negative integer (`-1`), nested duplicate member name, leading zero (`01`), explicit plus sign (`+1`).
- `offer.json` (`OFF-161` to `OFF-183`): reordered/pretty-printed offer and withdrawal, `sponsored: true`, missing `status` only, missing `reconcile` only, adapter with paid rail and empty `allowed_issuers`, two rails differing only in `finality`, identifier ASCII boundary characters (`!` and `~`), `sha256:` digest labels for `release`/`terms`/`proof`, endpoint port boundaries (`1`, `65535`, `0`, `65536`), `%` in path vs before path, `\` in endpoint, endpoint length `256` vs `257`, `-0`, `01`, trailing data, canonical size `131072` bytes vs `131073` bytes.
- `signature.json` (`SIG-049` to `SIG-054`): empty signature, non-string signature, trailing data after signed record, canonical signed record `131072` bytes vs `131073` bytes, malformed body in `offer.signing_input`.
- `directory.json` (`DIR-067` to `DIR-088`): OP-14 `include_sponsored: true` with sponsored settler, symmetric sponsored service + unsponsored settler, `WWAP-SERVICE/0.2` suppressing sequence 1 in both arrival orders and across restart, unauthentic/malformed `WWAP-SERVICE/0.2` suppressing nothing, unauthentic withdrawal suppressing nothing, reformatted signed record and compact+reformatted deduplication, conflicts in another audience and another role leaving `complete: true`, free offer rejected for `operations` and `settlers`, free adapter positive/negative, `terms` and `proof` digest labels as hard requirements, conflict resolution arrival order invariance, key rotation preserving monotone sequence, standalone withdrawal at sequence 1, multi-rail direct `role: "settlement"` query, uncheckable `scope` requirement, `directory.export` with conflict.
- `evidence.json` (`EVD-045` to `EVD-049`): broken unit leaving a healthy unit intact in the same call (OP-17), row `net` above `9007199254740991` refused as `MALFORMED` (OP-22), another asset `series` counting work with zero KNC support, negative `net` refused as `MALFORMED`, distinct `series` on same `(authority, operation, unit)` counted as separate economic units.
- `cases.json` (`CAS-036` to `CAS-039`): contradiction plus omitted key (`CONTRADICTION`), empty string refused as `MALFORMED`, negative integer refused as `MALFORMED`, integer above `9007199254740991` refused as `MALFORMED`.
- `fixtures/basis.json` (`BAS-001`, `BAS-002`): published portable evidentiary basis vectors (`WWAP-SERVICE/0.1/basis` + `0x00` + JCS `[offer without sequence and expires, rail]`) for a paid offer and a free offer.

## 3. Regression tags

| Tag | Confirmed difference | Cases |
| --- | --- | --- |
| `XD-001` | An answer without `complete` | `DIR-001`, `DIR-010` |
| `XD-002` | A record with other white space or member order refused | `OFF-161`, `SIG-010`, `DIR-074` |
| `XD-003` | A payment that is not yet mature hides the useful result of the work | `EVD-019` |
| `XD-004` | A signed record of a later profile version does not suppress the older offer | `DIR-070`, `DIR-071`, `DIR-088` |
| `XD-005` | A contradiction hidden behind a missing fact | `CAS-034`, `CAS-036` |

## Cases from generated inputs

Both programs passed the 437 cases above and then got inputs that no author had seen. Each cause of a difference is settled in the text and has cases since. No earlier case changed. Two quoted sentences grew longer (`UNSUPPORTED`, `OFF-017` to `OFF-019`).

| Difference | Cases | Subject |
| --- | --- | --- |
| XD-015 | `DIR-089` to `DIR-097` (9) | Which settlement record can hide a candidate |
| XD-016 | `EVD-050` to `EVD-062` (13) | Parties of a sale and circles of payments |
| XD-017 | `EVD-063` to `EVD-070` (8) | What a correction may change |
| XD-018 | `EVD-071` to `EVD-074` (4) | One subject for each role, names of revisions, money of a unit with a broken history |
| XD-019 | `EVD-075` to `EVD-077` (3) | Broken and expired |
| XD-020 | `EVD-078` to `EVD-080` (3) | Which fees of a unit count |
| XD-021 | `OFF-184` to `OFF-188` (5) | Class of a foreign or malformed `profile` value |
| XD-022 | `EVD-081` to `EVD-083` (3) | Rows from after the time of the assessment |
| XD-023 | `EVD-084` to `EVD-087` (4) | A revision without a name |
| XD-024 | `DIR-098` | The time that the reader uses |

## Cases from the next inputs and from the final review

No earlier case changed.

| Difference | Cases | Subject |
| --- | --- | --- |
| XD-025 | `EVD-088` to `EVD-091` (4) | Names of revisions from another unit or role, expired parties, broken history with one expired row |
| XD-026 | `DIR-099` to `DIR-103`, `DIR-107` to `DIR-109` (8) | Empty lists of acceptable parties, settlement operators in a search for settlement offers |
| XD-027 | `EVD-092` to `EVD-099` (8) | The form of an amount |
| XD-028 | `DIR-104`, `DIR-105` | An authentic record above the size limit |
| XD-029 | `CAS-040` | Text with only a space |
| XD-030 | `EVD-100`, `EVD-101` (2) | A row from a later time with the name of a current row |
| XD-031 | `EVD-104` to `EVD-106` (3) | Two different rows of a history with one name |
| none | `EVD-102`, `EVD-103` (2) | Two first rows with one name, and a correction |
| none | `DIR-106` | Two settlement offers of one settler |

## Cases from the second reader of the final review

No earlier case changed its answer. One quoted sentence grew longer (`EVD-050` and the cases after it that quote rule 6).

| Difference | Cases | Subject |
| --- | --- | --- |
| XD-032 | `DIR-110` to `DIR-112` (3) | An operation that only the settlement offer has to support |
| XD-033 | `DIR-113` to `DIR-122` (10) | A need that no offer can meet |
| XD-034 | `DIR-123` to `DIR-127` (5) | A dropped signature, a restart and a newer record |
| XD-035 | `SIG-055` to `SIG-060` (6) | The first class of refusal that fits |
| XD-036 | `EVD-107` to `EVD-117` (11) | A digest as the name of a row |
| XD-037 | `EVD-118` to `EVD-134` (17) | The accounts of the start allocation |
| XD-038 | `EVD-135` to `EVD-138` (4) | An empty member of the economic unit |
| XD-039 | `DIR-128` to `DIR-131` (4) | What a contested record itself says. From generated inputs after these corrections |
| XD-040 | `SIG-061` to `SIG-063` (3) | A signature that is no signature. From the third reader |

With the fixed order of the classes, 17 older cases that accepted several classes accept one now: `SIG-004`, `SIG-013`, `SIG-039`, `SIG-040`, `SIG-048`, `SIG-049`, `OFF-014` to `OFF-016`, `OFF-059` to `OFF-061`, `OFF-150` to `OFF-153` and `OFF-160`. Both programs had given exactly this class before.

## Cases and runner changes after the next review

No existing case ID changed. Four existing cases had empty object expectations replaced by interface checks, and 54 existing cases had their quoted sentences updated to match the tightened specification text.

### 1. Changed existing cases

| Case(s) | Change | Reason |
| --- | --- | --- |
| `SIG-005`, `SIG-006` | `expect.value` changed from `{}` to `{"record": {"$type": "nonempty_str"}}` | Require a nonempty string in `record` instead of accepting any object |
| `DIR-066` | `expect.value` changed from `{}` to `{"records": {"$type": "list_of_nonempty_str", "min_items": 1}}` | Require a nonempty list of nonempty strings in `records` |
| `DIR-087` | `expect.value` changed from `{}` to `{"records": {"$type": "list_of_nonempty_str", "min_items": 2}}` | Require at least two nonempty strings for an exported conflict |
| `CAN-014`, `CAN-015`, `CAN-017` to `CAN-020`, `CAN-022`, `OFF-062` to `OFF-065`, `OFF-181`, `SIG-041`, `SIG-051` | Quote updated to the expanded reading-rules sentence in `PROFILE.md` section 2 | Expected outcomes unchanged |
| `OFF-128` to `OFF-132`, `OFF-134` to `OFF-145`, `OFF-170` to `OFF-176` | Quote updated to the exact endpoint rule in `PROFILE.md` section 2 (AMB-049) | Expected outcomes unchanged |
| `SIG-043` to `SIG-046` | Quote updated in `INTERFACE.md` to include `another capability` | Expected outcomes unchanged |
| `SIG-059`, `SIG-060` | Quote updated to the tightened step 1 refusal rule in `PROFILE.md` section 3 | Expected outcomes unchanged |
| `DIR-026`, `DIR-073` | Quote updated in `PROFILE.md` section 2 (`readable and authentic`) | Expected outcomes unchanged |
| `DIR-065` | Quote updated in `INTERFACE.md` (added `UNSUPPORTED` sentence) | Expected outcome unchanged |
| `DIR-099` to `DIR-101` | Quote updated in `INTERFACE.md` (`An empty list of these accepts nobody.`) | Expected outcomes unchanged |
| `DIR-123` to `DIR-125` | Quote updated in `PROFILE.md` section 2 (added held record without accepted signature) | Expected outcomes unchanged |
| `DIR-087` | Quote updated in `PROFILE.md` section 2 (every kept signature is handed over) | Expected outcome unchanged |
| `CAS-035` | Clause and quote updated to `CONFORMANCE.md`, Comparison rule (`A name that is not in the list of cases MUST be refused as unsupported.`) | Expected outcome unchanged |

### 2. New cases

| Tag | Cases | Subject |
| --- | --- | --- |
| `XD-041` | `OFF-189` to `OFF-193`, `SIG-064` to `SIG-068`, `DIR-132` to `DIR-135` | 1048576-byte vs 1048577-byte record text limit (using `$pad` and `pad_bytes`) for offers and withdrawals in `offer.check`, `offer.verify` and `directory.run` |
| `XD-042` | `SIG-069` to `SIG-076`, `DIR-136` to `DIR-141` | Signed higher-sequence records with numbers outside the rule (this version and nested in `WWAP-SERVICE/0.2`) refused as `MALFORMED` and suppressing nothing; `WWAP-SERVICE/0.2` with `null` in an unknown member read and suppressing |
| `XD-043` | `DIR-142` to `DIR-146` | Key retirement on a held withdrawal with and without restart, replayed older offer, re-signing with an accepted key and superseding with a higher sequence |
| `XD-044` | `DIR-147` to `DIR-150` | Held conflict with both keys retired, before and after restart, ended by an authentic higher sequence |
| `XD-045` | `OFF-194` to `OFF-229` | Endpoint rules for host characters, IPv6 brackets and zones, port digits and leading zeros, and path characters and `%` hex pairs |
| `XD-046` | `EVD-139` to `EVD-171` | `censored` outcome counting as `unknown`, and malformed values, missing members and extra members for every row field in `evidence.assess` |
| `XD-047` | `EVD-172` to `EVD-178`, `CAS-041` to `CAS-048` | Rows and facts passed as `raw` with `-0`, fractions, duplicate members, lone surrogate escapes and trailing data, plus unknown case name |
| `XD-048` | `DIR-151` to `DIR-190` | Need validation (32 vs 33 list entries, duplicates, unknown effect/role/paid, bad identifiers, empty `operations`, independent member rules) and the closed list of unmeetable needs beside a conflict |
| `XD-049` | `CAN-025` to `CAN-037`, `OFF-230`, `SIG-077` to `SIG-079`, `DIR-191` to `DIR-193`, `EVD-179`, `CAS-049` | 64 vs 65 levels of array, object and mixed nesting (nonempty and empty innermost), and byte order mark at the start |
| `XD-050` | `DIR-222`, `DIR-223` | Eight signatures over one record, all their keys retired, a restart, then one key accepted again: the offer is found, since every kept signature goes through a restart |
| `XD-051` | `DIR-220`, `DIR-221`, `CAS-050`, `CAS-051` | Which refusal comes first: a malformed value in a need before a requirement that no reader can check, and an unknown case name before an object that is absent or cannot be read |
| none, AMB-051 | `SIG-080` to `SIG-093`, `DIR-194` to `DIR-204` | Versioned `profile` values (`WWAP-SERVICE/2`, `/00.1`, `/0.1.0`) vs non-version values (`/0.2-draft`, `/.1`, `/1.`, `/1..2`, empty, lowercase, foreign profile with and without kept members) |
| none | `SIG-094` to `SIG-099`, `DIR-205` to `DIR-219` | `capabilities` in `trust`; query options `exponent`, `proof_policy` and `finality`; more than eight signatures followed by retiring keys |

### 3. Runner and schema changes

- Request ids are neutral (`r-1`, `r-2`, ...) with no case, program or direction name; results still record `case_id`, `impl` and `signer`.
- Handover runs both the plain export check and replay of original `ingest` steps so a dropped withdrawal or suppressing record is caught.
- A run fails when any program or active direction passes zero cases (`programs_without_pass`, `directions_without_pass`).
- `compare_two_responses` compares refusal classes for `refused` and `unresolved` answers (removed duplicate check in `differential.py`).
- `specification_digest()` covers all six normative files with repository-relative paths, and `runner_digest()` covers `runners/*.py` in `examiner.tool_digest` (enforced by `examination-result.schema.json`, `check_schemas.py` and `matrix.py`).
- Added `$pad` and `pad_bytes` for exact UTF-8 byte padding without storing 1 MiB strings in fixtures, and trimmed long strings out of result reports.
- Extended `differential.py` with the new endpoint, row, raw JSON, need, `trust`-retirement, `capabilities`, `profile`, bad-number, deep-nesting and size-limit forms.


## Complete successor state

No existing case identifier or expected outcome changed. Quotes were corrected in `DIR-123` to `DIR-127`, `DIR-143`, `DIR-144`, `DIR-146`, `DIR-218` and `DIR-219` to match the current handover and dropped-signature sentences.

### New cases

| Tag | Cases | Subject |
| --- | --- | --- |
| `XD-052` | `DIR-224` to `DIR-234` | Nine handed-over signatures with the accepted signature first or last, replacement of a retired signature, retirement and reacceptance, higher sequences and complete source rereads |
| `XD-053` | `DIR-235` to `DIR-246` | A held record without an accepted signature after restart or handover, a new accepted signature, retirement and reacceptance, a restart at which the key is accepted again, later-version records and the ends of the gap |
| `XD-054` | `DIR-247` to `DIR-257` | Floors, stale records, source rereads with and without the floor record, unrelated needs, held-record sequences and settlement operators |
| `XD-055` | `DIR-258` to `DIR-270` | Unreadable handed-over records, export of that state, records that other needs can still use, refused keys, complete source rereads and a refused record in one of them |
| `XD-056` | `DIR-271` to `DIR-285` | Missing request members, handover position, malformed successor states, missing and zero sequences, `restart` that is false, sources and entries of `trust` with a wrong value, and `capabilities` with a non-object input |
| none | `DIR-286` to `DIR-291` | A successor that exports its own handed-over state, entries that become floors, and a handed-over conflict with one accepted record, none and a higher sequence |

### Runner and generated inputs

- Handovers start with the exact five-member export state. The runner validates that state in one place.
- Trust-changing cases are handed over. The predecessor baseline is the original case, a restart and the same record replay.
- The obsolete skipped-handover outcome and its counters were removed from reports, schemas, examples and qualification checks.
- Generated directory inputs include trust changes, restarts, complete source rereads and first-step states. Some inputs are exported and exchanged between programs. A seed fixes the inputs, and generated multi-signature bodies have at most eight signatures.
- The runner reads the answers of a program in blocks. It read them byte by byte before, so an answer of 1 MiB took about two seconds and could pass the time limit on a busy computer. The self-test asks for an answer of 8 MiB.
- After the merge: the self-test waits ten seconds and not three for a program that starts again, since one run failed on a busy computer. The cause of that failure was not proven. No case changed.
- The self-test exports complete state and checks planted faults involving floors, unreadable records, dropped signatures, refused keys and complete source rereads.

## A signing key that is accepted later

The profile has a new rule (AMB-054). A reader refuses what a signing key signs before it is accepted. When the key is accepted later, the reader can have missed a withdrawal, so its answers are incomplete until all sources were read again. The old text said the opposite for a key that is accepted again.

| Case(s) | Previous | New | Reason |
| --- | --- | --- | --- |
| `DIR-222`, `DIR-223`, `DIR-231`, `DIR-238`, `DIR-240`, `DIR-241` | `complete: true` | `complete: false`, same candidates | Each of them accepts a key later and does not read the sources again |
| `DIR-013`, `DIR-014`, `DIR-075`, `DIR-076`, `DIR-239`, `DIR-266`, `DIR-267` | | Quote updated | Expected outcomes unchanged |

| Tag | Cases | Subject |
| --- | --- | --- |
| `XD-057` | `DIR-292` to `DIR-328` | A withdrawal that was refused before its key was accepted, a key accepted again after a pause, a key that takes the place of another, a new issuer, a wider role, audience or capability, the end by reading all sources again, restarts, the state for a successor, and the changes that open no gap: a retired key, another order, a repeated entry and a split entry |

`differential.py` makes such histories too.

The interface fixes the form of a public key as well: 64 lowercase hexadecimal digits. One program took capital digits and the other refused them. `DIR-329` and `DIR-330` (`XD-058`) hold it.
