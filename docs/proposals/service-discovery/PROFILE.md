# WWAP-SERVICE/0.1 / Service and settlement discovery

**Negotiated review profile · Experimental · No dependency on a particular registry or SDK**

A directory can resolve a question such as “Who can independently examine a refused refund under these disclosure rules, and which accepted operator can settle their fee?” The requester needs a compatible combination. Discovering an examiner with no compatible way to pay it is a partial result.

This text is complete for the trial. No program adds a rule to it. The rules marked with an AMB number were made exact after [an independent implementer had to guess them](../../../conformance/independent-implementation/reports/core-104/SPECIFICATION-AMBIGUITY-REGISTER.md).

## 1. Ownership and negotiation

Use existing [WWAP discovery](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-116), [origin advertisements](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-265), [manifest](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-514) and [settlement driver](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-140) contracts. WWAP owns the offer and accepted terms. WWAP-ROUTE finds candidates. The principal owns consent. Each receiver enforces its own effects. SPINE records authorized history. The utilization owner and SPINE-BOM identify actual dependencies. VOUCH alone records funded settlement. EigenVouch supplies observer-scoped evidence.

This profile speaks signed offers, signed withdrawals and `GET /wwap/manifest`. It has no message for a quote, a consultation, a reservation, a capture or a refund. Those stay with their existing contracts. (AMB-037)

A publisher MAY add `service_catalog`, an array of signed records, to the JSON object served at `GET /wwap/manifest`, or provide a JSON array of the same records in a scoped feed. The order of the array has no meaning. A consumer ignores the other members of the manifest for this profile. The manifest itself is JSON in UTF-8 without a duplicate member name at any depth. The number rule of section 2 applies to its records and not to its other members. A manifest without `service_catalog` is valid and offers no evidence under this profile. A publisher MAY serve the same document at the existing `/.well-known/wwap.json` alias. (AMB-015)

A consumer contacts only origins that its operator approved. It MUST NOT follow a redirect to another origin, and it MUST NOT contact an endpoint or a locator learned from a record as part of matching. An [Interest-Consult](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-524) can suggest an origin. The operator still has to approve it. (AMB-016)

A directory MAY forward a record. It cannot sign for the origin without delegation, and this profile defines no delegation document. A record is intact when its canonical form and its signature are unchanged. White space, member order and escapes can change on the way and carry no meaning. (AMB-017) Do not scrape or enroll another service by default. An offer binds only the issuer named in it. It neither enrolls the operator of `endpoint` nor claims their endorsement. (AMB-034)

When an issuer publishes both a WWAP-ROUTE advertisement and an offer for the same capability and audience, both MUST use one sequence. A withdrawal of either withdraws both. A consumer that sees them disagree treats the offer as in conflict. No WebSocket opcode, published identifier or accepted v5.6 contract changes.

## 2. Signed offer

A record is one JSON object: the body below and exactly one more member, `signature`, a nonempty string. The example contains synthetic identifiers and omits the signature.

```json
{
  "profile": "WWAP-SERVICE/0.1",
  "issuer": "demo:service",
  "role": "service",
  "capability": "temporal-standing.examine",
  "release": "v1",
  "audience": "demo",
  "sequence": 1,
  "expires": 2000000000,
  "transport": "HTTPS",
  "endpoint": "https://service.example/api",
  "terms": "terms-v1",
  "proof": "proof-v1",
  "effect": "observe",
  "sponsored": false,
  "rails": [{
    "rail_id": "clearing",
    "asset_id": "KNC-GENESIS",
    "exponent": 6,
    "proof_policy": "book-v1",
    "finality": "booked",
    "operations": ["reserve", "status", "reconcile", "refund"],
    "allowed_issuers": ["demo:settlement"]
  }]
}
```

### Canonical form and signature

- A record is JSON in UTF-8. Text that is not valid UTF-8, a byte order mark at the start, an escape for one half of a surrogate pair, a duplicate member name at any depth, arrays and objects nested more than 64 deep, a number outside the rule below and trailing data MUST be refused. The outermost object is the first level. These rules for reading hold in every version of this profile. A record that breaks one of them cannot be read. (AMB-001, AMB-048)
- The canonical form is [RFC 8785](https://www.rfc-editor.org/rfc/rfc8785) in UTF-8. (AMB-001)
- The signing input is the ASCII value of `profile`, one zero byte, and the canonical form of the record without `signature`. There is no line end after it. (AMB-002)
- The agreed authentication profile lies outside the record and is chosen before the record is read. It binds the algorithm, the text encoding of `signature`, the verification authority, the allowed signer roles, the audience, the key status and the endpoint policy. The verifying authority MUST NOT come from the record. A valid signature by a key that the authentication profile does not bind to this `issuer`, `role`, `capability` and `audience` does not authenticate the record. Ask again at every use, since keys expire and are withdrawn. (AMB-003)
- Whether a record is authentic and whether the local policy wants to use its offer are two questions. A refusal by local policy never makes an authentic record vanish.

### Fields

Every member shown in the example is required. There are no defaults. `null` is never allowed. A body, a withdrawal and a rail with a member that this profile does not name MUST be refused. (AMB-004, AMB-009)

| Field | Required behavior |
| --- | --- |
| Every text value of the body | An identifier: 1 to 256 characters, each from U+0021 to U+007E. Comparison is by exact bytes. There is no normalization. The member `signature` is not part of the body. Its form and its length belong to the authentication profile. (AMB-005) |
| Every number | An integer written with digits only, without sign, fraction, exponent or leading zero, from 0 to 9007199254740991. Any other number, a number in quotes, and a Boolean in place of a number MUST be refused. (AMB-005) |
| Issuer, audience, capability and role | Stable authority in an agreed namespace. The role is `service`, `adapter` or `settlement`. The capability identifier is nonexclusive. Names identify claims, never title to a market. A distributor explicitly authorized for one audience cannot reuse the offer in another. (AMB-008) |
| Release, terms and proof | Labels. Discovery compares them as text. Before acceptance each label MUST be resolved, outside the offer, to the digest of an immutable document. The documents fix permitted use, licenses, duties, data boundary, delivery test, negative evidence, fees, limits, recovery, dispute, correction and exit. Without such a mapping acceptance stays unresolved. A label that already is a digest, written `sha256:` and 64 lowercase hexadecimal digits, needs no separate mapping. New offers SHOULD use this form. (AMB-026) |
| Transport and effect | The transport is `MCP`, `A2A` or `HTTPS`, an adapter choice over an authorized HTTPS endpoint. A service or adapter declares `observe` or `execute`. A settlement operator declares `settle`. Supporting a descriptor cannot establish tool or protocol compatibility. Protect disclosure and resources even on a read. (AMB-008) |
| Endpoint | Begins with the lowercase text `https://`, followed by a host, optionally a colon and a port, and optionally a path that begins with `/`. The host consists of letters, digits, `.`, `-` and `_`, or it is an IPv6 address in square brackets without a zone. The port is a number from 1 to 65535, written with digits only and without a leading zero. The path contains none of the characters `@`, `?`, `#` and `\`, and two hexadecimal digits follow each `%` in it. So the endpoint carries no credentials, query or fragment. Whether the host exists is no question of the form. (AMB-004, AMB-049) |
| Sequence | At least 1. The next record for the same (issuer, role, capability, audience) has any higher number. A change of key does not restart it. (AMB-011) |
| Expires | Unix seconds, exclusive. The offer is usable while the reader's clock is below this value. The profile grants no tolerance for clock differences. A reader that knows its clock to be uncertain uses the latest time that it could be. A clock that has gone back is uncertain. When the reader can name no latest time, the result is unresolved. (AMB-011) |
| Sponsored | `true` or `false`. Every paid inclusion or ranking influence needs separate [NET-013–016](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-378) disclosure. The flag does not replace it and does not attest to the neutrality of a relay. It MUST NOT count as a sign of quality. (AMB-010) |
| Rails | At most 16. The five members `rail_id`, `asset_id`, `exponent`, `proof_policy` and `finality` identify a rail, and no two rails of one offer agree in all five. The rail identifier includes network or domain. The exponent is 0 to 18, and exactly 6 for `KNC-GENESIS`. An empty list on a service or adapter means no fee for this offering. It cannot authorize a later charge. A settlement offer has at least one rail. (AMB-006, AMB-007) |
| Operations and allowed issuers | Lists of distinct identifiers, at most 32 each. `operations` MUST contain `status` and `reconcile`. For a service or adapter it names the operations that a settler has to support, and `allowed_issuers` names at least one accepted settler. For a settlement offer it names the supported operations, and `allowed_issuers` is empty. Price, beneficiary, refund capability and deadlines are validated again at quote. (AMB-007) |

The canonical form of a record has at most 131072 bytes. A larger one MUST be refused. This is a rule like the others of this section: an authentic record above the limit still takes part in the order of arrival below. The limit restricts the pilot representation, without narrowing existing WWAA assets.

The text of a single record has at most 1048576 bytes as received. A longer one MUST be refused as malformed without being read, and it changes nothing. This limit holds in every version of this profile. (AMB-050)

A reader has to be able to process a manifest of 1048576 bytes and a catalog of 32 records. It MAY stop beyond that. Then it MUST report the source as incompletely read.

### Updates and withdrawal

The body of a withdrawal has exactly the members `profile`, `issuer`, `role`, `capability`, `audience`, `sequence` and `withdrawn`, with the value `true`. It has no expiry. It is valid state even when the consumer never saw an earlier offer. (AMB-012)

For each (issuer, role, capability, audience) a consumer holds the latest authenticated sequence. A record that arrives is handled in this order. (AMB-013)

1. It has to be readable and authentic. Otherwise nothing changes. An unauthentic record never suppresses anything.
2. A lower sequence than the held one is stale. Nothing changes.
3. The same sequence and the same canonical body is the same record. Several valid signatures over it count once. The record stays usable while one of them is accepted. A reader MAY limit how many it keeps, to no fewer than eight. An accepted signature then takes the place of one that is no longer accepted. Every signature that it does not keep counts as dropped, also one that lost its place. While it accepts none of those it kept, its answer is incomplete. (AMB-053)
4. The same sequence and another body is a conflict. None of these bodies is usable until an authentic higher sequence arrives. Keep at least two of the different bodies as evidence. A held conflict stays one when the keys of its records are retired later.
5. A higher sequence replaces what is held, also when the new record is a withdrawal, has expired, is refused by a rule above, belongs to a later version of this profile or is not wanted by the local policy. A record that this profile cannot use offers nothing and still suppresses its predecessor.

For step 5 an unsupported record has to be recognizable. Every version of this profile keeps the rules for reading, a `profile` value that names the version, the members `issuer`, `role`, `capability`, `audience` and `sequence` with the rules above, the signing input and the member `signature`. When one of those is missing or malformed, the record is refused and changes nothing. A later version can have other members and can allow `null` in them.

The `profile` value that names a version is `WWAP-SERVICE/` followed by one or more groups of the digits 0 to 9, with a single dot between two groups. Every other value names no version of this profile. Two values name the same version only when all their characters are equal, so `WWAP-SERVICE/00.1` is not this version. (AMB-051)

A held record whose signatures are no longer accepted, for example since the keys were retired, offers nothing, whatever it says. Its sequence and its body still count in steps 2 to 4. The reader has accepted this record itself and sees that its keys are no longer accepted, so this alone makes no answer incomplete. That holds for a record of a later version too. After a restart or a handover the answer is incomplete, as the next section says.

A signing key that is accepted later is the opposite case. The reader has refused every record that this key signed before, and it can have missed an offer or a withdrawal. When the authentication profile accepts a signature that it did not accept before, for example by a new key, by a key that is accepted again, or by a key with a wider scope, this is a gap like a refused key: it concerns all answers until the sources were read again. That holds also when the change happened while the reader was not running. Whoever changes the authentication profile MUST tell the reader. A change that only takes something away opens no gap. (AMB-054)

Keep the latest sequence, its record and any conflict through a restart. Never evict them to free space. When space runs out, refuse new keys and report the answer as incomplete. (AMB-014) A new discovery path does not supersede status, charge or recovery obligations under a prior contract.

### Handing over to another implementation

The state of this profile is portable. It consists of the held signed records: for each key the latest record with every signature that the reader kept, also one that is no longer accepted, or the conflicting records. A key is here the four values (issuer, role, capability, audience). The predecessor adds what the records do not show:

- that it had to refuse a key, or that a signing key was accepted later,
- each key of which it dropped a signature, with the sequence of its record,
- each key of which it knows a sequence without the record, with that sequence,
- that it received a record from its own predecessor that nobody could read.

The successor takes this state only from its own predecessor and over a way that it trusts. Nobody else can establish a conflict or a sequence without an accepted signature. A restart follows the same rules. Internal storage stays private. (AMB-046)

The successor reads the records like records that arrive, in any order and with the same authentication profile. The predecessor has checked them already, so three things are different:

- A conflict that the predecessor held stays a conflict until an authentic higher sequence arrives, also when the successor accepts only one of its records or none.
- A record without an accepted signature, for example since its key was retired, stays held. It offers nothing. Its sequence and its body still count in steps 2 to 4 above.
- A sequence that comes without its record is the floor of its key. A lower sequence is stale. A key for which the successor has no space becomes such a floor too.

When it cannot keep every signature over one body, it keeps the accepted ones first, whatever the order was.

An answer of the successor is incomplete when something that it misses could hide a candidate for it (section 3, step 6). Each gap has its own reach and its own end: (AMB-053)

| What is missing | Which answers | What ends it |
| --- | --- | --- |
| A refused key, or what a signing key signed before it was accepted | All | Reading the sources again |
| A dropped signature | Those that need its key, while no kept signature is accepted | A higher sequence, or reading the sources again |
| An accepted signature over a record, when none was accepted at the restart or the handover | Those that need its key, while no kept signature is accepted | An authentic record of the key with this sequence or a higher one arrives, or reading the sources again |
| The record of a floor | Those that need its key | An authentic record with this sequence or a higher one arrives |
| A record that came with a handover and that nobody can read | All | Nothing that arrives. It takes a new handover |

Reading the sources again means that every source was read completely after the gap arose. A record that was refused counts as read. A gap that arises during this reading stays, and when one source cannot be read, no gap ends by it.

The predecessor held the record of a floor and the record that nobody can read. The successor knows of them and not what they say, so a source that does not have them settles nothing. In the third row the successor cannot see why no signature is accepted, so its answer can be incomplete where the answer of the predecessor was complete. The gap ends when an authentic record arrives, since the successor has then accepted it itself. When the keys are retired after that, the gap opens again only at the next restart or handover. A signing key that is accepted again while nothing arrives makes the record usable. That does not end the gap of the third row, and it opens the gap of the first row, so the answers stay incomplete until the sources were read again. A restart or a handover at which a kept signature is accepted ends the gap of the third row, and not that of the first.

Records that come without such additions are everything that the predecessor held, and a handover alone makes no answer incomplete. A gap that belongs to one key can last for ever when its issuer is gone. A need that names other acceptable issuers does not meet it.

## 3. Automatic search and safe selection

1. Derive a need from the local contract. A need names a role, an exact capability and an audience. It can add release, terms, proof, effect, asset, rail, exponent, proof policy, finality, operations, acceptable issuers, acceptable settlement operators, scope, authority and exposure. Validate it before any private lookup. Each value by itself follows the rule for its member in section 2. Whether an offer can have two of them together is no question of the form. Each of its lists holds distinct identifiers, at most 32. An empty list of operations asks for nothing. A need that breaks such a rule is malformed, whatever else it asks for. (AMB-052) A requirement that the reader cannot check, for example a scope, which is no field of an offer, makes the result unresolved. It MUST NOT be dropped silently. Keep a manual choice and an explicit no-match path. (AMB-018)
2. Search permitted caches or approved origins within existing contact, byte, hop, fee and disclosure budgets. This profile sets no numbers for them. A sensitive query MUST NOT leave the local system without permission for that disclosure. Verify issuer authority before considering an offer. A registry descriptor or translated record can suggest an origin.
3. A paid candidate joins one rail of the service or adapter with one rail of a settlement offer for the same audience. All five identifying members agree. The settlement issuer is in the `allowed_issuers` of the service rail. If the need names acceptable settlement operators, it is among them too. Its operations contain every operation that the service rail and the need name. If the need names no settlement operators, the caller has set no restriction, and the answer says so. Before commitment the caller has to accept the operator by name. Check current status, actual payee support, coverage, limits, rail details and proof before binding a quote. A missing refund mechanism cannot be synthesized by a wrapper. (AMB-019)
4. An offer with an empty rail list is a free candidate. It satisfies a need that asks for a free service or says nothing about payment. It never satisfies a need that names an asset, a rail, an operation or a settlement operator, or that asks for a paid service. (AMB-020)
5. Match adapters separately, with the role `adapter`. Bind their input and output types, principal, release, rights, source and downstream target in the document behind `terms`. The service cannot donate its history to an adapter. An endpoint that accepts the same JSON is insufficient evidence of compatible meaning. (AMB-021)
6. Return eligible alternatives, sponsorship labels, local reasons, query and policy references, coverage, age and truncation. Apply every hard requirement before ranking and before truncation. Name each source as `searched`, `stale`, `unreachable`, `incomplete` or `unsearched`. An empty answer from a searched source differs from an unsearched one. A known conflict, a failed source, a refused key, a signing key that was accepted after the last complete reading, or an authentic newer record that the reader cannot use makes an answer incomplete when it could hide a candidate. A record that has expired, was withdrawn or is not wanted by the local policy does not. A settlement record can hide a candidate for a service or an adapter only when a usable offer meets the need and one of its rails fits the need and allows the settlement issuer. What a contested or unusable record itself says does not count here, since nobody knows what its issuer offers now. Nothing can hide a candidate from a need that no offer can meet, so the empty answer to it is complete. Such needs are exactly these: a settlement service for free, a free service or adapter together with an asset, a rail, another identifying member of a rail, an operation or a settlement operator, and an empty list of acceptable issuers or settlement operators. For every other need the reader assumes that an offer could meet it. A complete answer says that the reader knows of no gap. It does not show that a directory or a source left nothing out. (AMB-045) A candidate that joins two offers is sponsored when one of them is. A remote response MUST follow NET-013–016. A local shortlist need not be published. A private client can recalculate order on permitted inputs. (AMB-022, AMB-030)
7. Before committing, revalidate the exact selected records and negotiate the quote under existing policy. An offer is no quote. A commitment needs a quote with price, asset, exponent, beneficiary, refund capability and deadlines, bound to the exact records. Until then the negotiation is unresolved, reserves nothing and commands nothing. Persist original intent and funding reservation. An outcome of `PAYMENT_UNKNOWN` requires original-owner recovery. A sponsored trial requires independent authority and cost bounds even if local ranking permits it. (AMB-023, AMB-031)

### Classes of refusal

Another party can act on these. The words are for reports and tests. They are no wire message.

| Class | Meaning |
| --- | --- |
| `MALFORMED` | Not JSON under the rules above, or a member is missing, extra, of the wrong type or outside its limits |
| `UNSUPPORTED` | Another version of this profile, any other `profile` value that is a valid identifier, or a requirement that the reader cannot check |
| `UNAUTHENTIC` | No accepted signature for this issuer, role, capability and audience |
| `STALE`, `WITHDRAWN`, `EXPIRED` | Superseded by a held record, withdrawn by the issuer, or past its expiry |
| `CONFLICT` | Different bodies at the held sequence |
| `INCOMPATIBLE` | An established fact fails a hard requirement |
| `INCOMPLETE` | A needed fact is missing. The result is unresolved. |

When several classes fit one record, the first of these decides. (AMB-044)

1. `MALFORMED`: its text is longer than the limit or cannot be read, or a member that every version keeps is missing or malformed. This comes first, also when `profile` names something else.
2. `UNSUPPORTED`: its `profile` value names no version of this profile, so its signing input is unknown.
3. `UNAUTHENTIC`: it has no accepted signature.
4. `UNSUPPORTED`: it belongs to another version of this profile.
5. `MALFORMED`: it breaks a rule of this version, for example the limit of its canonical form.

A body without a signature is judged in the same order, without step 3.

## 4. Evidence that can improve future selection

Use at least two independent questions. Did the provider deliver the agreed utility? Was the same unit funded from a mature independent source? Keep the denominators, exposure, context, time window and provenance for each.

| History | Evidence of utility | Independent KNC support |
| --- | --- | --- |
| Correctly refused an ineligible request, with independent reason and business-state evidence | Yes for that examination predicate | Only the qualified examiner fee |
| Correct service during a free, sponsor-funded or fiat trial | May qualify | None for KNC. Keep any other qualified rail separate |
| Buyer paid but the result was wrong, missing or unobservable | Adverse or unresolved | None toward useful-service credibility |
| One result reported by a relay, an adapter and two mirrors | One result. Assess active contributors under their separate predicates | One economic unit, never four |
| Service remains valid, fee refunded in full | Preserve the supported result | Zero for the reversed amount |
| The result itself is disputed | Unresolved until the dispute ends | Held |
| Only the payment is disputed, or its reversal is ambiguous | Preserve the supported result | Held |
| The work never occurred | None | None |
| External payment outcome unknown | Evaluate actual work independently | None until finality and maturity |

**Private accounting.** The economic unit is (series, source authority, original operation, delivered unit), where the series is the asset or funding series that the source authority records. Group by it before considering role. If one of the four is missing, hold the amount and invent no new unit. (AMB-027) Carry the unit across revisions, splits and branches. A correction names the revision that it replaces and stays with the same observer, scope, unit and subject. Nothing in this profile reverses a correction that leads to another unit or subject. The histories that it breaks stay broken, and new evidence needs a new unit. (AMB-040) A correction of an unknown revision, a loop, two corrections of one revision and two different rows with one revision hold that unit. It is unresolved, and other units are not affected. The rules under “Counting” say what that means for each number. Under [LIQ-012](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-178b) and LIQ-017, first reconcile the whole sale. Partition retained service fees into nonoverlapping qualified, sponsored, related, unresolved and other excluded amounts. Remove refunds, recapture and offsets once. Exclude principal, working capital, bonds, internal quotas, grants, circular trades and buyer-controlled funding from independent paid support. Re-evaluate control links and corrections before use. Funders whose common control is known, or is not excluded as far as the declared policy of the observer demands, are not counted as independent. Records alone cannot exclude a hidden common control. A report about support says so. A label such as “independent” in a record is a statement of whoever wrote it, and a reader cannot verify it from the record.

**Counting.** Two readers with the same rows have to reach the same numbers. An assessment is made for one observer, one scope and one time. It uses the rows of that observer and scope that were observed up to that time.

1. A history is all rows of one unit with one role. It is intact when exactly one row corrects nothing, every other row corrects the row before it, no row is corrected twice, and all rows name one subject. An exact copy counts once. Two subjects in one role of one unit contradict each other, since one of them delivered it. Revision names belong to their unit and role. A name belongs to one row: when two different rows of a history carry it, a correction of that name leads nowhere and the history is broken. A name that the history does not hold is an unknown revision, also when another unit uses the same name. A reference that identifies one row anywhere, for example by a digest, can lead to a row of another history. Then both histories are broken.
2. A correction may change the outcome, the marks for independence, dispute and finality, lower the amount, set an earlier expiry, and set a later observation or maturity. It MUST NOT change the funder or the class of funding, raise the amount, set an earlier observation or maturity, or set a later expiry. A row that does so breaks the history. New money or a longer validity needs a new unit with its own evidence, otherwise a late row could turn sponsored support into independent support.
3. An intact history counts once, by its last row. An outcome that is disputed or was not checked independently counts as unknown, also when it is adverse. A broken history counts as unknown once for each subject that it names. When every row of a broken history has expired, it counts as expired, since it makes no present claim.
4. As long as a unit has a broken history with a row that has not expired, its money is not reconciled. No role of that unit has independent paid support. The supported work of another role stays.
5. A unit has more than one fee when more than one of its roles has an amount above 0. The last row of an intact history decides, any row of a broken one. An expired fee is still a fee.
6. A funder is not independent when it is the issuer of a subject in the unit, when it is an account of the start allocation or the endowment, or when the rows show a circle. Whoever took part in a unit stays a party of it, also when that part has expired. (AMB-041) Each history with an amount above 0 is a payment from its funder to its issuer. The last row of an intact history counts, every row of a broken one, also when it is disputed, sponsored or not final. A history that has expired no longer counts here, so an old purchase in the other direction does not cancel a current fee for ever. When the payments in the series `KNC-GENESIS` lead from the issuer back to the funder, the support of that history counts for nobody. A circle through another series, through a party outside the rows or with a part that has expired stays invisible to this rule. Whoever relies on the number has to look for it separately.

**Accounts of the start.** The start allocation and the endowment of `KNC-GENESIS` are no money that a customer earned and spent. These accounts are never an independent funder, and a subject whose issuer is one of them has no independent paid support. Its verified work still counts. (AMB-043) The names are fixed: `SPEC_COMMONS_BOUNTY_POOL`, `FOUNDER_CUSTODIAN_TREASURY`, `UPSTREAM_SPEC_RIGHTS_POOL`, `VERIFIER_AUDIT_POOL`, `worker_builtin_0` to `worker_builtin_7`, and `HUMAN_CONTINUITY_ENDOWMENT`.

**Allocation example.** An examination funded with 100 micro-KNC may pay 95 to the examiner and 5 to the adapter under an agreed license. Both can receive role-specific credit for verified work. That makes one sale and 100 total micro-KNC. If a unit has more than one fee and no explicit partition that sums to the total, a reader MUST withhold independent paid support for it and MUST NOT invent a split. (AMB-028) A separately contracted settlement service may earn its own fee on a separately admitted unit. The customer principal, logo, introduction and upstream idea cannot automatically claim a cut. Four records stay separate: who had the idea, who did the work, which translator or verifier release was used, and which settlement service. (AMB-036)

**A finding for later use** records subject, role, capability, release, domain, policy, cohort, evidence window and intended use. It has no current utility without them, outside its window, or when its only source is its subject. An outcome is censored when it could not be observed in full, for example since the window closed first. It counts as unknown, never as useful or adverse, and the finding keeps the reason. Paid support also needs the time of finality and the time of maturity, and counts from that second on. Maturity concerns the payment. It never hides a supported result of the work. This profile sets no default for the maturity delay. (AMB-032) Totals that another party reads are decimal text, since a sum can exceed the range of a safe JSON integer.

**Illustrative local selection.** This is one possible policy. No part of it is a network rule, and another observer may rank in another way. Exclude observed adverse candidates. `OBSERVED` needs current independent utility on each selected role. `EXPIRED` holds candidates whose evidence has run out. `TRIAL` holds unfamiliar or incomplete candidates and needs explicit permission. Show `EXPIRED` even when trials are off, and never label it like a newcomer. Keep sponsored offers in a separate labelled list. Within a list, order by descending useful units, capped at eight, then descending distinct qualified KNC funding groups, capped at three, then the same two for the settlement role, then any stable order. The policy counts group diversity, never balances or raw fee magnitude. This local ordering makes no universal probability or EigenVouch propagation claim. If propagating, enforce [aggregation, caps, expiry and pre-normalization budgets](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-238). Prevent duplicate influence across roles and avoid using self-generated selection volume as independent merit. A result MUST NOT merge unknown history, adverse history, sponsorship, affiliation, observed utility and unresolved evidence into one number. Affiliation that was not stated is unknown. (AMB-024, AMB-035)

**Evidence scope.** The evidentiary basis is the unsigned offer without `sequence` and `expires`, together with the five identifying members of the selected rail, or `null` for a free offer. A change of any other member is a new basis, also under the same release label. Its portable reference is `sha256:` and the lowercase hexadecimal SHA-256 of the ASCII text `WWAP-SERVICE/0.1/basis`, one zero byte, and the canonical form of the array `[offer without sequence and expires, rail]`, where `rail` is an object with the five members or `null`. (AMB-025) Retain the historical reference. Renewal alone cannot extend evidence validity. Require requalification across control change. This profile defines no record that shows continuity, so nothing carries over. (AMB-038) Record distinct prior revisions and who supplied every premise. No public history, participant identifier or raw case data is required.

## 5. What this profile leaves open

These points need a new wire version or an economic decision. They are proposals for a later version. Nothing here is in force.

| Point | Why it is not in 0.1 |
| --- | --- |
| Require digests in `release`, `terms` and `proof` | Refuses offers that are valid today. In 0.1 the digest form is recommended, and acceptance needs a mapping. |
| Fields for input and output types of an adapter | A new member. In 0.1 they are part of the terms document. |
| One signed form for a delegation | Belongs to the authority chapters, and other profiles need it too. |
| A wire format for findings and their exchange | Appendix N.1 of the master owns the observation record. A second format here would compete with it. |
| A signed disclosure for paid placement next to an offer | NET-013 owns it. |
| A latest permitted `expires`, and an end for a withdrawal | Without a limit, a withdrawal has to be kept forever. A limit needs one reference time for every reader. This is being worked out together with the rules for directories. |
| A way back for an issuer that lost its sequence, or whose stolen key signed a withdrawal with the highest one | The held sequence counts for ever, also after the key is retired. Until there is a rule, the issuer needs another name, capability or audience, or the operator of each reader has to act. An end by time does not separate the issuer from the thief. |
| A signed form for the checkpoint of section 2 | Predecessor and successor agree on it. It must name the keys, their sequences, the time and whether the list is complete. Without an agreed one the successor reports its answers as incomplete. |
| How an offer travels inside another signed envelope | This version signs its own record. A binding to another envelope must keep one signer, one sequence and one expiry for both. |
| Whether the caps and the order of the illustrative policy are useful, and how a newcomer gets a first chance under it | An open question of research. They are local. |
| What an uncertain clock means for evidence | For `expires` the latest possible time is the cautious one, for `observed` and `mature` the earliest. An assessment is made for one time. Until this is settled, an observer with an uncertain clock counts no paid support. |
| How a directory says what it left out | A reader cannot see an omission. A statement by the directory needs a signed form and a rule for its limits. |
