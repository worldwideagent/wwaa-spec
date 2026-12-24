# Fixtures for WWAP-SERVICE/0.1

These files hold language-neutral examination cases derived from the specification text alone.

## Files

- `canonical.json`: `canonical` operation (RFC 8785 / I-JSON rules).
- `offer.json`: `offer.check` operation (offers, rails, withdrawals, limits, encodings).
- `signature.json`: `offer.signing_input`, `offer.sign`, `offer.verify`, plus `rfc8032_known_answers` taken verbatim from RFC 8032 section 7.1.
- `directory.json`: `directory.run` and `directory.export` operations.
- `evidence.json`: `evidence.assess` operation.
- `cases.json`: `case.evaluate` operation (all 27 published cases from `vectors.json` plus type, missing, extra, mixed and unknown-slug checks).
- `KEYS.json`: public Ed25519 test vectors from RFC 8032 section 7.1.
- `make.py`: generator script with every expected outcome and open point written by hand.

## Fixture file shape

Each fixture file has this top-level object:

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
- `quote`: short verbatim words from that clause.
- `op`: operation name from `conformance/independent-implementation/INTERFACE.md`.
- `input`: JSON object sent as `input`. Raw JSON inputs are stored as text strings (`raw`) so duplicate keys, escapes, numbers and whitespace survive parsing.
- `expect`: used on settled cases. Contains `status`, optional `class` (every class the text permits) and optional `value`.
- `open` and `allow`: used instead of `expect` where the text allows more than one reading. `open` states the readings in one sentence. `allow` lists every permitted outcome in the same shape as `expect`.

`expect.value` is compared as a subset: every named member must match, and extra members may exist. For `directory.run` `candidates` and `evidence.assess` output lists, element order is ignored. Booleans never equal integers (`true != 1`, `false != 0`).

## Signing placeholders (`$sign`) and patches

The suite does not precompute WWAP signatures with an external library. Any signed record inside a fixture input is written as:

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

At run time, `conformance/independent-implementation/runners/run.py` resolves every `$sign` object:

1. Look up `seed` for `key` in `KEYS.json`.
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

With `--signer all`, the runner executes every `$sign` case once per implementation that supports `offer.sign`.

## Keys (`KEYS.json`)

All four keys in `KEYS.json` come verbatim from RFC 8032 section 7.1 (TEST 1, TEST 2, TEST 3 and TEST SHA(abc)), with their seed, public key, message and signature marked `"source": "from RFC 8032"`. Never use these keys outside this examination suite.

## Regenerating fixtures

Run:

```sh
python3 conformance/independent-implementation/fixtures/make.py
```
