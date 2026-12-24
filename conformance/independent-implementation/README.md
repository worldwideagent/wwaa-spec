# WWAP-SERVICE/0.1 Independent Implementation Examination Suite

This suite examines independent programs that implement `WWAP-SERVICE/0.1` from the specification text alone, following `CORE-105.md`.

## Purpose

A program that passes its own author's tests only shows self-consistency. This suite tests programs written without seeing each other against a fixed set of fixtures, compares their answers in every direction, and checks state handover between directories.

Every expected outcome cites a verbatim sentence from the specification. Where the specification allows more than one reading, the case is marked `open` and lists every permitted outcome in `allow`. Open cases are listed in `OPEN-POINTS.md`.

## Layout

- `INTERFACE.md`: fixed stdio JSON-lines interface (`WWAA-IMPL-EXAM/0.1`).
- `fixtures/`: JSON fixture files, `KEYS.json`, `make.py` and `fixtures/README.md`.
- `runners/run.py`: standard-library Python 3.9+ runner.
- `runners/selftest.py`: self-test with tiny fake stubs showing that the runner catches planted faults.
- `runners/check_schemas.py`: JSON Schema 2020-12 checker for the suite schemas and examples.
- `independence-declaration.schema.json`, `implementation-capabilities.schema.json`, `examination-result.schema.json`: schemas by `CORE-105.md`.
- `examples/`: valid examples for all three schemas, including a closed-source program.
- `OPEN-POINTS.md`: ambiguities in the text and interface limits.

## How to run

Run two implementations against each other in all four signing directions and with directory handover:

```sh
python3 conformance/independent-implementation/runners/run.py \
  --impl py="python3 /path/to/py_adapter.py" \
  --impl go=/path/to/wwap-exam \
  --signer all \
  --out result.json
```

Useful options:

- `--signer NAME`: use one named implementation to sign `$sign` records (default: first implementation that supports `offer.sign`).
- `--signer all`: sign `$sign` records once with each implementation that supports `offer.sign`.
- `--only PREFIX`: run only cases whose `id` starts with `PREFIX` (for example `--only DIR-` or `--only OFF-01`).
- `--timeout SECONDS`: per-request timeout in seconds (default: `5.0`).
- `--out PATH`: write a JSON result conforming to `examination-result.schema.json`.
- `--examiner NAME`: examiner label written into the result file.

Exit code is `0` only if there are zero failures, zero handover failures and zero disagreements outside `open` cases. An `unsupported` response is counted and shown. It is never a pass.

Verify the runner and schemas with no implementation installed:

```sh
python3 conformance/independent-implementation/runners/check_schemas.py
python3 conformance/independent-implementation/runners/selftest.py
```

Check a produced result file against the schema:

```sh
python3 conformance/independent-implementation/runners/check_schemas.py conformance/independent-implementation/examination-result.schema.json result.json
```

## How to add a program

1. Read `specification/docs/proposals/service-discovery/` and `specification/docs/v5.6.2/` without consulting any other implementation, its tests or its traces during the independent phase (`CORE-105.md` IIC-02).
2. Keep a record of every place you had to guess.
3. Implement a small stdio adapter speaking `conformance/independent-implementation/INTERFACE.md` (one UTF-8 JSON object per line on stdin and stdout, no extra text on stdout).
4. Fill in an independence declaration matching `conformance/independent-implementation/independence-declaration.schema.json`.
5. Run `conformance/independent-implementation/runners/run.py --impl myprog="..."` alone first and save that first result (`CORE-105.md` IIC-02).
6. Run `conformance/independent-implementation/runners/run.py --impl myprog="..." --impl other="..." --signer all --out result.json` to examine interoperability and directory handover.

### Examples for different languages and closed programs

Any executable that reads JSON lines from stdin and writes JSON lines to stdout can join:

- Rust: build a small binary `target/release/wwap-exam` and pass `--impl rust=./target/release/wwap-exam`.
- TypeScript / Node.js: run a script reading `readline` on stdin and pass `--impl ts="node ./dist/wwap-exam.js"`.
- Java: package a CLI jar and pass `--impl java="java -jar ./wwap-exam.jar"`.
- Closed or proprietary binary: wrap the product in a thin local adapter binary with no source published. Pass `--impl vendor=./vendor-adapter`. In `independence-declaration.json` and `capabilities`, set `vendor` and `version`, set `source_available` to `false`, and set `source_reference` to `null`.

## How to add a case

1. Identify the exact clause and short verbatim sentence in the specification that requires the outcome.
2. Add the case in `conformance/independent-implementation/fixtures/make.py` (or directly in the target `conformance/independent-implementation/fixtures/*.json` file) with a unique `id`, `kind` (`positive`, `negative` or `unresolved`), `clause`, `quote`, `op` and `input`.
3. Put raw JSON inputs in `raw` strings so formatting, duplicate keys, escapes and numeric literals survive.
4. For signed records, use `{"$sign": {"body": ..., "key": ..., "patch": [...]}}` with a key from `conformance/independent-implementation/fixtures/KEYS.json`.
5. If the text allows more than one reading, do not guess. Set `open` and `allow`, and add the ambiguity to `conformance/independent-implementation/OPEN-POINTS.md`.
6. Regenerate with `python3 conformance/independent-implementation/fixtures/make.py` and run `python3 conformance/independent-implementation/runners/selftest.py`.

## What a result means and does not mean

A passing result means:

- On these specific synthetic cases, the examined programs matched the expected outcomes permitted by the cited specification sentences.
- Where two programs ran together, they agreed on status, values, canonical bytes, signing inputs, deterministic Ed25519 signatures and directory handovers outside open cases.
- Any open points where implementations differed are visible in the report instead of hidden.

A passing result does NOT mean:

- Absence of faults. Sampling behavior cannot prove correctness.
- Absence of shared mistakes. Two programs can share a wrong reading or a bug in a shared library.
- Operator or infrastructure independence (L4 / IIC-06). A single-host stdio run uses synthetic keys and one examiner.
- Trustworthiness, honesty, authority, payment, custody or production readiness of any operator or product (`CORE-105.md` Limits).
