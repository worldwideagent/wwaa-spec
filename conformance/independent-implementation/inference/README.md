# CORE-104 vertical 10 — Distributed inference and compute exchange

Run the [inference examination](../../../docs/proposals/service-discovery/INFERENCE.md) as an addition to the [original suite](../README.md). This pack uses the existing `WWAA-IMPL-EXAM/0.1` interface with one additional `case.evaluate` slug, `inference`. The [observation file](../../../docs/proposals/service-discovery/inference-vectors.json) defines the comparison. There are no new fields in `WWAP-SERVICE/0.1`.

## Reproduce locally

Use matching SDK and specification checkouts. From the specification root, set `SDK` to the SDK checkout. Install its Python dependencies and use Go 1.27. Build the existing Go examination command. The drivers run offline with the suite's public test keys.

```sh
SDK="$(cd ../wwaa && pwd)"
SUITE=conformance/independent-implementation
WORK="$(mktemp -d)"
(cd "$SDK/implementations/go" && go build -o "$WORK/wwap-exam" ./cmd/wwap-exam)
PYTHONPATH="$SDK" python3 -B "$SUITE/inference/examine.py" \
  --revision "$(git rev-parse HEAD)" \
  --impl "python=python3 '$SDK/implementations/python/wwap_exam.py'" \
  --impl "go='$WORK/wwap-exam'" \
  --out "$WORK/inference.json"
python3 -B "$SUITE/runners/check_schemas.py" \
  "$SUITE/examination-result.schema.json" "$WORK/inference.json"
```

Record the exact SDK commit, any local changes, toolchains and independence declarations alongside published results. Add any other executable with `--impl NAME=COMMAND`. A single driver can check itself. Handovers require two drivers. Running the same program twice cannot establish independence.

To inspect the JSON inputs, use `python3 -B "$SUITE/inference/examine.py" --export "$WORK/inputs"` with a fresh directory. The pack is reproducible from the text and public test keys. The original fixtures and historical reports stay unchanged.

## What the cases check

| Cases | Examination |
| --- | --- |
| 20 signed directory cases | Each program signs, all consume. Discover `inference.text.generate`, `compute.capacity.reserve`, `compute.capacity.release` and `compute.capacity.status` separately. Require the matching member-credit settler, operations, issuer, effect, model release, terms and proof labels. Exercise supersession, conflicts, stale replay, withdrawal and recovery of directory state. |
| 2 malformed offers | Refuse an extra fallback field or a rail missing status. |
| 2 economic cases | Count a duplicated report of independently observed useful work once. A receipt alone leaves utility unknown. In both cases the member-credit charge contributes zero independent KNC support. |
| 50 observation cases | Compare all three published controls. Change or withhold each of 22 observations. Check contradiction precedence over a missing fact, a Boolean in place of an integer and an extra observation. |

With two full drivers, the expected 188 checks comprise 20 signed cases in four directions plus 54 unsigned cases in two programs. There are also 80 cross-program directory handovers with replay. The wrapper fails on any missing signer, skipped check, disagreement, failed control or missing handover. The report binds both the base digest and the added files. Each augmented digest is SHA-256 over compact, key-sorted JSON of `[base_digest, additional_files]`, with paths relative to the specification root and lowercase hexadecimal SHA-256 values.

## Review evidence

The [supplemental report](results.json) records 74 cases, 188 checks and 80 cross-program directory handovers. The [run record](runs.json) pins the SDK revision, the targeted Python tests and the separate full-suite limitation. This extension was developed in a shared review environment. The independence declarations for the original nine cases do not cover these changes. VRT-10 remains at L2 pending a separately declared implementation and examination.

## Limits

These outcomes concern discovery, scoped accounting and **comparison of supplied observations**. The trial uses hypothetical offers and synthetic member credits. The labels stand for terms and proof policies. Actual acceptance requires binding their documents. The no-fallback test checks that a directory cannot match changed terms to a pinned need. It cannot show that a real gateway honored a route or protected a prompt.

Directory handover transfers discovery records only. Separate operators must examine actual capacity fencing, standing at dispatch, enclave evidence, usage metering, idempotent recovery and business outcomes. The pack never sends prompts, runs models, acquires leases, moves money or certifies an operator. A pass does not change the qualification matrix.
