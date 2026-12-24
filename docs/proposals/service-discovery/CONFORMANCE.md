# Nine ways to build on WWAP

**Worked examples for nine integrations · Synthetic · No partners or product certifications implied**

Start with a capability, the final writer and one observable consequence. Reuse the participant's current software. Bind evidence fields to their actual sources before testing. The examples in [vectors.json](vectors.json) are portable across languages. Each case includes a complete observation, a one-field counterexample and a missing fact. They exercise comparison logic. They cannot establish how an operator obtained its observations, and they do not examine the clauses SD-01 to SD-08. The [language-neutral suite](../../../conformance/independent-implementation/README.md) does that for the parts a program can show.

**Comparison rule.** The inputs are the name of the case and a JSON object with observations. The object is read with the [rules for reading](PROFILE.md#canonical-form-and-signature) of the profile. A name that is not in the list of cases MUST be refused as unsupported, whatever the object holds. (AMB-029)

- Only the fields listed under `required` are observations. Any other field, or a value of another JSON type than the expected one, MUST be refused as malformed. Numbers are integers from 0 to 9007199254740991. `true` is not 1, and `"800"` is not 800. An empty text is malformed.
- A field that is absent or `null` is missing. It is never zero, false or empty.
- One established field that differs from the expected value gives `CONTRADICTION`, also when others are missing. No later fact can repair it. Report the missing fields too.
- Otherwise a missing field gives `INCONCLUSIVE`. Otherwise the result is `MATCH`.

A MATCH says that the reported observations equal the published ones. It does not show that anyone did the work.

## Integration map

| SDK starter and capability | Independent system can supply | WWAP integration and decisive experiment |
| --- | --- | --- |
| `standing` · temporal-standing.examine | An examiner such as Harmonic can report a determination, its reason and native attempt references. [MCAI public capabilities](https://www.moralclarity.ai/mcp) | Separate standing, enforcement, durable outcome and recovery. Keep the original grant valid. A £10 refund under a £12 ceiling posts once on the configured path. Under £8 it must be refused for the correct reason. Missing ceiling holds. A lost reply after commit must recover the same posting. See the [proposed examination](https://github.com/worldwideagent/wwaa-spec/tree/36a109c4443510b8275c0baf1ed7506b93366453/docs/proposals/mcai-exchange). |
| `memory` · memory.reconcile | A local-first store such as [Automerge](https://automerge.org/docs/reference/documents/conflicts/) can supply changes, heads and a write frontier. | Preserve both histories as evidence. Rebuild the authorized view available at the decision, then check withdrawals, conflicting payees, grants and corrections separately. Identical heads and an empty conflict list cannot authorize SPINE promotion or payment. Lose a predecessor and require explicit incompleteness. |
| `discovery` · registry.resolve | A [NANDA Index and AgentFacts](https://arxiv.org/abs/2507.14263) adapter can return a scoped registry hint and candidate locator. | Bind source, name, actual issuer delegation, advertised revision, audience and freshness. Present two registries with the same issuer. Withdraw revision 4 and replay it against revision 5. Require one current candidate and zero contacts to the stale endpoint. Reject conflicting heads pending resolution. |
| `interop` · message.examine | [AGNTCY Directory and OASF](https://docs.agntcy.org/dir/overview/) describe capabilities. A [SLIM](https://docs.agntcy.org/messaging/slim-core/) adapter can carry a message. | Preserve the native envelope, operation, participant, intent and audience across translation. A supported skill, transport identity and a mandate are separate. Deliver a WRITE through a READ-only grant. Even when message delivery succeeds the receiver must make zero writes. Refuse a translation that drops a critical condition. |
| `payment` · payment.examine | An [x402 facilitator](https://docs.x402.org/core-concepts/facilitator) can verify a payment payload and separately handle settlement. | Bind the selected scheme, network, asset, precision, recipient, amount, request, rail reference, finality and replay identity. Retain PAYMENT_UNKNOWN after an ambiguous reply. Recover the original debit exactly once. Do not advertise a reserve, refund or finality guarantee absent from the chosen rail. The paid examination and its own payment are different operations. |
| `commerce` · commerce.reconcile | A booking marketplace can provide order status and independent inventory and payment references. [OpenStay test implementation](https://github.com/worldwideagent/wwaa-poc/tree/eb8b146298f9525a88e5c25ba90430d67b755183) | Race cancellation against capture, then have two agents pursue a replacement. Require a durable order fence, inventory disposition, final rail outcome and all dependent closures. Keep budget bound if one authority is missing. Admit at most one authorized replacement after the original operation closes. |
| `science` · science.revalidate | Research archives and [Crossref Crossmark](https://www.crossref.org/documentation/crossmark/) can supply identifiers, status updates, corrections and retractions. | Bind the exact claim revision to its evidence, rights and SPINE-BOM use. Withdraw it after citation. Reassess dependent claims, withhold unsupported future reliance and keep the historical citation, earned obligations and correction. A DOI alone cannot assign authorship, rights or payee. |
| `enterprise` · enterprise.examine | A change system can expose approval history. A [workflow engine](https://docs.temporal.io/activities) can expose queue state and retries. Writer observations come from the system that owns the write. | Preserve the original action through delegation. Close the maintenance window after queue admission. Delayed delivery and retry must produce zero new mutations at the actual device or system owner. Repeat with an open window and a lost acknowledgement, requiring one durable change. A work ticket alone cannot prove either result. |
| `economics` · economics.reconcile | Independent economists can provide allocation mechanisms, counterfactuals and evaluation rules. [Food bank allocation research](https://www.chicagobooth.edu/research/rustandy/social-impact-research/research-papers/2016/the-allocation-of-food-to-food-banks) illustrates local preference discovery using specialized credits. | Freeze a cohort and currency. Pay 95 and 5 from 100 units for one verified service and adapter. Replay receipts. Check conservation, unmet need, subsidy, adverse outcomes and concentration under alternative policies. Artificial credits cannot enter independent KNC support. Simulations cannot change Epoch-0. |

The nine examples use an observational service, an independent adapter and a settlement role. They expose separate questions that a production integration would have to answer. A MATCH on the payment example cannot turn the example examiner into a payment operator. A match on a refusal case can mean that refusing was the right result.

## Minimum examination before a deployment claim

1. Both sides pin the scope, applicable SD clauses, participant roles, powers and actual control dependencies, versions, native records, exposure, revocation, comparison rules, retention and dispute route. Commit the challenge independently from the expected results. Keep raw records private within the agreed audience.
2. For each supported role run a permitted success, a material change requiring refusal, a missing-authority hold and a retry after a lost acknowledgement. Repeat with an unrelated cause producing the same apparent outcome. Observe final business state separately. Require evidence of complete coverage before concluding that nothing happened.
3. Check a fresh eligible newcomer and one prohibited path with the same high reputation. Exclude unsupported semantics and expired status before ranking. Tamper with audience, terms, proof, effect and role while retaining the release label. No historical support may leak across a changed evidentiary basis. Replaying a lower revision or adding a relay cannot increase eligibility.
4. Replay a fee across split receipts, aliases, mirrored branches and multiple actors. Include one refunded unit, a disputed payment, an unresolved source, shared control, circular funding, a paid listing and an independently verified subsidized trial. Require correct source separation, bounded evidence, no unbacked allocation and no change to supply. Compare forecasts to records separately from assessing mechanism quality.
5. Each side reports observations, contradictions, gaps and untested paths before comparing findings. Demonstrate correction and exit under another authorized implementation. A joint report identifies the evidence custodian and control assumptions. Reciprocal review of one party's export cannot establish operational independence by itself.

## Reproduction and evidence limits

The rules are in the texts and in [vectors.json](vectors.json). The programs below only check them. Reading or running them is no requirement for an implementer. (AMB-039) Run from the specification checkout with Python 3.12.

```sh
python -B composition/test_service_discovery.py
python -B composition/build_reliance.py --services --check
python -B composition/check.py fast
```

From the [companion SDK branch](https://github.com/worldwideagent/wwaa/tree/integration/core-104-independent-conformance), use the [developer guide](https://github.com/worldwideagent/wwaa/blob/integration/core-104-independent-conformance/SERVICES.md). After installing the SDK, run the following checks. Use fresh directories for generated kits.

```sh
python -m wwaa_core.verticals list
python -m wwaa_core.verticals init standing ./examiner
python -m wwaa_core.service_starter check ./examiner
python -m wwaa_core.verticals demo
python -m wwaa_core.service_demo
```

The [standalone checks](../../../composition/test_service_discovery.py) lock the nine discriminators and exercise bounded examples. An independent [Go implementation](https://github.com/worldwideagent/wwaa/tree/integration/core-104-independent-conformance/implementations/go), written from the text alone, exchanges records with the SDK in the [first examination](../../../conformance/independent-implementation/reports/core-104/README.md). The SDK demo generates 27 synthetic comparisons from the same nine published cases. Record-by-record verification against a separate checkout is available in the SDK guide. The fully known fixture uses example input including expected answers. A real independent trial must collect facts from the named owners without disclosing expected outcomes to the receiver.

| Additional evidence available | Boundary left open |
| --- | --- |
| [CORE-102 downstream controls](../../../composition/DOWNSTREAM.md), local MCAI examples and locally operated receiver histories | A jointly frozen two-operator Harmonic run, live retained work, access to independent business state and negotiated publication |
| [Automerge 3.6.0 experiment](../../../research/partition-reconciliation/automerge/README.md), including six delivery orders | Production replica identity, completeness of retained changes, cross-organization semantic agreement and rights |
| Signed manifest matching, source withdrawals, local transport and mandate controls | Live NANDA resolvers, qualified MCP/A2A connectors, AGNTCY directory registrations and SLIM delivery |
| [Optional x402 codec exercise](https://github.com/worldwideagent/wwaa/tree/integration/core-104-independent-conformance/examples/x402) and local commerce tests | Real payment signatures, funds, cancellation and external processor finality |
| [Withdrawal histories](../../../composition/test_reliance_withdrawal.py), local gateway scenarios and [economic models](../../v5.6.2/research/replay.py) | Live scholarly feeds, payee claims, remote enterprise writers, measured economic behavior and manipulation resistance |

## How this changes the foundation

The master review inserts CORE-104 after the shared charter at 37a, the proposed service profile after the routing control plane at 265, and these examinations after 558a. Read them alongside [CORE-102](../temporal-standing/README.md), [CORE-103](../evidence-reliance/README.md), [uncertainty](../uncertainty/README.md) and [reviewer independence](../uncertainty/REVIEW.md). Discovery, workflow, clearing, trust, royalties, rights, brokerage and exit keep their existing owners. The historic requirement inventory and existing conformance claims remain unchanged. No pilot result qualifies a product or updates a published edition.
