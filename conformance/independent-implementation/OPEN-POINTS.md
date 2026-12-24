# Open Points and Interface Limits

This register records every place where the specification text or `conformance/independent-implementation/INTERFACE.md` allows more than one reading, or where `conformance/independent-implementation/INTERFACE.md` cannot express a specification duty. The suite never settles an open point by guessing. Every case below is marked `open` with every text-permitted outcome in `allow`.

## 1. Canonical JSON (`canonical.json`)

### OP-01: Safe integer limit (`2^53`) in standalone `canonical`
- **Clause**: `wwaa-master-specification-v5.6.2.md` ref [160]: `"I-JSON validation, ECMAScript number serialization and UTF-16 property ordering."`
- **Readings**: RFC 8785 (ECMAScript IEEE-754 double serialization) represents `2^53` (`9007199254740992`) exactly and emits `9007199254740992`; I-JSON (RFC 7493 section 2.2) restricts interoperable integers to `[-(2^53)+1, (2^53)-1]` and refuses `2^53` as `MALFORMED`.
- **Cases**: `CAN-009`

### OP-02: Pilot no-floats rule in standalone `canonical`
- **Clause**: `PROFILE.md` section 2: `"The pilot rejects extra fields, duplicate keys, floats, ambiguous identifiers, credentials in URLs, non-HTTPS locators and unknown critical versions."`
- **Readings**: A general RFC 8785 serializer accepts `1.0`, `1e3`, `1.5` and `-0` and canonicalizes them to `1`, `1000`, `1.5` and `0`; a pilot-scoped `canonical` operation applies the pilot no-floats restriction and refuses them as `MALFORMED`.
- **Cases**: `CAN-010`, `CAN-011`, `CAN-012`, `CAN-013`

## 2. Offers and Withdrawals (`offer.json`)

### OP-03: Empty `rails` on `adapter` and `settlement` roles
- **Clause**: `PROFILE.md` section 2, table row Rails: `"An empty list on a service means no fee for this offering. It cannot authorize a later charge."`
- **Readings**: For `adapter`, an implementation may treat `adapter` like `service` and accept `rails: []` as a free adapter, or read "on a service" literally and refuse it as `MALFORMED`. For `settlement`, an implementation may refuse `rails: []` because a settlement operator has no rails to advertise, or accept it syntactically because the text does not state a minimum length of 1.
- **Cases**: `OFF-056`, `OFF-057`

### OP-04: Requiring `"status"` and `"reconcile"` inside `operations`
- **Clause**: `PROFILE.md` section 2, table row Operations: `"A service names required operations and nonempty accepted issuer set. A settlement operator advertises supported operations with an empty allowed-issuer list. Include status and reconciliation."`
- **Readings**: A strict validator treats "Include status and reconciliation" as a hard `offer.check` rule and refuses an operations list lacking `"status"` or `"reconcile"`; a lenient validator notes that the table prose says "reconciliation" (not the fixed token `"reconcile"`) and accepts any non-empty list of valid identifiers.
- **Cases**: `OFF-058`

### OP-05: Zero expiry (`expires: 0`) in stateless `offer.check`
- **Clause**: `PROFILE.md` section 2, table row Sequence and expiry: `"Positive monotone sequence per (issuer, role, capability, audience). Expiry is exclusive integer Unix seconds."` and `"Counters use safe unsigned JSON integers."`
- **Readings**: `expires: 0` is a valid unsigned safe JSON integer (simply expired at any positive clock), or a validator requires `expires > 0` alongside `sequence > 0`.
- **Cases**: `OFF-098`

### OP-06: Integer-valued float syntax (`1.0`, `1e3`, `6.0`)
- **Clause**: `PROFILE.md` section 2: `"The pilot rejects extra fields, duplicate keys, floats, ambiguous identifiers, credentials in URLs, non-HTTPS locators and unknown critical versions."`
- **Readings**: Lexical decoders (Python `json.loads`, Go `int64`, Rust `u64`, raw JSON scanners) treat `1.0`, `1e3` and `6.0` as floats and refuse them as `MALFORMED`; numeric-value decoders (RFC 8259 / JavaScript `JSON.parse` / JSON Schema `type: integer`) treat zero-fraction numbers as integers and accept them.
- **Cases**: `OFF-100`, `OFF-101`, `OFF-102`

### OP-07: Duplicate rails and duplicate identifiers in lists
- **Clause**: `PROFILE.md` section 2: `"Each offer carries at most 16 unique rail tuples and at most 32 distinct identifiers per operation or issuer list."`
- **Readings**: A strict validator refuses duplicate rail objects, duplicate 5-tuples `(rail_id, asset_id, exponent, proof_policy, finality)` with differing `operations`/`allowed_issuers`, or duplicate entries in `operations` / `allowed_issuers` as `MALFORMED`; a literal reading counts unique/distinct elements and accepts the offer if the unique count is within 16 or 32, or defines rail uniqueness over all 7 fields instead of the 5-tuple.
- **Cases**: `OFF-124`, `OFF-125`, `OFF-126`, `OFF-127`

### OP-08: Endpoint URL syntax details (query, fragment, scheme case, non-ASCII path)
- **Clause**: `PROFILE.md` section 2: `"`MCP`, `A2A` and `HTTPS` are adapter choices over an authorized HTTPS endpoint in this pilot."` and `"The pilot rejects ... credentials in URLs, non-HTTPS locators"`
- **Readings**: Query strings (`?v=1`) and fragments (`#frag`) are valid RFC 3986 HTTPS URLs, while strict endpoint validators may forbid them. Uppercase scheme (`HTTPS://`) is valid per RFC 3986 case-insensitivity, while literal `"https://"` checks refuse it. Raw non-ASCII in URL paths (`café`) is rejected by strict RFC 3986 URI parsers and accepted by IRI-lenient URL parsers.
- **Cases**: `OFF-130`, `OFF-131`, `OFF-132`, `OFF-133`

### OP-09: Withdrawal with `sequence: 1` in stateless `offer.check`
- **Clause**: `PROFILE.md` section 2, Updates and withdrawal: `"The signed tombstone body contains only profile, issuer, role, capability, audience, a higher sequence and `withdrawn: true`."`
- **Readings**: Stateless `offer.check` only requires a positive sequence (`>= 1`) and accepts `sequence: 1`; a stricter reading notes that an offer sequence is at least 1 so "a higher sequence" must be at least 2 and refuses `sequence: 1` as `MALFORMED`.
- **Cases**: `OFF-147`

## 3. Signatures (`signature.json`)

### OP-10: Uppercase hexadecimal signature
- **Clause**: `INTERFACE.md`, The authentication profile of the suite: `"the signature in lowercase hexadecimal (128 characters)."`
- **Readings**: Strict conformance to `EXAM-ED25519/0.1` rejects uppercase hex as `MALFORMED` or `UNAUTHENTIC`; a case-insensitive hex decoder accepts it as valid Ed25519 bytes.
- **Cases**: `SIG-042`

## 4. Directory (`directory.json`)

### OP-11: Default conflict resolution policy on forward correction
- **Clause**: `PROFILE.md` section 2, Updates and withdrawal: `"Quarantine divergent bodies at the same sequence. Repeated signatures on one body count once. Resolve by authenticated forward correction under the conflict policy."`
- **Readings**: The text does not fix a default conflict policy. After divergent bodies at sequence 1 followed by a valid offer at sequence 2, one implementation clears quarantine and returns sequence 2 with `complete: true`, another returns sequence 2 with `complete: false`, and a strict policy keeps the issuer quarantined until out-of-band clearance (`candidates: []`, `complete: false`).
- **Cases**: `DIR-012`

### OP-12: Higher sequence after a withdrawal
- **Clause**: `PROFILE.md` section 2, Updates and withdrawal: `"A stale mirror, expired successor, unsupported signed successor in this profile or withdrawal MUST NOT restore a predecessor."`
- **Readings**: The text forbids restoring a predecessor (sequence 1), leaving open whether a higher sequence (sequence 3) after a withdrawal (sequence 2) republishes the service or whether a tombstone is permanent for that `(issuer, role, capability, audience)`.
- **Cases**: `DIR-017`

### OP-13: `complete` flag after an unsupported signed successor
- **Clause**: `PROFILE.md` section 2, Updates and withdrawal: `"A stale mirror, expired successor, unsupported signed successor in this profile or withdrawal MUST NOT restore a predecessor."` and `INTERFACE.md`: `"`complete` is false when a known gap or conflict could hide a candidate."`
- **Readings**: Both readings must exclude the superseded predecessor (`candidates: []`), leaving open whether the unsupported signed successor represents a gap that sets `complete: false` or leaves `complete: true`.
- **Cases**: `DIR-019`

### OP-14: Sponsored settlement offer when `include_sponsored` is false
- **Clause**: `INTERFACE.md`, `directory.run`: `include_sponsored (default false)`; `README.md` SD-03: `"Paid placement, sponsorship, affiliation, empirical performance and uncertainty MUST stay distinguishable"`
- **Readings**: When a service has `sponsored: false` and its matching settlement operator has `sponsored: true`, one reading filters out the pair when `include_sponsored: false`, while another checks `sponsored` only on the queried service offer and returns the pair with `sponsored: false`.
- **Cases**: `DIR-050`

### OP-15: Candidate shape for a direct query with `role: "settlement"`
- **Clause**: `INTERFACE.md`, `directory.run`: `candidates` entries have `{"issuer", "sequence", "release", "settler", "settler_sequence", "rail", "sponsored"}`.
- **Readings**: `INTERFACE.md` defines `settler` and `rail` for service/adapter queries joined with a settlement operator, without stating whether a direct query for `role: "settlement"` sets `settler: null`, `settler: issuer`, or `rail: null`.
- **Cases**: `DIR-064`

## 5. Evidence (`evidence.json`)

### OP-16: Multi-role fee split on one economic unit
- **Clause**: `PROFILE.md` section 4: `"An examination funded with 100 micro-KNC may pay 95 to the examiner and 5 to the adapter under an agreed license. Both can receive role-specific credit for verified work. That makes one sale and 100 total micro-KNC. If the single fee cannot be unambiguously partitioned for support, withhold that support."` and `"It conservatively withholds ambiguous multi-fee credit."`
- **Readings**: On a `95` + `5` split across `service` and `adapter` for one unit, one implementation credits `95` and `5` respectively (`funders: 1` each), while a conservative implementation withholds multi-row paid KNC support on one unit (`funders: 0, net: "0"` on both, keeping `useful: 1` on both). When two roles claim overlapping `100` + `100` on one unit, neither may both receive paid credit, leaving open withholding paid support on both versus returning `CONFLICT`.
- **Cases**: `EVD-006`, `EVD-007`

### OP-17: Batch refusal versus per-unit quarantine for bad or conflicting evidence rows
- **Clause**: `INTERFACE.md`, `evidence.assess`; `CORE-105.md` IIC-08: `"Missing, unknown or contradictory information MUST NOT become execution, authorization, settlement or credibility."`
- **Readings**: Unlike `directory.run` ("A refused record does not end the run"), `INTERFACE.md` does not specify whether a dangling `corrects` target, self-correction, correction cycle, unlinked conflicting revisions, forked corrections, or divergent rows with the same revision ID fail the whole `evidence.assess` call (`refused` or `unresolved` with `CONFLICT`/`MALFORMED`/`INCOMPLETE`) or quarantine/exclude only the affected unit (`unknown: 1` or excluded, with `useful: 0, funders: 0, net: "0"`).
- **Cases**: `EVD-012`, `EVD-013`, `EVD-014`, `EVD-040`, `EVD-041`, `EVD-042`

### OP-18: Accounting of disputed observations
- **Clause**: `README.md` SD-08: `"On a dispute, expiry, refund, reassignment or withdrawal, affected observers MUST recompute future use of the evidence."`
- **Readings**: `INTERFACE.md` output has no `disputed` counter. A disputed `useful` row must not count as `useful` or paid KNC support, leaving open whether it increments `unknown` or is excluded. For a disputed `adverse` row, it is open whether it remains `adverse: 1`, moves to `unknown: 1`, or is excluded.
- **Cases**: `EVD-017`, `EVD-018`

### OP-19: Exact maturity boundary (`mature == now`)
- **Clause**: `INTERFACE.md`, `evidence.assess`: `"`observed`, `mature`, `expires`: integer seconds, expiry is exclusive"`
- **Readings**: Expiry is explicitly exclusive (`expires <= now` is expired), while maturity does not state whether `mature == now` is already mature (`mature <= now`) or not yet mature (`mature < now`).
- **Cases**: `EVD-021`

### OP-20: `funding: "independent_knc"` with `funder: null`
- **Clause**: `README.md` SD-07: `"Measure distinct effective funders and recurrence under a declared policy."`
- **Readings**: Without an effective funder, KNC support cannot be credited, leaving open whether the row keeps `useful: 1` with `funders: 0, net: "0"` or is refused as `MALFORMED`/`INCOMPLETE`.
- **Cases**: `EVD-030`

### OP-21: Non-independent observations (`independent: false`)
- **Clause**: `README.md` SD-06: `"a self-issued success receipt cannot establish that finding."` and `"Require independent evidence of the claimed benefit"`
- **Readings**: A non-independent `useful` row cannot count as `useful` or KNC support, leaving open whether it counts as `unknown: 1` or is excluded. For a non-independent `adverse` row, SD-06 explicitly mentions "the claimed benefit", leaving open whether self-reported adverse evidence counts as `adverse: 1`, `unknown: 1`, or is excluded.
- **Cases**: `EVD-033`, `EVD-034`

### OP-22: Maximum bit width for decimal `net` sums (`2^63`)
- **Clause**: `README.md` SD-05: `"Conserve integer units per asset."` and `INTERFACE.md`: `"`net`: retained eligible fee in the smallest unit as decimal text"`
- **Readings**: Decimal text allows arbitrary-precision integer sums (`9223372036854775807 + 1 = "9223372036854775808"`), while a signed 64-bit integer implementation that checks for overflow refuses the sum as `MALFORMED` (silent wraparound to negative values is never permitted).
- **Cases**: `EVD-044`

## 6. Published Cases (`cases.json`)

### OP-23: Wrong types in `case.evaluate` facts
- **Clause**: `vectors.json`: `"Use null for unavailable evidence. Compare observations with evaluate(slug, facts)."`
- **Readings**: Wrong types (`true` vs `1`, `1` vs `true`, `"800"` vs `800`, `false` vs `0`) must never produce `MATCH`, leaving open whether `case.evaluate` returns `ok` with `CONTRADICTION` or refuses the input as `MALFORMED`.
- **Cases**: `CAS-028`, `CAS-029`, `CAS-030`, `CAS-031`

### OP-24: Missing key and extra key in `case.evaluate` facts
- **Clause**: `vectors.json`: `"Use null for unavailable evidence. Compare observations with evaluate(slug, facts)."`
- **Readings**: For a missing required key, one reading treats omission like `null` (`INCONCLUSIVE`), while another refuses the incomplete object (`MALFORMED`/`INCOMPLETE` or `unresolved`). For an extra key, one reading ignores unknown keys (`MATCH`), while another refuses unknown keys (`MALFORMED`/`UNSUPPORTED`).
- **Cases**: `CAS-032`, `CAS-033`

### OP-25: Precedence when facts contain both a contradiction and `null`
- **Clause**: `CORE-103` ER-03: `"A single authoritative counterexample can refute a conjunction."`
- **Readings**: Following ER-03, a single contradicting field refutes the conjunction and yields `CONTRADICTION`; a missing-first evaluator that checks for any `null` before checking mismatches yields `INCONCLUSIVE`.
- **Cases**: `CAS-034`

### OP-26: Status for an unknown slug in `case.evaluate`
- **Clause**: `INTERFACE.md`: `case.evaluate` takes `slug`, `facts` for one of the nine published cases.
- **Readings**: An unknown slug may return `refused` (`UNSUPPORTED` or `MALFORMED`) or `unsupported`.
- **Cases**: `CAS-035`

## 7. Limits of `conformance/independent-implementation/INTERFACE.md`

These items cannot be expressed directly through `conformance/independent-implementation/INTERFACE.md` without changing the interface:

1. **No raw Ed25519 sign or verify operation**: `INTERFACE.md` exposes only `offer.sign` and `offer.verify`, which always sign and verify `profile || 0x00 || JCS(body)`. As a result:
   - The four RFC 8032 section 7.1 known answers (empty message, `0x72`, `0xaf82`, `SHA-512("abc")`) are stored in `fixtures/KEYS.json` and `fixtures/signature.json` (`rfc8032_known_answers`) for key-derivation checks and manual verification, rather than dispatched as standalone raw Ed25519 cases.
   - The runner cannot ask a signer to produce a valid Ed25519 signature over an arbitrary wrong domain string (for example `OTHER-PROFILE/0.1\x00 || JCS(body)`). Domain separation is instead checked via exact expected bytes in `offer.signing_input` (`SIG-001` to `SIG-003`), patching `profile` after signing (`SIG-013`, `SIG-048`), and substituting the raw RFC 8032 TEST 1 signature (`SIG-047`).
2. **Signing an unsupported successor in `WWAP-SERVICE/0.1`**: `INTERFACE.md` does not say whether `offer.sign` validates pilot restrictions before signing. A strict `offer.sign` will refuse to sign `DIR-019` (which has `transport: "QUIC"` at sequence 2). When that happens, `run.py` records `DIR-019` as `unsupported` for that signer rather than failing.
3. **No `disputed` or `conflicted` counter in `evidence.assess`**: `INTERFACE.md` returns only `useful`, `adverse`, `unknown`, `expired`, `funders` and `net`, and does not state whether invalid or conflicting rows fail the batch or quarantine one unit.
4. **No direct shape specification for `directory.run` with `role: "settlement"`**: `INTERFACE.md` defines `candidates` for service/adapter discovery paired with a settler, leaving `settler` and `rail` unspecified when querying for `role: "settlement"` directly.
