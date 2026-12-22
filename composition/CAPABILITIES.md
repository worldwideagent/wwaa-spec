# Compatibility and capability decisions

These checks address the [v5.6.2 review](../docs/v5.6.2/README.md).
No release, new operating agreement or live provider certification follows from them. See [the candidate record](evidence.json)
for exact public revisions and [the coverage table](REPORT.md) for exclusions.

## Negotiation and recovery

| Combination | Accept | Refuse or hold |
|---|---|---|
| Issued v5.3 and v5.6 | Retain their own terms, signatures, decisions, historical receipts and independent profile negotiation. The old edition numbers still identify those editions. | A prior success, package name or version string cannot assert CORE-101. |
| [Composition proposal in v5.6.2](../docs/v5.6.2/wwaa-master-specification-v5.6.2.md#page-37a) | Explicitly assess CORE-COMPOSITION in addition to each selected profile. Reading the proposal is optional. Passing the duty for enabled combinations is mandatory for any claim under it. | No new identifier on the wire, optional profile inferred from another one, forced economic rail or new global signer. |
| Public SDK 5.6.1 at eb05b1b vs [SDK 5.6.2](https://github.com/worldwideagent/wwaa/tree/21efdfcf00b59dc00aa3a50173e64051cf3590e8) | WWAP/5.3 framing and WWAP-COMMERCE-CLOSE/1.0 are retained. The packaged reading guide still targets v5.6. Pin the source revision. | Reject stale owner authority, inconsistent evidence and a successor dispatch without the current need callback. Upgrade callers before switching writers. |
| [VOUCH-LIQUIDITY/0.1 proposal](../docs/v5.6.2/WWAA-KNC-economics.md#page-37b) and [SDK reader](https://github.com/worldwideagent/wwaa/blob/21efdfcf00b59dc00aa3a50173e64051cf3590e8/ECONOMIC-OBSERVATORY.md) | The optional reader evaluates selected observations offline. Epoch-0 and the 10 KNC sponsored consultation retain their terms. | No issuance, posting, budget release or replacement may rely on an observed price. The 12 KNC example remains a research scenario. |
| Scoped compute client and matching operator | Require explicit origin, domain, genesis, epoch, signing authority and terms. Retain the lookup handle before a potentially chargeable request. | An earlier unscoped grant cannot authorize fresh work. Reissue for matching peers. Preserve already accepted work, status and historical receipts. A lost reply or HTTP error does not establish a refund. |
| [OpenStay](https://github.com/worldwideagent/wwaa-poc/tree/eb8b146298f9525a88e5c25ba90430d67b755183) | The local application SDK and the public SDK have separate module trees. T17 starts a fresh external adapter. Compose uses its original ledger. | Do not import either journal into the other, backdate a UI confirmation, infer closure from a missing quote, or use the new demo to authorize a Compose payment. |

Before migration, inventory outstanding reservations, delegations, signing and
review rights, evidence retention, liens, grant IDs and outbox routes. Stop
old writers at their actual effect boundaries. Back up related files together.
An OpenStay memory store requires the original tenant and an independently
retained chain checkpoint for first adoption of a populated legacy file.
Keep historical access separate from fresh actions. If a previous binary
cannot enforce a new fence, use read-only export and supervised recovery.
Do not roll back by starting that binary as another writer. Reconcile issued
rights and late replies before resuming. No compiled graph is required at runtime.

## Adapter boundaries

In the following table I means initiation, O observation, S supervised recovery,
C definitive closure and R replacement. A letter applies only inside the named
fixture. An omitted letter carries no qualification. A dash means no runtime
adapter was qualified. Rows with several names share the same missing final
authority or exact enforcing path.

| Scope and adapter | Level | Final authority, identity and observation | Retention, downstream gap, correction and fallback |
|---|---|---|---|
| SDK SQLite transactional effect hooks, three-role and separate owner tests | I O S C R | Owner journal keys bind principal, issuer, role, original slot and intent. Capture and void serialize in the local transaction. Broker verifies signed role, children, command lineage and the current writer. | Refusal and command records live for the life of the intact files. Only transaction-local effects qualify. An independent processor, writer copy, offline delegate or expired proof invalidates this assumption. Keep liabilities and seek evidence. Full and agreed partial remedies preserve gross and fee. |
| Earlier single-provider SDK broker | I O S | Reconcile the original operation, provider and intent under its verifier. | Signed local rejection can resolve only its own scope. Never release a separate owner or automatically rebook from it. |
| OpenStay single-owner example | I O S C R | One effective writer, one actor and three role records. The owner checks the journal and signatures. The UI checks consistency. | Local test units, file-bound replay, adjacent witness and no offline rights. Unknown, overdue and disputed exposure remains reserved. Copying both files is outside the profile. |
| OpenStay T17 | I O S C R | Three SDK owner journals, two independently opened broker clients and one local choice authority. | All keys remain under one simulation operator. Restart reopens the completed step. Display logs are observations. No durable distributed UI outbox, independent rail or irreversible provider handoff. |
| PoC Compose KNC test balances and holds | I O S | Sequencer, validators, signed account, operation digest, policy and original ledger status. | Local journals govern replay. An expired quote or missing submission is unresolved. No full Chapter 39 backing, external reversal guarantee or automatic cross-owner replacement. |
| SDK VOUCH fixed-supply allocation and funding callbacks | I O S | Local postings, exact asset and authenticated funding snapshot, integer arithmetic and horizon tests. | No independently enforceable seller lien, public disposition, spendable fee-cover exchange or external warranty continuation. Retain the claim, report a breach and obtain funded review. |
| SDK local CLEAR helper | I O S | One SQLite book identifies each whole source slice and its batch. The host supplies canonical identities and the authorization decision. Prepared and disputed principal stays reserved. | Retain postings and batch history for the life of the obligation. Retry returns the original result. Query current phase separately. No independent participant, external decision or multilateral netting. |
| SDK observer ranking | O | The caller supplies one observer, one scope, outcome identities, funding origins and collateral. Linked records remain available for review. | Rebuild from a complete snapshot. The helper has no durable evidence store and grants no financial or adjudication authority. |
| KNC-Internal, KNC-External and external VOUCH-HOLD | — | No distinct deployable payment adapter with independently verified refusal and capture serialization in the reviewed products. | Do not infer a production rail from the PoC name or internal hold. No authenticated finality, alias, adjustment or retention qualification. |
| Card, bank transfer, ACH and optional blockchain | — | No concrete provider integration, provider agreement, authorized sandbox or downstream expiry guarantee identified. | No provider-specific promise was used. Disable dependent automation. Preserve references and obtain authoritative evidence. A sandbox alone could not qualify production. |
| SDK local SPINE State and projected reads | I O S | Local adjudicator locks exact parents, retains decisions by operation, orders outbox positions. Cache must match the authority. | Index restore is replayable. A restored authority requires an external continuity mechanism. Uncertainty blocks new dependent truth. Prior payments survive. |
| [Portable SDK worker](https://github.com/worldwideagent/wwaa/blob/21efdfcf00b59dc00aa3a50173e64051cf3590e8/wwaa_core/active_state.py) | O S | A local writer associates each pending operation with its own hold. Captures and retained holds count separately. The reconciler verifies the underlying decision. | Preserve an older budget shortfall. Reconcile existing work and block new obligations and cutover until exposure fits the budget. An independent writer still needs a fence at the effect owner. |
| Compute worker and CLI | I O S | Explicit actor, job, terms, audience and lease. A public consultation has a separate scoped recovery handle. | A job lookup cannot authorize another unit. Independent streaming cancellation, no-egress hardware and every remote execution alias remain outside evidence. |
| Portable state, signed evidence, key changes and transfer | O S | Exact signed payload, original policy epoch and current authorization are distinct. Local cutover and tenant tests have a single authoritative domain. | Retain historical records and outstanding rights. No automated upgrade of a foreign owner, new credential assurance, independent archival SLA or failover guarantee. |
| Discovery, ranking, translation and tools | O | The observed public site serves discovery and documentation. A selected endpoint or suggested answer cannot delegate authority. | No executable AgentFacts/NANDA, MCP, A2A, HireTenure, Virideon, NLI or EBR bridge was identified in the audited operator paths. Preserve local operations. Require fresh authority at each new effect boundary. |
| Physical inventory, carriers, installation, care, stewardship, independent archive and panels | — | Simulated facts and incomplete local analogues only. No real professional, custodian, clinician, beneficiary or adjudicating authority is connected. | Require explicit independent evidence, privacy and continuity guarantees before enabling dependent action. Refer to authorized assistance. |

An external adapter needs a scoped identity and operation lookup, a declared
idempotency horizon longer than every delayed path, durable refusal at the
last capable executor, verifiable payment and partial reversal history, current
writer fencing, claims and dispute funding, and adverse and recovery evidence
under its own accepted terms. Unilateral local expiry never supplies those facts.
If an owner cannot prove a possible capture dead, an automatic replacement may
wait indefinitely. That must not suspend unrelated local work or assisted review.

## Bundle decisions

* **P0 Solo** can enter isolated review for local memory and tenant reopening.
  A verified authority restore, offline allocation or branch merge needs more evidence.
* **P1 Core** can rehearse the fixed-credit cases. Withhold live commerce,
  automatic cross-provider substitution, evidence export beyond recovered grants
  and any claim of protected indexed funding.
* **P2 Mesh** remains unqualified for route, trust and branch composition.
  Require source and destination fencing plus tenant-isolated discovery tests.
* **P3 Cooperative services** can test the pinned compute boundary. Require
  independent worker, cancellation, budget, payout and CLEAR evidence before
  broader rollout.
* **P4 Commons stewardship** remains fixture-only. Require competent authorities,
  funded continuity, appeal, health and custody evidence before any operational use.

No bundle receives a production verdict. A narrower approval must name only the
tested scope and versions, demonstrate disablement of every other claimed effect,
preserve pending work and survive independent review.

## SDK boundaries

The [chapter map](https://github.com/worldwideagent/wwaa/blob/21efdfcf00b59dc00aa3a50173e64051cf3590e8/SCOPE.md) separates 14 chapters with local reference code, five with selected client calls and 21 outside the package. The counts identify starting points for review. No bundle is certified. Use `wwaa-client scope --chapter 40` offline.

The fixed-origin verifier requires a verified genesis and independently established ingress. A plain internal HTTP hop cannot prove public TLS termination. Keep scoped funding and worker submission disabled on that path. A missing payment reply, failed lookup sync or unresolved old writer requires the original identity and assisted recovery. An indexed funding stop survives a fresh verifier result. A deployment with a clock that can move backwards cannot rely on expiry for automatic execution.

The single-book clearing helper can preserve a prepared share slice through a dispute and restart.
The host remains responsible for identifying the source debt, obtaining consent and authorizing the
outcome. Retain the prepared balance until a decision is durable. Before downgrading a book with open
batches, stop all writers and preserve clearing records, posting IDs, account balances and earlier holds
together. Continue with a compatible writer or assisted recovery. The older writer cannot interpret
those reservations. A local rank, funding observation or signed receipt cannot settle another book.

The [20-interaction review](LOCAL.md) distinguishes product observations from model-only decisions.
P0 has four local subsets, P1 eleven, P2 two and P3 four. P4 remains model-only.
The [bundle decisions](#bundle-decisions) still apply to all five bundles.
