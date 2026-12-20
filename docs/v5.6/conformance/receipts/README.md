# WWAP-COMMERCE-CLOSE/1.0 | Draft owner receipt

Use `receipt.schema.json` to check one owner report for a single operation and slice. `valid.json` and `invalid.json` contain independent synthetic examples. Validate each example's `receipt` object. The surrounding `case` and `expected_keyword` labels belong only to the test harness. The example.invalid schema identifier is a placeholder. No external documents are fetched.

## Run the shape checks

From this directory, with Python 3.9+ and the `jsonschema` package 4.18+ installed, run `python -B test_receipts.py`. Expect 8 accepted and 45 rejected. The harness checks the schema itself, rejects duplicate JSON members and confirms the expected failure keyword for every invalid example. It uses the schema pattern for the timestamp and adds calendar-date validation because Draft 2020-12 implementations can treat format as an annotation. The test covers the ordinary RFC 3339 calendar range supported by Python and does not consult leap-second tables.

## Draft encoding choices

- Each receipt requires a provider, issuer, principal scope, role, original and owner operation keys, action, quote, terms, initial owner manifest and slice bindings. An owner can fence an unseen operation without creating a booking. A close request ID is optional for autonomous rejection and expiry.
- Opaque strings must contain a non-whitespace character. Reference arrays have unique entries. Versions use unsigned decimal strings without leading zeros. Terminal reports require a positive fence and at least one evidence digest. A pending report can have a zero fence and no evidence yet.
- Only FENCED_UNUSED and PENDING allow empty effect references. An EFFECT_REVERSED or EFFECT_FINAL report must identify the effects. A report can have no child references. The initial owner manifest remains unchanged as child operations are discovered.
- This strict example rejects undeclared fields, including a client's private choice_id. A different wire extension needs an agreed profile. No universal digest format, signature suite or issuer registry is selected here.

## Interpretation limits

Every signature in these examples is a deliberately unusable placeholder. The schema checks shape only. Real acceptance requires the profile's signed canonical bytes, authenticated issuer and delegated role, exact request and manifest bindings, complete child coverage, live owner fences, nonconflicting journal evidence and rail-specific finality. A valid PENDING document leaves uncertainty open. A valid EFFECT_FINAL may record a successful booking. Passing this test never authorizes release, cancellation, a replacement purchase or a balance adjustment.
