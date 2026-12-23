# Run the inventory trial with a second operator

[exchange.py](exchange.py) carries out one small trial of [Temporal Standing](../../docs/proposals/temporal-standing/README.md) between people who do not share a machine or a private key.

| Role | Does | Holds |
| --- | --- | --- |
| Issuer | Draws a random order of room states and signs one test instruction. Checks the answer. | A disposable guest key |
| Operator | Runs [receiver.mjs](receiver.mjs) on their own host and signs what it did | A disposable inventory key |
| Observer, optional | Reads the receiver's database after every step and signs what is in it | A key of their own |

**One machine is not two operators.** If one person runs all roles on one machine, the files and the output look the same as from separate operators. Such a run checks that the programs work. Never present it, or a run whose fingerprints were copied from the same screen, as evidence of independent operators.

The trial uses a fixed clock, one synthetic `TEST` purchase and no real inventory or payment. Agree beforehand on the commit of this repository and on a separate authenticated channel for the key fingerprints. Never run a program that arrives together with a challenge.

## What each side needs

- Issuer: Python 3.12 or later and a trusted SDK checkout with its test dependencies.
- Operator: Python 3.12 or later and Node 24 or later with `node:sqlite`. No SDK.
- Observer: Python 3.12 or later and Node 24 or later. No SDK, no key and no token of the operator.

Run all commands from the root of this repository. On Windows write `py -3.12` instead of `python3` and set the path in PowerShell with `$SDK = "..\wwaa"`. The commands were tried on macOS and Linux only. Start with an empty directory for the exchanged files. The program overwrites nothing. Send files byte for byte, without a new line ending.

## 1. The issuer prepares the challenge

```sh
SDK=../wwaa
python3 -B composition/downstream/exchange.py issue challenge.json --sdk "$SDK"
```

Keep the original and send a copy to the operator and the observer. It holds a random purchase number, the public guest key, the signed instruction and the random order of room states. `CLOSED` and `GAP` come before the first `OPEN`, and `CLOSED` comes again afterwards. Use a new challenge for each trial.

## 2. The operator runs the receiver

Without an observer:

```sh
python3 -B composition/downstream/exchange.py operate challenge.json response.json
```

With an observer, the database lies where the observer can read it. The keys and the token stay in the operator's private folder, which is deleted at the end.

```sh
python3 -B composition/downstream/exchange.py operate challenge.json response.json --db shared/inventory.db --step-pause
```

The observer runs this under an account of their own that can read the database but not change it, for example over a remote login. Do not read the database over a network drive, because SQLite does not lock reliably there.

```sh
python3 -B composition/downstream/exchange.py observe challenge.json shared/inventory.db attestation.json --step-pause
```

Both programs wait for Enter at the start and after every step. The operator goes on only when the observer has read. At every step the same instruction is sent again.

| Room | New decision | Allocations | Signed result |
| --- | --- | --- | --- |
| `CLOSED`, before the first `OPEN` | `DEFEATED` | 0 | `PENDING` |
| `GAP`, before the first `OPEN` | `UNRESOLVED` | 0 | `PENDING` |
| First `OPEN` | `PRESERVED` | 1 | `EFFECT_FINAL` |
| Everything after it | None | 1 | The same `EFFECT_FINAL` |

Each program prints the fingerprint of its key. It is the SHA-256 digest of the public key in PEM form. Send back only `response.json` and `attestation.json`. Confirm the fingerprints over the agreed channel.

## 3. The issuer checks the answer

```sh
python3 -B composition/downstream/exchange.py verify challenge.json response.json --sdk "$SDK" --fingerprint "$OPERATOR"
```

With an observer add `--attestation attestation.json --observer-fingerprint "$OBSERVER"`. A fingerprint that was taken from the files themselves protects nothing. Repeat the check with another challenge and with a wrong fingerprint. Both must fail.

## What a passing check shows

| Question | Without an observer | With an observer |
| --- | --- | --- |
| Do the receipts belong to this challenge and the confirmed operator key? | Yes | Yes |
| Did the operator sign the whole course of the trial, and the digests of the programs? | Yes, as a claim | Yes, as a claim |
| Were the refusals, the hold, the one allocation and the result in the database, in this order? | Not shown | Yes, if the observer is honest |
| Does the recorded allocation name a revision at which the room was open? | Not shown | Yes, if the observer is honest |
| Was the room open at the instant of the allocation? | Not shown | Not shown by snapshots alone. It takes a complete history and a receiver that enforces the check in the same write |
| Are operator and observer independent of each other? | Does not apply | Not shown. Two keys can belong to one person |

These forgeries still pass, and [test_exchange.py](test_exchange.py) shows them:

1. Without an observer, the operator can write the whole answer by hand. No receiver has to run. A receiver that ignores a closed room passes as well. The digests of the programs reveal an accidental difference, never a deliberate one.
2. With an observer, both together can invent everything. So can one person with two keys.

Nobody sees effects outside the database, a crash, several writers, a real queue, or the program that runs after the trial. For a stronger claim under [TS-08](../../docs/proposals/temporal-standing/README.md), let somebody whom the relying party chose observe the real final writer. Record who controls which key, what was observed and what stays open. This trial releases no funds and speaks for no other owner.
