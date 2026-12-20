# WWAA broker reconciliation check

All seven reported local budget outcomes reproduced on the [pinned WWAA source](https://github.com/worldwideagent/wwaa/tree/6b04d58e90952506ad4ea8fb17ae5ea7e23a5b5d/wwaa_core). Three binding controls also passed. The Git blob for `broker.py` was `3a3d0ac52de6d6fcbd3c9a6d0a122c0420c08f66`. The script checks SHA-256 digests of all four source files against `broker_results.json`'s recorded source versions.

## Reproduce the exercise

Use a clean Python 3.12 environment and a local copy of the pinned source with original LF line endings. Only `wwaa_core/{__init__,broker,mandate,canonical}.py` are needed. The following commands assume the source directory is named `wwaa` and does not already exist.

```sh
git clone --no-checkout https://github.com/worldwideagent/wwaa.git wwaa
git -C wwaa -c core.autocrlf=false checkout 6b04d58e90952506ad4ea8fb17ae5ea7e23a5b5d -- wwaa_core
python -m pip install rfc8785==0.1.4 cryptography==50.0.0
python -B check_broker.py wwaa
```

The script itself runs offline. It prints JSON on success and raises an error if the source or a result differs. The original run used Python 3.12.16. Each trial starts from a new in-memory broker with ten units of budget. Reserving eight, dropping the acknowledgement and repeating the identical reservation leaves the broker in `unknown` with two units available.

| Reported result | Test signature | Calls to verifier | Local state | Available |
|---|---|---:|---|---:|
| not_found | absent | 0 | unknown | 2 |
| not_found | valid | 0 | unknown | 2 |
| expired | valid | 0 | unknown | 2 |
| cancelled | valid | 0 | unknown | 2 |
| rejected | absent | 0 | unknown | 2 |
| rejected | valid | 1 | released | 10 |
| confirmed | valid | 1 | captured | 2 |

The harness verifies each signed fixture independently before invoking the broker. The [broker method](https://github.com/worldwideagent/wwaa/blob/6b04d58e90952506ad4ea8fb17ae5ea7e23a5b5d/wwaa_core/broker.py#L116-L142) calls the supplied verifier only for recognized, signed outcomes matching the stored operation ID, intent digest and provider. Changing any one binding on a freshly signed rejection kept two units available in each of three controls. The upstream [invariant test](https://github.com/worldwideagent/wwaa/blob/6b04d58e90952506ad4ea8fb17ae5ea7e23a5b5d/tests/test_protocol_invariants.py#L61-L110) uses a stub verifier and creates a second reservation, explaining its different remaining balance.

## Interpretation

The fixture uses disposable Ed25519 keys solely for the injected callback, plus the source package's actual RFC 8785 serializer. No native WWAA signing service, payment rail, reservation system or OpenStay server participated. Operational states describe the local Mandate budget. A local `released` result proves neither durable provider cancellation nor payment finality. No restart, concurrency or cross-authority behavior was exercised. The matrix characterizes this specific reference implementation and makes no conformance claim for a newer receipt profile.
