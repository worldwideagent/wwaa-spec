# Temporal Standing integration review

**23 December 2026 · Engineering evidence for the review branch.** [CORE-102](../docs/proposals/temporal-standing/README.md) contains the proposed protocol rule. [Conformance histories](../docs/proposals/temporal-standing/CONFORMANCE.md) describe observable outcomes. This document reviews a particular implementation and its limits. No implementation choice below is a prerequisite for WWAP.

**Follow-up.** Read the [downstream evidence study](DOWNSTREAM.md) for the separate Node.js inventory receiver, the SDK callback fix and the new strict local checks. Results on this page refer to the initial review at `1c9c75f`.

## What changes

The existing [point-of-use guard](../docs/v5.6.2/wwaa-master-specification-v5.6.2.md#page-51a) already requires continuity. Tim Zlomke's contribution makes that duty testable even when nobody revokes the original grant. Ask an independent observer to count what the receiver actually did after a material change. A valid signature, successful admission, historical receipt and present authority answer different questions.

| Question | Owner and evidence | Failure to avoid |
| --- | --- | --- |
| May the receiver cause this new effect? | The last effective writer must establish standing under the accepted conditions and pass every independent gate. | Reusing approval after the room closes or the audience changes |
| What happened to the original command? | Recover its exact operation and result from the responsible owner. | Replaying a charge, or treating a new refusal as proof of prior non-use |
| What is the current disposition? | Account for later versions, corrections, outstanding children and every relevant owner. | Treating an earlier successful receipt as current after reversal |
| May the result be shown or forwarded? | The disclosing receiver checks current purpose, recipient and permitted view. | Revealing a private result through a retry, dispute or redirect |

## Review across profiles

The [matrix](UNCERTAINTY.md) gives one example per registered interaction. The [401 graph links](REPORT.md) identify shared resources and dependencies. These are review coverage and model checks. They cannot substitute for an adapter test at each actual writer.

| Area | Consequence for review |
| --- | --- |
| [Authority and version negotiation](../docs/v5.6.2/wwaa-master-specification-v5.6.2.md#page-39a) | Refine CORE-101. Keep CORE-09 recovery, old profiles and existing receipt vocabulary. Preserve the signed terms while checking mutable conditions. See [EC-04](../challenges/04-license-change.md). |
| [SPINE and withdrawals](../docs/v5.6.2/wwaa-master-specification-v5.6.2.md#page-102a) and [partition reconciliation](../research/partition-reconciliation/PROPOSAL.md) | Retain evidence available at the historical frontier. Reconsider current promotion, forwarding, model use and disclosure separately. A merged history cannot elect a writer. Treat uncertain cutover or remote order as a gap. |
| [Commerce closure](../docs/v5.6.2/wwaa-master-specification-v5.6.2.md#page-735a), [border](../docs/v5.6.2/wwaa-master-specification-v5.6.2.md#page-192) and replacement | A failed local predicate does not fence the original slot. Keep reservation, payment, order and descendants independent. Even after closure, require current need, standing, funding and exclusive choice at successor dispatch. |
| [Work and capacity](../docs/v5.6.2/wwaa-master-specification-v5.6.2.md#page-279a), [care](../docs/v5.6.2/wwaa-master-specification-v5.6.2.md#page-335a) and physical effects | Reassignment defeats a stale worker's new act. Preserve payment earned before reassignment. Check replacement providers independently and continue authorized assistance under separate backing. |
| [Clearing](../docs/v5.6.2/wwaa-master-specification-v5.6.2.md#page-178a) and [economic observation](../docs/v5.6.2/wwaa-master-specification-v5.6.2.md#page-37b) | Recheck permission to release funds. Preserve beneficiaries and accrued claims under the pinned policy. No change to Epoch-0, supply, rates, oracle authority or allocation. The [existing rounding disagreement](INTEGRATION.md) still prevents automatic interchange. |
| [Evidence and panel review](../docs/proposals/uncertainty/REVIEW.md), [export and substitution](../docs/proposals/uncertainty/README.md) | Distinguish an authorized remedy, a reviewer's eligibility to see private evidence and power to enforce a decision. Re-evaluate disclosure on new release. Preserve scoped appeals. A panel cannot confer missing owner finality. |

## What the SDK actually demonstrates

Reviewed [SDK main at 7dd2e9c](https://github.com/worldwideagent/wwaa/tree/7dd2e9cc4989a974c050456dc452c5e6e566fde5) and [the evidence pin at 21efdfc](https://github.com/worldwideagent/wwaa/tree/21efdfcf00b59dc00aa3a50173e64051cf3590e8). The five changed files cover release, wire and client behavior. The commerce code and fixture are identical.

The [replacement check](https://github.com/worldwideagent/wwaa/blob/7dd2e9cc4989a974c050456dc452c5e6e566fde5/wwaa_core/commerce.py#L989-L1082) checks continuing need for successors. The [owner journal](https://github.com/worldwideagent/wwaa/blob/7dd2e9cc4989a974c050456dc452c5e6e566fde5/wwaa_core/commerce.py#L397-L457) validates the command and current writer, replays the stored result for an exact duplicate and lets the application check local business conditions when performing a new effect. These checks have different scopes.

The [SDK experiment](test_standing_sdk.py) uses a temporary order database, unchanged signed instruction, independent reader, booking table and an undrained dispatch queue. A second writer competes for the same local state. Reopening the journal exercises durable replay within one process. No response reaches the broker. The original reservation stays encumbered.

| Experiment | Observed result |
| --- | --- |
| Valid command, change before first write, and missing condition | One booking on a permitted path. Closure refuses both attempts. Missing state holds twice. Fresh eligibility then permits one booking. |
| Competing write between check and commit | The competing local write is excluded until execution commits. In the opposite order closure is already visible and prevents execution. |
| Independent owner disappears | A simulated unavailable owner forces a hold. Reconnection confirms closure. Even a later open observation is insufficient in the fixture without protection through use. |
| Lost acknowledgement and later closure | The same command returns the original result with one booking and one queued instruction in total. |
| Authorized local reversal | Replaying EXECUTE still yields historical EFFECT_FINAL revision 1. Current status reports EFFECT_REVERSED revision 2. This fixture reverses only an undrained local instruction. |
| Exception after tentative writes | Raising a refusal rolls back both writes. A later eligible retry commits once. |
| Two intentionally faulty callbacks | Omitting the check commits a prohibited booking. Returning false without writing can leave a signed success with no booking. The tests pass by reproducing both failures. |

**SDK integration consequence.** The [documented callback](https://github.com/worldwideagent/wwaa/blob/7dd2e9cc4989a974c050456dc452c5e6e566fde5/COMMERCE.md#L22) must raise to veto the transaction at both reviewed revisions. Its return value is ignored there. [wwaa pull request 3](https://github.com/worldwideagent/wwaa/pull/3) proposes that returning False also vetoes and rolls back. The two checks named after this behavior accept either outcome, but never a refusal that leaves a success behind. The application must keep the decision, business update and executable work within its enforceable boundary. A rolled-back attempt can still be pending. Compare the separate [terminal fence regression](https://github.com/worldwideagent/wwaa/blob/7dd2e9cc4989a974c050456dc452c5e6e566fde5/tests/test_commerce.py#L142-L156). The fixture's local refusal labels have no wire meaning. Check disclosure separately before returning a stored result to a caller.

## OpenStay and external limits

[OpenStay main at 63d24e6](https://github.com/worldwideagent/wwaa-poc/tree/63d24e6a594568a43a12de6efb7ef8940e8f17f4) has the same tree as [pin eb8b146](https://github.com/worldwideagent/wwaa-poc/tree/eb8b146298f9525a88e5c25ba90430d67b755183). [Intake](https://github.com/worldwideagent/wwaa-poc/blob/63d24e6a594568a43a12de6efb7ef8940e8f17f4/protocol/wwaa_services/agent_node/runtime/border_intake.py#L142-L204) distinguishes missing evidence from denial. The [local checkout](https://github.com/worldwideagent/wwaa-poc/blob/63d24e6a594568a43a12de6efb7ef8940e8f17f4/protocol/wwaa_services/agent_node/commerce_close.py#L430-L460) and [demo adapter](https://github.com/worldwideagent/wwaa-poc/blob/63d24e6a594568a43a12de6efb7ef8940e8f17f4/tools/t17_adapter.py) exercise a local service. The three owners in the demo do not establish how independent payment, inventory or booking services keep a fact true at their commits.

Before claiming end-to-end coverage, repeat the histories at each final owner, including delayed workers, reorderings, failover, timed-out submissions and post-recovery disclosure. Instrument the actual queue, egress and rail. Document what prevents stale work through use and what happens when it fails. If that evidence is unavailable, withhold the affected action and narrow the claim. No live deployment, remote finality, confidentiality guarantee, or release qualification is asserted.

## Verification record

The following results are from the Temporal Standing review. The suites overlap. Counts must not be added or treated as coverage of live authorities.

| Scope | Result and limit |
| --- | --- |
| Proposed rule | 18 model histories and 36 observations passed. Ten local receiver checks passed separately at each SDK revision. Two are negative controls. The [integration review](REVIEW-2026-12-23.md) later added three histories (TS-T19 to TS-T21) for 21 histories and 43 observations. |
| Pinned composition | Input inventory and seven recorded journey outputs matched. All 74 observer checks, including 12 liquidity scenarios, and the 27 SDK checks in verify20 passed. The Docker step was unavailable. |
| Full SDK suites | 301 passed on the evidence pin and 319 on main. Each run had one failure in the real signer subprocess because this host denied Unix-domain socket creation. |
| OpenStay | 145 native gate and commerce closure tests passed. The three T17 demonstrations passed. Of seven additional named interoperability cases, the rights case passed and six could not start the cold-device fixture under the same socket restriction. |

No checks were relaxed to obtain these results. Repeat the signer, independent peer, complete container and extended stress gates on a capable host before any release claim. No additional product combination receives production qualification.

## Reproduce

From the spec root with Python 3.12, the first two commands require only the standard library. The third accepts a separately collected JSON trace in the [fixture format](../docs/proposals/temporal-standing/CONFORMANCE.md).

```sh
python -B composition/check.py fast
python -B composition/test_standing.py
python -B composition/test_standing.py --trace /path/to/observations.json
```

The portable suite checks 21 histories at 43 observation points, all 27 three-valued input combinations for the example eligibility rule, and rejection of faulty traces. The model simulates order and gaps. Trace equality checks observations only. Preserve independently inspected boundary evidence alongside any report.

Run the following separately against a trusted SDK checkout with its test dependencies, including pytest, cryptography and rfc8785. The updated command runs twelve checks. Historical mode reproduces the previous false-success behavior. Use the veto mode for the proposed fix. Its module paths must resolve to that checkout.

```sh
python -B composition/test_standing_sdk.py --sdk ../sdk-pin --false-hook historical
python -B composition/test_standing_sdk.py --sdk ../sdk-evidence --false-hook veto
```

The [review workflow template](../ci/composition.yml) runs the receiver checks against the pinned SDK separately from the portable suite. Existing [product and release checks](CHECKS.md) remain required. These tests neither replace those checks nor alter the production flags.
