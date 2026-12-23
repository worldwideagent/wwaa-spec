# Proposed v5.6.1 / How to review the changes

21 December 2026 · Engineering Draft 0.1 · Pending publisher incorporation

The [complete reading copy](wwaa-master-specification-v5.6.1.pdf) combines the
748 numbered leaves of [v5.6](../v5.6/README.md) with 33 lettered leaves at
the affected transitions. The [chapter map](README.md) and
[single file](wwaa-master-specification-v5.6.1.md) use the same folios.
The draft retains earlier text, page anchors, code examples and citations.
A letter after a folio number marks proposed additions. The links below
original footers and section keys identify where to apply them. For example,
the capture decision on 735 leads to 735a.

## Authority, scope and versioning

The [contribution policy](../../CONTRIBUTING.md) reserves the authoritative
pipeline for the publisher. The [baseline review](BASELINE.md) records the
available public inputs and their hashes. This proposal uses a reproducible
public assembly. It awaits acceptance in the publisher's sources and
publisher review of the regenerated text and pagination. It cannot supersede
the issued PDF or establish approval of a deployment.

The publication label v5.6.1 does not advance wire versions. In particular,
WWAP-COMMERCE-CLOSE/1.0 and CLS-T01 through CLS-T16 keep their meanings.
Negotiate the additional composition duties before relying on them. A new
critical field or incompatible behavior needs an explicitly supported
profile or extension. Acquiring a new document cannot expand old evidence,
authorize a retry or amend an existing term. Pending work and protected
claims continue under the rules that admitted them.

## Reading order

| Where | What changed |
|---|---|
| [Shared contracts, 37a](00-shared-contracts.md#core-composition) | CORE-101, also named CORE-COMPOSITION, places the universal rule with the charter. [P0–P4](00-shared-contracts.md#page-39a) apply it to enabled combinations. |
| [Reconciliation, 42a](00-shared-contracts.md#dec-227) | DEC-227 through DEC-230 explain the common duty, payment finality, independent effect closure and the exclusive successor. CORE-09 and CORE-95 through CORE-100 continue to apply. |
| [SPINE, 102a](02-memory-and-provenance.md#page-102a) | An admission worker races withdrawal. The ordered decision, gap recovery and [restored serving state](02-memory-and-provenance.md#page-105a) preserve both current permissions and historical evidence. |
| [Commerce, 294a](22-commerce-and-merchant-evidence.md#page-294a) | The booking, allocation, credential, delegation and money paths can close separately. |
| [Assurance, 475a](37-mathematical-models-and-verification.md#page-475a) | Each qualification identifies actual dependencies. The [funding case](39-conserved-decay-and-protected-commitments.md#page-505a) retains claims during a delay. |
| [Implementation audit, 553a](appendix-p-implementation-audit.md#page-553a) | P.13 and P.14 require a transition trace, reproducible evidence, adverse and recovery outcomes, an accountable review and reassessment after a change. |
| [Chapter 40, 734a](40-commerce-closure-and-replacement.md#page-734a) | CLS-001 through CLS-030 meet at the actual writers. The [8/6/2 calculation](40-commerce-closure-and-replacement.md#page-743a) separates residual cash from available authority. |
| [Joint test, 745a](40-commerce-closure-and-replacement.md#cls-t17) | CLS-T17-A through CLS-T17-I combine four durable authorities, competing agents, stale writers, crashes, contradiction and silence. Their publication makes no claim that an implementation passed. |
| [Glossary, 668a](glossary.md#page-668a) | Definitions distinguish reliance, enforcement, closure, choice, first decisive receipt and recovery frontier. |

The [transition sheets](sources/transitions.md) connect Chapters 1 through 39
to their contract appendices. [Commerce](sources/commerce.md) completes the
path. [Shared text](sources/contracts.md), [assurance](sources/assurance.md)
and [figure data](sources/figures.json) are the remaining editorial inputs.
An application points back to the owner responsible for the invariant.

## Implementation evidence

Use the [interaction register and checks](../../composition/README.md) for
the capability scope, journeys, reproducible fixtures, model limitations,
implementation revisions and operational review. Follow CMP-COMMERCE-001
and CMP-SPINE-001 to their actual owners. These records govern what was
tested. The [earlier receipt checks and broker exercise](../v5.6/conformance/README.md)
retain their limited scope.

The [public SDK](https://github.com/worldwideagent/wwaa) and
[OpenStay proof of concept](https://github.com/worldwideagent/wwaa-poc)
are separate projects. Their repository home pages move over time. Use the
[recorded candidate revisions](../../composition/candidate.json) and evidence from the interaction register for a claim.
The SDK review concerns the commerce and SPINE journals, including
`wwaa_core/commerce.py` and `wwaa_core/spine_journal.py`.
The operational review must independently identify the running revision,
actual payment owner, dispatch gates, storage, recovery and review process.
A local journal or public capability announcement alone cannot qualify those
dependencies. Keep any unsupported combination disabled for automatic use.

## Discussion and rights

Scott Benson raised the motivating question about a lost booking reply in
the [public discussion](https://www.linkedin.com/feed/update/urn:li:activity:7539846599859089408/).
This link identifies the discussion. Credit is limited to the question.
It implies no endorsement, technical review or authorship of the proposal.

Original text and figures © 2026 ryade76, publishing as The Higher
Intelligence Agency. The proposed text and figures retain [CC BY 4.0](../../LICENSE).
The original dedication of code boxes and their captions under
[CC0 1.0](../../LICENSES/CC0-1.0.txt) is preserved. See the
[repository terms](../../README.md#licence), [patent statement](../../PATENTS.md)
and [trademark statement](../../TRADEMARKS.md). The public assembly script
uses the [tools licence](../../tools/LICENSE). No new patent or trademark
representation is made.

[Build instructions](BUILD.md) · [Checksums](SHA256SUMS)
