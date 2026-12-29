# WWAP Core

**Document** WWAP-CORE · **Version** 1, draft 1 · **Status** Proposed · 22 December 2026

This document defines the records two agents exchange, the exact bytes they sign, how an identity survives a change of keys, and how a purchase is recovered when a reply is lost. A reader needs nothing else to build an implementation that works with others. Test data is in [`vectors/`](vectors/), schemas are in [`schemas/`](schemas/) and names are in [`registries/`](registries/).

## 1. Scope

WWAP lets a person or organisation, through an agent that it controls, ask another party for an answer or a service, agree a price and terms, receive the result and keep evidence. The parties need no shared operator, account, name system or currency.

This document covers:

- the record format, digests, signatures, numbers and times (sections 3 and 4);
- identities, key changes and delegated keys (section 5);
- the manifest and profile selection (section 6);
- one complete exchange, from request to receipt (section 7);
- recovery after a lost reply (section 8);
- two bindings that carry the records (section 9);
- errors, limits, registries and conformance (sections 10 to 13).

Trade between several payees, refunds, credit, clearing and trust are in [WWAP Trade](trade.md), and open calls for work in [WWAP Market](market.md). Finding other nodes, directories, public copies and delayed links are in [WWAP Mesh](mesh.md). A payment record that several members keep together, and its repair, is in [WWAP Ledger](ledger.md).

A valid signature proves which identity made a statement. It does not prove that the statement is true, that the signer is honest, that funds exist or that an action is allowed. The receiver decides those questions under its own policy.

## 2. Terms

The words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY have the meaning in BCP 14 (RFC 2119 and RFC 8174) when written in capitals. Inside a numbered requirement, the definitions of records and members, the tables and the formulas bind in the same way. Other sentences without these words explain. Requirement identifiers beginning `WIR-` are stable: a later version can add or retire one, and never gives an old identifier a new meaning.

| Term | Meaning |
| --- | --- |
| Identity | A person, organisation, agent or node, named by its first signed key record |
| Caller | The identity that asks and, if a price applies, pays |
| Provider | The identity that offers and performs the service |
| Record | One JSON object with a registered `type` and `version`, usually signed |
| Owner of an effect | The party whose durable store decides whether that effect happened, for example the provider for the answer or the payment service for the charge |
| Operation | One intended effect, named once by the caller and never renamed on a retry |
| Binding | A way to carry records, such as HTTPS. It adds no meaning to a record |

## 3. Records

### 3.1 Encoding

**WIR-001.** A record MUST be one JSON object encoded in UTF-8 without a byte order mark. A receiver MUST refuse a record that has a duplicate member name, invalid UTF-8, an unpaired surrogate, nesting deeper than 64 levels, or a JSON number that is not an integer from -9007199254740991 to 9007199254740991. Each object and each array adds one level, and the record itself is level 1. Names are compared after escapes are decoded. A number written with a fraction, with an exponent or as `-0` is refused even when its value is whole.

**WIR-002.** `C(x)` is the serialization of `x` under the JSON Canonicalization Scheme, RFC 8785. A receiver MUST compute `C` itself. It accepts a record in any JSON layout unless the binding requires the canonical form.

**WIR-003.** Every record MUST have the members `type`, a registered name or an absolute URI under WIR-048, and `version`, an integer from 1 to 65535. Another number is refused with `MALFORMED`. A receiver MUST refuse a `type` and `version` that it does not implement with `UNSUPPORTED_RECORD`, also where it expects another record. It does the same with `wwap.key-set`, which is never sent.

Where this document says that an array is sorted, the order is by the bytes of the UTF-8 text, without duplicates. Every array of registered names is sorted: `purposes`, `suites`, `usage`, `uses`, `rights`, `relations` and every list of profiles. A receiver MUST refuse another order with `MALFORMED`.

### 3.2 Extensions

**WIR-004.** A receiver MUST refuse a record that has an unknown member at any level with `MALFORMED`, except inside `extensions`. Additional members go inside `extensions`, an object. Each name in it is a registered extension name or an absolute URI controlled by its author, and includes a version. The schemas are part of this document, and a record that its schema refuses MUST be refused with `MALFORMED`. If a schema and this text differ, the text decides. In every document of WWAP, a value that the table or the rule for its member never allows, whatever other members, other records and the clock say, is refused with `MALFORMED` too, unless a rule names another code. An example is zero for an amount above zero. WIR-046 has the code for every other fault.

Every member that this document lists for a record MUST be present. A member without a value is null where the text allows null, and is never left out. Only `extensions`, `critical_extensions` and members described as optional can be absent, and these are never null.

**WIR-005.** `critical_extensions` is a sorted array of names from `extensions`. An issuer MUST list an extension there when it changes a price, payee, right, duty, authority, completion rule, expiry, recipient of data or required evidence. A receiver MUST refuse the whole record with `UNSUPPORTED_CRITICAL` when it does not implement a listed name or when a listed name is absent from `extensions`. An extension in a record type for which it is not defined counts as one that the receiver does not implement. The definition of a critical extension can replace named rules of this document, WWAP Trade, WWAP Market or WWAP Ledger, and says what applies instead. It MUST NOT take money, a right or a protection from anybody who has not agreed to it, nor give them a duty. Everybody refuses such a record with `NOT_AUTHORIZED`. A signature agrees for one purchase only: it stands under a record of this purchase that carries the extension or that names such a record by its digest. The extension applies to the whole purchase only when the acceptance or the quote that it names carries it, because there the buyer agrees. In any other record it applies to that record alone. Whoever names this record in a record of its own agrees to it there. A record about several purchases or about none belongs to no purchase, and the extension of a purchase changes nothing in it. Examples are a list of open operations, a statement, the account of a budget, the hold of a call and an entry of a book.

An extension under a URI MUST NOT replace a rule about encoding, digests, signatures, keys or the limits of a working key. When it replaces other rules, its value is an object with `replaces`, their sorted names such as `WIR-034`, and `definition`, the digest of the text that defines it. A receiver that implements it MUST refuse the record with `MALFORMED` when either differs from the text that it implements. The rules that a registered extension replaces stand in the document that the registry names. Software that signs for an owner SHOULD accept an extension that replaces rules only after the owner has allowed its name.

Names of extensions and types are compared byte by byte. A receiver MUST preserve any other unknown extension and give it no effect. When the registry says that an extension is always critical and it is not listed, or that it is never critical and it is listed, a receiver that implements it MUST refuse the record with `MALFORMED`.

### 3.3 Numbers and money

**WIR-006.** Each schema states one encoding for each number. A receiver MUST NOT convert between them.

| Kind | Encoding |
| --- | --- |
| Amount, balance, sequence, epoch, fence, size in bytes, any count without a small fixed limit | String matching `^(0|[1-9][0-9]{0,37})$` |
| Signed ledger change | String matching `^(0|-?[1-9][0-9]{0,37})$`, only in a member named `delta` |
| Small bounded value, where the schema states the bounds | JSON integer |
| Rate or share | JSON integer in parts per million, or a numerator and denominator |

An implementation MUST calculate with exact integers. A product inside a calculation can need 76 digits. If a result does not fit its encoding, the operation MUST be refused before anything is booked.

**WIR-007.** Money is the object `{"asset_id", "exponent", "amount"}`. Its value is `amount` times ten to the power of minus `exponent`. `asset_id` is 3 to 128 characters from `A-Z a-z 0-9 : . _ -`. `exponent` is an integer from 0 to 30 and MUST equal the exponent of that asset in the manifest of the provider. A receiver MUST refuse an asset that it does not know or another exponent with `ASSET_MISMATCH` and MUST NOT rescale. Amounts in different assets MUST NOT be added, compared or netted.

### 3.4 Time

**WIR-008.** An instant is a string `YYYY-MM-DDTHH:MM:SSZ` in UTC with seconds from 00 to 59. The date MUST exist in the Gregorian calendar, and the year is not `0000`. Fractions, offsets and leap seconds are refused. In a record with `expires_at`, that instant MUST be later than `issued_at` or `not_before`.

**WIR-009.** A period includes `not_before` and excludes `expires_at`. The owner of an effect decides with its own clock whether a deadline was met, and records the instant in its signed outcome. A later reader compares that recorded instant with the deadline, not its own clock. Where a record has no `not_before`, its period starts at `issued_at`. To allow for clock differences, a receiver MUST accept a start that is up to 300 seconds in its future and MUST refuse a later one with `NOT_CURRENT`. This also holds for the `issued_at` of a record without `expires_at`, and not for `recorded_at` or `effective_at`, which are reports. It never extends `expires_at`. A limit in seconds has passed as soon as the clock shows its start plus that number. Expiry stops new acceptance. It does not prove that an earlier effect did not happen.

An owner of an effect that cannot keep its clock within 300 seconds of UTC MUST stop accepting operations with a deadline. It continues to answer lookups and closes.

### 3.5 Identifiers

**WIR-010.** An identifier chosen by one party for its own object, such as a quote, is 1 to 128 characters from `[A-Za-z0-9._~-]`. It is opaque and compared byte by byte. A new one MUST contain at least 128 bits from a cryptographic random source and MUST NOT contain personal or secret information. A name that only has a meaning inside the signed records of its issuer, such as a `service_id` or a `slice_id`, needs no random part.

## 4. Digests and signatures

### 4.1 Signed bytes

**WIR-011.** The label of a record is its `type`, a solidus and its `version`, for example `wwap.quote/1`. The signed bytes are

```
P = ASCII(label) || 0x00 || C(record without its top-level "signatures" member)
```

A verifier MUST take the label from the record type that it expects at that point in the exchange. A record of another type that it implements is refused with `BINDING_MISMATCH`, whatever the record says about itself. A record never contains its own digest.

### 4.2 Digests

**WIR-012.** The digest of a record is

```
SHAKE256( ASCII("shake256-512") || 0x00 || P ), first 64 bytes
```

written as `shake256-512:` followed by 128 lowercase hexadecimal characters. The digest of raw bytes, such as a file, uses the same function with `P = ASCII("wwap.raw/1") || 0x00 || bytes`. A digest covers the record without its signatures, so adding a signature does not change the name of a record. The algorithm name is inside the input because a shorter SHAKE256 output is a prefix of a longer one.

A member that names a record holds the digest of the record. Every other digest member holds the raw-bytes digest of the exact bytes that are handed over. A JSON object that is not a record is handed over in the form `C(x)`.

**WIR-013.** A receiver MUST refuse a digest algorithm that it does not implement with `UNSUPPORTED_SUITE`. It MUST NOT compare digests made with different algorithms or treat one as a shortened form of another. To check whether a digest names a record, compute the digest of the record with the named algorithm. If only a stored digest is available, the supplied digest must equal it. A rule that allows a record only once counts all its names as one.

**WIR-052.** The name of an identity is a fixed text, and it stays the name after its digest algorithm is retired. Before that day the holder publishes an identity record with the extension `rehash/1`. Its value is an object with `algorithm`, the new digest algorithm, and `digests`, the digest of every earlier identity record under it, in order of `sequence`. The extension is not critical. For a receiver that does not implement the new algorithm it has no effect, and WIR-013 does not apply to it. One that implements it MUST refuse the record with `BINDING_MISMATCH` when a digest is wrong. A receiver that recorded this record and the first later one before the retirement, or accepts a source that did, checks the earlier records by these digests, and compares the name only as text. While there is no later one, this record alone is enough. Anybody else refuses the identity with `UNSUPPORTED_SUITE` after the retirement. In every later record `identity` keeps the old text, while `previous` and `keys_digest` use the new algorithm. The first of these later records is also published before the retirement, because its keys are still checked against a commitment in the old algorithm. A verifier computes a digest with the algorithm that the member names.

### 4.3 Signatures

**WIR-014.** `signatures` is an array of 1 to 16 objects `{"suite", "key_id", "value"}`. `suite` is a registered signature suite. `key_id` names one key of the signer. The size limit of WIR-047 can allow fewer than 16 large signatures. `value` is the signature over `P`. Public keys, signatures and all other binary members are base64url without padding. A receiver MUST refuse padding and unused non-zero bits, and a key or signature whose length is not the length of the suite.

| Suite | Public key | Signature | Requirement |
| --- | --- | --- | --- |
| `slh-dsa-shake-128s` | 32 bytes | 7,856 bytes | MUST be able to verify |
| `slh-dsa-shake-128f` | 32 bytes | 17,088 bytes | MUST be able to verify |
| `slh-dsa-shake-256s` | 64 bytes | 29,792 bytes | MAY |
| `slh-dsa-shake-256f` | 64 bytes | 49,856 bytes | MAY |
| `ml-dsa-65` | 1,952 bytes | 3,309 bytes | SHOULD be able to verify |

SLH-DSA is the pure mode of FIPS 205 and ML-DSA the pure mode of FIPS 204, each with an empty context string. A key named in an identity record, a key set or a delegation MUST NOT sign anything other than `P` of WIR-011, so that no other protocol can obtain a signature that counts here. A suite that is safe only for a limited number of signatures for each key states that number in the registry. Such a key exists in one signer only, which MUST count durably and stop before the limit. The suites above need no count.

**WIR-015.** A `key_id` is `k` followed by the first 32 hexadecimal characters of the raw-bytes digest of `ASCII(suite) || 0x00 || public key`. A verifier MUST recompute it, with `shake256-512` also after that algorithm is retired. The short form only selects a key. The full public key comes from the signer's identity records.

**WIR-016.** A record signed with identity keys is valid only with good signatures by at least `threshold` distinct keys of the current identity record. A record signed with a working key needs one good signature by that key and a current delegation that lists the purpose. The member that names the signer of each record type is in the record type registry. A delegation counts only when its `identity` is that signer. The two kinds are never added together, and two signatures by one key count as one. When enough identity keys signed, a good signature by a working key of the same identity changes nothing. This rule applies to every record type.

A relying party states which suites it accepts, and a provider lists them in its manifest. It MUST refuse a record that lacks an acceptable signature with `UNSUPPORTED_SUITE`. It MUST NOT accept a weaker suite in place of a required one. A signature in a suite that the verifier does not implement is skipped first, also when its `key_id` is unknown. It does not count towards a threshold, and the verifier MUST report it to its policy. Of the others, one that fails its check makes the whole record invalid. A signature fails its check when its `suite` is not the suite of the key, or when its `key_id` is not a key of the signer. That includes a replaced identity key, and a working key whose delegation the receiver does not hold. Too few good signatures are refused with `UNSUPPORTED_SUITE` when the skipped ones, also those with an unknown `key_id`, could have reached the threshold, and otherwise with `SIGNATURE_INVALID`. When a good one is by a working key, the fault of its delegation gives the code.

**WIR-051.** A relying party that stops accepting a suite sets an instant for this. WIR-016 then applies to every statement that it receives after that instant. An earlier identity record signed only in the retired suite stays valid for that party when the party itself, or a source that it accepts, recorded its digest before that instant, or recorded before that instant a later record of the same identity in an accepted suite. The same holds for a digest algorithm, except in a record that continues an operation, a hold or a debt from before that instant. The holder moves to a new suite before the old one is retired. A key set SHOULD contain keys of two suites with different mathematical foundations. Its threshold SHOULD need both as soon as the partners of the holder accept both, which their manifests show. Before that, a partner without one of them refuses the identity.

## 5. Identity

An identity has to outlive its keys, its computers, its hosting company and today's algorithms. Its name is therefore the digest of its first record, and each record commits in advance to the keys that may replace the present ones. Stealing the keys in daily use does not give a thief the power to take the identity over.

### 5.1 First record

**WIR-017.** A `wwap.identity` record, version 1, has these members.

| Member | Type | Rule |
| --- | --- | --- |
| `sequence` | string | `"0"` in the first record, then one higher in each later record |
| `identity` | string or null | null in the first record. Later, the digest of the first record |
| `previous` | string or null | null in the first record. Later, the digest of the record before it |
| `keys` | array, 1 to 16 | `{"key_id", "suite", "public_key"}`, sorted by `key_id`, without duplicates |
| `threshold` | integer | 1 to the number of keys |
| `next` | object or null | `{"keys_digest", "threshold"}`, the commitment to the next key set. null ends key changes for good. The two thresholds together are at most 16, because the next record needs the signatures of both sets. The holder MUST check that this record will fit the size limit of WIR-047 |
| `nonce` | string | Identifier under WIR-010 |
| `issued_at` | string | Instant, not earlier than in the record before it |
| `signatures` | array | At least `threshold` valid signatures by distinct keys in `keys` |

A first record with an `identity` or a `previous`, and a later one without them, are refused with `BINDING_MISMATCH`. Two thresholds that together are above 16 are refused with `MALFORMED`.

The name of the identity is the digest text of its first record.

**WIR-018.** `keys_digest` is the digest of the record `{"type": "wwap.key-set", "version": 1, "keys": [...], "threshold": n}`. In it, `keys` has the same members and the same order as in the identity record that will show them: sorted by `key_id`, without duplicates. Only the digest is published. The holder SHOULD create the next keys at the same time as the current ones and keep them on separate, offline storage. With its identity keys the holder MUST keep a copy of all its identity records and of every delegation that has not expired. The keys alone show neither the name of the identity nor the `delegation_id` that a revocation needs.

### 5.2 Changing keys

**WIR-019.** A later record MUST carry the whole new key set, and `keys` and `threshold` MUST match the `next` commitment of the record before it. It MUST be signed by at least that threshold of the newly shown keys, and also by at least the threshold of the keys in the record before it. A signature by a key that is in both sets counts once in each. The holder SHOULD sign with every key of both sets that it still has, as far as they fit, because a partner may not implement every suite. A verifier MUST refuse a change that does not match the commitment, or that follows a record with `next` null, with `NOT_AUTHORIZED`, whoever signed it. It checks `sequence`, `identity`, `previous` and `issued_at` first, and refuses a gap, a wrong link or an instant before that of the earlier record with `BINDING_MISMATCH`.

A verifier can meet a later record that it cannot check to the end, because it does not implement the version, a critical extension, a digest algorithm or a suite. The replaced keys, which may be stolen, must not stay in force there. Every version of `wwap.identity` therefore keeps the encoding of section 3.1, the signed bytes of WIR-011 and the members `type`, `version`, `sequence`, `identity`, `previous` and `signatures` of version 1, and is signed by at least the threshold of the keys in the record before it. When these members link the record to the one before it and those signatures are good, the verifier MUST record that the earlier key state has ended. It compares `previous` only when it implements the algorithm. In a version that it does not implement it looks only at the signatures whose `key_id` is a key of the record before, and ignores the others, because the new keys sign too. In version 1 the commitment comes first: a record that does not match it ends nothing. One that matches it ends the earlier key state also when signatures are missing only because of an unknown suite, because nobody but the holder could show these keys. The verifier checks the link, in version 1 the commitment, and then the signatures. It names what it cannot check only when these are good, and otherwise the first fault.

The verifier then keeps the record, refuses it and every new statement of this identity with `UNSUPPORTED_RECORD`, `UNSUPPORTED_CRITICAL` or `UNSUPPORTED_SUITE`, whichever names what is missing, and tells its user that newer software is needed. This lasts until it has checked a record with that `sequence` to the end. A kept record proves a fork only to a verifier that can check it to the end. What the verifier had recorded before stays: it goes on with those operations, holds and debts, returns their records, and reports earlier statements as `as-of`.

The second set of signatures matters after the change. Without it, a thief who holds only the newest keys could issue a second version of the newest record with a commitment to keys of the thief's own. For the same reason, the holder destroys the old private keys when the new record is published, which means that it has given the record to every place from which its partners take its records. A threshold below the number of keys lets the identity survive the loss of one key.

**WIR-020.** Two valid records with the same `identity` and `sequence` and different digests are a fork of that identity. Copies that differ only in their signatures have the same digest and are the same record. A verifier that holds both MUST keep both as evidence, MUST refuse new statements that depend on that sequence or a later one with `IDENTITY_FORKED`, and MUST tell its user. It MUST NOT choose one by arrival time, length or popularity. A fork in the evidence of a message refuses only what depends on that identity. A person can repair trust only by a new introduction outside this protocol or under a recovery policy that both sides accepted earlier.

**WIR-021.** A verifier MUST check a statement that it receives for the first time against the newest identity record, delegations and revocations that it holds at that moment. An older key state applies only when the verifier itself, or a source that it accepts, recorded the digest of the statement while that state was current. An instant inside a statement is a claim by its signer and is never such a source, because a thief with old keys can write any instant. A receiver of a statement that has to last therefore records its digest and the time when it verified it.

A verifier MUST record durably the highest sequence it has verified for each identity and every verified revocation of a delegation that has not expired. It MUST NOT go back to an earlier state of either, including after restoring a backup or changing software. If it cannot exclude such a loss, it MUST report `as-of` (WIR-023) for a delegation and answer a record with the purpose `spend` with `BUSY` until it checks the delegation again with the identity. It puts a question with a new `nonce` and gets the answer. On the verifier's own clock the question MUST come at a later instant than the loss. The same instant does not count. No instant inside a record shows this.

A verifier can forget a revocation only when it holds every delegation that the revocation names and all of them have expired, or when a newer identity record has ended them. Without room for one more revocation of an identity it MUST NOT refuse or drop it silently. It then records durably the highest `identity_sequence` of all revocations that found no room. From then on the check of every delegation of this identity with this or a lower `identity_sequence` gives `as-of`, and a record with the purpose `spend` is refused with `NOT_AUTHORIZED`, also before `BUSY`. This lasts until the delegation ends, also when a newer identity record keeps it (WIR-023), because the revocation that is missing can name it. It never concerns a delegation with a higher `identity_sequence`. A revocation needs no room when every delegation that it names is named already by a stored revocation with the same or a higher `identity_sequence`. Without this rule, whoever has replaced identity keys could fill the room with revocations of one delegation. A verifier SHOULD have room for at least 16 revocations of each identity. This number is a choice and was not measured. A party that has held no record of an identity and has had no business with it for 400 days can forget its highest sequence too, and then treats it as one that it meets for the first time.

### 5.3 Working keys

**WIR-022.** A `wwap.delegation` record, version 1, lets a working key act for an identity. It has `delegation_id`, `identity`, `identity_sequence`, `key` (one key object), `purposes` (registered names, sorted), `limits`, `not_before`, `expires_at` and `signatures` by the identity's current threshold. It is checked with the keys of the identity record that its `identity_sequence` names. A receiver without that record refuses it with `BINDING_MISMATCH`, and a revocation in the same way. A period longer than 400 days of 86,400 seconds MUST be refused with `MALFORMED`, and so must one longer than 30 days when `purposes` contains `recover`. A working key MUST NOT sign a record for which the registry names no purpose: an identity record, a delegation or a revocation. For these it is not a key of the signer, so its signature is refused with `SIGNATURE_INVALID`. A verifier MUST refuse a statement by a working key outside the period of its delegation with `NOT_CURRENT`, and with `NOT_AUTHORIZED` when the delegation does not list the purpose, was revoked or was ended by a newer identity record. When several of these hold, the newer identity record counts first, then the period, the revocation and the purpose. The code is then the same after the verifier has forgotten the revocation. The purpose that each record type needs is in the record type registry.

`limits` is an array of `{"asset_id", "exponent", "record_keeper", "max_per_operation", "max_total"}`, and is empty when the key may not spend. `record_keeper` is an identity, or null for every record keeper. The array is sorted by `asset_id` and then by `record_keeper` with null first, without two entries for the same pair.

*Which entry applies.* The entry MUST have the `asset_id` and `exponent` of the price. Of those, the one that names the `record_keeper` of the quote applies, and otherwise the one with null. A debt that no `record_keeper` holds needs an entry with null. An amount of `"0"` needs no entry.

*One operation.* A provider MUST refuse an acceptance signed by a working key with `NOT_AUTHORIZED` when no entry applies, or when the `max_total` of the acceptance is above the `max_per_operation` of the entry.

*The total.* The `record_keeper` MUST refuse with `NOT_AUTHORIZED` to set an amount aside when the total would exceed `max_total` of the entry. A provider that is the `record_keeper` refuses the acceptance for this reason. The total is the price of the new operation plus, over all earlier operations of this key to which the same entry applied, `charged` less `returned` plus `still_chargeable`, or the price while no receipt exists. An operation that an allowance under WWAP Trade pays counts towards the total of the key that signed its acceptance, like every other. When the same key also signed the allowance, it counts once, with the ceiling. A record that several working keys signed counts for each of them with the whole amount, also when one of them signed the same bytes later, because each alone could have caused the payment. A later charge within an amount that was set aside MUST NOT be refused because of the total.

*Several delegations.* When one key has several current delegations of one identity, the lowest `max_per_operation` and the lowest `max_total` apply, and the operations under all of them count together. A holder that renews early SHOULD use a new key, and lowers a limit by a revocation and not by a second delegation.

*Other promises.* The same limits apply to every other record with the purpose `spend` in which the signer promises an amount or gives up a claim, such as a debt, a pledge, a trial or a consent to a set-off. A consent counts the sum of `reduce` over all entries that name the signer as creditor. A settlement by the caller of an order needs an entry whose `max_per_operation` is at least the released amount and adds nothing to the total, because the acceptance counted the amount. One by a payee counts `to_caller`. Whoever relies on such a record MUST check it against the limits, and refuses it with `NOT_AUTHORIZED` when no entry covers the amount.

*The caller's own software* MUST apply the same rules across all providers and record keepers, because none of them can see the others.

A thief who holds the working key does not run that software and can spend `max_total` of an entry with null once at every record keeper. A holder with money in several places therefore SHOULD use one entry for each of them.

**WIR-023.** A `wwap.revocation` record, version 1, has `identity`, `identity_sequence`, `delegation_ids` (sorted), `effective_at`, `reason` and `signatures` by the identity's current threshold. A revocation cannot be withdrawn. So that every receiver can read it, it always has version 1, and one with a critical extension is refused with `MALFORMED`. The holder SHOULD sign it with every key that it still has of the identity record that `identity_sequence` names. It applies only to delegations whose `identity_sequence` is not higher than its own, so replaced keys cannot stop later ones. It is checked with the keys of the identity record that its `identity_sequence` names, also when a newer record exists, because it can only take authority away. For each receiver it takes effect at the later of `effective_at` and the instant when that receiver first held it. It never cancels an acceptance that the provider had already decided at that instant, nor the charge for it. At a `record_keeper` that is not the provider, the instant that counts is the one when it set the amount aside. It MUST refuse with `NOT_AUTHORIZED` an acceptance that it first receives after the revocation took effect for it, whatever the provider states about its own decision. A newer identity record has effect in the same way. The holder sends a revocation or a new identity record in the `evidence` of a question under WIR-055, and the list shows that the receiver holds it.

An identity record ends every delegation made under a lower sequence, except those that it lists in the critical extension `keep-delegations/1`. The value of that extension is an array of digests of `wwap.delegation` records, sorted and without duplicates. Each later identity record lists again what it keeps, and what it does not list ends. A `delegation_id` is not enough, because the holder of old keys could sign another record with the same id. Every implementation of this document MUST implement this extension.

A receiver cannot know that no newer record exists. When it reports the check of a stored record, it gives one of three results. `current` means that every check passed and its identity records and revocations are as recent as its policy asks for this action. Age counts from the later of two instants on the receiver's clock. One is when it first held a record of this identity. The other, if any, is when it asked the most recent question about newer records that a source it accepts has answered. The wait for the answer counts towards the age. An unsolicited record never makes the information more recent. `as-of` means that every check passed with older information, and the report states its time. `refused` comes with an error code. A service that cannot be reached never turns `as-of` into `refused`, and `as-of` is never shown as `current`.

### 5.4 Evidence that travels with a record

**WIR-024.** A sender supplies what the receiver needs to check its signatures, so that no lookup service is required. `evidence` is the object `{"identity_records", "delegations", "revocations"}`, each an array of records. All three members are required, an array can be empty, and the records can belong to several identities. The identity records of one identity stand together in order of `sequence` and start with the first record, or with a later one that is at most one above the highest that the receiver has confirmed. A receiver MUST refuse a message that carries evidence which does not verify. It MUST use every newer identity record and revocation that it already holds, even when the sender leaves it out. Evidence that ends below the highest sequence that it has confirmed, or that repeats records that it holds, is therefore not a fault. Another order, or the same record twice, is refused with `MALFORMED`, and a gap, also before the first record, with `BINDING_MISMATCH`. Two different records with one `sequence` can stand side by side, and prove a fork (WIR-020). A history that does not fit into one message is sent before it, in parts, as the evidence of a lookup. If neither the evidence nor its own store has an identity record of the signer, the receiver MUST refuse with `BINDING_MISMATCH`.

## 6. Manifest and profile selection

**WIR-025.** A provider publishes a signed `wwap.manifest` record, version 1. Anyone MAY read it without authentication.

| Member | Rule |
| --- | --- |
| `issuer` | Identity name |
| `identity_records` | The identity's records from sequence 0 to the current one, in order |
| `delegations` | Current delegations used by this provider |
| `revocations` | Every revocation of a delegation that has not expired |
| `revision` | String counter, not greater than the number of seconds from 1970-01-01T00:00:00Z to `issued_at`. A higher one is refused with `MALFORMED`, so that a stolen key cannot use up all numbers. An issuer SHOULD use exactly this number of seconds, so that it never repeats a revision after it restored a backup. A receiver MUST refuse a lower one than it has verified with `NOT_CURRENT`. Two manifests with the same revision and different digests prove that the issuer contradicted itself. The receiver keeps both, refuses the second with `NOT_CURRENT`, tells its user and starts no new purchase until it has verified a higher revision. Accepted operations continue |
| `issued_at`, `expires_at` | At most 90 days apart. A longer period is refused with `MALFORMED` |
| `profiles` | Exact profile identifiers that the provider implements, sorted |
| `services` | Array of service entries, see WIR-026 |
| `endpoints` | Object from registered binding name to a list of locators, the preferred one first. A locator is `https://host[:port]` for `https`, `wss://host[:port]` for `frame-websocket` and `tls://host[:port]` for `frame-stream`, without a path. The paths of section 9 and of the bindings registry follow it |
| `suites` | Signature suites and digest algorithms that the provider accepts for new statements, sorted. A list without a digest algorithm means `shake256-512` alone. The caller chooses from this signed list, never on the word of an unsigned error |
| `limits` | `max_body_bytes`, at least 1,048,576, and `max_operation_seconds`, the longest `deliver_within_seconds` that the provider quotes |
| `assets` | Asset identifiers and exponents that the provider accepts. A `service_id` or `asset_id` that occurs twice is refused with `MALFORMED` |
| `payment` | How the provider can be paid: 1 to 32 different objects `{"rail", "record_keeper"}`, the preferred one first. A provider without any price lists the rail `none` with itself |

A party that keeps balances for the rail `prepaid` or `clearing` has a service with the `service_id` `account` and the kind `action`. Its description states how money comes in, what WIR-059 asks for about money that can be taken back, how its owner takes out the free part, how long this takes at most, every fee, and what happens to the balance when the owner has lost its keys. A manifest without this service is valid, and the software of the caller shows that these terms are missing.

**WIR-026.** A service entry has `service_id`, `kind` (a registered name such as `answer`), `title`, `description`, `input_types`, `output_types`, `rights` (what the caller may do with the result, registered names), an optional `price_hint` and an optional `extensions` object under WIR-004. A hint is not an offer.

**WIR-027.** A profile identifier is compared byte by byte and ends with a solidus and one version number, `/[1-9][0-9]*`. Another form, such as `latest` or a range, is refused with `MALFORMED`. A caller sends `required_profiles` and `optional_profiles` in its request. A provider that does not support every required profile MUST refuse with `UNSUPPORTED_PROFILE`, list the missing ones and create no obligation. The quote carries `selected_profiles`. A caller MUST refuse a quote that omits a required profile or adds one that it did not list.

The records of one operation use only the record versions and critical extensions of version 1 of these documents, unless the quote carries the extension or a selected profile names the other one. A receipt that the caller cannot read would keep its money set aside.

## 7. One exchange

```
caller                                         provider
  | read manifest --------------------------------> |
  | request  ------------------------------------>  |  no obligation yet
  | <-------------------------------------- quote   |  provider bound until expiry
  | store operation key, acceptance and limit       |
  | acceptance ---------------------------------->  |  decided once, stored, then acted on
  | <------------------- pending, answer or refusal |
  | <------------------------------------- receipt  |
  | reply lost? lookup by the same operation key    |
```

### 7.1 Request

**WIR-028.** A `wwap.request` record, version 1, has `request_id`, `caller`, `audience` (the provider), `service_id`, `input` (`{"media_type", "size", "digest"}`), `usage` (what the caller wants to do with the result, registered names, sorted), `payment` (what the caller can pay with, in the form of the manifest, from 0 to 32 pairs), `required_profiles`, `optional_profiles`, `issued_at`, `expires_at` and signatures. Media types are compared byte by byte. The input bytes travel beside the record. A provider MUST check them against `digest` and `size` before use. It MUST refuse another audience, a `service_id` or media type that it does not offer, and input bytes that do not match with `BINDING_MISMATCH`, and a use that it does not offer with `USE_NOT_OFFERED`. It uses `NOT_AVAILABLE` when it cannot supply the service or goods now and a short wait would not help. A request creates no obligation and MAY be answered with a quote, a refusal or nothing.

An empty `payment` array leaves the choice of payment open. A free service needs no common pair. This includes every service of a provider whose manifest lists only the rail `none`. When the service has a price and the request lists any pairs, the request and the manifest MUST have a pair in common with a rail other than `none`. Both `rail` and `record_keeper` must match in the same pair. Without such a pair the provider refuses with `NOT_AVAILABLE`.

### 7.2 Quote

**WIR-029.** A `wwap.quote` record, version 1, has `quote_id`, `issuer`, `caller`, `request_digest`, `service_id`, `terms`, `price` (money), `rail` (registered name of the payment method, or `none`), `record_keeper` (the identity that keeps the payment record, which can be the provider), `selected_profiles`, `issued_at`, `expires_at` and signatures. The price is the most that the caller can be charged for this operation, including every fee. A quote for a free service has amount `"0"`. The price of rail `none` MUST be `"0"`. The registry entry of the rail says who the `record_keeper` is. When the request names pairs in `payment`, `rail` and `record_keeper` MUST be one of them, unless the rail is `none`. A quote can outlast the request. It lasts at most 90 days. The provider keeps each signed quote until it expires.

A purchase paid from a book under [WWAP Ledger, section 12](ledger.md#12-a-record-keeper-that-uses-a-book) uses the existing rail `clearing`. The manifest and the request use the ordinary payment pair. The quote names a writer as `record_keeper` and carries the critical extension `book/1` (LDG-031). A caller that does not understand it MUST refuse with `UNSUPPORTED_CRITICAL`. The caller checks the book before it moves any money and again before it accepts (LDG-064). A transfer into the caller's account does not pay for an answer.

A quote binds its issuer. The provider MUST accept an acceptance that passes every check of WIR-033. A provider that sells limited stock or capacity sets it aside before it signs the quote, counts each unit once and frees it when the quote expires without an acceptance. A provider that does not set it aside says so in the critical extension `subject-to-availability/1`, whose value is `true`, and only then may it decline a valid acceptance.

A change of keys does not end a quote. After a revocation or a new identity record, a holder can send a quote, an order, a consent or terms back to the issuer with Submit (WIR-043). The issuer MUST sign it again with a current key and return it when it is inside its period, stands in the issuer's own records and was not withdrawn. The digest stays the same. A record that the issuer does not know is refused with `BINDING_MISMATCH`, an expired quote with `QUOTE_EXPIRED`, and another record that has expired or was withdrawn with `NOT_CURRENT`.

**WIR-030.** `terms` states in the quote itself: `rights`, the granted uses, which MUST include every use in the request; `deliver_within_seconds`, see WIR-034; `retain_seconds`, how long the provider keeps the result available for recovery, at least 86,400 when the price is above zero (`MALFORMED` if less); `refund`, the name of one refund rule; `documents`, further terms as an array of `{"title", "content"}` sorted by the digest in `content`, which can be empty; and `payees`, each with `identity`, `role` and `amount`, whose amounts MUST add up to the price exactly. A use grants only what its registry entry says, and no use includes another. The reply with the quote MUST contain the bytes of every listed document in `objects` (WIR-043). For a quote with the extension `order/1` it also contains the order in `with` and the bytes of its `goods` in `objects`. A reply that lacks any of these is refused with `BINDING_MISMATCH`. The documents of a quote and the `goods` of its order together have at most 2,097,152 bytes. More is refused with `MALFORMED`. A provider MUST NOT make a quote whose reply does not fit the limit of WIR-047. A longer text is named by its digest inside a document. Before it accepts, the caller MUST hold the bytes, and it keeps them. If a document contradicts a member of the quote, the member applies.

**WIR-050.** Before it stores an acceptance, the caller MUST check that the quote is inside its period, that its `issuer` is the `audience` of the request, that `caller`, `service_id` and `request_digest` match that request, that the rights include every requested use, that the selected profiles obey WIR-027, that the price and `record_keeper` fit the rail and the pairs of the request, and that the payee amounts add up to the price. It refuses an expired quote with `QUOTE_EXPIRED`, one that starts too late with `NOT_CURRENT`, a wrong selection of profiles with `UNSUPPORTED_PROFILE`, an asset or exponent that is not in the manifest with `ASSET_MISMATCH`, and another fault of this list with `BINDING_MISMATCH`. When the `record_keeper` is not the issuer, the caller MUST also hold a verified manifest of the `record_keeper` with an endpoint. Otherwise it could not reach the only party that can release the money.

An operation, answer or receipt counts only when its `operation_key` matches the stored key, its `acceptance_digest` names the stored acceptance (WIR-013), it names this caller, its `issuer` is the provider or, where WIR-036 and WIR-041 say so, the `record_keeper`, and the content bytes match `size` and `digest` in the answer. An answer also needs an operation in state `ready` whose `answer_digest` is the digest of that answer. A receipt of the `record_keeper` that shows a charge and has this digest in `answer_digest` is enough too, because the provider can disappear after the charge. The caller then has the two from different replies, because no reply holds them without the operation (WIR-043). The caller treats anything else as an unreadable reply under WIR-037.

### 7.3 Acceptance

**WIR-031.** A `wwap.acceptance` record, version 1, has `operation_key`, `caller`, `audience`, `quote_digest`, `max_total` (money), `issued_at`, `expires_at` and signatures. `operation_key` is an identifier under WIR-010. `audience` is the `issuer` of the quote. `max_total` MUST have the asset and exponent of the price and MUST NOT be lower than it. `expires_at` MUST NOT be later than that of the quote.

**WIR-032.** Before it first sends an acceptance, the caller MUST store durably the operation key, the exact bytes it will send and the amount it sets aside, which is `max_total`. Software that decides about spending MUST be separate from any language model whose output it acts on. The model can propose. It never holds a key and never raises a limit.

When the loss of one computer or one host would also lose this store, the operation key, the acceptance digest, the provider and the `record_keeper` with an address of each, and the amount set aside MUST also be stored, before the acceptance is sent, where the owner can read them without that computer or host. Software that cannot do this MUST tell the owner before its first use.

**WIR-033.** The provider MUST decide each acceptance once.

1. It verifies the signatures, the delegation and the revocations. For an acceptance whose digest is already recorded, it uses the keys and the delegation that were current when it was decided. A message that fails here, or whose evidence is incomplete, is answered with an error. It is not a decision and MUST NOT write or change anything for that operation. Otherwise a spoiled copy could block the genuine one.
2. If the scope `(provider identity, caller identity, operation_key)` is already recorded, the same acceptance (WIR-013) returns the recorded outcome without a new check of expiry, price or limits, and another acceptance is refused with `OPERATION_KEY_CONFLICT` and changes nothing.
3. A quote can be accepted once. If an operation that was not refused exists for the same quote, the provider MUST refuse with `OPERATION_KEY_CONFLICT` and put the original key in `operation_key` of the error. It shows that key only to the caller of the quote, and refuses anyone else with `BINDING_MISMATCH`.
4. In one durable step it checks the quote, caller, audience, price, limits, purpose and expiry, and records the decision. When the provider is the `record_keeper`, the same step sets the price aside from the balance of the caller, and an acceptance that the balance does not cover is refused with `FUNDS_NOT_AVAILABLE`. When another party is the `record_keeper`, the provider SHOULD NOT begin the work until it holds a receipt from that party for this acceptance with `still_chargeable` equal to the price. The caller sends this receipt in `with` beside the acceptance, and a provider that misses it asks for it with a lookup (WIR-038).

The codes of step 4 are `BINDING_MISMATCH` for an unknown quote, a wrong caller or audience or an acceptance that ends after its quote, `ASSET_MISMATCH`, `LIMIT_TOO_LOW`, `NOT_AUTHORIZED` and `NOT_CURRENT` for an expired acceptance. A failed check records nothing, so the caller can correct the acceptance and use the same operation key, and it frees nothing. The state `refused` is recorded only after a close, or when a provider that may decline does so, and is always returned as a signed operation. The provider MUST NOT begin a charge or a delivery before the decision is durable. It MAY answer a repeated acceptance with the operation record alone, because someone else could hold a copy of the acceptance. The caller then uses a lookup.

**WIR-053.** The provider MUST keep the scope, the quote, the acceptance with the signatures that it checked, for an order also the order and its consents, the digest of the delegation that was used, the last operation record and the receipt of every accepted operation for as long as it uses its identity. Only the content can be deleted, after `retain_seconds`, and in state `failed` at once. When an operation has been final for 400 days, the provider MAY delete the answer record and its own signatures. It keeps every other member of the last operation record and the last receipt, and signs the same records again when it is asked, so their digests do not change. The reply then has null for the answer. It MUST NOT report `OPERATION_NOT_FOUND` or `refused` for an operation that it once accepted.

After restoring a backup or losing decisions, the provider still returns any decision it has for the same acceptance (WIR-033). For a new decision the quote's `issued_at` MUST be later than the restore or loss. If it is earlier or equal, the provider MUST answer `QUOTE_EXPIRED`, even after it rebuilds its records. Within the same second it cannot tell which came first.

Until it has rebuilt the missing decisions from its payment records or the lists of its record keepers (WIR-055), it MUST answer `BUSY` to every question of WIR-055 and to a lookup or close for a scope it cannot find.

A `record_keeper` keeps the same records for every amount it set aside. If it loses them, it has no second source. It MUST keep a note of the number and digest of its last change outside both the storage and the backup of these records.

- Before the first change, write the first note while the place for it is empty.
- After each change the keeper MUST durably replace the note **before replying**. It may do so only if the note still matches the last one this copy wrote. Check and replace in one step or under a lock at the place that holds the note.
- If the outcome is uncertain, keep the change pending. Confirmation that the new note is durable counts as success. If the place still holds the previous note, retry the same replacement.
- If the check shows a different note, undo the change. Stop as for a newer note in the table below.

At every start, compare the stored note with this copy’s own notes.

| Note | What the record keeper does |
| --- | --- |
| Matches its own note for the last change | Continue. |
| Matches an earlier note of its own | The copy stopped between a change and its note. Write the note for the last change and continue. |
| Newer, missing or not one of its own | Stop as described below. |

While stopped, the record keeper MUST NOT sign a new receipt, hold or charge. It MUST answer `BUSY` to every acceptance with a price, every answer, every other record that moves money, every question of WIR-055 and any lookup or close for an operation it cannot find. For a lookup or close naming an operation it can find, it returns the newest record whose note it had written and changes nothing. This lasts until it holds the missing records again or the next paragraphs let it go on.

Records that are gone for good can come back from the other parties. The issuer publishes a new manifest with the extension `records-lost/1`, whose value is the instant after which its records are incomplete. Each party then sends it, with Submit, the latest operation, receipt, hold and list that it holds from this issuer, and in `with` the quote, the acceptance and its own signed `wwap.lookup` for the operation, which shows who sends them. An operation that names a receipt counts as shown only with that receipt. A party that holds no record of the issuer sends this lookup with the quote and the acceptance. The issuer checks its own signature and takes what it signed as its own record. As soon as every party of an operation has done this, the issuer goes on with that operation. When 90 days have passed since that manifest, the issuer MAY go on. It then treats what nobody has shown as not accepted, and it stays bound by every record of its own that is shown later. All this time a provider can issue and accept new quotes under its own identity when the price is zero or another party keeps the payment record. As a `record_keeper` it answers an acceptance with a price with `BUSY` and takes new money only under a new identity, until the 90 days are over or its records are complete.

More can have happened than a backup shows. An operation that the backup holds as open waits like a missing one, also when its price is zero or another party keeps the payment record. The provider MUST NOT do its work again or sign a new state, answer, receipt or charge for it until the parties have shown what they hold, its records are complete or the 90 days are over. One that nobody has shown by then was accepted all the same. It goes on under WIR-034, so it ends in `failed` when its delivery time has passed. The same waiting holds for a final operation with a price whose payment record the provider keeps itself, so it signs no refund for it before that. What it decided after the restore goes on. A lookup and a close still show the stored records of the backup, and the same record signed again (WIR-038) is not new. A caller that holds a later record than the one shown sends it, and the provider takes it as its own.

When another party is the `record_keeper`, the provider MUST ask it for its newest receipt before it charges or returns money for an operation that it decided before the loss, and it waits while that party is silent. Otherwise the same refund could go back twice.

### 7.4 Outcome

**WIR-034.** A `wwap.operation` record, version 1, reports the state of an operation. It has `operation_id`, `operation_key`, `issuer`, `caller`, `acceptance_digest`, `state`, `revision`, `recorded_at`, `answer_digest` (or null), `receipt_digest` (or null), `code` (or null) and signatures.

| State | Meaning | Can change to |
| --- | --- | --- |
| `accepted` | Decision recorded. Work or payment can be in progress | `ready`, `failed`, `unknown` |
| `unknown` | The provider is waiting for the outcome of an effect that it does not control | `ready`, `failed` |
| `ready` | The answer is stored and can be fetched. Everything that will be charged has been charged | Nothing |
| `failed` | No answer will be delivered. The receipt states what was charged and returned | Nothing |
| `refused` | Never accepted. Nothing was charged or will be | Nothing |

A provider MUST NOT report `failed` or `refused` while any charge for the operation can still occur. The order is: store the answer, charge, record `ready`, send the answer. If the charge is refused, the content is not sent. The operation ends in `failed`, with another `record_keeper` as soon as the provider holds its signed refusal. The provider also MUST NOT report `failed` or `refused` while a party that it engaged for this operation can still perform it, hold capacity for it or charge the caller. Until each of them has closed its part, the state is `unknown`.

When the price is above zero, an operation in state `ready` or `failed` MUST have a `receipt_digest`, the provider MUST return that receipt with it, and the receipt MUST have `still_chargeable` zero. A provider waiting for the receipt reports `unknown`. Before reporting `ready`, the provider MUST check that this receipt names the answer in `answer_digest` and that the payees meet WIR-036, even when `charge/1` reduces the charge to zero. There are two exceptions when another party is the `record_keeper`. If the provider has never sent it the answer, nothing can be charged without the provider. It can then report `failed` with `receipt_digest` null. After that it MUST NOT send the answer. It sends this record to the `record_keeper`, which frees the amount. If the provider has sent the answer, a `wwap.operation` in state `refused` that the `record_keeper` signed for this acceptance has the effect of a receipt with nothing chargeable. The provider can then report `failed` with `receipt_digest` null too.

`deliver_within_seconds` runs from the `recorded_at` of the first `accepted` record of the operation, which MUST NOT be later than the `expires_at` of the acceptance. If the answer is not stored when that time has passed, the provider MUST NOT begin a charge. This also holds when another party is the `record_keeper`, and no pause of that party moves this time. An answer whose `issued_at` is not before its end and that asks for more than zero proves that the provider broke this rule, together with the first `accepted` record. The provider MUST record the operation as `failed`, or as `unknown` while an earlier charge, the part of an engaged party or the outcome of an effect is still open, no later than its reply to the next lookup or close. From the end of that time on, the operation counts as being in that state also before a record says so. If no charge is open, a provider that is the `record_keeper` returns with either state a receipt whose `still_chargeable` is zero, so the caller does not wait for the other party. A `record_keeper` that is not the provider counts this time from the `expires_at` of the acceptance, and WIR-057 can move its end. It MUST refuse with `NOT_AUTHORIZED` a charge that it first receives after this time, or for which it set nothing aside.

In state `unknown` the provider can still deliver an answer that it stored later, when nothing is charged for it, so that the caller learns what took place. The state is then `ready`. When another party is the `record_keeper`, this answer has `charge/1` with `"0"` for each payee. If its own time has passed too, the next paragraph applies.

An answer can reach another `record_keeper` too late, also one that was stored in time, for example after a long outage of the provider. The time there ends at the `charge-until/1` of the newest receipt when that is there (WIR-057), and otherwise `deliver_within_seconds` after the `expires_at` of the acceptance. The error with which that party refuses the charge proves nothing and changes no state. The provider then asks it with a lookup for the signed refusal (WIR-054). When it holds this refusal and no receipt that shows a charge, nobody can charge any more. The operation ends in `failed`, and the provider deletes the content.

The first `revision` of an operation is `"1"`, and each new record of it adds one. A new record can repeat the state, and a caller that missed records accepts any state that the table allows in one or more steps. `answer_digest` is null except in state `ready`, and `code` is null in state `accepted` and `ready`. Otherwise it can be a name from the outcome code registry that explains the state. The state alone decides what the caller may do. Two records by one issuer for the same operation that have the same `revision` and different digests, or that show a change which the table does not allow, prove that the issuer contradicted itself. Two records in state `refused` for one acceptance digest do not. The holder MUST keep both and MUST tell its user. The issuer is bound by the one after which less is charged. The books of the caller follow WIR-041. After a signed `failed` or `refused`, everything charged for that operation MUST be returned by a new revision of the receipt. When another party is the `record_keeper`, the provider orders this return there with a `wwap.payment` record (TRD-042 in WWAP Trade).

The provider owes the same when a receipt shows a charge, the delivery time has passed, and it does not answer a lookup with `ready` and the content. This debt needs no signed `failed`, because the only party that could sign it is the one that owes the money.

**WIR-035.** A `wwap.answer` record, version 1, has `operation_key`, `issuer`, `audience`, `acceptance_digest`, `content` (`{"media_type", "size", "digest"}`), `sources` (each with `digest`, `title` and a `role` from the payee roles), `limits` (what the answer does not establish), `issued_at` and signatures. Before storing the answer, the provider MUST check its own identity as `issuer`, the caller as `audience`, the `operation_key` and the reference to the acceptance (WIR-013). A mismatch is `BINDING_MISMATCH` and leaves the operation unchanged. The provider MUST store the answer durably before it charges and MUST NOT charge twice for sending it again. The content is at most 2,097,152 bytes, so that every reply fits the limit of WIR-047 together with its records and evidence. An answer that states more is refused with `MALFORMED`. If the result is larger, the provider MUST NOT charge and MUST record the operation as `failed`. A larger result is offered as a list of digests, with the parts beside it or as answers of their own. `retain_seconds` runs from the `recorded_at` of state `ready`. During that time the provider MUST return, on every lookup, content that matches the answer. If it cannot, everything charged MUST be returned by a new revision of the receipt, whatever the refund rule says. The rights in the accepted quote apply to the answer, and nothing in the answer narrows them.

**WIR-036.** A `wwap.receipt` record, version 1, has `receipt_id`, `revision`, `previous` (digest or null), `issuer`, `caller`, `provider`, `operation_key`, `acceptance_digest`, `answer_digest` (or null), `rail`, `charged` (money), `returned` (money), `still_chargeable` (money), `payees` (as in the terms, with what each received), `status`, `recorded_at` and signatures. `status` is `booked` when the issuer has recorded the payment, `settled` when it is final under the rules of the rail, and `reversed` exactly when `charged` is above zero and `returned` equals it. `charged` is the total ever charged and `returned` the total ever returned. The first `revision` is `"1"` with `previous` null. A correction has the same `receipt_id`, a `revision` one higher and the digest of the receipt before it in `previous`. The amounts of `payees` are what each payee received before returns, and MUST add up to `charged`. Add the rows for each pair of `identity` and `role`, in any order. Each pair MUST occur in the quote. Its sum MUST NOT exceed that pair’s total in the quote or the lower total in `charge/1` of the answer the receipt names. Zero amounts may be omitted. `returned` MUST NOT exceed `charged`, and `charged` plus `still_chargeable` MUST NOT exceed the price. From one revision to the next, `charged` and `returned` MUST NOT fall, and `charged` plus `still_chargeable` MUST NOT rise. A caller MUST refuse a revision that breaks this rule and keep it as evidence. When `still_chargeable` is zero, no later charge for the operation is valid. The issuer MUST be the `record_keeper` of the quote, `provider` its `issuer`, and `rail` the same as there.

The provider owes the caller everything that has to be returned, including a share that another payee already received. The `record_keeper` MUST NOT take that share from the other payee, unless that payee agreed to it in a signed record before the sale. If a rail reinstates a charge that a receipt shows as returned, the receipt does not change. The amount is a new debt of the caller, and the provider states it in a separate record that names the receipt.

When the rules of the rail say how long a `booked` payment can be reversed, the receipt carries the extension `reversible-until/1` with the instant from which nobody can do so any more. A receipt says what its issuer recorded. It does not prove that money reached a bank or that a rail cannot reverse it. When the rail of the receipt takes the payment back, the amount counts as `returned`, up to `charged`. Money that a bank takes back from the balance behind a payment is another matter (WIR-059) and changes no receipt.

**WIR-059.** A bank or another rail can take back a payment into a balance weeks after it came. The party that keeps the balance fixes before that who carries the loss: until the payment is final, this balance and then the party itself. After that the party alone. Nobody else owes anything for it. But when this party fails, everybody who has money there can lose it (section 9 of [WWAP Trade](trade.md)).

Who saw money come from outside signs a `wwap.paid-in` record, version 1. Who saw it leave signs a `wwap.paid-out` record, version 1. Both have the purpose `cosign`. A party without a book signs them itself. For a book, its witnesses do (LDG-053 in [WWAP Ledger](ledger.md)). The owner gets them with the list of WIR-055.

| Member | `wwap.paid-in` | `wwap.paid-out` |
| --- | --- | --- |
| `issuer`, `issued_at`, `signatures` | Who saw it, and when it signed | The same |
| `book` | null, or the book that gets the money | null, or the book that it left |
| `name` | `outside:`, the account outside that received the money, `/`, and the reference that the rail gave to this payment, exactly as the rail writes it | The same for the payment back or out. It is another payment, with a reference of its own |
| `account` | The identity that owns the balance. In a book also `missing`, or `book:` and a name. Both are refused with `BINDING_MISMATCH` when `book` is null | The account of the record in `for`. For an order this is its `issuer`. `missing` when `for` is null |
| `amount` | Money above zero | Money above zero |
| `for` | Not there | The digest of the `wwap.paid-in` that was taken back, or of the `wwap.payment` that ordered the money out. null for any other loss of a book (LDG-055). `for` and `account` that do not fit each other are refused with `BINDING_MISMATCH` |
| `rule` | 1 to 200 characters: the rule of the rail behind `reversible_until` | 1 to 200 characters: the rule, and the reason that the rail gave |
| `reversible_until` | The instant from which this rule lets nobody take the payment back. For a payment that is final already, the instant when it became final. null when the rule names no end | Not there |

In `name`, the account has 1 to 64 printable ASCII characters without a space and `/`, and the reference 1 to 135 printable ASCII characters. `reversible_until` follows from the rule and never from what usually happens. The date binds the party for which it was signed, also when it was wrong.

- The service `account` of the party states for each way in: by which rule and until when a payment can be taken back, whether the money waits until then or can be used before and up to which amount, the smallest payment, how an owner has money that waits sent back to where it came from, and how soon the party replaces money that it then lacks. It also states that a payment taken back in time lowers this balance now and from later money.
- Money that waits pays for nothing and is not in `balances`. It becomes free at `reversible_until`, or before that when the party lets it be used. From then on it is like any other money, and the party carries the risk.
- A return is in time when its `wwap.paid-out` has an `issued_at` before `reversible_until`, or when the rule names no end. Up to what is left of the payment, the part that still waits goes down first, and then the free part of this balance, but not below zero. The owner owes the rest to the party, which MAY take it from money that becomes free in this balance later.
- A later return, and what is above that rest of the payment, is the loss of the party. This balance does not change, and the owner owes nothing for it under this document.
- Nothing else changes. Because of a return the party MUST NOT change, delay or refuse a receipt, an amount set aside, a result, a payment to somebody else or another balance. There is one exception: an amount that the same owner set aside to take out (TRD-050 in WWAP Trade) and that the party has not sent. The party SHOULD refuse that payment first, and then enter the return.
- A receipt for a purchase from this balance does not carry `reversible-until/1` because of a payment into the balance, and what a payee received is not marked.

Check the `name` of a return first. The same return again changes nothing. If the name was used for different content, refuse the return with `OPERATION_KEY_CONFLICT`. If the name is new and the payment unknown, refuse it with `BINDING_MISMATCH`.

Before an owner pays in, software MUST show when the money becomes free, and that money whose rule names no end may never become free. It shows which part of the balance can still be taken back and until when, and never adds money that waits to the money that can be spent. In a book, LDG-053 to LDG-056 give the exact entries, and the state of the book decides whether a payment is final there.

## 8. Lost replies

**WIR-037.** Only a success body of section 9 tells the caller what became of an acceptance. After a timeout, a broken connection or any other reply, also an error with a registered code, the caller MUST treat the outcome as unknown and keep the amount set aside. An error can say why the provider stopped, but a provider or a machine in front of it can send one after the acceptance took effect. The caller MUST NOT create a new operation for the same need until it holds a record that settles the first one under WIR-041, and it gets one by a lookup or a close, unless its owner accepts that both can succeed and its limits cover both amounts. The software shows both amounts first and never decides this on its own.

**WIR-038.** The caller recovers in this order. It sends a signed `wwap.lookup` record, version 1, with `caller`, `audience`, `operation_key`, `acceptance_digest`, `nonce` and `issued_at`. Each lookup, including one sent after `BUSY` or a lost reply, has a new `nonce` and `issued_at`. The provider stores the nonces of each caller, and only after it has verified the signature. It MUST refuse a lookup whose `issued_at` is more than 300 seconds from its own clock, or whose `nonce` it has already seen from that caller in that period, with `NOT_CURRENT`, and puts its own time in `provider_time` of the error. The caller MAY use that time for `issued_at` in a new lookup, and for nothing else. The provider MUST answer the authenticated caller of that operation with the `wwap.operation` record, with the receipt when it exists, and in state `ready`, and in no other state, with the answer and its content. An answer that is stored but not yet charged is not shown. A lookup or close whose `acceptance_digest` does not match the recorded acceptance (WIR-013) is refused with `OPERATION_KEY_CONFLICT`. After `retain_seconds` the provider still returns the operation, the answer record and the receipt, with `content` null. After a change of its keys, a party signs its stored operation, answer, receipt or hold again with its current keys before it returns it, and the caller can sign the same acceptance again. The records and their digests stay the same. If the provider reports `OPERATION_NOT_FOUND`, the caller MAY send the identical acceptance bytes again before its expiry.

The reply to a lookup returns the quote and the acceptance in `with`. Until the operation is final it also returns the bytes of the documents in `objects`. Each party returns what it holds. The provider keeps both papers for every operation it accepted (WIR-053). For `refused`, `with` can be empty. A close can arrive before the acceptance (WIR-040). Only the evidence in WIR-041 frees an amount. A `record_keeper` MUST NOT refuse an acceptance because the bytes of a document are missing. The same record serves the other parties. The caller and the provider can send it to the `record_keeper`, and so can everyone whom an order under WWAP Trade names. Whoever asks names itself as `caller` and the receiver as `audience`, and the receiver finds the operation by `acceptance_digest`. It returns the receipt and its own signed refusal, as far as they exist, and never the answer or its content. For anybody else, and when it has no operation with this `acceptance_digest`, the reply is `OPERATION_NOT_FOUND`, also when it knows the operation key.

**WIR-039.** `OPERATION_NOT_FOUND` says that the provider had no record at that moment. It is not a refusal and frees nothing, because the first message can still arrive.

**WIR-040.** The caller closes an operation that it no longer wants by sending a signed `wwap.close` record, version 1, with `caller`, `audience`, `operation_key`, `acceptance_digest`, `nonce` and `issued_at`. It can arrive before the acceptance. If the acceptance was never decided, the provider MUST durably record a refusal for that scope, so that a late acceptance can no longer take effect, and return the operation in state `refused`. If it was already decided, the provider returns the current state and the operation continues under its terms.

The reply to a close contains the operation record and the receipt, and never the answer or its content, because anyone can hold a copy of the close. The caller fetches those with a lookup. The provider acts on a close of any age, because repeating it changes nothing. If every quote that the provider issued to that caller expired more than 600 seconds ago, no acceptance from it can take effect, so the provider returns `refused` and need not store anything. Otherwise it keeps the refusal until 600 seconds after the last of those quotes has expired. Two clocks that each keep WIR-009 can differ by that much, and a refusal must also hold at the slower one. WIR-053 comes first for an operation that was once accepted.

**WIR-041.** Only the `record_keeper` of the quote can release an amount that the caller set aside, because it is the party that would book the charge. The caller frees the amount only when it holds a verified record for the same acceptance (WIR-013) whose `issuer` is that `record_keeper`: a `wwap.operation` in state `refused`, or a receipt. After a receipt, `charged` less `returned` is spent, `still_chargeable` stays set aside, and the rest is free. A refusal by a provider that is not the `record_keeper` frees nothing. Neither do the caller's own timer, a transport error or an expired acceptance. When the price is zero, a final state from the provider frees the amount without a receipt.

For a quote with `book/1`, only a statement proved by the book under LDG-032 counts as the record keeper's decision. A different writer can return the proof. The statement still names the keeper in the quote. A transfer, a writer's signature by itself or a missing proof frees nothing.

When another party is the `record_keeper`, the caller sends it the acceptance with Submit, and the quote in `with`, before it sends the acceptance to the provider. The `record_keeper` sets the price aside once and returns a receipt with `still_chargeable` equal to the price. It charges when the provider sends the signed `wwap.answer`, never before it holds that answer, and at most once for each provider, caller and operation key. It charges the whole price, unless the answer has the critical extension `charge/1`: an array with one amount for each payee of the quote, in the same order and never above the amount there. Then it charges these amounts and frees the rest in the same receipt. Another number of amounts, or one above the quote, is refused with `BINDING_MISMATCH`. Every implementation of this document MUST implement `charge/1`, and it applies in the same way when the provider is the `record_keeper`. An answer for another acceptance digest than the one that is recorded for this provider, caller and operation key is refused with `OPERATION_KEY_CONFLICT`.

When the `record_keeper` accepts an answer for a quote with a price above zero, its receipt MUST name the answer in `answer_digest`, even when `charge/1` asks for zero. When it frees the amount without accepting an answer, `answer_digest` MUST be null. If the provider has asked for zero and holds only this release, it reports `unknown`, keeps the answer private and asks for the signed refusal with a lookup (WIR-054).

The `record_keeper` MUST refuse a quote or an order that names another `record_keeper` with `BINDING_MISMATCH`. Before it sets an amount aside it also applies steps 1 to 4 of WIR-033 with the same codes: one acceptance for each provider, caller and operation key, one operation for each quote, and `FUNDS_NOT_AVAILABLE` when the balance of the caller does not cover the price. By its own clock it refuses an expired acceptance with `NOT_CURRENT`. This covers an expired quote, because an acceptance never lasts longer than its quote. It applies the rules of every critical extension of the quote. A caller whose acceptance is set aside there and has to be corrected closes the operation and uses a new key.

The same answer sent again gets the current receipt, also after the delivery time, so a provider that lost a reply asks again in the same way. The answer does not prove that the caller can open the content, so a larger purchase SHOULD use an order with someone who confirms the delivery.

A receipt, hold or balance of one `record_keeper` is never money at another.

The caller checks all the records it holds, whatever came first. Refuse a record that does not verify, names another acceptance, breaks WIR-036 or charges more than the answer allows under `charge/1`. Give its error code and leave it out. If a predecessor or answer shows that a receipt broke a rule, refuse that receipt even if it came first.

When several acceptances use the same operation key, provider and `record_keeper`, only one can take effect. Keep the bytes and digest of each. Set the largest `max_total` aside once. Settling any one settles the whole amount.

Use the highest `revision` on each line of receipts. Two different receipts of one revision start two lines. Follow `previous` to tell them apart. A correction naming a different predecessor from the one held for the preceding revision also shows a second line, even if its beginning is missing.

First check each receipt on its own and against the quote, acceptance and answer. Among the receipts that pass, check each correction against the receipt it names, if present (WIR-036). A named receipt can show that a correction breaks a rule even if it too fails as a correction. A refused correction neither starts a line nor fills a gap.

Read the revisions in order. Compare all receipts of one revision with the same earlier lines. If there are earlier receipts but the preceding revision is missing, compare the `receipt_id` and amounts with the latest receipt on each line (WIR-036). If only one line fits, continue it. If several fit, keep them all and count the correction on its own. If none fits, refuse the correction.

A refusal by the `record_keeper` frees everything if no receipt shows a charge. With more than one line, or a charge beside a refusal, the caller MUST keep the conflicting records, tell its user and use the line that frees least. If several free the same least amount, use the one that shows most spent.

**WIR-054.** If the provider disappears, refuses, or passes the delivery time, and another party is the `record_keeper`, the caller sends the same `wwap.close` record to the `record_keeper`. Its `audience` remains the provider, and the `record_keeper` MUST accept it in that form. In `with` the caller sends the quote and the acceptance when it still has them, and an operation of the provider in state `failed` or `refused` when it holds one. The `record_keeper` needs neither quote nor acceptance to bar a key and has both for every amount that it set aside, so it MUST NOT refuse a close because they are missing.

- If it has recorded no charge and no amount set aside, it MUST durably bar every later charge for that provider, caller and operation key, and return a `wwap.operation` in state `refused` with itself as `issuer`. A later charge for that scope is refused with `NOT_AUTHORIZED`. The acceptance that the close names, or that was refused before, gets the recorded refusal again (WIR-033, step 2). Every other acceptance is refused with `NOT_AUTHORIZED`, which here takes the place of `OPERATION_KEY_CONFLICT`.
- If an amount is set aside, it does the same as soon as it holds the provider's own signed `wwap.operation` in state `failed` or `refused` for this acceptance, or the delivery time has passed, counted from the `expires_at` of the acceptance (WIR-034). Until then it returns the current receipt. With the refusal it returns the next revision of the receipt, in which `still_chargeable` is zero. The provider gets the same refusal when it asks with a lookup. After the delivery time its lookup has the effect of a close here.
- If a charge exists, including a charge of zero under `charge/1`, it returns the current receipt.

When the provider is its own `record_keeper`, nobody else can release the amount if it disappears. The caller MUST recognise this case by comparing `record_keeper` with `issuer`, and MUST check before accepting that the policy of its owner allows an amount of this size to stay set aside without end. If the owner later writes the amount off, the caller records it as spent, never as free.

**WIR-057.** The party that decides by its own clock can fail too, and nobody else may lose money by that. At least every 60 seconds it MUST send itself a signed test in one of the ways that its manifest names, as a stranger would, and note when the test came back and was read. A verified record from another party counts in the same way. While it has to answer `BUSY` under WIR-053, it makes no such note. A pause is a time of more than 300 seconds from one note to the next. It begins at the first of the two and ends at the second. For an operation with which the party goes on under WIR-053 before that, the pause ends at that moment.

Every date that others had to meet there, and that does not lie before the beginning of the pause, moves by the length of the pause and 3,600 seconds more. A date gets the 3,600 seconds only when it did not get them in the 86,400 seconds before, counted between the ends of the pauses. A pause that gave a date no 3,600 seconds does not start the 86,400 seconds again. Otherwise short pauses could keep it away for ever. Such dates are the delivery time at a `record_keeper` that is not the provider and, in WWAP Trade, the deadlines, the times for objections and the time of the arbiter of an order, the `present_by` of an allowance and, for the pledges that it holds, the `give_up_at` of a funding round. The deadlines of an order move also by a pause before its confirmation. The end of a quote, an offer or an acceptance and `confirm_by` do not move. Whoever has to meet such a date sends the message also after the date that it knows, because the date may have moved.

Such a date has passed only when the party holds a note that it made after it. Until then it decides nothing because of the date, for a pause may have begun. The party MUST move the dates in one durable step before it decides anything else, and it states the new ones in its next record about them: `until` in a hold, `present_by` in a statement about a payment, and for a delivery time the extension `charge-until/1` in a new revision of the receipt, which it returns from then on. The value of this extension is the instant from which the issuer makes no charge any more, unless a later revision states a later one. A failure on the side of anybody else moves nothing.

**WIR-055.** An owner who has lost records, for example with a host that disappeared, asks each provider and record keeper for what is still open. A `wwap.open-operations` record, version 1, has `caller` (the identity that asks), `audience`, `since` (an instant or null), `after` (a digest or null), `nonce`, `issued_at` and signatures by the identity keys, or by a working key with the purpose `recover`. WIR-038 applies to `nonce` and `issued_at`. The receiver first stores the newer identity records and the revocations in the evidence, and then answers with a signed `wwap.open-operations-list` record, version 1.

| Member | Rule |
| --- | --- |
| `issuer`, `caller`, `nonce` | The answering party, and the other two as in the question |
| `identity_sequence` | The sequence of the caller's identity that the issuer now applies |
| `revocations` | Sorted digests of the revocations of this caller that it holds, also of those whose `effective_at` is still to come |
| `operations` | See below. Sorted by `acceptance_digest` |
| `other` | Everything else under which the issuer holds money of the caller or owes it, such as a pledge, an allowance or a debt: `type` (of the record), `digest` and `open` (money), sorted by `digest`. `digest` names the newest revision of the record. It lists each `wwap.paid-in` of the caller for as long as it can be taken back, with the part that waits (WIR-059), and each `wwap.payment` whose amount is set aside to leave, with this amount. The row of a `wwap.paid-out` is the other way round: `open` is what the caller still owes the issuer because of it, and the row stays as long as this is above zero. With `since` the list also has each `wwap.payment` of the caller that was booked and each other `wwap.paid-out` from its balance since then, with the amount `"0"`, so that nobody pays twice |
| `balances` | What the caller owns at the issuer and is free: money objects, one for each asset, sorted by `asset_id`. An asset with the amount `"0"` is left out |
| `more` | true when the size limit (WIR-047) cut `operations` and `other` at one common digest. See below |
| `recorded_at` | Instant |

The issuer lists an operation for its caller, its provider or a party named in its order. Include it while it is not final, has money set aside or is `ready` with content still available. With `since`, also include it if its latest operation record, receipt or hold is at least that recent. Never include a `refused` operation.

Each row has `acceptance_digest`, `operation_key`, `caller`, `provider`, `record_keeper` (who can free the money), `order_digest` (or null), `state`, `still_chargeable` (money) and `delegation`. The last is the digest of a delegation under which the issuer accepted the purchase, or null for identity keys. A separate record keeper reports `accepted` while money is set aside or was charged. For that keeper an operation is final when nothing remains set aside. The reply includes the records of `other` in `with` as far as they fit.

The requester MUST refuse the list with `BINDING_MISMATCH` if the issuer is neither the provider nor the record keeper of a row, or if a row without an order names the requester as neither caller nor provider.

Read `acceptance_digest` in `operations` and `digest` in `other`. When `after` is set, every such digest MUST sort later. If `more` is true, at least one such digest MUST be present. Refuse either violation with `BINDING_MISMATCH`. Ask again with the greatest of these digests in `after` until `more` is false.

After losing a host, moving or starting from a backup or incomplete copy, the caller MUST revoke all working keys the old host held or change its identity keys. If the host held identity keys, the caller MUST change them. Otherwise a pending acceptance could still take effect after the reply.

Before buying a replacement the caller MUST obtain a complete list confirming the change from each provider and record keeper it used. Set `since` before the first operation that may be missing. A reply confirms the change when `identity_sequence` is at least the sequence of the caller's latest identity record and every revocation required for the change is listed (WIR-013) with `effective_at` no later than `recorded_at`. Other revocations do not enter this check.

Silence leaves the outcome open. Show the owner which parties did not answer so the owner can decide as in WIR-037. The record keeper's reply suffices for the money even if the provider is silent. Two copies of one owner's software MUST NOT both hold a current key with the purpose `spend` for the same store of operations.

**WIR-042.** A bridge to another protocol MUST carry the operation key and the signed records unchanged to the owner of the effect. An identifier assigned by the carrier, such as a request, task or message number, is never the operation key. A bridge that cannot do this MUST refuse paid operations.

A bridge that writes an amount into a record of another protocol computes `amount * 10^(target exponent - exponent)` with exact integers. If the result is not whole or has more than 38 digits, it MUST refuse with `ASSET_MISMATCH` or ask for a quote in the target unit. A permission granted in another protocol is evidence and never widens the limits of the owner. When both apply, the lower amount, the smaller set of recipients and actions and the earlier expiry count. Software MUST refuse a condition that it cannot interpret. A completed task, a success status or a payment request of another protocol is not an answer, a receipt or a quote.

## 9. Bindings

### 9.1 HTTPS

**WIR-043.** Every provider that can be reached over the web MUST offer this binding.

| Operation | Request | Success |
| --- | --- | --- |
| Manifest | `GET /wwap/manifest` | 200, `wwap.manifest` |
| Quote | `POST /wwap/v1/quotes` with `{"record": request, "with", "input": base64url, "evidence"}` | 200, `{"record": quote, "with", "objects", "evidence"}` |
| Accept | `POST /wwap/v1/consultations` with `{"record": acceptance, "with", "evidence"}` | 200 or 202, `{"operation", "answer", "content", "receipt", "with", "objects", "evidence"}` |
| Lookup | `POST /wwap/v1/operations/lookup` with `{"record": lookup, "evidence"}` | 200, same object as Accept |
| Open operations | `POST /wwap/v1/operations/open` with `{"record": question, "evidence"}` | 200, `{"record": list, "with", "evidence"}` |
| Submit | `POST /wwap/v1/records` with `{"record", "with", "objects", "evidence"}` | 200, `{"records", "objects", "evidence"}` |
| Close | `POST /wwap/v1/operations/close` with `{"record": close, "with", "evidence"}` | 200, same object as Accept with `answer` and `content` null |

Bodies are JSON with `Content-Type: application/json`. A body has exactly the members of this table. A receiver MUST refuse any other body with `MALFORMED`. A later version that needs another member uses another path. WIR-001 applies to every JSON text that a binding carries, also to bodies, evidence and errors, with the nesting of WIR-047. `evidence` is the object of WIR-024. Members of the reply that do not exist yet, or that WIR-038 does not allow yet, are null. The status is 202 while the state is `accepted` or `unknown`, and 200 otherwise. The caller goes by the signed state and not by this number. `operation` is null only in a reply of a `record_keeper` that has not decided the operation, and `receipt` is then present. A body without both is refused with `MALFORMED`, and an answer without an operation in state `ready` with `BINDING_MISMATCH`, because WIR-038 lets nobody send one. `content` holds the answer bytes in base64url.

`with` is an array of the other records that the receiver needs, and is empty when there are none. Beside a quote it holds the records that the quote names, such as an order with its consents, and what the provider shows about itself, such as a presentation under WWAP Trade. Beside an acceptance it holds the receipt of a separate `record_keeper`, and for an order the hold as well. Beside a close it holds the records of WIR-054, and in the reply to a lookup the papers of WIR-038. A receiver ignores a record in `with` that it does not need.

`objects` is an array of base64url texts without duplicates, and is empty when there are none. Each is a file that a record of the same message names by its digest, such as a document of the quote or the photo in the evidence of an event. The receiver computes the raw-bytes digest of each one and so finds the place where it belongs. An object that no record of the message names is refused with `BINDING_MISMATCH`. With Submit, what does not fit into one message is sent with further copies of the same record.

Submit carries every other signed record to the party that has to act on it, such as an event to a record keeper. The reply contains the records in which the receiver states the result, for example the current hold and receipt. A receiver that has no rule for the type refuses it with `UNSUPPORTED_RECORD`. The same record sent again gets the current result and has no second effect.

`GET /wwap/manifest` returns only the record of section 6. A provider that also serves an earlier manifest format uses another address for it. `/.well-known/wwap.json` MAY return the same manifest. A client MUST NOT send a record to a different origin because of a redirect.

**WIR-044.** TLS protects the connection. It does not replace a signature on a record. A client that already knows the identity of the provider MUST check the manifest against that identity, whatever certificate the server shows.

TLS ends at the server or proxy that terminates it. This document defines no sealed content. A party MUST NOT hand a request, its input, an answer, an acceptance or a receipt to a carrier that can read it, unless both sides accept that disclosure. A host that runs the software or the memory of a party for that party alone is neither a carrier nor a processor under the use `process-elsewhere`. The party is responsible for it and MUST be able to tell the other side which host can read the content.

### 9.2 Frame

**WIR-045.** This optional binding carries the same bodies over a WebSocket or a byte stream. Each message is a 12-byte header followed by a canonical JSON object. All integers are big-endian.

| Bytes | Field |
| --- | --- |
| 0 to 3 | `57 57 41 50`, the ASCII letters WWAP |
| 4 | Frame version, `0x53` |
| 5 | Operation, from the frame operation registry |
| 6 to 7 | Flags: 0 for a request, 1 for a response |
| 8 to 11 | Length of the body in bytes |

A response repeats the operation byte of its request. Its body is either the success body of 9.1 or the error object of WIR-046, which always has the member `code`. No success body has that member. Responses on one connection are sent in the order of the requests. A sender that misses one closes the connection and uses section 8. A body is at most 98,304 bytes unless the registry entry states another limit. The body of a manifest request is `{}`. A receiver MUST refuse an operation byte that it does not implement with `UNSUPPORTED_RECORD`, then a body above the limit with `TOO_LARGE` before it reads the body, and every other fault with `MALFORMED`: another frame version or flag value, a wrong length, or a body that is not in canonical form. The frame version, the edition of any specification and the version of a record are independent numbers.

Over a WebSocket, each frame is exactly one binary message, and a text message is refused. The path and the subprotocol names are in the bindings registry, and every name there selects the same frame format. Outside a trusted local network the connection MUST use TLS.

### 9.3 Inside another protocol

**WIR-056.** The bodies of section 9.1 can travel inside another protocol when both ends receive them unchanged.

| Carrier | Where the body goes |
| --- | --- |
| Model Context Protocol | The arguments and the structured result of one tool for each operation of section 9.1 |
| Agent2Agent | A data part, under an extension with a versioned URI that both sides marked as required |
| Another carrier | One message for each body |

The names of the tools or the URI of the extension are agreed by the two ends. The request, task, message and context identifiers of the carrier are never the operation key, and a carrier's own retry MUST send the same signed bytes. A payment rail that cannot carry these records is not a bridge. Its adapter MUST store a one-to-one mapping between the scope of WIR-033 with its acceptance digest and the identifier of the rail before it first sends. The operation key alone is not enough, because two callers can use the same one. The adapter MUST NOT create a second payment for that scope unless the rail has confirmed that the first one did not take effect and cannot take effect later.

## 10. Errors

**WIR-046.** Over HTTPS an error is an RFC 9457 `application/problem+json` object with `type`, `title`, `status` and `code`, and, where they apply, `operation_key`, `missing`, `retry_after_seconds` and `provider_time`. A client decides by `code`, not by the status number alone. It ignores other members of an error, and treats a code that it does not know like no readable reply. An error is not signed and proves nothing. A final refusal is a signed `wwap.operation` in state `refused`. `type` can be `about:blank`, and `title` is a short text for people.

Where a rule names no code, a receiver uses this order.

| Fault | Code |
| --- | --- |
| Form of one record: syntax, schema, order, encoding, length, a derived name, a threshold above the number of keys, a period that is empty, too long or too short | `MALFORMED` |
| A member does not agree with another record, with the receiver or with another member. This includes a reply from another issuer than the quote names | `BINDING_MISMATCH` |
| A signature is wrong or missing, or its key is not a key of the signer | `SIGNATURE_INVALID` |
| The signature is good, but the key may not make this statement, or the signer is not the one from whom a rule expects this step, such as an event, a dispute, a decision, a consent or a notice | `NOT_AUTHORIZED` |
| A record is outside its period, too old or used before | `NOT_CURRENT` |

What the caller does next. For an acceptance WIR-037 comes before every row, so the caller looks up or closes the operation before it buys elsewhere.

| Code | HTTP | What the caller does |
| --- | --- | --- |
| `MALFORMED` | 400 | Correct the message |
| `UNSUPPORTED_RECORD`, `UNSUPPORTED_PROFILE`, `UNSUPPORTED_CRITICAL`, `UNSUPPORTED_SUITE` | 422 | Compare with the manifest. Never drop a required condition to fit |
| `SIGNATURE_INVALID`, `IDENTITY_FORKED`, `NOT_AUTHORIZED` | 403 | Stop. A repeat does not help. For a quote or a consent, first ask its issuer to sign it again (WIR-029) |
| `BINDING_MISMATCH`, `ASSET_MISMATCH` | 422 | Correct the named field |
| `USE_NOT_OFFERED` | 422 | Ask for other uses only if they are enough for the need |
| `NOT_AVAILABLE` | 409 | Choose another provider, or ask again later with a new request |
| `NOT_CURRENT` | 422 | The record is outside its period or was seen before. Compare the clock with `provider_time`, then make a new record |
| `QUOTE_EXPIRED` | 409 | Ask for a new quote |
| `LIMIT_TOO_LOW` | 422 | The price exceeds `max_total`. Ask the owner before raising it |
| `FUNDS_NOT_AVAILABLE` | 402 | The balance or the payment method does not cover the price. Add funds, then repeat the same bytes before they expire, or close the operation |
| `OPERATION_KEY_CONFLICT` | 409 | The key was used with other bytes, or the quote was already accepted under another key. Look up the original operation. Never change the key to avoid this |
| `OPERATION_NOT_FOUND` | 404 | See WIR-039 |
| `TOO_LARGE` | 413 | Respect the published limit |
| `BUSY` | 429 or 503 | Wait `retry_after_seconds`, then repeat the same bytes, or for a lookup make a new one |
| No readable reply | any | See section 8 |

## 11. Limits

**WIR-047.** An implementation MUST accept a record up to 262,144 bytes, not counting records embedded in it, and a manifest or a whole message up to 4,194,304 bytes in total. The size is that of the received bytes. A record inside a message counts its nesting from its own outermost object, and the message can add up to 4 levels. A record inside a manifest counts from the manifest, which is itself a record. A provider MAY state a lower limit for the messages that it receives in `max_body_bytes` of its manifest. It MAY refuse anything larger with `TOO_LARGE`. It MUST check size before parsing, and structure before verifying a signature. It MUST bound the number of signatures, keys, records and lookups that one unauthenticated peer can make it process.

## 12. Registries

The registries are data files with stable names: record types, signature suites, digest algorithms, bindings, frame operations, profiles, purposes, uses, payee roles, service kinds, refund rules, rails, extensions, assets, outcome codes and error codes. WWAP Trade, WWAP Mesh and WWAP Ledger add a few of their own. Each entry has a name or code and a status: `active`, `proposed`, `deployed` for a name that was in use before this document, or `retired`.

**WIR-048.** A name that is an absolute URI needs no registration, so nobody has to ask permission to extend the protocol. A record of an application can have such a name as its `type`. Its signed bytes and digest then follow section 4 without a change. A short name is added by a public proposal with a specification and test vectors. An entry is never deleted or given a new meaning. A retired entry stays so that old records can be read. Short names are the entries of the registry copies published with this document and its later versions, and no others. If no later version appears, the list of short names is closed and every new name is an absolute URI. The text of a URI is only compared, never fetched to find its meaning, and a later owner of its domain cannot change that meaning. A copy of a registry is identified by its digest, and an implementation works from a copy that it holds. No registry needs to be reachable at run time.

A receiver that does not implement a name in `rail`, `refund`, `usage`, a payee `role`, the `event` of a slice or a service `kind` that it is asked to use MUST refuse the record with `UNSUPPORTED_CRITICAL`. A name in `rights` that the caller does not implement grants nothing. Where no rule says otherwise, any other name that a receiver does not know, such as one in `purposes`, `profiles`, `suites`, `relations` or `endpoints`, has no effect for it and is no reason to refuse the record.

## 13. Conformance

| Profile | An implementation does this |
| --- | --- |
| `wwap:verify/1` | Verifies identities, delegations, revocations and any signed record of this document |
| `wwap:caller/1` | `verify`, plus requests, acceptances, lookups, closes and the rules of section 8 |
| `wwap:provider/1` | `verify`, plus the manifest, quotes, one durable decision for each operation, answers, receipts and the HTTPS binding |

**WIR-049.** A claim names the profile, the version of this document and the digest of the vector set that the implementation passed. The file `vectors/index.json` lists every vector file with its raw digest and the profiles that need it, and says what each step word means. The digest of the vector set is the raw digest of that file. An implementation MUST pass every vector for its profile, including those that must be refused. A case that needs an optional suite, a second digest algorithm or a rail that it does not implement is left out, and the claim names it. Each vector that must be refused has one fault. When a real message has several faults, any code that applies is correct. Passing the vectors shows agreement on bytes and decisions. It does not certify security, solvency or honesty.

## 14. Security considerations

- **Wrong context.** Labels stop a signature on one record type from being used as another. Audience, caller and operation key stop a valid record from being used with another party.
- **Stolen working key.** Its damage is limited by purposes, limits for each record keeper and expiry. Revoke it with the identity keys.
- **Stolen identity keys.** A thief who holds a threshold of the present keys can sign in the name of the identity until receivers learn of the change of keys, but cannot replace the key set. Change keys at once. A thief who holds a threshold of two consecutive key sets can take the identity over, so keep the next keys apart and destroy old ones.
- **Lost keys.** Losing so many present keys or next keys that a threshold is out of reach ends key changes. Use a threshold below the number of keys. No message of this protocol can move such an identity to another one, so a thief who claims the loss cannot do it either. The owner starts a new identity and tells its partners by other means. A working key that is still current can fetch results and pay the free money to the new identity (TRD-042 in WWAP Trade) until its delegation ends. For the rest, the party that keeps a balance states in its service `account` what it asks for.
- **Disappeared provider.** An amount set aside with a provider that keeps its own payment record has no second party that can release it. Keep such amounts small, or choose an independent `record_keeper`. A provider that disappears after a charge owes the amount, but nothing in this document can bring it back. An order under WWAP Trade holds the money until the work is confirmed and avoids this.
- **Money that a bank takes back.** A balance can rest on a payment that is not final. WIR-059 fixes in advance who carries the loss, and a party without a book states how it covers this. The date in `reversible_until` decides between the owner and the party, and the day on which the return was signed decides with it, so an owner compares both with the rule and the statement of its bank. Nobody else can compute what such a party lacks, and nothing here can make it pay. A book shows the numbers (LDG-056 in WWAP Ledger).
- **Old information.** A verifier that is cut off can miss a revocation. It MUST show the age of its information and refuse actions whose policy needs something newer.
- **Large signatures.** Check cheap conditions first. Sign one record for many small facts where that keeps their meaning.
- **Metadata.** Signed records identify the parties to anyone who obtains them. A digest does not hide content that can be guessed, such as the description of a medical visit. Content that a receiver of the digest is not meant to know MUST contain at least 128 random bits. Use a confidential channel, and do not publish requests, acceptances or receipts. Only an extension that both parties signed can make them public.
- **Models.** Text from another party can contain instructions. It is data. Authority comes only from the owner's own policy.
- **New cryptanalysis.** Suites and digests are named, so a relying party can stop accepting one without waiting for a new version of this document. Records that must be trusted for decades SHOULD carry signatures from two suites with different mathematical foundations, as soon as those who have to check them accept both (WIR-051).

## 15. References

Normative: RFC 2119, RFC 8174, RFC 3339, RFC 4648, RFC 8259, RFC 8785, RFC 9110, RFC 9457, FIPS 202, FIPS 204, FIPS 205.

Informative: RFC 6455 (WebSocket), RFC 8446 (TLS 1.3), RFC 7493 (I-JSON).
