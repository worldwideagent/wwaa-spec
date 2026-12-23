# Appendix N — Outcome-trust contracts

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix M — Clearing contracts](appendix-m-clearing-contracts.md) · [Contents](README.md) · [Appendix O — Commerce and logistics contracts →](appendix-o-commerce-and-logistics-contracts.md)

<a id="page-547"></a>

## Appendix N.1 / records, authorities and transitions

<sub>[PDF page 547](wwaa-master-specification-v5.6.1.pdf#page=567) · section key `consensus_records`</sub>

**Proposed v5.6.1 application** · [279a / Decide what a receipt can establish](21-cooperative-compute.md#page-279a)

These logical records extend existing event, policy and value contracts; they do not create a second ledger or global truth authority.

| Record / scope | Mandatory field groups and invariant |
| --- | --- |
| TrustProfile / TRU-001-003,015-017 | Tenant/observer/domain, immutable profile digest, predicate, seed/cohort snapshot, calibration, stage caps, decay, missingness, diversity and threshold rules; activation authority and effective interval. |
| Observation / TRU-001,004-010 | Scoped event ID; subject/task/model revisions; issuer; predicate; evidence and outcome digests; source receipts; correlation group; measured exposure; label status/deadline; censoring; uncertainty; ACL and supersedes link. |
| Assignment / TRU-011-014 | Task/rubric digests, eligible evaluator/control clusters, evaluation-only capabilities, selection/randomness record, flag-curator evidence ACL, commit/reveal deadlines, reward policy and funded budget reservation. |
| Verdict / TRU-012-014 | Scoped assignment and stable evaluator identity; commitment, reveal, salt, canonical verdict/evidence digest, SUPPORTS / CONTRADICTS / INCONCLUSIVE judgment and review status. Key rotation does not create a second assignment. |
| Decision / TRU-021-023 | Case, allegations/duties, exact evidence checkpoint, findings/uncertainty, responsible authority, conflict recusals, reason, effective time, remedy scope, appeal and superseding decision. |
| Effect / TRU-018-023 | Decision/effect ID, plane, allowed target revision, policy, asset/reservation where relevant, idempotency key, execution state and external operation reference. Replaying an effect cannot debit twice. |

**FIELD CONTRACT SKETCH / JCS CONFORMANCE REQUIRED**

```
money = {"asset_id": "<registry-id>", "exponent": <registry-int>,
         "amount": "<nonnegative-decimal-integer>"}
commitment = SHA256(JCS({
  "domain": "WWAA/EVAL-COMMIT/2.0", "tenant": tenant_id,
  "epoch": epoch, "assignment_id": assignment_id,
  "task_digest": task_digest, "evaluator_id": stable_issuer_id,
  "rubric_digest": rubric_digest, "verdict_digest": verdict_digest,
  "salt": base64url(random_32_bytes)
}))
# verdict_digest binds the canonical verdict and evidence manifest.
# Store the salt securely; never log the preimage before reveal.
```

Use scoped uniqueness and foreign keys across tenant, assignment, subject revision and asset. Observation intake: RECORDED -&gt; VALIDATED -&gt; REVIEW_READY -&gt; DECIDED. A pending or censored label remains explicit. Audit: ASSIGNED -&gt; COMMITTED -&gt; REVEALED or EXPIRED -&gt; SCORED or VOID -&gt; funded reward effect. Case and money transitions remain separate. \[[188](references.md#ref-188)\]

> Crypto scope: legacy remains legacy; Chapters 36/38 govern selected assurance and migration.

<a id="page-548"></a>

## Appendix N.2 / acceptance and adversarial fixtures

<sub>[PDF page 548](wwaa-master-specification-v5.6.1.pdf#page=568) · section key `consensus_fixtures`</sub>

Each fixture needs an expected decision, projection change, monetary effect and retained audit evidence.

| Fixture / requirement | Required outcome |
| --- | --- |
| TRU-F01 / 001-004: replay and stage reuse | The same receipt/observation replay adds no mass. Multiple evidence rungs for one service remain correlated and respect the combined cap. |
| TRU-F02 / 005-007: correlated quorum | Three keys with common operator or model ancestry fail a disjointness requirement. Unknown lineage stays unknown; minority evidence is retained. |
| TRU-F03 / 008-010: delayed or censored label | A never-executed job and a silent 90-day window do not become success. A late failure supersedes the projection without deleting prior history. |
| TRU-F04 / 011: flag escapes isolation | A flag cannot reach production tools, user publication, live State promotion or a creator payout. An attempted capability escape is denied and recorded. |
| TRU-F05 / 012: commit/reveal replay | Wrong epoch/task/rubric, altered verdict, short/malformed salt and second commitment are rejected. No-reveal follows timeout policy; key rotation does not bypass uniqueness. |
| TRU-F06 / 013-014: invalid incentive assumptions | Constant reports, collusion, shared signals, leaked flag labels and distribution shift expose the tested mechanism's limits. Ambiguous flags void rewards/penalties under the declared policy. |
| TRU-F07 / 015-017: plurality boundaries | Empty cohort -&gt; INSUFFICIENT_COVERAGE; one guild -&gt; its support; all zeros -&gt; 0. Reproduce the three-guild table. Guild splitting cannot silently alter a frozen comparison. |
| TRU-F08 / 018-020: concurrent liabilities | Two cases cannot reserve the same free collateral. Exhausted audit/bounty budgets refuse new assignments; no invoice or fee allocation is counted twice. |
| TRU-F09 / 021-023: correction and appeal | Withdrawal repairs dependent evidence without automatic fraud forfeiture. A reversed decision appends scoped repair effects; unrelated funds remain untouched. |
| TRU-F10 / 023-024: crash and UNKNOWN | Crashes before/after projection or external payout preserve the operation ID. Reconciliation precedes retry; exactly one authorized economic effect is recorded. |

Release evidence includes fixture inputs, policy/source revisions, expected and observed outputs, cost/exposure bounds, reviewer sign-off and reproducible projection checkpoints. Publish per-domain calibration, false-positive/negative rates, abstention, coverage and label latency; do not report one undifferentiated honesty percentage.

Pilot acceptance tolerances, outcome horizons, independent-control criteria and scoring-mechanism choice remain explicit deployment decisions. Implementers must flag unresolved policy inputs. Defaults cannot authorize penalties.

[← Appendix M — Clearing contracts](appendix-m-clearing-contracts.md) · [Contents](README.md) · [Appendix O — Commerce and logistics contracts →](appendix-o-commerce-and-logistics-contracts.md)
