# Local evidence for the v5.6.2 review

This tooling checks an optional experiment and the existing composition exercises. It changes no manuscript, tariff, profile negotiation, endowment or deployment claim. The [publisher’s integrated master](../docs/v5.6.2/README.md) contains the proposed v5.6.1 changes. The coverage denominator for the existing [28 interactions](REPORT.md) stays separate from the [25 proposed economic requirements](liquidity.json). A related exercise demonstrates only part of a rule.

## Tested sources

| Input | Scope |
| --- | --- |
| [Specification a6e9373](https://github.com/worldwideagent/wwaa-spec/tree/a6e9373dbdadba383ea21aafdfb647f85a77ea82/docs/v5.6.2) | Publication verifier checked 12 files, both parent hashes, 781 inherited and 34 new pages, 1,298 compared PDF links and 853 Markdown targets. Disposable copies of the three numerical models passed 30 replay checks, 11 settlement scenarios and a 1,681-point control grid. |
| [SDK 21efdfc](https://github.com/worldwideagent/wwaa/tree/21efdfcf00b59dc00aa3a50173e64051cf3590e8) | The integrated candidate includes [the original reader](https://github.com/worldwideagent/wwaa/commit/826033d370acda13fb890a8060846c14e6627860) and the composition repairs. The tree matches [merged SDK main](https://github.com/worldwideagent/wwaa/commit/3ff54f6d90edd808e70cb09fd1421608a0a9bb69). Package numbers alone cannot identify this combination. |
| [OpenStay eb8b146](https://github.com/worldwideagent/wwaa-poc/tree/eb8b146298f9525a88e5c25ba90430d67b755183) | Local concept with three simulated effect owners, independent broker clients and one shared writer. The pinned public SDK is used by the interoperability harness. The receiving service can be checked independently. This tree matches [OpenStay main](https://github.com/worldwideagent/wwaa-poc/commit/63d24e6a594568a43a12de6efb7ef8940e8f17f4). |

## Executed checks

The Linux amd64 SDK container used Python 3.12.13 and pinned liboqs 0.16.0 with no external network. Its 302 passes in 174.20 seconds included 138 commerce cases and 32 observation tests. The 100 four-worker schedules at seed 561017 took 37.394 seconds. Capture won 56, void won 44. B won 45, C won 55. Both first claims failed in 26 schedules. All six relative orders occurred. The [record](schedules.json) retains the original orders and journals. Earlier stress experiments apply only to their original inputs.

The separate interoperability job reproduced the seven [journey observations](PRODUCTS.md). It passed 27 cross-authority and accounting checks, 25 checkout checks and nine host UI checks. The forced void and six-unit reversal left 93 and 91 units respectively after rebooking. A concurrent run also left 93. The checkout schema and documentation checks passed. These suites overlap.

The [33 OpenStay packages](openstay-results.json) ran 2,904 cases in 1,470.3 seconds with three slots on a shared Intel Mac. They recorded 2,902 passes and two existing expected failures. The standalone narrative fixture lacks the settled host's mandate request and a shared hold on the host release path. A verbose RUNNER rerun confirmed the exact two expected failures and 27 passes. All 100 contract files, four generated client files, eight OpenAPI snapshots and the static boundary checks passed.

The named checks found 17 SDK passes and seven OpenStay passes, including four independent receiver checks. A correctly signed request was refused for the wrong domain, stale writer, omitted writer or wrong channel. Each corrected request progressed once. A status service supplies current writer authority in this fixture. Independent external enforcement remains outside this demonstration.

The original v5.6 receipt checker accepted eight structural examples and rejected 45 invalid examples. It does not verify signatures. The v5.6 booking model reproduced the published result. The new [finite models](BOUNDARIES.md) and [commerce and SPINE schedules](model-results.json) cover bounded histories only.

The SDK wheel built from merged main ran six synthetic windows twice in an isolated environment. The expected signals were TIGHT_REVIEW, CAPACITY_REVIEW, MIXED, UNKNOWN for a missing owner, LOOSE_REVIEW and IN_BAND. Reports were identical on replay. The source snapshot retained its checksum and every report denied posting authority.

The final review ran 21 checks of the gate itself. Source inventories matched both pinned trees. The observer job passed 74 tests, including all 24 explicitly required outcomes. These overlap the SDK run. The release check correctly withheld a production claim for all 28 interactions.

## Regressions

* A worker with 7 spent and 3 independently held accepted a new 3-unit reservation against 10. The original total used the larger of pending and held totals. The [checkpoint](https://github.com/worldwideagent/wwaa/blob/21efdfcf00b59dc00aa3a50173e64051cf3590e8/wwaa_core/active_state.py) now allows overlap only on the matching pending operation. Existing legacy shortfalls permit recovery without increasing exposure. New work and migration wait for coverage.
* The [offline migration journey](exercise_products.py) originally passed a one-unit hold named grant alongside a one-unit operation named original, with a budget of one. The repaired worker correctly rejected this. That input now exercises refusal. The successful transfer binds collateral to the original operation, records the verified final decision and preserves the earlier expected observations.
* The original [sale reader](https://github.com/worldwideagent/wwaa/blob/826033d370acda13fb890a8060846c14e6627860/wwaa_core/liquidity_sales.py) could count a capture after a void or remove a refund on linked evidence. The [tests](https://github.com/worldwideagent/wwaa/blob/21efdfcf00b59dc00aa3a50173e64051cf3590e8/tests/test_liquidity_sales.py) require inconsistent chains to stop qualification. They also distinguish zero net fees from positive fees below the floor.
* The [offline observer](https://github.com/worldwideagent/wwaa/blob/21efdfcf00b59dc00aa3a50173e64051cf3590e8/ECONOMIC-OBSERVATORY.md) accepts a private journal directory. It compares the normalized inputs across observers, retains disagreements and blocks continued reliance. Callers retain trusted history checkpoints and source authentication responsibility.
* The review tooling initially accepted an edited report that substituted a different exercise for LIQ-T06. It also accepted a changed command or edition, a Boolean failure count and a workflow missing its publication verifier. The [regressions](test_checker.py) now check these cases separately. The archived report covers exactly twelve observation cases. The broader rerun also requires independent worker and economic controls.

## Limits

Run the [local gates](CHECKS.md) with the exact inputs above. Templates remain outside the hosted workflow directory. Local results cannot establish independent ownership of market evidence, provider commitments across failover, production calibration or a safe monetary intervention. The observation profile carries zero posting authority. A silent final effect owner can leave replacement suspended indefinitely. Preserve exposure, status, unrelated work and supervised remedies. The production gate must still fail.
