# Reproduce the review

## Offline gate

From the root of the proposed specification run the following on Python 3.12.

```sh
python3 -B composition/check.py fast
```

This verifies published and proposed file manifests, reconstructs the clause
index, checks journey fixtures, compares bounded results and stress observations,
validates pinned references, re-renders the coverage matrix and tests gate
failures. No network or product checkout is necessary. Offline success never
substitutes for checking a release build. The detailed [reading copy build](../docs/v5.6.1/BUILD.md)
also verifies publication layout and preservation.

## Receiver verification without a starter SDK

Use the pinned OpenStay checkout with its offline Docker test image.

```sh
python3 -B composition/check.py peer --poc "$POC"
```

The service must refuse a valid signature if the execution domain, active
writer or receiving channel is wrong. The four cases include an omitted
fence. Each also checks the corrected request and a replay. The status fixture
supplies a simulated current writer. The host compares the exact peer revision
and path inventory. No SDK checkout, SDK-generated verdict or package install
is needed by the receiver check. Read the [authority and evidence boundaries](RECEIVERS.md)
before interpreting the results.

## Combined product checks

Use clean sibling source trees for the product commands. Install the SDK test
extras and its pinned native library per its instructions. Make the SDK Python
environment active. Set up OpenStay's Python dependencies and offline images
per its README. Specify the actual library path for the operating system.
The [exact SDK tree](https://github.com/worldwideagent/wwaa/tree/669fc239dcbfb5d0b53a6112d066dfa413589c1f)
and [OpenStay tree](https://github.com/worldwideagent/wwaa-poc/tree/b155b8ad8b4bded14e061f93d46c220e2ddca59f)
are pinned independently of package labels.

```sh
export SDK=/absolute/path/to/wwaa
export POC=/absolute/path/to/wwaa-poc
export OQS_INSTALL_PATH="$SDK/.build/pqc/native"
export WWAA_LIBOQS_PATH="$OQS_INSTALL_PATH/lib/liboqs.dylib"  # .so on Linux
python3 -B composition/check.py inputs --sdk "$SDK" --poc "$POC"
python3 -B composition/check.py verify20 --sdk "$SDK" --poc "$POC"
python3 -B composition/check.py affected --sdk "$SDK" --poc "$POC"
python3 -B composition/check.py full --sdk "$SDK" --poc "$POC"
python3 -B composition/model.py
WWAA_CLS_T17_REPORT=/tmp/wwaa-extended.json python3 -B composition/check.py stress --sdk "$SDK" --poc "$POC"
python3 -B composition/check.py release
```

* **inputs** compares clean source revisions and the public path/call index,
  then runs the [seven SDK exercises](PRODUCTS.md) and compares their output
  with [observed product values](product-results.json).
* **verify20** includes the fast gate, exact candidate input checks, the receiver cases, [20 finite models](BOUNDARIES.md)
  and [13 local subsets](LOCAL.md). It requires each named SDK and OpenStay case to report a pass.
  Empty, duplicate, skipped or deselected required cases fail the check. Run just the models with
  `python3 -B composition/boundaries.py`. The other seven interactions lack adapters.
* **affected** expands to all locally represented SDK cases and relevant PoC
  packages. No change filter can discard a recovery or compensation case.
  **full** uses the entire SDK and PoC suites. Either requires Docker and
  checked images. Operator-only evidence must be assessed separately.
* **stress** requests at least 10,000 schedules. The tested sample was 100.
  Long jobs must retain the report, schedule and revisions. **release**
  must exit nonzero on this proposal. No enabled production combination has
  the required field evidence. Changing a pass label is insufficient.
* Supply `--previous /path/to/previous/graph.json` to include both ends of
  removed and added edges, all connected readers, co-writers and recovery paths.
  There was no published interaction register at v5.6. The [baseline](baseline.json)
  instead indexes the historical SDK and PoC inputs. No prior edge was
  retroactively certified. The first review considers the whole graph.

## Results for the candidate

All subjects, accounts, funds and authorizations are disposable. The December
2026 follow-up used Linux amd64 containers, Python 3.12.13 and liboqs 0.16.0
for the SDK. The receiver ran in the PoC protocol test image.
The Mac also hosted other jobs. Timings do not predict production capacity.

| Check | Result | Limitation |
|---|---|---|
| Baseline v5.6 receipts, broker and model | 8 accepted, 45 rejected. Seven original outcomes and three controls. 536 states, 3,296 transitions and six negative controls. | Broker runtime differed only by the cryptography dependency recorded in the output. See [baseline](BASELINE.md). |
| Reviewed SDK | 262 passed in 358.54 seconds. The 138 commerce cases comprise the original 30, 19 targeted composition checks and 89 T17 cases. | The SDK version was already 5.6.1. No independent providers or live credentials. |
| Receiving peer | Four direct cases failed on the earlier implementation. The new service refused each out-of-scope request, admitted the correction and refused replay. | Disposable keys and simulated current status. No proof of account inclusion or remote provider behavior. |
| Public SDK journey observations | Seven examples, 56 observed steps with 82 checked values and 96 additional broker-order prefixes. All reproduced. | Compare [actual calls and omissions](PRODUCTS.md) to the 71-step normative vectors. The latter include human determinations and simulated outcomes. |
| Local operator build | 434 passed in Docker, including the Git history check and Chromium at 390 and 1280 CSS pixels. The optional Rust interoperability case passed separately on macOS. The exported SDK passed 262 tests. All 90 exported files matched the public checkout. | One Starlette deprecation warning. Private results remain with the operator. No production validation. |
| OpenStay earlier offline matrix | The earlier full run executed 2,860 tests in 1,471 seconds, with four failures. The unmapped temporary rendering path and three earlier wrong-payer fixtures failed. The second LEDGER check was skipped after failure. | The old run was not green. The current results below cover all packages in separate runs. |
| OpenStay recovery checks | All 33 packages ran in Docker at full selection in 1,446 seconds. [Package totals](openstay-results.json) give 2,902 passes and two expected failures. Includes 129 node, 120 gate, 56 SPINE, 100 ledger, 25 journal and 106 boundary cases. | Two existing RUNNER cases expect missing shared state for mandate approval and the release receipt. Existing demos were preserved. No live four-act run. |
| OpenStay fast tier at the prior revision | 1,996 passed, 893 deselected, no stale package. 251.758 seconds. | The 60-second time gate failed. No threshold or test selection was relaxed. |
| Interactive examples | 25 local checkout and 9 application SDK and host cases passed. Pinned receipt schema and both T17 payment orders plus concurrent replay passed. An earlier 375-pixel browser trace completed 20 actions without recorded layout or off-origin issues. | One operator, fixtures only. The T17 UI separates the two races. Only the SDK schedules exercise the four-worker overlap. |
| Source, model and graph checks | Both manifests, the 1,246 entry trace, 28 rows, 401 links, seven fixture families, negative controls and exact candidate input gate passed. | 21 of 28 have narrow product observations and seven have finite models only. Release preflight refused the production claim. |

The package evidence records the full Docker selection on a clean detached checkout.
The test containers had networking disabled. The runs emitted nine Starlette
deprecation warnings and three Pydantic field alias warnings.
Package counts exclude the focused reruns and host demonstration. The standard
`test-all` target below repeats the entire selection. Two existing expected failures
in `tests/scenarios/narrative/test_act1.py` require the real node interactions.
The contract snapshots, schemas, static boundary rules and import canaries passed.
Local verification ran the workflow stages separately. The host launched the
isolated Docker jobs and checked their logs against the pinned test names.
There was no nested Docker daemon or hosted GitHub run.

The integrated branch spans several owners. The standalone CLOSE-only ownership filter rejected unrelated paths on this branch. A separate inventory found one owner for every changed path. Run the package tests in integration mode with the pinned SDK and specification locations exported as above. Retain individual ownership checks for single-package work.

```sh
make docs-check close-test checkout-check t17-check WPFLAGS=--no-ownership
make contracts-check boundaries-static test-all
python3 -B tools/wp_check.py NODE --no-ownership
python3 -B tools/wp_check.py GATE --no-ownership
python3 -B tools/wp_check.py LEDGER --no-ownership
python3 -B tools/wp_check.py SPINE --no-ownership --no-lint
```

To reproduce the earlier selected node cases in the PoC checkout, use

```sh
K='test_lookup_of_missing_quote or r10_u1 or r13_every_ledger_request or r11_act1_app_shapes_end_to_end or stage4_act1_end_to_end or r2_f14_crash_after_sign or r12_reconcile_peer_confirm or r2_f14_f16_crash_after_send or r13_slow_final_vs_drop_ack' python3 -B tools/wp_check.py NODE --no-ownership --no-lint
K='test_recheck2_money_repro or test_act2_royalty or journal' python3 -B tools/wp_check.py LEDGER --no-ownership --no-lint
```

## Deterministic cases and stress

The [original commerce suite](https://github.com/worldwideagent/wwaa/blob/669fc239dcbfb5d0b53a6112d066dfa413589c1f/tests/test_commerce.py)
retains CLS-T01–16. [CLS-T17](https://github.com/worldwideagent/wwaa/blob/669fc239dcbfb5d0b53a6112d066dfa413589c1f/tests/test_commerce_t17.py)
uses independent clients, file-backed stores, synthetic signers and a shared
authority. Separate owners and shared operators are fixture variations.

| Cases | Verified observation |
|---|---|
| T01–04 | Delay, lost reply, opposite commit orders and explicit action kept the original identity. |
| T05–08 | Binding, children, restored writer and signer interruption checks refused unsafe transitions. |
| T09–12 | Capture versus void, partial remedy, successor exclusivity and evidence binding passed. |
| T13–16 | Export and resume, contradictory evidence, pending exposure and coverage recovery stayed distinct. |
| T17-A/B | Withheld void prevents premature success. A winning charge remains spent through a pending remedy. Even a free claim waits. |
| T17-C | All six orders of R (first decisive receipt), B and C under both payment outcomes, zero and seven-unit prices, and one or several operators. 48 forced combinations. Repeated authorization after stale eligibility reads. |
| T17-D/E | Alias replay and old evidence preserve history. Contradictions are retained before claim, after reservation, at outbox, after dispatch and after later replacement. |
| T17-F | Charge 8, return 6, retain 2. With 100 net leaves 98 then 91, gross leaves 92 then 85. At 10 only net fits a paid 7-unit successor. |
| T17-G/H | Old writer and outstanding delegated slot block action. Rollback, loss at handoff, reopening and replay exercise durable boundaries. |
| T17-I | Silent payment past deadlines leaves exposure intact. Reconciliation can progress after sufficient evidence. |

The pinned [schedules](schedules.json) record 100 four-worker file-backed
runs in 77.5 seconds, seed 561017. Capture won 53, void 47. B won 50 and
C won 50. In 23 runs both initial claims were refused before retry. Each
broker ordering occurred. The checker compares both rounds of claims with
the final journal, budget adjustment, signed instruction and outbox. No failure or timeout was observed. The earlier
[development sample](https://github.com/worldwideagent/wwaa/blob/669fc239dcbfb5d0b53a6112d066dfa413589c1f/evidence/commerce-t17.json)
had a different distribution. Replay from the recorded order. A seed cannot reproduce concurrent commit timing. One Python process runs the threads. No cross-host crash,
storage power cut or multi-process lease proof is implied. The [SDK guide](https://github.com/worldwideagent/wwaa/blob/669fc239dcbfb5d0b53a6112d066dfa413589c1f/COMMERCE.md#reproducing-a-concurrent-result)
lists replay and longer-run arguments.

## Bounded exploration

The [additional models](BOUNDARIES.md) covered 619 states and 2,985 enabled decisions
across 20 separate machines, including self-loops. Each has a positive trace, an adverse
ordering, an explicit recovery, a goal reachable from every state and a rejected mutant.
The totals sum 20 separate state spaces. They do not cover arbitrary joint interleavings.

[model.py](model.py) complements the earlier published model. The commerce
state has one payment identity, a pending refund and two final refund amounts,
three closure bits, one observed outcome, one adjustment, two writer epochs,
two successor bits, dispatch bits and a dispute flag. Replays include loops.
It explored 304 states and 1,628 transitions. Safety checks found no forbidden
prefix. The 72 conflict states require review. Knowledge has one source and
correction, stale and restored projections, a candidate, current claim and
earned bit. It reached 31 states and 118 transitions without a stale approval
or lost earned claim. Mutants for generation, child coverage, double posting,
lease, conflict and projection all produced [counterexample prefixes](model-results.json).

The reverse reachability search finds a path to dispatch or corrected approval
from every non-review state. This is existential recovery under cooperative
delivery, funding, valid authority and an eventually scheduled enabled action.
It is not a guarantee that every scheduler is fair. Silence, a permanently
lost authority or unresolved contradictory evidence can prevent completion.
These finite bounds exclude unbounded histories, arbitrary additional children,
independent effects, conflicting physical decisions or independent rollback.

## Refresh and protection

A maintainer must review additions and deletions, causality, scope and
counterexamples before changing evidence. Record actual results and source
revisions first. For an intentional model revision review the new counterexamples from
`python3 -B composition/boundaries.py --write` before committing them. With clean trees, run `python3 -B composition/inventory.py "$SDK" "$POC"`,
review the source delta and set the independent evidence pins. Run
`python3 -B composition/check.py render`, then
`python3 -B composition/trace_requirements.py` and rerun fast and product checks.
Gate controls exercise missing evidence, test path, requirement, invalid
owner, changed source, missing revision, failed result, duplicate ID,
unauthorized qualification and deleted edges.

The [review workflow](../ci/composition.yml) is inactive while GitHub
workflow permission is pending. Activation requires an authorized maintainer
to place each reviewed template in its repository's workflows directory,
update any public-export allow-list and evidence pins, and protect the gates
against unreviewed changes. Enforce required checks on protected branches
and release approvals outside the change under test. Nothing in this draft
can configure those repository settings or guarantee a hosted run.
