# CORE-104 / Vertical 10 - Distributed inference and compute exchange

**Proposed application of SD-01 to SD-08. Synthetic examination. No new wire message or settlement asset.**

A member delegates one coding job to an agent. A cooperative offers the same model through two operators. Only one route meets the member's requirement for enclave execution. When its reply disappears, the agent needs to establish what ran, which capacity remains occupied and what was charged. A second call to the cheaper route could disclose the prompt and buy the work twice.

The `inference` [starter](https://github.com/worldwideagent/wwaa/blob/5744bb426e2e663d4b8541bd400e00caf2d6e81d/SERVICES.md#distributed-inference-and-compute-exchange) extends the [original nine examinations](CONFORMANCE.md). Keep their [frozen vectors](vectors.json) and their original examination results intact. For the extended set, add the distinct case in [inference-vectors.json](inference-vectors.json). Apply the same comparison rule, including refusal of unknown fields and exact types. Implementations without this example return unsupported for its name. The rules below govern a claim to this example. The base [service profile](PROFILE.md) remains unchanged.

## What each party offers

Publish only capabilities the issuer can substantiate, through an authorized catalog or scoped feed. A broker may translate existing APIs, hosted runtimes or local schedulers. The allocation authority can be different from the service provider. Multiple cooperating providers can exchange available capacity without exposing a complete cluster inventory. No central registry, broker, particular hardware, currency or membership scheme is required.

| Example capability | Effect and evidence boundary |
| --- | --- |
| `inference.text.generate`, `inference.embedding`, `inference.multimodal`, `inference.decision` | `execute` for contracted jobs. Pin input and output semantics for each. A probability has no power to authorize a downstream action. |
| `compute.capacity.offer`, `compute.capacity.status` | `observe` for listings and status reads. Availability at lookup grants no lease. Treat private capacity and usage as scoped disclosures. |
| `compute.capacity.reserve`, `compute.capacity.release` | `execute` at the resource owner. Offer these independently when a participant can actually allocate or release capacity. Bind a lease, generation and window. |
| `inference.privacy.attest`, `inference.energy.attest` | `observe` for retrieval of existing evidence. Identify scope, issuer, measurement interval, workload and limitations. Issuing a new consequential assertion needs separate authority. |
| `inference.usage.reconcile`, `inference.outcome.evaluate` | `observe` for comparison only. Any correction to a book, a new paid job or a publication needs the applicable separate power. A settlement provider uses `settle`. |

These names are illustrative and nonexclusive. A participant can support a subset. The SDK example advertises a generator, an observing adapter and a synthetic settlement offer. The separate discovery examination also advertises capacity functions. Neither runs a scheduler.

For example, two resellers may publish the same spare accelerator. A buyer can compare both offers, but the resource owner counts that device once. Both resellers must draw on a common allocation decision or on disjoint rights issued by that owner. Adding their advertised quantities would overstate capacity.

## From discovery to the resource owner

1. **Match.** Use the [signed service offer](PROFILE.md#2-signed-offer) exactly as specified. Compare the issuer, role, capability, release, audience, terms, proof, effect and rail together. Keep private prompts, outputs, access keys, lease records and worker telemetry outside the catalog. Model or privacy policy fields added to the closed offer are malformed. Resolve labels to immutable documents before acceptance. A required predicate that cannot be checked stays unresolved.
2. **Agree.** Use [WWAP-COMPUTE/1.0](../../v5.6.3/wwaa-master-specification-v5.6.3.md#page-274) and [Appendix K](../../v5.6.3/wwaa-master-specification-v5.6.3.md#page-535) for job, quote, lease, branch, attempt, meter and result bindings. Pin the model manifest, tokenizer, adapters, sampling, context and output limits, workload, owner, allowed recipients, preemption class, deadline, verification test, tariff and aggregate exposure. Distinguish a billable capacity interval from a delivered token interval. Charging for both requires explicit terms.
3. **Authorize.** Recheck standing before releasing data, allocating capacity, consuming queued work, dispatching and posting a charge. For each new effect, PRESERVED permits only the scoped consequence, DEFEATED refuses it and UNRESOLVED holds it. An already committed result can still be recovered under separate read authority. A grant for one worker does not extend to another by delegation alone.
4. **Reserve.** The resource owner MUST serialize overlapping allocations or partition them into disjoint bounded rights. Bind tenant, resource, quantity, interval, operation, lease generation and fence. The sum of active allocations MUST stay within capacity at every instant. Each worker MUST honor the current fence at its consequential boundary. An expired offer, an unreachable worker or a timer alone cannot establish cessation. Keep unresolved occupancy unavailable for conflicting reuse until the owner establishes safe exclusion.
5. **Execute.** Enforce the [disclosure policy](../../v5.6.3/wwaa-master-specification-v5.6.3.md#page-275) at every hop, including routers, verifiers, caches, logs, shards and pipeline activations. Local-only forbids remote fallback. Require fresh evidence covering the selected workload and protected session for confidential execution. Gateway plaintext access needs its own permission. A zero-retention policy, a renewable-energy claim and an enclave are different predicates. Failover MUST NOT relax a hard requirement.
6. **Recover.** On lost acknowledgement, inspect the original operation first. Bind retries to its digest and preserve accepted stream prefixes. Separate stopping work, releasing capacity, accepting delivery, and settling money. Before replacement, fence the old attempt and resolve possible conflicting effects under the accepted closure rules. A paid or preempted partial prefix can survive cancellation. Deduplicate each billable interval across branches, retaining pending exposure under the original job ceiling.
7. **Recognize.** Metering supports a price calculation. Independently establish delivery and downstream utility for the same result before admitting that finding. A correct charge can coexist with a useless output. Preserve the actual contributor, adapter, provider, funder, evidence and correction path separately. A later refund changes eligible net support without erasing valid delivery evidence. A false execution claim removes reliance on that work. A free or member-funded use can demonstrate utility. Neither is independent KNC demand by itself.

A gateway can retain its existing API. Map the native request, scheduler job, lease and ledger posting to one stable operation. If the gateway exposes only a receipt and a token count, report the execution count as unknown. Two separate executions can produce a single debit.

## Frozen example and amounts

Use the synthetic audience `demo`, issuer `demo:service`, release `model-a:r1`, effect `execute`, terms `inference-terms-v1` and proof `inference-proof-v1`. Only `route-a` is permitted. The illustrative membership ledger is `demo:member-book`, asset `MEMBER-CREDIT`, exponent 6, proof policy `book-v1`, finality `booked` and settlement owner `demo:settlement`. The exercise requires reserve, status, reconcile and refund. An empty rail list would advertise free service. The synthetic adapter neither implements those operations nor claims they exist at a real cooperative.

One example credit buys one US dollar of usage under explicit example terms. It has no redemption right. The rates below are in microcredits per million tokens. Charge the accepted input once and the accepted output once. The example has no other fees, rebilling or fractional remainder. A different tariff must state its own rounding and conversion rules.

| Item | Units | Rate | Microcredits |
| --- | --- | --- | --- |
| Input | 10,000 | 1,800,000 | 18,000 |
| Accepted output | 2,000 | 5,750,000 | 11,500 |
| Debit for job-1 | One original job | One posting | 29,500 |
| Unused portion of ceiling | 50,000 less 29,500 | After closure only | 20,500 |

Recover `job-1` after the reply is lost. The capacity owner confirms one grant and one release of `lease-1`. The runtime observer confirms one execution through retry. The ledger observer confirms one debit. A separate observer checks the delivered `result-1` against the agreed downstream test. All required observations match. Change only the execution count to two for CONTRADICTION. Omit it or supply null for INCONCLUSIVE. A mismatch remains a contradiction even when other evidence is missing. Unknown execution must never become a zero count.

## Independent examination and limits

The [supplemental suite](../../../conformance/independent-implementation/inference/README.md) checks discovery and observation comparison, including handover of directory state. A catalog handover leaves active leases and mandates with their original owners. Keep the nine-case evidence under its original scope. Report this supplement independently under [CORE-105](../independent-implementation/README.md). Before claiming operational coverage, an examiner MUST run the corresponding controls below.

| Control | Observation at the relevant boundary |
| --- | --- |
| Preserving and defeating changes | Keep the grant live. An eligible job runs once. Revoke route permission after queueing and require zero new dispatches on delivery and retry. Missing authority holds. |
| Competing reservations and partition | Race two requesters for one exclusive slot. At most one lease wins. Deny unbacked offline allocation. A stale worker cannot commit after a proven fence. |
| Substitution and evidence | Offer the same model elsewhere. Reject a prohibited recipient before disclosure. Missing enclave evidence holds. A green-power preference cannot waive a privacy requirement. |
| Interrupted delivery | Preempt during streaming, replay a chunk and overlap another. Only agreed unique intervals under one authorized prefix can count. Keep disputed exposure pending. |
| Lost reply and handover | Resume status under the original key after a client change. Reconcile job, lease, delivery and payment separately. A missing authority blocks a conflicting replacement. |
| Accounting and attribution | Reconcile a failed downstream test, a refunded fee and a corrected execution claim separately. Prove that neither aliases nor retries multiply attribution. |

A cooperative such as [Inference Cooperative](https://inference.coop/) illustrates the choice of a member API and multiple providers. Its [gateway documentation](https://docs.inference.coop/guides/what-happens-with-your-data/) distinguishes gateway access from provider protection. The example makes no claim about participation, contracts, billing support, available capacity or live integration. No physical job, commercial settlement or separately controlled operator is established by this exercise.
