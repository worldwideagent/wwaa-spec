# Open Points and Interface Limits

This register tracks ambiguities found in the specification text or [INTERFACE.md](INTERFACE.md), how each point was settled in the corrected specification, and the remaining limits of the test interface.

## Open

None. Every point from OP-01 to OP-26 is settled by the corrected specification (`../../docs/proposals/service-discovery/PROFILE.md`, `README.md`, `CONFORMANCE.md` and [INTERFACE.md](INTERFACE.md)). All 584 fixture cases have a single expected outcome.

## Settled

| Point | Cases | Decision | Place in the text |
| --- | --- | --- | --- |
| OP-01 | `CAN-008`, `CAN-009` | Refused, `MALFORMED`. `canonical` takes JSON whose numbers follow the number rule (`0` to `9007199254740991`, no sign). `CAN-008` omits the negative number. | `PROFILE.md` section 2, Fields (Every number, AMB-005); `INTERFACE.md`, Operations (`canonical`) |
| OP-02 | `CAN-010` to `CAN-013` | Refused, `MALFORMED`. Fractions, exponents and signs (including `-0`) are refused. | `PROFILE.md` section 2, Fields (Every number, AMB-005); `INTERFACE.md`, Operations (`canonical`) |
| OP-03 | `OFF-056`, `OFF-057` | An adapter with empty `rails` is a free adapter (`ok`). A settlement offer with empty `rails` is `MALFORMED`. | `PROFILE.md` section 2, Fields (Rails, AMB-006, AMB-007) |
| OP-04 | `OFF-058` | An `operations` list without `status` or `reconcile` is `MALFORMED`. | `PROFILE.md` section 2, Fields (Operations and allowed issuers, AMB-007) |
| OP-05 | `OFF-098` | `expires: 0` is a valid number in stateless `offer.check` (`ok`). | `PROFILE.md` section 2, Fields (Every number, Sequence, Expires, AMB-005, AMB-011) |
| OP-06 | `OFF-100` to `OFF-102` | `1.0`, `1e3` and `6.0` are refused as `MALFORMED`. | `PROFILE.md` section 2, Fields (Every number, AMB-005) |
| OP-07 | `OFF-124` to `OFF-127` | Duplicate rails (agreeing in all five identifying members) and duplicate entries in `operations` or `allowed_issuers` are `MALFORMED`. | `PROFILE.md` section 2, Fields (Rails, Operations and allowed issuers, AMB-006, AMB-007) |
| OP-08 | `OFF-130` to `OFF-133` | Query (`?`), fragment (`#`), uppercase scheme (`HTTPS://`) and non-ASCII path are `MALFORMED`. | `PROFILE.md` section 2, Fields (Every text value, Endpoint, AMB-004, AMB-005) |
| OP-09 | `OFF-147` | A withdrawal with `sequence: 1` is `ok`. | `PROFILE.md` section 2, Fields (Sequence, AMB-011) and Updates and withdrawal (AMB-012) |
| OP-10 | `SIG-042` | An uppercase hexadecimal signature is refused as `UNAUTHENTIC`. | `PROFILE.md` section 2, Canonical form and signature (AMB-003); `INTERFACE.md`, The authentication profile of the suite |
| OP-11 | `DIR-012` | A higher authentic sequence ends the conflict: candidate with sequence 2, `complete: true`. | `PROFILE.md` section 2, Updates and withdrawal, steps 4 and 5 (AMB-013) |
| OP-12 | `DIR-017` | A higher sequence after a withdrawal offers the service again, `complete: true`. | `PROFILE.md` section 2, Updates and withdrawal, step 5 (AMB-013) |
| OP-13 | `DIR-019` | An unsupported signed successor suppresses the older offer: `candidates: []`, `complete: false`. | `PROFILE.md` section 2, Updates and withdrawal, step 5 (AMB-013); section 3, step 6 (AMB-022); `INTERFACE.md`, `directory.run` |
| OP-14 | `DIR-050`, `DIR-067` | A pair is sponsored when either offer is sponsored. Omitted by default (`complete: true`); returned with `sponsored: true` when `include_sponsored: true`. | `PROFILE.md` section 3, step 6 (AMB-022); `INTERFACE.md`, `directory.run` |
| OP-15 | `DIR-064`, `DIR-085` | Direct `role: "settlement"` query returns one entry per matching rail with `settler: null` and `settler_sequence: null`. | `INTERFACE.md`, `directory.run` |
| OP-16 | `EVD-006`, `EVD-007` | Two fees on one unit give both rows `useful: 1`, `funders: 0`, `net: "0"`. | `PROFILE.md` section 4, Allocation example (AMB-028); `INTERFACE.md`, `evidence.assess` |
| OP-17 | `EVD-012` to `EVD-014`, `EVD-040` to `EVD-042`, `EVD-045` | `ok`. The broken unit counts once as `unknown` for its subject and nothing else. Other units in the same call are unaffected. | `PROFILE.md` section 4, Private accounting; `INTERFACE.md`, `evidence.assess` |
| OP-18 | `EVD-017`, `EVD-018` | A disputed row counts as `unknown: 1`, both for `useful` and for `adverse`. | `INTERFACE.md`, `evidence.assess` |
| OP-19 | `EVD-021` | Paid support is mature from the second `mature` on (`mature <= now`). | `PROFILE.md` section 4, A finding for later use (AMB-032); `INTERFACE.md`, `evidence.assess` |
| OP-20 | `EVD-030` | `funding: "independent_knc"` with `funder: null` gives `useful: 1`, `funders: 0`, `net: "0"`. | `PROFILE.md` section 4, Private accounting; `README.md` SD-07; `INTERFACE.md`, `evidence.assess` |
| OP-21 | `EVD-033`, `EVD-034` | A non-independent row counts as `unknown: 1`, both for `useful` and for `adverse`. | `INTERFACE.md`, `evidence.assess` |
| OP-22 | `EVD-044`, `EVD-046` | One row holds at most `9007199254740991`. Two rows with that value sum to `"18014398509481982"`. A row above `9007199254740991` is `MALFORMED`. | `PROFILE.md` section 4, A finding for later use; `INTERFACE.md`, `evidence.assess` |
| OP-23 | `CAS-028` to `CAS-031` | Wrong JSON type in `facts` is refused as `MALFORMED`. | `CONFORMANCE.md`, Comparison rule (AMB-029) |
| OP-24 | `CAS-032`, `CAS-033` | A missing key is a missing fact (`INCONCLUSIVE`). An extra key is refused as `MALFORMED`. | `CONFORMANCE.md`, Comparison rule (AMB-029) |
| OP-25 | `CAS-034`, `CAS-036` | `CONTRADICTION` has priority over missing facts. | `CONFORMANCE.md`, Comparison rule (AMB-029) |
| OP-26 | `CAS-035` | An unknown slug is refused as `UNSUPPORTED`. | `INTERFACE.md`, `case.evaluate`; `PROFILE.md` section 3, Classes of refusal |

## Limits of `INTERFACE.md`

These items cannot be dispatched directly through [INTERFACE.md](INTERFACE.md) without changing the interface:

1. **No raw Ed25519 sign or verify operation**: `INTERFACE.md` exposes only `offer.sign` and `offer.verify` over `profile || 0x00 || JCS(body)`.
   - The four RFC 8032 section 7.1 known answers are stored in [fixtures/KEYS.json](fixtures/KEYS.json) and [fixtures/signature.json](fixtures/signature.json) (`rfc8032_known_answers`) for key checks and manual verification.
   - Domain separation is checked through exact expected bytes in `offer.signing_input` (`SIG-001` to `SIG-003`), patching `profile` after signing (`SIG-013`, `SIG-048`), and substituting the RFC 8032 TEST 1 empty-message signature (`SIG-047`).
   - Because a strict `WWAP-SERVICE/0.1` `offer.sign` may refuse to sign an unsupported transport (`DIR-019`), a `WWAP-SERVICE/0.2` record (`DIR-070`, `DIR-071`, `DIR-088`), or an oversized record (`SIG-053`), those few records are pre-signed with RFC 8032 Ed25519 in [fixtures/make.py](fixtures/make.py) (self-checked against `KEYS.json`) so every consumer runs them.
2. **No operation for the portable evidentiary basis**: `INTERFACE.md` has no operation for computing the `sha256:` reference of `PROFILE.md` section 4 (`Evidence scope`). Published test vectors with the exact input, canonical bytes and expected `sha256:` value are provided in [fixtures/basis.json](fixtures/basis.json).

## Limits of the check of the matrix

[matrix.py](runners/matrix.py) compares files. It cannot do more than that:

1. **No format for L4 and L5 yet.** The check refuses both levels. The first examination with separate operators, or the first report about operation, brings the format for its evidence, together with false examples that the check refuses. What the levels ask for is in [CORE-105](../../docs/proposals/independent-implementation/README.md#qualification-levels).
2. **A test file is only a name.** For L2 a recorded run has to cover the file, at the named commit and for the named program, and the file must not be among the failures of the run. Whether the test covers positive, negative and unresolved situations is for a reader to see.
3. **It opens no link.** The list of runs names each file that a run covered. Whether that list is true for another repository is for a reader to see. For a test in this repository the check does not compare the commit, since the published run belongs to the commit before the reports.
4. **A record can be false.** The check finds a contradiction between files. It does not find a report that somebody made up, or a list of failures that is not complete.
