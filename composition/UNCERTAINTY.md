# Decisions when evidence is missing

This is a review of the [registered interactions](REPORT.md) against the proposed
[uncertainty contract](../docs/proposals/uncertainty/README.md). Each row names
one risky action, a path that can continue under its own authorization and the
minimum issue to resolve. Existing consent and safety checks still apply.
A resumption condition triggers a fresh decision at the owner. It is never a
transferable permission. See the [integration audit](INTEGRATION.md) for limits.

The last column applies [proposed CORE-102](../docs/proposals/temporal-standing/README.md).
In each example the original grant remains unrevoked. The receiver assesses
the exact consequence under the accepted terms when it can still prevent the
effect. In each example those terms make the named fact a condition of this
consequence. Where terms assign it to a separate gate, standing can be PRESERVED
and that gate withholds the effect. Assume all other conditions hold. The standing column describes a
proposed **new** effect. An original-identity status lookup may instead stop
at recovery without proposing that effect. Deployment evidence is still required.

| Interaction | Withhold while uncertain | Preserve under separate authority | Required before retry | Temporal Standing at the receiver |
| --- | --- | --- | --- | --- |
| CMP-COMMERCE-001 | New stay on the same choice | Original lookup and dispute | Close all relevant owners and descendants, recheck budget and atomically claim the choice | DEFEATED for a new stay when a second agent has already claimed the same choice |
| CMP-SPINE-001 | Promotion from a disputed dependency | Authorized historical view | Prove contiguous status and compare the current parents at commit | DEFEATED when the parent is withdrawn after review but before promotion |
| CMP-ROYALTY-001 | New allocation using changed weights | Valid earned payable | Reconstruct the original use, engine, order and rounding | PRESERVED for the original earned allocation when a later catalogue changes only future weights |
| CMP-RIGHTS-001 | Seat reuse after a stale grant | Existing valid rights within scope | Revalidate grant and supply in one consumption decision | DEFEATED when another buyer consumes the last unreserved seat before grant issuance |
| CMP-ROUTE-001 | Redirect with inherited consent | Local results | Authenticate new audience, domain and receiving writer | DEFEATED when a redirect would send private context to a tenant outside the agreed audience |
| CMP-WORKFLOW-001 | Fallback tool with wider rights | Unsigned draft | Fresh scoped mandate at launch | DEFEATED when the fallback tool asks for a write under a read-only mandate |
| CMP-COMPUTE-001 | Second worker payout | Verified completed units | Fence prior lease and deduplicate metered unit | DEFEATED for the old worker’s next unit after the scheduler reassigns its lease |
| CMP-CLEAR-001 | Spending an externally prepared slice | Other disjoint obligations | Original operator proves discharge or non-use | UNRESOLVED when the clearing operator goes offline after preparation and the slice may still settle |
| CMP-HOLD-001 | Unfunded extension or credit reuse | Protected claim and recovery | Assign fresh disjoint backing and reconcile elapsed intervals | DEFEATED for an extension when another lien consumes its required backing |
| CMP-TRUST-001 | Extra influence from affiliated evidence | Unrelated scoped observations | Deduplicate collateral and evidence origin | DEFEATED for extra ranking weight once the observer traces two receipts to the same stake |
| CMP-BORDER-001 | Redirection of an upstream payable | Private accounting on net margin | Confirm original public creditor and current authority | PRESERVED for the original creditor’s funded claim after an internal margin split changes |
| CMP-EXIT-001 | Disclosure on a stale export grant | Existing permitted archive | Verify bytes, new scope and current access | DEFEATED when the recipient leaves the permitted group after packaging but before export |
| CMP-ATTEST-001 | Admission or penalty on a contested badge | Timely warranty claim | Establish use-time predicate, scope, causation and applicable cap | UNRESOLVED for fresh admission when the badge status feed develops a gap after preflight |
| CMP-CLIENT-001 | Spend from restored delegated rights | Read-only recovery | Reconcile prior use and fence old writer | DEFEATED for a new spend once the owner confirms the delegate already spent that unit |
| CMP-BRANCH-001 | Rerouting an unconfirmed transfer | Import of scoped evidence | Establish exclusive source disposition and destination state | UNRESOLVED when a partition hides whether the destination consumed the transfer before rerouting |
| CMP-CUSTODY-001 | Automatic liability from conflicting scans | Record both handoff observations | Independent condition evidence and recognized remedy | UNRESOLVED when a second scan contradicts the first about damage at handoff |
| CMP-PHYSICAL-001 | Further use of a superseded installation | Accrued use and warranty | Bind active installation epoch and verified work | DEFEATED for new use credited to the old installation after a replacement takes effect |
| CMP-CARE-001 | Duplicate provider disbursement | Separately funded service continuity and assisted appeal | Reconcile the service unit without closing recipient eligibility | DEFEATED for a substitute’s duplicate claim after the disburser pays the original provider for that unit |
| CMP-STEWARDSHIP-001 | Release based on a single disputed sensor | Protected remediation | Check lot balance, competing liens and independent attribution | DEFEATED for a second release when recombined lots include mass already credited |
| CMP-ARCHIVE-001 | Ruling by default after loss of evidence | Alternate custody and appeal | Recover permitted bytes and reestablish notice | UNRESOLVED when the last accessible copy of required evidence disappears before review |
| CMP-IDENTITY-001 | New privilege from historical signature | Scoped prior evidence | Confirm current authorized policy, channel and recipient | DEFEATED for a new signature when the device no longer meets the agreed live signing policy |
| CMP-MIGRATION-001 | New writer activation | Original status and remedies | Account for in-flight obligations and enforce cutover | UNRESOLVED when a newly reported write is missing from the successor’s cutover history |
| CMP-GATEWAY-001 | Signing after an origin change | Original query handle | Revalidate pinned endpoint and grant | DEFEATED when the compute endpoint presents a different genesis identifier before signing |
| CMP-OPENSTAY-001 | Display of final success before commit | Prior recorded status | Reload durable local outcome and independent owner positions | UNRESOLVED for displaying success when the fixture restarts before the commit outcome is known |
| CMP-RECONCILE-001 | Replacement from an empty query | Poll original operation | Bind the original account and authoritative terminal evidence | UNRESOLVED for resubmission when a timeout leaves the original provider unreachable |
| CMP-RACE-001 | Second successor during capture versus void | Retain both reports | Serialize the payment result, close other owners and recheck at dispatch | DEFEATED for a replacement that requires non-use when the payment owner confirms capture won the race |
| CMP-TENANT-001 | Cross-account recovery on an empty replica | Isolated read-only history | Independent account binding and exclusive current writer | DEFEATED for a new export after the recovering user loses access to the original tenant |
| CMP-LOCAL-001 | New spending from contradictory finality | Previously backed unrelated work | Reconcile original provider decision and conserved budget | UNRESOLVED for spending a released amount when the provider later authenticates a conflicting capture |
