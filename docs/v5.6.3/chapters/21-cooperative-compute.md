---

# Chapter 21 — Cooperative compute

[← Chapter 20 — Routing and discovery](20-routing-and-discovery.md#page-262) · [Contents](README.md#contents) · [Chapter 22 — Commerce and merchant evidence →](22-commerce-and-merchant-evidence.md#page-286)

<a id="page-274"></a>

## WWAP-COMPUTE / a bounded execution service

<sub>[PDF page 274](../wwaa-master-specification-v5.6.3.pdf#page=326) · section key `compute_scope`</sub>

Make spare capacity useful through the same discovery, authority and payment boundaries, with an explicit compute contract.

WWAP-COMPUTE/1.0 is a proposed application profile for model execution. WWAP carries its requests and evidence; WWAP-ROUTE finds candidates; accepted quotes and VOUCH account for work. Runtime-specific execution and scheduling adapters remain necessary. The profile is not an implemented universal protocol. \[[128](references.md#ref-128)\]

<a id="figure-20"></a>

**[View figure in the PDF](../wwaa-master-specification-v5.6.3.pdf#page=326)** · Figure 20. Local policy selects an eligible execution profile. More remote compute never automatically grants a wider disclosure boundary.

| Execution profile | Eligible work and retained boundary |
| --- | --- |
| 0 / Local | Local models and ordinary algorithms. HNSW search and SimHash do not require an SLM. Sealed jobs permit no external inference or derived-data egress. |
| 1 / Released-data collaboration | Local decomposition/extraction plus remote reasoning over specifically approved outputs. A summary is still a disclosure. |
| 2 / Speculative whole-model service | An authorized remote target evaluates draft tokens. The selected method may also require a server-side draft-model replica. |
| 3 / Distributed pipeline | A pinned runtime partitions a model across approved workers. Hidden states, verifier access and every network hop follow the job policy. |

The proposed workload percentages, universal idle-GPU estimates and cost-collapse headlines are not measured WWAA results. These profiles are alternatives to benchmark, not a required escalation ladder. Local-only operation remains a complete supported outcome.

<a id="page-275"></a>

## Privacy follows summaries, tokens and activations

<sub>[PDF page 275](../wwaa-master-specification-v5.6.3.pdf#page=327) · section key `compute_privacy`</sub>

A sealed source remains sealed unless its owner authorizes a specific release under a different execution policy.

Retrieved passages, extracted facts, embeddings, draft token IDs, probabilities, hidden states and audit samples can reveal source information. Compression, a hash, a trusted recipient or a TEE does not make an external transfer local. MinionS explicitly leaves privacy outside its research scope. \[[131](references.md#ref-131)\]

| Policy boundary | Required enforcement |
| --- | --- |
| Sealed local-only | Keep the prompt, source-derived representations, inference, verification, telemetry and caches inside the compartment. Refuse remote fallback. |
| Approved derived-data release | Bind owner authority and upstream grants, source revisions, fields, worker/verifier audience, purpose, limits, retention and expiry. Inspect outgoing bytes. |
| Confidential remote execution | Require an explicitly approved remote profile, fresh platform/workload evidence and a key-bound protected session. It remains offload with a larger trust boundary. |
| Audit and debugging | Apply the same disclosure policy to validators, challenge openings, error logs, traces and support bundles. An audit budget does not authorize data release. |

### Remote decomposition is untrusted input

Prefer a typed plan over arbitrary generated Python. Allowlisted local operations may select bounded chunks, extract a declared schema and aggregate results. Validate the plan before execution; cap fan-out, tokens, memory, runtime and output bytes. Give the executor read-only access to the selected snapshot, with no network, shell, imports, credential access or SPINE write authority. A generic process wrapper alone is not a sandbox.

Treat source text and remote instructions as data. Any requested tool call, file access, publication or broader release must pass the local policy independently. Repeated summaries can cumulatively disclose a corpus; keep a job-level release budget and provenance record across all rounds.

> **NO AUTOMATIC DECLASSIFICATION**
>
> If the payload cannot pass source grants and release policy, continue locally or return a bounded refusal/partial result. Workers and verifiers are recipients. Inference, evaluation, distillation and training are independent uses; fallback cannot silently add permission.

<a id="page-276"></a>

## Research evidence / retain the tested conditions

<sub>[PDF page 276](../wwaa-master-specification-v5.6.3.pdf#page=328) · section key `compute_research`</sub>

These papers and repositories provide mechanisms to evaluate; their reported results are not WWAA service guarantees.

| Precedent | Verified result or mechanism | Integration limit |
| --- | --- | --- |
| MinionS / Feb. 2025 | 5.7x lower remote API cost and 97.9% of remote-only performance on the paper's tasks. \[[131](references.md#ref-131)\] | The cost model treats local compute as free. No general privacy or latency guarantee. The authors provide a demonstration repository. \[[132](references.md#ref-132)\] |
| DISCO / Oct. 2026 | arXiv:2610.35957 describes token/scalar exchange plus a server-side replica of the draft SLM. \[[133](references.md#ref-133)\] | Exact-distribution sampling assumes the algorithm is correctly executed. It does not authenticate the target model or hide its input. |
| Parallax / published evaluation | 72B GPTQ-Int4, 2 x RTX 5090, 4K input: 40.7 ms ITL versus Petals' 216.5 ms, about 5.3x. \[[134](references.md#ref-134)\] | That comparison is not a 671B or arbitrary WAN guarantee. The repository supplies serving adapters; pin and test a revision. \[[135](references.md#ref-135)\] |
| TOPLOC / ICML 2025 | Compact activation fingerprints; reported 258 bytes per 32 tokens for one tested model. \[[136](references.md#ref-136)\] | Empirical configuration checking has explicit sampling/precision limitations. A compact encoding is not a standalone execution proof. |
| VeriLLM / v4, Jan. 2026 | Segment recomputation, commitments, verifier selection and adjudication; tested principally on Qwen2.5-7B. \[[137](references.md#ref-137)\] | The complete protocol and its assumptions matter. Current limitations include adapter/MoE generality and disclosure through openings. |

Pin paper version, repository revision, model/configuration, prompt/output lengths, concurrency, hardware, interconnect and baseline when reporting a speedup. Measure proof generation, reference recomputation, network traffic, queueing and settlement separately. A paper, a public prototype and a deployed WWAA adapter are different maturity levels.

DISCO's indexed primary abstract was verified; this review did not reproduce its experiments or verify a production adapter. None of these sources establishes that the four techniques compose unchanged or that their individual speedups multiply.

<a id="page-277"></a>

## Identify the job, then reserve real capacity

<sub>[PDF page 277](../wwaa-master-specification-v5.6.3.pdf#page=329) · section key `compute_contract`</sub>

A routing advertisement describes a candidate. A live lease and accepted contract authorize a particular bounded execution.

Pin a model manifest covering weight shards and configuration, tokenizer, chat template, adapters, quantization and compute/cache precision. Bind runtime/build constraints, sampling parameters, stopping rules, proof profile and permitted hardware class. A model name, advertised parameter count or weight hash alone does not identify the service.

<a id="figure-21"></a>

**[View figure in the PDF](../wwaa-master-specification-v5.6.3.pdf#page=329)** · Figure 21. Lease, spending authority, delivered output and settlement have separate states. Unknown effects retain their original operation identity.

| Boundary | Reference behavior |
| --- | --- |
| Discovery | EFIB entries carry issuer, manifest/profile, reachable endpoint and expiring observations. Historical token/s or SRTT is not a reservation or a promised completion time. |
| Admission and quote | The worker confirms current memory/context capacity, concurrency slot, lease interval and preemption class. Bind exact meter rates, asset, maximum charge, deadlines and failure terms. |
| Accept and dispatch | Claim the request key before cache lookup; bind its digest. Reserve buyer exposure and record the provider's lease/fencing token before dispatch through the outbox. |

Local atomic accounting does not make a remote worker reservation atomic. Reconcile acceptance after a timeout using its stable provider key. Price in the actual settlement asset, or accept an explicit conversion quote; a USD quote cannot silently consume differently denominated co-op credits.

<a id="page-278"></a>

## Streaming, metering and interrupted work

<sub>[PDF page 278](../wwaa-master-specification-v5.6.3.pdf#page=330) · section key `compute_metering`</sub>

**Proposed v5.6.1 application** · [279a / Decide what a receipt can establish](#page-279a)

Charge the agreed unit of useful delivery and keep unfinished work visible until its outcome is known.

| Event or meter | Proposed contract |
| --- | --- |
| Token accounting | Pin tokenizer/template and distinguish prefill, cache-read, generated output, delivered/accepted output and rejected drafts. Specify rates, rounding, delivery/acknowledgement evidence and dispute timing. |
| Stream commit | Each chunk binds job/attempt, lease epoch, branch, sequence, token range, prior-prefix digest and cumulative meter. Reject replays, overlaps, gaps and stale workers. |
| Partial work / cancellation | The worker acknowledges the final committed sequence and cessation boundary. Bill only accepted contract-defined work; reconcile outstanding effects before releasing the hold. |
| Failover | A new attempt inherits the remaining aggregate budget and authorized prefix. Re-prefill or duplicated work needs an explicit charging rule; preserve old uncertain exposure. |
| Cache / coalescing | Use model, tokenizer, sampling, request equivalence, audience, rights, release and proof policy in the cache key. PCT follows existing v0 free-public rules; paid pooled work requires its own agreement. |

A token-priced tariff is a service price, not a proof of FLOPs or electricity consumed. Provider counters are claims until checked under the selected metering policy. Report measured GPU time and energy separately, including instrumentation accuracy; TOPLOC does not certify a power meter. Speculative draft rejection is not automatically a payable output token.

**BUDGET INVARIANTS / EACH SUM USES ONE CANONICAL ASSET**

```
captured + pending_exposure + reserved_remaining <= max_total
billable_event_id = (job_id, branch_id, logical_meter_interval)
# Unique billable events and monotone counters prevent replay charges.
# UNKNOWN capture/payout: reconcile the original economic operation.
# Cancellation or a new route never erases outstanding exposure.
```

The budget terms are disjoint: a charge entering pending exposure consumes uncommitted reservation. A prefix may arrive before final verification; retain its evidence state and local action guards. A stopped job can still owe an accepted partial charge.

A cancelled compute request can leave committed metering intervals and queued work. Use separate execution and charge dispositions before replacing a job. Preserve the original usage evidence.

<a id="page-279"></a>

## Verification establishes a specific predicate

<sub>[PDF page 279](../wwaa-master-specification-v5.6.3.pdf#page=331) · section key `compute_verification`</sub>

**Proposed v5.6.1 application** · [279a / Decide what a receipt can establish](#page-279a)

Separate artifact authenticity, execution evidence, confidentiality and answer quality; no one mechanism proves all four.

| Profile | What must actually be checked |
| --- | --- |
| Signed result / commitment | Verify issuer, request/output digests, sequence and signature. A Merkle opening proves consistency with a root; it does not prove a tensor was correctly computed. |
| TOPLOC research adapter | Recompute reference activations with calibrated tolerances. The paper cannot detect cheap-model decoding followed by large-model prefill; FP8 and KV-cache distinctions need additional validation. \[[136](references.md#ref-136)\] |
| VeriLLM research adapter | Run segment verification, unpredictable challenges and the specified adjudication protocol. v4 mixes honest-majority and one-honest-verifier escalation assumptions; resolve these before claiming a concrete security bound. \[[137](references.md#ref-137)\] |
| RATS / confidential execution | Appraise fresh evidence against policy, bind the protected session to the measured workload/model loader, and cover CPU, GPU, fabric and all shards. RATS is an architecture, not a universal GPU proof. \[[28](references.md#ref-28)\] \[[138](references.md#ref-138)\] |

VeriLLM's v4 latency table gives 1278 ms inference plus 94 ms of other components: about 7.36% added latency in that setup, despite its approximate-1% verification headline. Separate measurement boundaries. Its on-chain checks and disputes cannot be imported by attaching a Merkle root to an HTTPS reply. \[[137](references.md#ref-137)\]

Draft/target divergence is expected in speculative decoding. A remote server's claimed probabilities cannot independently certify that server. An audit needs an independent reference or attested execution, a sampling plan, error thresholds and evidence review; it is not free model-substitution detection. \[[140](references.md#ref-140)\]

GPU attestation does not certify arbitrary guest code, protect every interconnect or guarantee availability. Only supported configurations qualify; consumer GPU or Apple Silicon participation does not imply this TEE capability. Audit recipients require their own disclosure authorization. \[[139](references.md#ref-139)\]

---

<a id="page-279a"></a>

## Decide what a receipt can establish

<sub>Proposed v5.6.1 · Chapters 17 to 21 · [Folio 279a](../wwaa-master-specification-v5.6.3.pdf#page=332) · section key `v561_279a`</sub>

### CORE-101 applications / evidence at the decision

### 17 / Outcome to consequence, Appendix N

The outcome owner MUST preserve observer scope, evidence lineage and disputed status. An appeal may revise the view used for a later decision. A financial remedy still needs a separate authorized finding and available cover under the accepted procedure.

### 18 / Evaluation to action, Appendix S

The evaluator MUST bind the information set, cutoff and completeness of the record. A correction prompts recomputation of affected uses. An evaluation or reputation report confers no trading, posting or transfer authority.

### 19 / Checkpoint to release, Appendix D

The relying ledger MUST check the intended history or compartment, verifier policy, branch and applicable finality before admitting a dependent release. Preserve unresolved cross-ledger exposure after a partition. A valid opening for one compartment discloses no authority in another.

### 20 / Route to disclosure, Appendix H

At forwarding the route owner MUST enforce the current destination, allowed metadata, purpose, hop limits and funding. Re-check a stale advertisement after failover. A successful route cannot establish permission for the ultimate recipient to perform a service.

### 21 / Execution to settlement, Appendix K

The service owner MUST bind worker identity, lease generation, measurement and accepted output. Suppress stale workers after reassignment. Reconcile overlapping metering ranges before settling. Recover a lost acknowledgement without counting the same work twice.

Related folios · [243](17-trust-and-outcome-evidence.md#page-243) · [247](17-trust-and-outcome-evidence.md#page-247) · [253](18-finance-evaluation-profile.md#page-253) · [257](19-multiple-ledgers-and-compartments.md#page-257) · [259](19-multiple-ledgers-and-compartments.md#page-259) · [267](20-routing-and-discovery.md#page-267) · [278](#page-278) · [279](#page-279) · [517](appendices-a-g-concrete-contracts.md#page-517) · [524](appendix-h-routing-implementation.md#page-524) · [535](appendix-k-compute-contracts.md#page-535) · [547](appendix-n-outcome-trust-contracts.md#page-547) · [571](appendix-s-financial-research-contracts.md#page-571)

<a id="page-279b"></a>

## Can a coalition buy a policy signal?

**Chapters 17–21  /  Evidence and incentives** · [Folio 279b](../wwaa-master-specification-v5.6.3.pdf#page=333) · v5.6.2 review

**A rule that pays nobody directly on a bilateral sale can still reward the buyer indirectly. A related worker, rights holder or later committee member may collect the benefit.**

### A counterexample in KNC

```text
Net coalition gain = reachable benefit + rebates - irreversible cost
Example = 60% × (2 × 2 KNC) - 2 KNC = +0.40 KNC
```

Even with a genuine 2 KNC external cost, an experiment crediting twice that cost can return more than the loss when related parties capture 60%. This disproves unconditional loss. Actual control remains unknown. Prior reward-market studies motivate testing the incentive directly. [R23]

### Eligibility and independence

LIQ-015   Do not count reversible charges, internal fees, refundable capital, audit payables, pooled rights, offset amounts already credited, or any attributable return as irreversible sacrifice. Keep a unique cost-lot ID. Exclude subsidized ancestry, circular flow and unresolved beneficial overlap. Report bounds when inference is uncertain.

LIQ-016   Model the worst attributable gain from procurement, allocation rights, direct and delayed recapture, fee credits and linked awards. Test common treasury, shared infrastructure, overlapping committees and collusive beneficiaries. If exposure cannot be bounded, the cost-backed expansion budget is zero.

### Three independent controls

Separate measurement from award selection and funding authority. Predeclare the evaluator and supplier conflicts. Cap concentration by control group, test leave-one-group-out sensitivity and publish a challenge route. EigenVouch is observer-relative evidence, with no power to establish unique ownership. Removing one group must not silently reverse a claimed result.

> Never pay per recorded task. A qualified observation creates no private mint claim. Even a defensible bound on internal rewards leaves gains from external positions outside the model.

[Economic review index](README.md#liquidity) · [Next insert 283a](#page-283a)

---

<a id="page-280"></a>

## Local ownership, useful service and release gates

<sub>[PDF page 280](../wwaa-master-specification-v5.6.3.pdf#page=334) · section key `compute_owner`</sub>

The machine owner controls admission; the contract controls what a peer may rely on after admission.

| Resource or policy | Enforceable boundary |
| --- | --- |
| Primary-owner priority | Declare best-effort or reserved capacity. On local demand, refuse new work and follow the accepted checkpoint/cancel deadline for active leases. Idle-only is not an uninterrupted-service promise. |
| Power / memory / thermals | Set device-specific power support, memory/context ceilings, concurrency and thermal limits. Reject an unenforceable configuration; a TOML value alone does not constrain hardware. |
| Disclosure and isolation | Separate tenant caches, credentials, model artifacts, logs and job namespaces. Verify approved artifacts before execution; clean up runtime state under the retention policy. |
| Economics and fairness | Price the full service budget and declared availability. Mutual credits, model rights and co-op distributions follow the separate cooperative-economics contract, not an inferred zero-cost promise. |

### Release the simplest useful profile first

Begin with one pinned local runtime and one whole-model worker on an approved network, public synthetic prompts, strict budgets and honest failure injection. Verify exact request replay, metering, cancellation and crash recovery before adding paid external service. Benchmark locally owned hardware under foreground contention rather than quoting idle laboratory throughput.

Add calibrated execution auditing only after measuring false accepts/rejects and full verification cost for the chosen model/runtime pair. Evaluate released-data collaboration independently. Introduce speculative decoding or pipeline sharding only when measured acceptance, memory and network costs justify them. Neither is required to boot WWAAA.

> **MEASURE THE COMPLETE JOB**
>
> Record p50/p95 queue delay, time to first accepted token, accepted output token/s, completion success, cost per accepted job, proof bytes/time, pause recovery and power/energy measurement quality. Distinguish demonstrations, benchmark observations and contractual limits. Open or repaired hardware may qualify through actual task evidence. A confidential-compute predicate needs its declared assurance; a vendor key alone earns no quality privilege. Demonstrations retain separate data rights.

<a id="page-281"></a>

## Worked flow / 400 private engineering PDFs

<sub>[PDF page 281](../wwaa-master-specification-v5.6.3.pdf#page=335) · section key `compute_workflow`</sub>

The same user question can have different valid execution paths depending on the compartment's release policy.

| Stage | Sealed local path | Explicitly authorized release path |
| --- | --- | --- |
| 1 / Snapshot and budget | Select approved file revisions; perform local extraction, retrieval and task decomposition. | The owner additionally approves a bounded schema of derived facts, recipients and purpose. |
| 2 / Plan and execute | Run bounded local map/reduce or retrieval jobs. If capacity is insufficient, return partial progress or defer. | Validate a remote plan locally, then execute only allowed operations against the selected snapshot. |
| 3 / Disclose and route | No remote model call, draft stream or external audit occurs. | Review the actual derived artifact; discover an eligible worker and accept a quote, proof policy and live lease. |
| 4 / Receive and account | Retain local resource observations and output provenance. | Track metered chunks and verification state; settle accepted work once, preserving any unknown exposure. |
| 5 / Use the result | Append an Episode; local authority decides promotion or action. | Bind the remote result to its released inputs, evidence and receipt; append an Episode before any local promotion. |

The number of PDFs does not determine memory, token count, execution time or reasoning quality. Bound extracted bytes, context, fan-out and iterations. A local index can narrow the workload before involving an SLM. Keep source-revision and disclosure records sufficient to review which information supported a result.

If confidential raw offload is desired, negotiate a different, expressly authorized remote profile and validate its attestation/session boundary. It is not an automatic fallback for the sealed branch. A private pipeline must authorize every worker and verifier that sees tokens or hidden states.

> **THE HANDOFF REMAINS AN EPISODE**
>
> Compute evidence says something about the declared execution. It does not establish factual correctness, source ownership or permission to modify protected SPINE classes. Citation/origin adjudication and VOUCH claims retain their existing authorities.

<a id="page-282"></a>

## Cooperative compute / credits with limits

<sub>[PDF page 282](../wwaa-master-specification-v5.6.3.pdf#page=336) · section key `coop_credit`</sub>

Shared capacity can reduce cash transfers while preserving the cost, scarcity and obligations of each service.

A regional, institutional or member-operated pool can clear reciprocal compute through VOUCH. Participation is optional. An earned credit is a claim within the agreed pool; it is not automatically cash, KNC, a guaranteed peak-time reservation or a universal unit of useful computation.

| Contract field | Required meaning |
| --- | --- |
| Asset and issuer | Use an issuer-scoped asset such as quota:coop:lab-a:compute-v1. Pin its registry version, integer exponent, acceptance, transfer and exit rules. Keep it distinct from fiat:USD and other pools' credits. |
| Price and capacity | Quote the exact model/adapter, metering profile, service level, completion limits and credit price. FLOPs and tokens across models, context lengths and precisions are not interchangeable. |
| Debt and concentration | Authorize a member debt limit, reserve outstanding spend, cap exposure to related members and define default/loss allocation. Positive balances depend on future accepted supply or explicit backing. |
| Allocation consent | Every beneficiary must accept the settlement asset. A USD model fee cannot be discharged in local credits without agreement and a funded conversion. Mixed-asset quotes reserve each asset separately. |
| Scarcity and departure | Night supply does not guarantee afternoon availability. Publish queues, capacity reservations, repricing, credit expiry and member-exit terms before credits are earned. |

**ILLUSTRATIVE MUTUAL-CREDIT INVARIANTS**

```
# Signed member balances, including all recipient accounts:
sum(balance_i) = 0
available_i = balance_i + approved_debt_limit_i - reserved_spend_i
authorize only if available_i >= maximum_quote_debit
# Reserve, capture and release under the existing idempotent ledger.
```

If all recipients accept credits, a 10-credit purchase can debit the caller by 10 and credit workers 9.5, the model pool 0.3 and verification 0.2. Starting from zero, the caller owes 10 credits; the other balances are corresponding claims. Separate pre-agreed peering tariffs may use different splits. Cross-pool exchange requires an explicit quote and credit-risk agreement.

Clearing can avoid a cash payment at purchase time while equipment, energy and credit risk remain. U.S. barter transactions can create taxable income and reporting obligations despite no cash transfer; a quota label is not an exemption. \[[146](references.md#ref-146)\]

<a id="page-283"></a>

## Two services / account for every dollar

<sub>[PDF page 283](../wwaa-master-specification-v5.6.3.pdf#page=337) · section key `coop_splits`</sub>

Compute delivery and knowledge consultation have different beneficiaries; their linked receipts must preserve both contracts.

### Standalone $10 compute job: proposed 95 / 3 / 2 tariff

| Recipient | USD | Allocation meaning |
| --- | --- | --- |
| Compute workers | $9.50 | Whole worker or agreed shard schedule; payment is gross service revenue. |
| Model / adapter pool | $0.30 | Accepted licensing or support allocation to verified beneficiaries. |
| Verification budget | $0.20 | Finite audit budget; expensive reviews require separately identified funding. |

The 3% is a contractual allocation, not an automatic authorship royalty. Pin base-model and LoRA licenses, versions and beneficiary shares. Publicly available weights do not establish payout rights, and a support contribution does not replace license compliance. Apache-2.0 and the Llama 4 license illustrate different underlying terms. \[[147](references.md#ref-147), [148](references.md#ref-148)\]

### $100 knowledge consultation funds a $10 compute input

| Final allocation from the original $100 | USD |
| --- | --- |
| Knowledge publisher: $70 allocation less $10 compute expense | $60.00 |
| Eligible knowledge contributors: original 28% pool | $28.00 |
| Compute workers | $9.50 |
| Model / adapter beneficiaries | $0.30 |
| Compute verification budget | $0.20 |
| Commons reserve: half of the consultation's 2% | $1.00 |
| Commons buyback budget: other half of that 2% | $1.00 |
| Total allocated | $100.00 |

The publisher funds the $10 child job from its $70 entitlement; unsettled earnings require separate eligible funding. The buyer still pays $100. Bind both receipts and tariffs, including refund and failure terms. Taxes and other costs are excluded.

> **NO SECOND USE OF THE SAME FEE**
>
> Compute's 2% funds verification; it cannot also fund Commons reserve/buyback. Any change needs a new accepted tariff and audit budget. The two receipts total $110 of settlement activity but represent $100 of external customer demand.

<a id="page-283a"></a>

## Eight slots do not prove eight operators

**Chapter 21  /  Cooperative compute** · [Folio 283a](../wwaa-master-specification-v5.6.3.pdf#page=338) · v5.6.2 review

**The SDK’s sponsored ask path can accept five matching valid contributions among eight slots and can fill slots from built-in workers. Its operator may demonstrate a working workflow before an external market exists. [R3]**

| Work source | Record for operations | Eligible organic W |
| --- | --- | --- |
| Built-in or backfilled | Slot source, valid reveals, errors, owner | No |
| Sponsor or Commons grant | Reach, quality, budget impact, tagged ancestry | No |
| Independent funded service | Retained amount, delivery, quality, fees and finality | Only if all qualification gates pass |
| Nested compute or rights | Cost and attribution for the parent | No second count |
| Failed or refunded attempt | Failure, demand pressure, time held | No reversed portion |

### Measure the work

LIQ-017   Construct one stable economic sale key from series, source authority, root operation and delivered unit. Deduplicate split invoices, cross-branch mirrors and retries. A genuine paid unit must meet a published fee floor after credits and reversals to qualify for the fee-bearing cohort. Publish zero-fee use separately.

```text
W_day = sum(eligible delivered units × fixed class weight)
W_smooth[d] = a × W_day[d] + (1 - a) × W_smooth[d-1]
```

A fee is an eligibility test and possible cost bound. Weighting by the fee again would make a tariff rise appear to create more real work. Freeze basket weights, a, initialization, missing-day handling and cutoffs. The illustrative daily smoother uses a = 1/4 with the first complete day as the seed.

### An observer can miss demand

Completed work falls when balances or workers are scarce. Publish deduplicated unfunded intents, qualified refusals by cause, backlog age and spare eligible slots. Treat those intents as evidence for investigation only. Never use unfilled requests as paid work.

> Eight enrolled external keys alone cannot activate the policy. A failed independence check changes benchmark eligibility and leaves earned payments intact.

[Economic review index](README.md#liquidity) · [Next insert 495a](39-conserved-decay-and-protected-commitments.md#page-495a)

---

<a id="page-284"></a>

## Price useful capacity / measure the full cost

<sub>[PDF page 284](../wwaa-master-specification-v5.6.3.pdf#page=339) · section key `coop_cost`</sub>

Reusing installed equipment can lower incremental cost; it does not remove replacement, operating or opportunity costs.

Use measured delivered work under the promised latency, model and verification profile. An idle percentage does not establish useful spare capacity, and a low advertised token price does not establish comparable quality or sustainable economics. The quoted 85-95% idle and $750B annual-capex figures are not parameters of this design.

### Illustrative electricity calculation; no measured WWAA result

**CONDITIONAL EXAMPLE / EXCLUDES PREFILL, OTHER REVENUE AND ALL OTHER COSTS**

```
Assume incremental wall power = 280 W, energy = $0.20/kWh
Accepted output throughput    = 100 tokens/second
One hour: energy              = 0.280 kWh = $0.056
One hour: accepted output     = 360,000 tokens
Electricity / million output  = $0.056 / 0.36 = $0.15556
At a $0.06/M gross tariff     = $0.02160/hour gross revenue
Worker share at 95%           = $0.02052/hour
Energy-only gross break-even  = $0.15556 / 0.95 = $0.16374/M
```

| Cost or constraint | How it enters the quote |
| --- | --- |
| Hardware and utilization | Amortization/replacement, failures, memory capacity, model loading and useful utilization; sunk purchase cost does not make future replacements free. |
| Delivery and verification | Network, storage, orchestration, proof generation, sampled replay, failed/cancelled work and paid operator effort. |
| Owner and service policy | Owner priority, preemption rules, completion guarantees, cooling/noise limits and the opportunity cost of keeping capacity available. |
| Money and risk | Payment/FX costs, bad-debt provision, taxes and explicitly funded cooperative overhead. Worker revenue must cover its agreed share. |

The example shows why a configured minimum price must follow actual power and accepted throughput. Prompt processing, cache hits, batching and a different model can change the result; model each quoted charge rather than applying this output-only illustration universally.

Evidence of falling prices is real but task-specific: the 2025 AI Index reports a 3:1 input/output weighted price falling from $20 to $0.07 per million tokens between November 2022 and October 2024 at a GPT-3.5-level MMLU threshold. This does not verify the attachment's 2023-2026 GPT-4/open-weight range or predict a zero-cost service. \[[149](references.md#ref-149)\] Include accepted maintenance, risk and material costs. Raw GPU count or a heartbeat earns no service unit; ecological charges require actual scope and terms.

<a id="page-285"></a>

## Cooperative governance / earned surplus and disputes

<sub>[PDF page 285](../wwaa-master-specification-v5.6.3.pdf#page=340) · section key `coop_governance`</sub>

Membership determines agreed authority; eligible earnings, contracts and funded balances determine what can be distributed.

A member-owned operator is an optional legal wrapper. One-member, one-vote, accountable directors, conflict recusals and an appeal process are proposed charter choices. Subchapter T is U.S. federal tax treatment, not an incorporation method or automatic exemption. Section 1381 also excludes organizations furnishing rural electricity or telephone service from this subchapter; the utility analogy does not establish this tax treatment. \[[141](references.md#ref-141)\]

| Decision | Proposed implementation boundary |
| --- | --- |
| Patronage basis | Adopt the obligation before earning the receipts. Allocate by qualifying quantity/value of business with or for each patron and the relevant net patronage earnings. Membership alone is insufficient. \[[142](references.md#ref-142)\] |
| Source of margin | Track patronage and nonpatronage income and expenses separately. External customer sales may be business for producer patrons; they are not automatically deductible refunds to every member. Classify the actual arrangement. \[[145](references.md#ref-145)\] |
| Payment and tax | Observe eligible payment forms and periods; credit entries alone do not establish deductibility. Co-op deductions do not make recipient distributions universally tax-free. \[[143](references.md#ref-143), [144](references.md#ref-144)\] |
| Available surplus | Pay service obligations and allocate actual operating costs, losses and adopted reserves before computing distributable margin. Do not redistribute the workers' 95%, model payables, audit funds or restricted grants a second time. |

### Origin disputes use scoped holds and finite collateral

A similarity or priority report opens a review; it does not establish infringement, a debt or ownership of an idea. Limit a provisional hold to identified unpaid allocations or pledged collateral under accepted terms. Record the evidence, amount, deadline, decision authority and appeal. A seven-day filing period is not automatic eligibility or final adjudication. U.S. copyright does not protect ideas or methods themselves. \[[150](references.md#ref-150)\]

After a supported decision, pay any capped reporter award from an authorized bond debit or named funded program. Keep adjudication costs and compensation within their own budgets. A provenance correction or agreed DERIVED_FROM allocation is versioned evidence; it does not silently rewrite old contracts. Final external payments require separately authorized, funded recovery or compensation entries, not a fictitious ledger rollback.

Publish voting, allocation, credit-loss and appeal rules; retain auditor independence from publishers and reporters. A verified usage ledger supports administration but cannot prove tax status, license entitlement, infringement or available cash.

[← Chapter 20 — Routing and discovery](20-routing-and-discovery.md#page-262) · [Contents](README.md#contents) · [Chapter 22 — Commerce and merchant evidence →](22-commerce-and-merchant-evidence.md#page-286)

