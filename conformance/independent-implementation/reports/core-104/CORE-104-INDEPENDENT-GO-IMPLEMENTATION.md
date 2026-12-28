# The independent Go implementation

**State of 24 December 2026 · Source: [implementations/go](https://github.com/worldwideagent/wwaa/tree/main/implementations/go) · Standard library only**

**Question.** Can somebody build WWAP-SERVICE/0.1 from the published text alone? **Answer: yes for the basic exchange, with 39 places where the text had to be guessed at.** The first version signed and read every record that the Python SDK signed, and found the same candidates in all 104 searches that both supported. The guesses are in the [register of ambiguities](SPECIFICATION-AMBIGUITY-REGISTER.md). The text now answers each one.

## How it was made

| Item | Fact |
| --- | --- |
| Input | 34 files of the specification at commit `8ca5682532209a8e01df421c9897cc2ad97d373a`, with their digests, and the Go standard library |
| Withheld | The Python SDK, its tests, its results, every discussion, the network |
| Enforcement | A sandbox closed every other folder and the network. Each builder checked that first and kept the output. Only the connection to its own model service was open |
| Builders | Two outside coding agents of different vendors, one after the other. The first wrote the code and reached its usage limit. The second wrote the documents, checked the code against the text and corrected it |
| Frozen | Before any comparison, with a digest for each file. The commit "Freeze the first independent Go implementation before any comparison" keeps that state for good |
| Comparison | Only after that. The first results are [published unchanged](first-examination/README.md) |
| Second version | A third agent corrected the program against the corrected text, with the 437 cases of that time and still without the SDK |
| Third version | The text had become more exact after [generated inputs](differential.json). An agent got the changed sentences and no example of what had failed |
| Fourth version | The same again after the [final review](FINAL-REVIEW.md) and the next inputs. Another agent then corrected the handover of state in two steps, from the text |
| Fifth version | After the second reader of the final review. An agent got the changed sentences and the faults that the reader had found in the Go program, and no new case. Another agent then corrected it in two steps from the text |
| Sixth version | After the fifth and the sixth reader. An agent got the changed sentences and the faults that the readers had found in the Go program, and no new case. Four more sessions then corrected it from sentences that had become exact since |
| Seventh version | After the eighth reader. An agent got the changed sentences about what a successor can miss and what follows from them in words, and no new case. Two more sessions made the form of requests exact and added tests |
| Eighth version | After the merge. An agent got the changed sentences about a signing key that is accepted later, what follows from them in words, and no new case. Two more sessions let the command that keeps a state end this gap, and corrected that after a review |
| History | Each version is a commit of its own |

The complete record, with the tasks, the digests and the checks of the sandbox, is in the [clean-room folder](https://github.com/worldwideagent/wwaa/tree/main/implementations/go/cleanroom). The declarations of the [first](declarations/go.json) and the [present](declarations/go-corrected.json) version state each dimension of independence.

## What it covers

| Part of CORE-104 | State |
| --- | --- |
| Canonical form, signing input, Ed25519 signatures, `WWAP-SERVICE/0.1` offers and withdrawals | Built and examined in all four directions |
| Sequences, conflicts, expiry, withdrawal, a journal that survives a restart | Built and examined, also by handing the whole state of one program to the other |
| Search with every required condition, rails, separately authorized settlers, incomplete answers | Built and examined |
| Evidence: units, corrections, finality, maturity, funders, circles of payments | Built and examined |
| The nine published comparisons | Built and examined |
| `GET /wwap/manifest` | A local demonstration only. No authenticated transport |
| Signing keys of a real issuer, terms storage, a settlement rail, an observer of real effects | Not built. These are duties of an application |
| Post-quantum signatures, routing, booking, clearing, memory | Out of scope. No claim |

## What each version could show

A known case that passes shows that a fault did not come back. Only a question that the builder had not seen shows whether the text is enough.

| Version | What it had not seen | Result |
| --- | --- | --- |
| First, frozen | The whole examination, 373 cases at that time | The [first examination](first-examination/README.md). Same candidates in all 104 searches that both programs supported |
| Second | 1,500 generated inputs | 86 answers differ from the Python SDK, from ten causes: `XD-015` to `XD-024` |
| Third | The 53 cases for these ten causes | 51 right at the first attempt. In the other two the text contradicted itself: `XD-025` |
| Third | 6,000 generated inputs | 35 answers differ, from three causes: `XD-025` to `XD-027` |
| Third | The 21 cases that followed | 14 right at the first attempt. The other seven are the points that the text settled only then |
| Fourth | The same 21 cases | All 21 right at the first attempt, and the seven that followed them as well |
| Fourth | The handover of its state to the other program | It called every answer after a handover incomplete. The text did not say when that applies and says it now |
| Fourth | 20,000 generated inputs | 3 answers differ, from one cause on the Python side: `XD-030` |
| Fourth | 40,000 generated inputs with new seeds | 1 answer differs, because the text left a point open: `XD-031`. The Go program already followed the rule that the text has now |
| Fourth | 60,000 generated inputs with twelve new seeds | No difference |
| Fourth | 18 examples that a reader worked out by hand | 7 showed a fault or an open point in one program or both: `XD-032` to `XD-038`. The generator had never made such inputs |
| Fifth | The 56 cases for these seven points | All right at the first attempt |
| Fifth | 10,000 inputs of the extended generator | 5 answers differ, because the text left a point open: `XD-039` |
| Fifth | 25 examples that a third reader worked out by hand | All right. One fault on the Python side: `XD-040` |
| Fifth | 60,000 generated inputs with twelve new seeds | No difference |
| Fifth | Questions of a fifth and a sixth reader | Faults or open points in one program or both: `XD-041` to `XD-049`. The generator had never made such inputs |
| Sixth | The 229 cases that followed | 227 right at the first attempt. In the other two the text had not said clearly that each value of a need is checked by itself |
| Sixth | 10,000 inputs of the extended generator | 106 answers differ. 69 come from the same two cases, one from `XD-050` and 36 from `XD-051` |
| Sixth | 16,000 more inputs | 57 answers differ, all from `XD-051`. In 49 of them the Go program already followed the rule that the text has now |
| Sixth | 60,000 more inputs with twelve new seeds | No difference |
| Sixth | Questions of a seventh reader | Three differences: W-01, W-02 and W-04 of the [final review](FINAL-REVIEW.md) |
| Sixth | Random sequences with states that go to a successor | Faults or open points in one program or both: `XD-052`, `XD-053`, `XD-055` |
| Seventh | The 62 cases that followed | All right at the first attempt. Four of the cases had expected something else, and the text decided against them |
| Seventh | 152 malformed requests | It answered 9 that the Python program refused. The interface had not said that its forms are exact: `XD-056`. Six more cases hold this |
| Seventh | 20,000 random sequences against a small model of the text, also with a state from the Python program | No difference |
| Seventh | 80,000 inputs of the extended generator, with handovers | No difference. Three long answers came too late, since the examination program read them slowly. It is corrected |
| Both programs at the merge | 60,000 generated inputs with twelve new seeds | No difference |
| Eighth | The 37 cases about a signing key that is accepted later, and the six older ones with a new answer | All right at the first attempt. The builder had the 879 other cases and knew that eight were left out |
| Eighth | 3,000 random histories with changing keys against a small model of the text, also with a state from the Python program | No difference |
| Eighth | 60,000 generated inputs with twelve new seeds | No difference |

The [list of differences](CROSS-IMPLEMENTATION-DISCREPANCIES.md) says for each one which side was wrong: the text, the Go program, the Python program or the examination.

## What it proves and what it does not

It proves that the text can carry an implementation in another language without asking its authors, and that both programs reach the same conclusions in the examined cases.

It does not prove independence of operators: one person commissioned the text, both programs and the examination, on one computer. The builders are language models whose training data may contain public texts of this project. Both programs use the same public standards, and the Go program uses the cryptography of its standard library. A person or a company that repeats this from the text would add evidence that this examination cannot give.

## Repeat it

```sh
cd implementations/go
export GOPROXY=off GOTOOLCHAIN=local
go vet ./...
go test ./...
go test -race ./...
go build -trimpath -o wwap-exam ./cmd/wwap-exam
```

The [suite](../../README.md) says how to examine it together with another program.
