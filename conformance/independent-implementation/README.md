# Examination of independent implementations

**Suite for `WWAP-SERVICE/0.1` · Works with programs in any language · No registration, no certificate**

This folder examines whether two programs that were written separately from the text understand each other. The rules behind it are in [CORE-105](../../docs/proposals/independent-implementation/README.md).

A program that passes the tests of its own author shows that the author agrees with themselves. Here each program gets the same cases, every expected answer comes from a sentence of the text, and each program has to read what the others signed. No program is the reference. When two programs differ, the text decides. When the text allows both, the text gets corrected.

Anybody can run this, add a program, add a case and publish a result. Nobody has to ask. A result is worth what its evidence is worth, no matter who publishes it.

## What is here

| Path | Content |
| --- | --- |
| [INTERFACE.md](INTERFACE.md) | The interface of an examined program: one JSON object per line on standard input and output |
| [fixtures/](fixtures/README.md) | Cases in JSON, two vectors for the reference of evidence, public test keys, and [make.py](fixtures/make.py), which writes them and compares each quoted sentence with the text |
| [runners/run.py](runners/run.py) | The examination. Python 3.9 or later, standard library only |
| [runners/differential.py](runners/differential.py) | Gives several programs the same generated inputs and reports where they differ |
| [runners/selftest.py](runners/selftest.py) | Shows with small faulty programs that the examination notices faults |
| [runners/check_schemas.py](runners/check_schemas.py) | Checks a result, a declaration or a list of capabilities against its schema |
| [runners/matrix.py](runners/matrix.py) | Writes the [qualification matrix](QUALIFICATION-MATRIX.md) from [its data](qualification-matrix.json) and refuses a level without the evidence for it. It refuses L4 and L5 altogether, see the [open points](OPEN-POINTS.md#limits-of-the-check-of-the-matrix) |
| [examination-result.schema.json](examination-result.schema.json), [independence-declaration.schema.json](independence-declaration.schema.json), [implementation-capabilities.schema.json](implementation-capabilities.schema.json) | The three documents of a report, each with an [example](examples/examination-result.example.json) |
| [reports/core-104/](reports/core-104/README.md) | The first examination: the Python SDK and an independent Go program |
| [OPEN-POINTS.md](OPEN-POINTS.md) | Points where the text allowed several answers, how each was settled, and the limits of the interface |
| [CHANGES.md](CHANGES.md) | Each case that changed since the first version of the suite |

## Vertical 10

The [distributed inference and compute exchange examination](inference/README.md) adds signed discovery, member credits, directory handover and one more observation case. Run it separately from the historical nine-case suite. Its results cannot qualify live execution.

## Run it

All commands run in the root of this repository. Without any implementation:

```sh
python3 composition/test_independent_implementation.py
```

With two programs, in every direction, and with the state of one handed to the other:

```sh
python3 conformance/independent-implementation/runners/run.py \
  --impl wwaa-sdk="python3 ../wwaa/implementations/python/wwap_exam.py" \
  --impl wwap-go=../wwaa/implementations/go/wwap-exam \
  --signer all --expect-open 0 --out result.json
```

The [SDK repository](https://github.com/worldwideagent/wwaa) holds both programs and tells how to build them.

| Option | Meaning |
| --- | --- |
| `--impl NAME=COMMAND` | A program. Repeat it for each one. With one program the suite only shows that this program follows the text |
| `--signer all` | Each program signs once, and all programs read what it signed. `--signer NAME` uses one signer |
| `--only PREFIX` | Only the cases whose number begins like this, for example `DIR-` |
| `--expect-open N` | Fail when more than `N` cases have no single answer in the text |
| `--timeout SECONDS` | Limit for one question, 5 seconds by default |
| `--out FILE` | Write the result as [JSON](examination-result.schema.json) |
| `--revision NAME` | Name the examined text in the result, for example by its commit. The result also holds a digest of the normative texts and a digest of the runner programs |
| `--declaration NAME=FILE` | Name the [declaration of independence](independence-declaration.schema.json) of a program in the result |

The exit code is 0 when nothing failed, no hand-over failed, no two programs differed on status, refusal class or value, and every examined program and direction passed at least one case. Requests carry neutral names (`r-1`, `r-2`, ...) so a program cannot infer the case or direction from the request id. `directory.export` must return exactly `records`, `refused`, `dropped`, `floors` and `unreadable`, with the types defined by the interface. During hand-over, the successor starts with that state in a first `handover` step. It is checked on the state alone, after each original `ingest`, and after all of them. A case without a `trust` step is compared with its original answer. For a case with a `trust` step, the predecessor runs the original steps, a restart and the same replay to make the baseline. An answer `unsupported` never counts as passed. The program prints for each implementation what it does not support, since these paths remain unexamined.

## Inputs that nobody has seen

Builders know the cases. So the second examination makes its inputs from a number, the seed, and asks all programs the same:

```sh
python3 conformance/independent-implementation/runners/differential.py \
  --impl wwaa-sdk="python3 ../wwaa/implementations/python/wwap_exam.py" \
  --impl wwap-go=../wwaa/implementations/go/wwap-exam \
  --seed 1 --count 5000 --out differences.json
```

There are no expected answers here. A difference says that a program or the text is wrong, never which one. Generated directory inputs include trust changes, restarts, complete source rereads and first-step handovers with every member of the successor state. Some runs also export each program's state and continue it in every other program with the same checks as the case runner. One seed always produces the same inputs. A generated body has at most eight different signatures. Read the sentence, decide, correct, and add the smallest input as a case. In the [first examination](reports/core-104/README.md) both programs passed every case and still differed in 86 of 1,500 generated inputs. That led to ten corrections and 53 new cases. Use a new seed each time: a seed that was used for corrections shows nothing new.

## Add a program

1. Read [CORE-104](../../docs/proposals/service-discovery/README.md) and its [profile](../../docs/proposals/service-discovery/PROFILE.md). Do not look at another implementation, its tests or its results before your first result exists.
2. Write down every place where you had to guess. That list is worth as much as the program.
3. Write a small adapter for [INTERFACE.md](INTERFACE.md). It only translates. A rule of the profile belongs in your program.
4. Run the suite with your program alone and keep this first result unchanged.
5. Run it with another program and `--signer all`.
6. Fill in an [independence declaration](examples/independence-declaration.example.json). Name what you share with the other program. A shared library can hide a shared fault.

Any executable can take part: a Rust or C++ binary, `node ./exam.js`, `java -jar exam.jar`. The source can stay closed. Set `source_available` to `false` and `source_reference` to `null`. The [example declaration](examples/independence-declaration.example.json) describes such a program.

## Add a case

1. Find the sentence of the text that requires the answer.
2. Add the case to [make.py](fixtures/make.py) with a new number, the kind (`positive`, `negative` or `unresolved`), the clause, the exact words, the operation and the input. For a confirmed difference between two programs add `regression` with a number `XD-nnn`, and a line in the report.
3. When the text allows several answers, mark the case as `open`, list the answers in `allow` and add the point to [OPEN-POINTS.md](OPEN-POINTS.md). Never settle it by looking at a program.
4. Run `python3 conformance/independent-implementation/fixtures/make.py` and the first command of this page.

## Another profile

Use the same three schemas and the same runner. Add an interface text, fixtures with quoted sentences and an entry in the [matrix](QUALIFICATION-MATRIX.md). The [guide for an integration](../../docs/proposals/independent-implementation/INTEGRATION.md) says which parts of the specification apply.

## What a result means

| It shows | It does not show |
| --- | --- |
| These programs gave the required answers in these cases | That they have no faults. Cases are samples |
| They read each other's signed records and reached the same conclusions | That they share no wrong reading. Two programs can misunderstand a sentence in the same way |
| Which paths nobody examined | That an operator is honest, a service is good or a payment is safe |
| The named versions and texts | Anything about another version, product or operator |

All records are synthetic and the keys are public test keys. One examiner on one computer cannot show the independence of operators. That needs [another examination](../../composition/downstream/EXCHANGE.md) with separate operators.
