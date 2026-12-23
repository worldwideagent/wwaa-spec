# What a participant can establish

**Design rationale for the CORE-103 proposal · 23 December 2026.** This note explains the choices behind the proposal. The papers and standards below address narrower problems. None certifies a WWAA implementation.

A guest has an authentic receipt for a room allocation. An inventory clerk can see the allocation. An auditor can also see that the room closed before the allocation. All three can agree about the receipt and the clerk's record. Only the auditor has the additional observation needed here to demonstrate the violation.

This example comes from the [deliberately faulty receiver in TS-Q12](../../../composition/DOWNSTREAM.md). The test operator controlled both the receiver and the observer. A second read caught a defect within that setup. It did not establish independence from an operator able to change both records.

## A test for overstated claims

[Halpern and Moses, *Knowledge and Common Knowledge in a Distributed Environment*, PDF p. 13](https://arxiv.org/pdf/cs/0006009#page=13) describe knowledge relative to the situations a participant can distinguish from its view. Apply that idea to the precise claim and the failures the parties admit.

1. Construct two histories allowed by the fault model. In both, the owner allocates the same room and issues the same receipt. In one, the room was open. In the other, it had closed and the owner ignored the change.
2. Give the reviewer exactly the evidence it may see in each history. Keep the signed outcome, policy and every visible input identical. The reviewer can establish the same attribution in both. It cannot independently distinguish authorized from unauthorized allocation.
3. Add an authorized observation of the room's state and its order relative to the allocation. Check who could alter that observation. If both events depend on the same disputed writer, repeat the test under that failure assumption.
4. If the histories remain indistinguishable, narrow the claim, obtain another admissible observation or withhold the dependent decision. A choice to trust the writer can support an action where the profile permits it. Preserve that assumption when another party receives the result.

This is a way to **disprove** an assurance claim. Passing selected pairs cannot prove that all relevant histories have been considered. A useful second pair compares a transfer never sent with a transfer committed before its reply was lost. The sender's identical timeout cannot justify spending the money again.

## Foundations and limits

| Source | Design consequence for WWAA | Limit |
| --- | --- | --- |
| [W3C Verifiable Credentials 2.0, §§1.1 and 2](https://www.w3.org/TR/vc-data-model-2.0/) | Separate successful verification of an issuer's statement from judging its content. | An issuer may be mistaken, outside its competence or dishonest. |
| [IETF RFC 9334, §5.1](https://www.rfc-editor.org/rfc/rfc9334.html#section-5.1) and [§10](https://www.rfc-editor.org/rfc/rfc9334.html#section-10) | A verifier appraises evidence and a relying party applies its own policy to the result. Record the policies and reasons for relying on each party. | Even fresh evidence can precede a material change. A remote appraisal alone cannot keep a condition true through execution. |
| [W3C PROV-DM, §§2.1.2–2.1.3](https://www.w3.org/TR/prov-dm/) | Trace derivation and responsibility. Count three agents summarizing the same measurement as one measurement. | A recorded dependency can expose duplication. Omitted lineage gives no assurance that sources are independent. |
| [Kim et al., ICML 2025, abstract and experiments](https://proceedings.mlr.press/v267/kim25e.html) | The authors observed correlated model errors across several tasks. Test panels on jointly wrong answers and shared sources. | Their results supply no WWAA error rate, optimal panel size or universally safe voting threshold. |
| [Lamport, *Time, Clocks, and the Ordering of Events*, pp. 558–559](https://lamport.azurewebsites.net/pubs/time-clocks.pdf#page=1) | Preserve causal order and identify concurrent observations. Declare how the owner orders competing actions. | Sorting timestamps after a partition cannot establish what a receiver had observed at execution. |
| [Chandy and Lamport, *Distributed Snapshots*, §§2–3](https://lamport.azurewebsites.net/pubs/chandy.pdf#page=3) | Account for work in transit when evaluating a claim about the whole operation. | Their algorithm assumes ordered reliable channels. An empty local queue cannot exclude a copy already handed off. |
| [Hellerstein and Alvaro, *Keeping CALM*, Definition 1 and Theorem 1](https://arxiv.org/pdf/1901.01930#page=3) | Adding an observation can preserve a history while invalidating a conclusion about absence. Identify the scope that must be complete before relying on a negative. | The theorem concerns consistency under a particular distributed computation model. It cannot decide who may close a booking. |
| [Lee et al., RIFL, §3](https://web.stanford.edu/~ouster/cgi-bin/papers/rifl.pdf#page=3) | Coupling the completion record with a mutation and locating it on retry can prevent duplicate execution at the responsible store. | This depends on durable storage and recovery. A local completion record cannot certify a separate provider's action. |
| [Bloomfield and Rushby, *Assurance 2.0 in a Nutshell*, Structure and Defeaters](https://csl.sri.com/~rushby/papers/a2nutshell.pdf) | Explain why observations support a claim, what could defeat that reasoning and who accepts residual risk. | An argument can omit a failure mode. A structured case alone supplies no guarantee about a deployment. |

## Practical choices

A participant deciding whether to show a provisional status may reasonably rely on a provider statement. Releasing an encumbered payment can demand additional evidence from every relevant owner. Requiring independent audits for every status display would add latency and expose more private data. Reusing the display's weaker rule for settlement would put another party's funds at risk.

[W3C VC 2.0 §8.9](https://www.w3.org/TR/vc-data-model-2.0/#the-principle-of-data-minimization) recommends minimizing what issuers supply and verifiers request. In the room example, an authorized auditor might return only the applicable room revision, ordering result and decision for the disputed operation. The recipient still depends on the auditor's coverage. A reviewer who can read a guest record can also copy it. If no permissible view provides enough evidence, the parties need a narrower decision or an agreed fallback.

[CORE-101](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-37a) already requires compatible guarantees. [CORE-102](../temporal-standing/README.md) tests current standing at the receiver. CORE-103 makes the reasoning from observation to claim to permitted use explicit across those boundaries. The [uncertainty clauses](../uncertainty/README.md) preserve exposure and fallback choices. The [review clauses](../uncertainty/REVIEW.md) constrain disclosure and adjudication. A new reviewer can reassess the evidence without inheriting another party's authority.
