# Run the inventory trial with a second operator

Use [exchange.py](exchange.py) to collect portable evidence for [Temporal Standing](../../docs/proposals/temporal-standing/README.md). The issuer controls a test guest key. An independently selected operator runs [receiver.mjs](receiver.mjs) on a separate host, controls the inventory key and changes room availability. Agree on a trusted revision of both programs and an already authenticated channel for comparing the key fingerprint. Never accept a script supplied inside a challenge.

This is a disposable test with a fixed clock, one synthetic TEST purchase and no external inventory or payment. A local round trip checks interoperability. It cannot demonstrate that the two operators are independent.

## 1. Issuer prepares the challenge

From the spec root, use Python 3.12 with the trusted SDK's test dependencies installed. Set SDK to that checkout. Start with a fresh empty directory for the exchanged files. The scripts refuse to overwrite existing outputs.

```sh
SDK=../wwaa
python -B composition/downstream/exchange.py issue challenge.json --sdk "$SDK"
```

Retain the original file and send only a byte-identical copy of `challenge.json`. It contains the synthetic plan with a fresh random quote value, a disposable public guest key and a signed EXECUTE command. Use a new challenge for each trial.

## 2. Inventory operator runs the receiver

The operator needs Python 3.12 with SQLite and Node 24 with `node:sqlite`. No SDK is required on this side. Review the challenge as a synthetic test and run from the same spec revision.

```sh
python -B composition/downstream/exchange.py operate challenge.json response.json
```

A private temporary workspace holds the operator's new signing key, a local access token and the database. Only loopback traffic reaches the temporary service. Operator input changes room state and the same signed command is submitted at each step. A separate read-only database connection counts decisions, allocations and terminal results. The temporary workspace is removed on normal completion.

| Room | New recorded standing | Allocations | Signed inventory disposition |
| --- | --- | --- | --- |
| CLOSED | DEFEATED | 0 | PENDING |
| GAP | UNRESOLVED | 0 | PENDING |
| OPEN | PRESERVED | 1 | EFFECT_FINAL |
| CLOSED after success | No new decision | 1 | Original EFFECT_FINAL |

Send only `response.json` back. Separately confirm the 64-character fingerprint printed on stdout through the agreed authenticated channel. It is the SHA-256 digest of the exact ASCII public key PEM bytes, including the final newline. Never share the workspace, private keys or local control token.

## 3. Issuer verifies the original challenge and response

Use the fingerprint from the independent channel. Deriving it from the response defeats key pinning.

```sh
python -B composition/downstream/exchange.py verify challenge.json response.json \
  --sdk "$SDK" --fingerprint "$PIN"
```

The issuer checks the guest command, exact synthetic plan, pinned operator key, SDK receipt bindings and proofs, dispositions and final replay. The verifier also compares the unsigned rows with the expected room, revision, new decision and cumulative counts. Repeat with a different challenge or an incorrect operator fingerprint and require failure.

## Evidence limits

The operator signed the inventory statements. The observations in `unsigned` are local operator reports. Matching the expected rows checks consistency only. Neither PENDING receipt distinguishes refusal from a hold. The fixed clock can make both pending statements identical. A party could copy a signed result. The file cannot prove the number or order of requests, actual database writes, absence of other effects, operator independence or the deployed code revision.

For a stronger claim arrange independent observation at the final writer, including retries, queue delivery and external effects. Record scope, tested revisions, observer, limitations and outstanding exposure. These inventory results alone never release broker funds or certify any other authority.
