# Decisions when evidence is missing

This is a review of the [registered interactions](REPORT.md) against the proposed
[uncertainty contract](../docs/proposals/uncertainty/README.md). Each row names
one risky action, a path that can continue under its own authorization and the
minimum issue to resolve. Existing consent and safety checks still apply.
A resumption condition triggers a fresh decision at the owner. It is never a
transferable permission. See the [integration audit](INTEGRATION.md) for limits.

| Interaction | Withhold while uncertain | Preserve under separate authority | Required before retry |
| --- | --- | --- | --- |
| CMP-COMMERCE-001 | New stay on the same choice | Original lookup and dispute | Close all relevant owners and descendants, recheck budget and atomically claim the choice |
| CMP-SPINE-001 | Promotion from a disputed dependency | Authorized historical view | Prove contiguous status and compare the current parents at commit |
| CMP-ROYALTY-001 | New allocation using changed weights | Valid earned payable | Reconstruct the original use, engine, order and rounding |
| CMP-RIGHTS-001 | Seat reuse after a stale grant | Existing valid rights within scope | Revalidate grant and supply in one consumption decision |
| CMP-ROUTE-001 | Redirect with inherited consent | Local results | Authenticate new audience, domain and receiving writer |
| CMP-WORKFLOW-001 | Fallback tool with wider rights | Unsigned draft | Fresh scoped mandate at launch |
| CMP-COMPUTE-001 | Second worker payout | Verified completed units | Fence prior lease and deduplicate metered unit |
| CMP-CLEAR-001 | Spending an externally prepared slice | Other disjoint obligations | Original operator proves discharge or non-use |
| CMP-HOLD-001 | Unfunded extension or credit reuse | Protected claim and recovery | Assign fresh disjoint backing and reconcile elapsed intervals |
| CMP-TRUST-001 | Extra influence from affiliated evidence | Unrelated scoped observations | Deduplicate collateral and evidence origin |
| CMP-BORDER-001 | Redirection of an upstream payable | Private accounting on net margin | Confirm original public creditor and current authority |
| CMP-EXIT-001 | Disclosure on a stale export grant | Existing permitted archive | Verify bytes, new scope and current access |
| CMP-ATTEST-001 | Admission or penalty on a contested badge | Timely warranty claim | Establish use-time predicate, scope, causation and applicable cap |
| CMP-CLIENT-001 | Spend from restored delegated rights | Read-only recovery | Reconcile prior use and fence old writer |
| CMP-BRANCH-001 | Rerouting an unconfirmed transfer | Import of scoped evidence | Establish exclusive source disposition and destination state |
| CMP-CUSTODY-001 | Automatic liability from conflicting scans | Record both handoff observations | Independent condition evidence and recognized remedy |
| CMP-PHYSICAL-001 | Further use of a superseded installation | Accrued use and warranty | Bind active installation epoch and verified work |
| CMP-CARE-001 | Duplicate provider disbursement | Separately funded service continuity and assisted appeal | Reconcile the service unit without closing recipient eligibility |
| CMP-STEWARDSHIP-001 | Release based on a single disputed sensor | Protected remediation | Check lot balance, competing liens and independent attribution |
| CMP-ARCHIVE-001 | Ruling by default after loss of evidence | Alternate custody and appeal | Recover permitted bytes and reestablish notice |
| CMP-IDENTITY-001 | New privilege from historical signature | Scoped prior evidence | Confirm current authorized policy, channel and recipient |
| CMP-MIGRATION-001 | New writer activation | Original status and remedies | Account for in-flight obligations and enforce cutover |
| CMP-GATEWAY-001 | Signing after an origin change | Original query handle | Revalidate pinned endpoint and grant |
| CMP-OPENSTAY-001 | Display of final success before commit | Prior recorded status | Reload durable local outcome and independent owner positions |
| CMP-RECONCILE-001 | Replacement from an empty query | Poll original operation | Bind the original account and authoritative terminal evidence |
| CMP-RACE-001 | Second successor during capture versus void | Retain both reports | Serialize the payment result, close other owners and recheck at dispatch |
| CMP-TENANT-001 | Cross-account recovery on an empty replica | Isolated read-only history | Independent account binding and exclusive current writer |
| CMP-LOCAL-001 | New spending from contradictory finality | Previously backed unrelated work | Reconcile original provider decision and conserved budget |
