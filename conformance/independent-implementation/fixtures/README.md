# Fixtures for WWAP-SERVICE/0.1

These files hold language-neutral examination cases derived from the corrected specification text alone.

## Files

- [canonical.json](canonical.json): `canonical` operation (RFC 8785 and the profile number rule).
- [offer.json](offer.json): `offer.check` operation (offers, rails, withdrawals, limits, encodings, serialization).
- [signature.json](signature.json): `offer.signing_input`, `offer.sign`, `offer.verify`, plus `rfc8032_known_answers` taken verbatim from RFC 8032 section 7.1.
- [directory.json](directory.json): `directory.run` and `directory.export` operations (expiry, arrival order, conflicts, withdrawals, `WWAP-SERVICE/0.2` suppression, restarts, settlement join, sponsorship, hard requirements, successor state and complete source rereads).
- [evidence.json](evidence.json): `evidence.assess` operation (economic units, series, splits, corrections, disputes, maturity, expiry, safe integer row limits and exact decimal sums).
- [cases.json](cases.json): `case.evaluate` operation (all 27 published cases from `vectors.json` plus type, empty text, range, missing, extra, mixed and unknown-slug checks).
- [basis.json](basis.json): published test vectors for the portable evidentiary basis of `PROFILE.md` section 4 (`Evidence scope`).
- [KEYS.json](KEYS.json): public Ed25519 test vectors from RFC 8032 section 7.1.
- [make.py](make.py): generator script with every expected outcome written by hand and verbatim quote verification against the specification files.

## Fixture file shape

Each executable fixture file has this top-level object:

```json
{
  "schema": "WWAA-IMPL-FIXTURES/0.1",
  "profile": "WWAP-SERVICE/0.1",
  "cases": [ ... ]
}
```

Each entry in `cases` has:

- `id`: unique case identifier (`CAN-001`, `OFF-001`, `SIG-001`, `DIR-001`, `EVD-001`, `CAS-001`).
- `kind`: `positive`, `negative` or `unresolved`.
- `clause`: exact location in the specification or interface text.
- `quote`: verbatim words from that cited file. `make.py` fails if any quote is not found verbatim.
- `op`: operation name from [../INTERFACE.md](../INTERFACE.md).
- `input`: JSON object sent as `input`. Raw JSON inputs are stored as text strings (`raw`) so duplicate keys, escapes, numbers and whitespace survive parsing.
- `regression`: optional regression identifier (`XD-001` to `XD-057`) marking cases that cover confirmed differences between programs and the text.
- `expect`: used on settled cases. Contains `status`, optional `class` (every class the text permits) and optional `value`. Structural matchers inside `expect.value` (`{"$type": "nonempty_str"}` and `{"$type": "list_of_nonempty_str", "min_items": N}`) check nonempty strings and lists of nonempty strings.
- `open` and `allow`: used instead of `expect` when the text permits more than one outcome. No case does that today.

`expect.value` is compared as a subset: every named member must match, and extra members may exist. For `directory.run` `candidates` and `evidence.assess` output lists, element order is ignored. Booleans never equal integers (`true != 1`, `false != 0`).

## Published basis vectors (`basis.json`)

[../INTERFACE.md](../INTERFACE.md) defines no operation for the portable evidentiary basis in `PROFILE.md` section 4 (`Evidence scope`). [basis.json](basis.json) publishes two vectors computed with the Python standard library alone:

- `BAS-001`: the paid service offer from `PROFILE.md` section 2 with its five-member `KNC-GENESIS` rail.
- `BAS-002`: a free service offer (`rails: []`) with `rail: null`.

Each vector gives:

- `input`: the unsigned `offer` and the selected 5-member `rail` (or `null`).
- `canonical_payload`: the RFC 8785 canonical UTF-8 JSON of `[offer without sequence and expires, rail]`.
- `bytes_hex`: the lowercase hexadecimal encoding of `WWAP-SERVICE/0.1/basis` (ASCII), one zero byte (`0x00`), and `canonical_payload` in UTF-8.
- `basis`: `sha256:` followed by the 64 lowercase hexadecimal digits of the SHA-256 digest of those exact bytes.

## Successor state and source rereads

A `directory.run` case can begin with `{"handover": {...}}`. The state has exactly `records`, `refused`, `dropped`, `floors` and `unreadable`. Records are JSON text. Dropped and floor entries name `issuer`, `role`, `capability`, `audience` and a positive `sequence`. Later steps can replace `trust`, restart the reader or use `{"all_sources": [...]}` for a complete reread of every source.

The runner exports this state from every usable directory case. The successor receives it as the first step. For a case with a trust change, the predecessor baseline includes a restart before the same record replay. When a later `trust` allows more than the one before, the answer stays incomplete until such a reread.

## Signing placeholders (`$sign`), pre-signed records and patches

Valid `WWAP-SERVICE/0.1` records in fixtures are written as:

```json
{
  "$sign": {
    "body": "<raw unsigned JSON text>",
    "key": "service_a",
    "patch": [
      {"op": "set", "path": ["endpoint"], "value": "https://evil.example/api"}
    ]
  }
}
```

At run time, [../runners/run.py](../runners/run.py) resolves every `$sign` object:

1. Look up `seed` for `key` in [KEYS.json](KEYS.json).
2. Call `offer.sign` on the active signer program with `{"raw": body, "secret_key": seed}`.
3. Apply each item in `patch` (if present) in order to the returned signed JSON text.

Supported `patch` operations:

| `op` | Parameters | Effect |
| --- | --- | --- |
| `set` | `path`, `value` | Parse JSON, set member at `path` (keys and array indices), serialize back. |
| `delete` | `path` | Parse JSON, delete member at `path`, serialize back. |
| `flip_sig` | none | Flip the first hex character of `signature`. |
| `upper_sig` | none | Convert `signature` hex string to uppercase. |
| `truncate_sig` | `len` | Truncate `signature` to `len` characters. |
| `reformat` | none | Reorder top-level keys and add indentation whitespace without changing semantics. |
| `replace_raw` | `old`, `new` | Replace the first occurrence of `old` with `new` in the raw JSON string. |
| `append_raw` | `suffix` | Append `suffix` to the end of the raw JSON string. |
| `pad_bytes` | `bytes` | Insert ASCII spaces after the first `{` until the UTF-8 encoding reaches exactly `bytes` bytes. |

Unsigned long-text fixtures use `{"$pad": {"text": "<json>", "bytes": N}}`, which the runner expands in the same way so no 1 MiB text is stored in a fixture file.

A few negative and version-suppression cases (`DIR-019` with `transport: "QUIC"`, `DIR-070`, `DIR-071` and `DIR-088` with `WWAP-SERVICE/0.2`, and `SIG-053` with 131073 canonical bytes) contain signed records that a strict `WWAP-SERVICE/0.1` `offer.sign` refuses to sign. Those records are pre-signed in [make.py](make.py) using RFC 8032 Ed25519 arithmetic in the Python standard library, self-checked on every run against all four RFC 8032 vectors in [KEYS.json](KEYS.json).

With `--signer all`, the runner executes every `$sign` case once per implementation that supports `offer.sign`.

## Keys (`KEYS.json`)

All four keys in [KEYS.json](KEYS.json) come verbatim from RFC 8032 section 7.1 (TEST 1, TEST 2, TEST 3 and TEST SHA(abc)), with their seed, public key, message and signature marked `"source": "from RFC 8032"`. Never use these keys outside this examination suite.

## Regenerating fixtures

Run:

```sh
python3 conformance/independent-implementation/fixtures/make.py
```

`make.py` verifies all RFC 8032 keys, checks every case quote verbatim against the corrected specification files, regenerates all six fixture files and [basis.json](basis.json), and prints the counts.
