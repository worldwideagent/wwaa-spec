# Findings and decisions

The first question concerned an in-flight capture racing a void. The
[published discussion](https://www.linkedin.com/feed/update/urn:li:activity:7539846599859089408/)
identifies Scott Benson's concern about recovery after a lost acknowledgement.
The exact permalink for the follow-up was not independently established.
Credit is for the question and the coverage it prompted.

## Three decisions and one reassessment rule

1. The authority controlling the final payment effect decides capture versus
   void. Record it before issuing terminal evidence. A signed pending request,
   silence or a later local timestamp is insufficient.
2. Each owner must establish closure of its own binding, including aliases,
   outstanding workers and children. Aggregate authenticated evidence and
   check the meaning of the resulting state. Active capacity or an unpaid
   liability can still preclude substitution.
3. A current authoritative choice writer admits at most one replacement. It
   checks current need, terms, generation, finality and gross or net funding
   in the committing transaction. It persists dispatch intent and checks the
   guards again before sending. A downstream executor needs its own fence.
4. Proposed DEC-227 through DEC-230 and CORE-101 require this analysis for
   every enabled combination. [The manuscript](../docs/v5.6.2/wwaa-master-specification-v5.6.2.md#page-42a)
   retains all earlier decisions and independently negotiated wire identifiers.

## Defects, gaps and limits

These entries describe the original [v5.6.1 review](BASELINE.md) at the revisions
cited below. See [the current inputs](evidence.json) before applying any result
to a different checkout.

The [SDK witnesses at 4e7b931](https://github.com/worldwideagent/wwaa/blob/4e7b931359b708547977b2dfcef8481941cbad3a/tests/test_commerce_composition.py)
failed before the [owner and broker repair](https://github.com/worldwideagent/wwaa/commit/0df1fc4582f0f170f4fe1382cdfa594012cbc1fc).
The checks below concern isolated, cooperative authorities. Severity reflects
the consequence if the unsupported behavior were used to admit an effect.

| Owner · severity | Minimal input and previous observation | Decision and result | Remaining boundary |
|---|---|---|---|
| Payment · critical | Capture, return six, observe three money-bearing callbacks. | Only the payment effect receives six. Regression passes. | External posting and rail settlement need independent idempotency. |
| Final owner · critical | Withdraw lease inside an effect hook. An old decision committed. | Recheck authority before commit and roll back the local effect. Regression passes. | Remote effects cannot be rolled back by SQLite. |
| Choice writer · critical | Transfer the writer during the need check. The stale claimant acquired a generation. | Writer rechecked before commit. Another current claimant can proceed. | The lease source must fence all writers. |
| Dispatch · critical | Reserve, restart and omit current need. A successor was executable. | Require current consent at successor handoff. Regression passes. | The integration must supply fresh facts. |
| Funding · critical | Withdraw cover between outbox and signing. A usable command escaped. | Revalidate funding and keep the reservation. Regression passes. | External cover still requires an enforceable guarantee. |
| Broker · critical | Reference an unsigned close entry while the signer is offline. The choice released. | Retain exposure and require an issued binding. Regression passes. | A malicious independent issuer still requires adjudication. |
| Review · critical | After closure, supply a signed reversal for an unknown remedy. Evidence was discarded. | Preserve and suspend the affected choice, account for newly discovered exposure. Regression passes. | No automatic dispute judgment. Preserve existing successors. |
| SPINE · high | Original SDK has no durable parent binding. Old evidence could not be qualified as current. | Added opt-in StateJournal. Both commit orders, cascade, gap and restored projection tested. Missing capability addressed locally. | Authoritative rollback, remote branches and offline merge remain open. |
| OpenStay memory · critical | Capture under synthetic tenant A and reopen the same file under B. A prior revision was returned. | Pin the first owner under writer serialization. Require a prior tenant and chain checkpoint for populated legacy files. Reopen, assignment race and signed-context checks pass. | No defense against someone replacing all storage or supplying a false external checkpoint. |
| Compute · critical | Move a cached authority to another local domain or lose the reply after submission. | Verify live scope, reject unpinned work, retain a bound lookup handle and verify settlement evidence. Synthetic client and operator checks pass. | Existing scoped execution requires matching peers and reissued authorization. |
| Site and operator · high | A local request could fall through to chargeable processing. A service error implied a refund. | Local requests stay local. An ambiguous reply is reported as unresolved. Verify restored budget references against receipts. | Deployed service remains unchanged. No public test transactions. |
| PoC test owner · high | Signed fee terms named the recipient as payer. The ledger refused before fee, freeze and conservation checks. | Corrected fixtures use the signer. Wrong-payer refusal remains tested independently. No ledger guard relaxed. | Synthetic ledger observations only. |
| Docs and integration · moderate | Clean checkout lacked a generated directory. A rendering directory and undocumented workflow path later failed the plane check. | Document generated files without a required path, isolate rendering and record the workflow plane. Docs and 106 boundary tests pass. | CI templates require activation. |

## Invariant crosswalk

| Review key | Contract owner and clauses | Enforcing operation | Adverse evidence |
|---|---|---|---|
| INV-PAY-FINALITY-01 | PAYMENT, CORE-97 and CLS-007–015 | OwnerJournal.process | T09, T17-A/B |
| INV-RECEIPT-EVIDENCE-01 | Broker, CORE-05/97/98 | validate, receive and authenticated history | T12, T17-D/E |
| INV-CLOSURE-COMPLETE-01 | Sealed manifest, CORE-98 | _latest, _closed and child coverage | T06, T17-G and missing-child mutant |
| INV-EXPOSURE-01 | Budget writer, CORE-90/95 | reserve, status and check_horizon | T15/16, T17-I |
| INV-SUCCESSOR-01 | Choice writer, CORE-100 and CLS-018 | reserve and unique generation | T11, T17-C including free stays |
| INV-ACCOUNTING-ONCE-01 | Payment posting, CORE-07/99 | receive and adjustments | T10, T17-D/F |
| INV-NO-RESURRECTION-01 | Effect authority, CORE-97 | slot, command identity and writer fence | T07, T17-A/D/G |
| INV-CLOSURE-STABILITY-01 | Broker, CORE-98 and CLS-018 | _predecessor and _dispatchable | T17-C/G and funding withdrawal |
| INV-CONFLICT-FREEZE-01 | Review owner, CLS-021/022 | receive and dispatch guards | T14, T17-E |
| INV-DISPATCH-01 | Broker and final owner, CORE-04/09 | execute, _command and process | T17-G/H and no-need witness |

These keys index the review. They do not introduce additional normative owners.
See [candidate testing](CHECKS.md), [the coverage report](REPORT.md) and
[the adapter matrix](CAPABILITIES.md) before interpreting any pass.
## Second review of the proposed SDK and OpenStay integration

[Public SDK change set](https://github.com/worldwideagent/wwaa/compare/5a9dc548b05eac40ff0e64f3c6cae784aba9ddd7...06d9999ae4d927457acc303bc0ecc9956850026f) · [OpenStay change set](https://github.com/worldwideagent/wwaa-poc/compare/eb2a0a2feac3477e954eea3c9feeea0a310559f8...be69dee040c4e5e0ef5c0731e17d12ca92abdead)

| Severity and owner | Minimal adverse history | Disposition and residual condition |
| --- | --- | --- |
| High · Budget writer | Old close intent remains unsigned. Imported release permits spending all 10 elsewhere despite 8 in question. | Recheck old credits and preserve the disputed ceiling. Versioned local writes prevent older clients updating those tables. An external lease and final-owner fencing remain essential. |
| High · Choice writer | Inventory verifier goes offline as a contradictory payment arrives. On recovery B signs before redelivery. | Keep authenticated evidence and suspend the choice. A descriptive reason cannot hide a contradictory typed decision. |
| High · Mandate and funding authorities | Signer returns after mandate expiry. A funding failure vanishes after a good reading. | Sample live clocks after signing and retain a stop on funded dispatch or horizon failure. Fixed timestamps assume continuing validity. Guard independently executable external actions separately. |
| High · Original local broker | The sole provider both rejects and confirms an operation. Arrival order decides spend. | Keep both outcomes and count the disputed amount. CMP-LOCAL-001 covers this in-process helper only. |
| High · Adjudicator and restore operator | An absent target appears then disappears before approval. A missing file is opened against a populated checkpoint. | Fence the prior promotion on vacancy. Treat an absent index as uncertain. Validate the checkpoint inside the adoption or import transaction. |
| High · Compute peers | An endpoint changes transport without changing node identity. A caller sends before the lookup path is durable. | Match independently observed origin. Persist directory entries before transmission. A terminating proxy requires its own trusted integration. |
| High · PoC reconciliation | The receiver records a nonce and stops before applying an offer. Redispatch reports a replay. | Require an application-level result. Leave the operation uncertain when status cannot be established. |
| Medium · Application SDK | Mixed owner histories or stale available funds offer replacement. The wrong remedy version is acknowledged. | Validate the whole snapshot and requested remedy. In the separate T17 demo preserve original and reversed outcomes and withhold successor payment evidence during an outage. |
| Medium · OpenStay operator | A clock moves backward after a read-only expiry observation. | Open limitation. Require nondecreasing time across restarts. Disable automatic execution where that condition is unavailable. |
| High · Conformance maintainer | Both agents are recorded as winners, observations are empty, or a workflow exists only in comments. | Match each claim to ordering and durable dispatch. Check the recorded product fields, approved commands, test paths and workflow structure. Rerun the pinned products. This cannot prove execution from a file alone. |

The current graph includes live cover, lease and policy inputs to the broker. Additional shared resources still require human review. A successful observation on a simulated fixture does not qualify a live adapter.
## Review of the 20 remaining interactions

The [SDK comparison](https://github.com/worldwideagent/wwaa/compare/06d9999ae4d927457acc303bc0ecc9956850026f...803db3d96d3f7892215afe912216e153d83d8caf)
and [OpenStay comparison](https://github.com/worldwideagent/wwaa-poc/compare/be69dee040c4e5e0ef5c0731e17d12ca92abdead...0e74b8cca2d37754e7ce3e751f6f4e7887c11e55)
contain the reproductions and repairs. The [local test map](LOCAL.md) narrows each observation to
its actual enforcing component. Runtime changes are distinct from the [reference models](BOUNDARIES.md).

| Severity and owner | Failing trace | Repair and measured recovery |
|---|---|---|
| High · SDK public exporter | Request a public historical receipt. A transport returns a full restricted opening. Valid inclusion allowed unsolicited private material into the export. | Withhold the opening and preserve prior bytes. The original redacted checkpoint exports after recovery. Recipient-specific private delivery remains unsupported. |
| High · SDK compute worker | Look up a consultation payout. A signed notice with matching details passed the earlier check. | Bind the expected genesis on the worker path and require the consultation receipt type. A correct payout for this worker and commitment succeeds. Scheduler and payout replies are simulated. |
| High · SDK checkpoint writer | Copy the old operation with its numeric epoch changed from 1 to a boolean. Host equality accepted the modified history. | Compare canonical representations of the copied operations. Reject changed history and allow migration with the original operation intact. |
| High · OpenStay rights gate | Accept a consultation, withdraw consent and retain the BOM and licence digests. The former gate still returned ALLOW. | Require the grant's consenting quote in the pinned consent set. Withhold signing for absent or expired evidence and resume with renewed authority. |
| High · New SDK clearing helper | Catch a failed statement between reserving 103 shares and recording the batch. A caller could commit the outer transaction with orphaned shares. | Roll back the entire clearing event to its savepoint. The caller can retain unrelated work and retry the same claim. Single-book only. |
| High · New SDK observer helper | Rank a funding path after excluding a sponsored return edge. The remaining edge inherited a positive score through a cycle. | Check reachability against the full scoped observation graph before scoring. The linked edge goes to review. A score provides no spending power. |

The first four failures reproduced on earlier code. The last two appeared while developing new local
helpers. The implementation checks found no further failure in the other tested subsets. The lack of
an enforcing product for ATTEST, BRANCH, CUSTODY, PHYSICAL, CARE, STEWARDSHIP and ARCHIVE remains
an open deployment gap. Their negative controls are deliberately weakened transition models.

## Follow-up on authority and recovery

The [peer changes](https://github.com/worldwideagent/wwaa-poc/compare/0e74b8cca2d37754e7ce3e751f6f4e7887c11e55...b155b8ad8b4bded14e061f93d46c220e2ddca59f) and the [SDK changes](https://github.com/worldwideagent/wwaa/compare/803db3d96d3f7892215afe912216e153d83d8caf...669fc239dcbfb5d0b53a6112d066dfa413589c1f) have different enforcement roles. These findings apply only to the supported paths listed here.

| Severity and owner | Prior observation | Current check and residual risk |
|---|---|---|
| High · receiving agent service | A correctly signed discovery message was admitted despite an incompatible domain, missing or old active writer fence, or incompatible channel. | The [receiver](RECEIVERS.md) checks its own channel and the trusted snapshot before consuming the nonce. Each corrected request succeeded. The status service remains trusted. An initial change also refused ledger-addressed messages with the wrong reason. Restoring audience checks before channel checks preserved the original refusal code. All five targeted cases passed together. |
| Medium · SDK worker checkpoint | A previously reserved or unknown operation could never checkpoint either verified final outcome. A seven-unit hold could remain stuck across migration. | Both signed outcomes passed across two transfers. A reduction applies once at first finality, to the matching operation, up to its amount. Preserve unbound holds. The trusted reconciler still authenticates decisions. |
| High · SDK local VOUCH book | A statement could fail after a posting but before updating the hold. Catching it and committing unrelated work could leave the receipt without the corresponding state. | Open, settle, cancel, transfer and bounty now use the same savepoint boundary as clearing. Five injected failures rolled back the affected event. Existing inconsistent books still require review before retry. |
| Medium · SDK receipt consumer | A signed boolean could compare equal to zero in a refund check. | Delivery and recovery share a typed job, funding and settlement check. Missing owner evidence remains unconfirmed. A signed observation alone cannot release exposure. |

Two SDK improvements refine the developer interface. Each live identity is verified once at response time. Historical verification remains separate. Public export reports exactly what it verified and can require an independently supplied block hash before writing. The signed receipt format is unchanged. Neither improvement authorizes a remote action.
