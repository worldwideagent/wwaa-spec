# WWAA specification

The specification of the World Wide Agent Architecture (WWAA), published as The Higher Intelligence Agency ([thehigherintelligenceagency.com](https://thehigherintelligenceagency.com)) by its author, GitHub user [ryade76](https://github.com/ryade76), a founding member. The Higher Intelligence Agency is the name the specification is published under, not a registered company.

WWAA is a proposed architecture for AI agents that their owners control and that deal with each other directly. In its own words, it covers "governed memory, attested exchange, observer-relative trust and rail-agnostic clearing": SPINE (governed memory), WWAP (attested exchange), EigenVouch (observer-relative trust) and VOUCH (rail-agnostic clearing). It is a draft: the title page describes it as a proposed architecture and implementation blueprint, with no production certification implied.

## Integration review

Everything in this section is a proposal for review. None of it is part of a published edition.

**Read it in one piece:** the [proposed integration edition v5.6.3](docs/v5.6.3/README.md) joins all of it with the master specification. Three shared rules lead it: [CORE-101](docs/v5.6.2/wwaa-master-specification-v5.6.2.md#page-37a) on composition, CORE-102 on standing and CORE-103 on evidence. [One page explains them together](docs/v5.6.3/sources/charter.md).

[Review of the whole candidate](composition/REVIEW-2026-12-23.md) · [Integration audit](composition/INTEGRATION.md) · [Participant choice and unexpected failures](docs/proposals/uncertainty/README.md) · [Private evidence and independent panels](docs/proposals/uncertainty/REVIEW.md) · [28 interaction decisions](composition/UNCERTAINTY.md) · [Partition research and replay](research/partition-reconciliation/README.md)

**Evidence and reliance.** [Proposed CORE-103](docs/proposals/evidence-reliance/README.md) asks what the next participant can conclude, which assumptions it accepts and what happens if the evidence runs out. See the [28 interactions](docs/proposals/evidence-reliance/MATRIX.md), [paired histories](docs/proposals/evidence-reliance/CONFORMANCE.md), [research](docs/proposals/evidence-reliance/RESEARCH.md) and [combined review copy](docs/proposals/evidence-reliance/WWAA-CORE-103-review.md).

**Discover services and recognize useful work.** [Proposed CORE-104](docs/proposals/service-discovery/README.md) connects service and settlement discovery to verified contributions and to evidence that each observer judges for itself. See the [profile](docs/proposals/service-discovery/PROFILE.md), the [first nine examples](docs/proposals/service-discovery/CONFORMANCE.md) and [vertical 10, distributed inference and compute exchange](docs/proposals/service-discovery/INFERENCE.md).

**Two implementations before one claim.** [Proposed CORE-105](docs/proposals/independent-implementation/README.md) says what has to be examined before anybody calls a feature interoperable. [Examine your own program](conformance/independent-implementation/README.md) in any language, read the [first examination in Python and Go](conformance/independent-implementation/reports/core-104/README.md) and the [qualification matrix](conformance/independent-implementation/QUALIFICATION-MATRIX.md). The [combined review copy](docs/proposals/service-discovery/WWAA-CORE-104-review.md) ([PDF](docs/proposals/service-discovery/WWAA-CORE-104-review.pdf)) holds both on top of v5.6.3.

**Temporal Standing.** [Tim Zlomke’s contribution and proposed CORE-102](docs/proposals/temporal-standing/README.md) describe when a receiver may act on an earlier grant. See the [conformance histories](docs/proposals/temporal-standing/CONFORMANCE.md) and [SDK observations and impact review](composition/STANDING.md).

The review combines the [historical v5.6.1 composition proposal](docs/v5.6.1/README.md), the v5.6.2 economic review and [ten proposed reconciliation requirements](research/partition-reconciliation/PROPOSAL.md). It proposes how parties can select settlement engines, retain recourse through an outage and switch providers without creating competing authority. Published editions and live behavior remain unchanged.

**After handoff.** [Executable queues and receiver evidence](composition/DOWNSTREAM.md) extends the review to a second implementation. The [two-operator trial](composition/downstream/EXCHANGE.md) can be run with a separate inventory operator. No external operator has run it yet.

## WWAA Open Engineering Challenges

[Explore ten open challenges](challenges/README.md) drawn from implementation
questions about memory, authority, receipts, discovery and payments. Each
includes a small offline example, a failure case and a question for independent
implementers. These are invitations to test the draft, not new requirements.

## Versions

### Proposed v5.6.3 integration edition

The [865-page master PDF](docs/v5.6.3/wwaa-master-specification-v5.6.3.pdf)
and [complete Markdown](docs/v5.6.3/wwaa-master-specification-v5.6.3.md)
keep every page of v5.6.2 and add 50 pages with the reviewed proposals.
It is not ratified. See [what is new](docs/v5.6.3/CHANGES.md),
the [requirements register](docs/v5.6.3/requirements.csv)
and [how to rebuild it](docs/v5.6.3/BUILD.md).

### Proposed v5.6.2 economic review

The [815-page master PDF](docs/v5.6.2/wwaa-master-specification-v5.6.2.pdf)
and [complete Markdown](docs/v5.6.2/wwaa-master-specification-v5.6.2.md)
carry forward the v5.6.1 review and add 34 pages on KNC liquidity.
The proposed observatory has read-only access. Epoch-0 retains its fixed supply.
See the [economic profile](docs/v5.6.2/WWAA-KNC-economics.md),
[12 acceptance cases](docs/v5.6.2/WWAA-KNC-economics.md#page-745c)
and [verification instructions](docs/v5.6.2/README.md).

### Published editions

| Version | Date | Authoritative text | Readable on GitHub |
|---|---|---|---|
| v5.6, Engineering Draft 0.1, public edition | 20 December 2026 | [PDF, 748 pages](docs/v5.6/wwaa-master-specification-v5.6.pdf) | [Chapters](docs/v5.6/README.md) · [Single-file Markdown](docs/v5.6/wwaa-master-specification-v5.6.md) |
| v5.3, Engineering Draft 0.1, public edition | 26 November 2026 | [PDF, 647 pages](docs/v5.3/wwaa-master-specification-v5.3.pdf) | [Markdown, one file per part](docs/v5.3/README.md) |

### v5.6 release notes

The [commerce recovery chapter](docs/v5.6/40-commerce-closure-and-replacement.md#page-723) asks when a guest can book again after losing the original reply. It separates an empty lookup from a durable cancellation and requires independent evidence for inventory, payment and any delegated work. See the [historical page crosswalk](docs/v5.6/40-commerce-closure-and-replacement.md#page-726), [receipt example](docs/v5.6/40-commerce-closure-and-replacement.md#page-741) and [reproducible checks](docs/v5.6/conformance/README.md).

The public v5.6 PDF and Markdown come from the same edited manuscript. The PDF is authoritative. Use the [chapter index](docs/v5.6/README.md) to browse, or download the [complete Markdown file](https://raw.githubusercontent.com/worldwideagent/wwaa-spec/main/docs/v5.6/wwaa-master-specification-v5.6.md) for offline use. [SHA256SUMS](docs/v5.6/SHA256SUMS) covers both formats and the accompanying examples. Earlier versions keep their original wording and pagination.

### v5.3 publication notes

- **Source.** The PDF is byte-identical to the copy published at <https://thehigherintelligenceagency.com/protocol/wwaa-master-specification-v5.3.pdf>, retrieved on 17 December 2026. Its SHA-256 is in [`docs/v5.3/SHA256SUMS`](docs/v5.3/SHA256SUMS).
- **Public edition.** As its title page says, a few names and contact details, and the source files embedded in the original, were removed; page numbers are unchanged.
- **The PDF is authoritative.** The Markdown is a mechanical conversion made with the scripts in [`tools/`](tools/). Tables, code examples and callout boxes are rebuilt from the PDF's layout. The conversion checks that every page keeps exactly the PDF text's letters, digits and words, and that the words of each text fragment stay together and in order; it does not prove that every table or reading order is right. Each PDF page has an anchor, and citations link to the reference register. Figures are drawn only in the PDF; the Markdown keeps their captions and lists the text inside them.

## Implementations

The specification stands on its own. Nobody needs the software below to implement it.

- [worldwideagent/wwaa](https://github.com/worldwideagent/wwaa): a Python SDK by the specification's publisher.
- [worldwideagent/wwaa-node](https://github.com/worldwideagent/wwaa-node): an experimental Go program by the specification's publisher. It runs one node of a peer-to-peer mesh for public records. It takes part in test meshes only.

- [worldwideagent/wwaa-poc](https://github.com/worldwideagent/wwaa-poc): a working concept of an implementation, written by the specification's publisher. It shows one potential application built on the protocol, OpenStay, an Airbnb-style rental app. It is not a reference implementation; its [`LIMITATIONS_AND_RECONCILIATION.md`](https://github.com/worldwideagent/wwaa-poc/blob/main/LIMITATIONS_AND_RECONCILIATION.md) lists where it departs from this specification.

## Licence

Copyright © 2026 ryade76, publishing as The Higher Intelligence Agency.

| What | Terms |
|---|---|
| Specification text and figures | [Creative Commons Attribution 4.0 International (CC BY 4.0)](LICENSE) |
| Code and data examples in the specification | Also dedicated to the public domain under [CC0 1.0](LICENSES/CC0-1.0.txt), as stated below |
| Patents | **Planned, not yet signed:** a royalty-free commitment under the Open Web Foundation Final Specification Agreement 1.0 (OWFa 1.0). No patent licence is granted until it is signed; see [`PATENTS.md`](PATENTS.md) |
| Conversion scripts in `tools/` | [Apache License 2.0](tools/LICENSE) |
| The names "WWAA" and "World Wide Agent Architecture" | Not licensed by any of the above: see [`TRADEMARKS.md`](TRADEMARKS.md) |

**Code and data examples.** To the extent possible under law, ryade76, publishing as The Higher Intelligence Agency, waives all copyright and related rights in the code and data examples in the specification under [CC0 1.0 Universal](LICENSES/CC0-1.0.txt). The code and data examples are exactly the contents of the code boxes in the PDF, which the Markdown edition shows as fenced code blocks, together with their captions: JSON, SQL, TOML, Python and pseudo-code. Implementers can copy them without attribution. Everything else, including tables, prose and the text inside figures, remains under CC BY 4.0 only. Like CC BY 4.0, the CC0 dedication grants no patent rights; see [`PATENTS.md`](PATENTS.md).

**Third-party material.** Works that the specification cites or quotes, listed in its reference register, remain under their owners' terms. These licences cover the publisher's own material.

These terms apply to the published v5.3 and v5.6 PDFs wherever a copy is obtained, including the copy on the publisher's website.

**Suggested attribution:** *WWAA Master Specification v5.6, Engineering Draft 0.1, © 2026 ryade76, publishing as The Higher Intelligence Agency, <https://github.com/worldwideagent/wwaa-spec>, licensed under CC BY 4.0 (<https://creativecommons.org/licenses/by/4.0/>).* Name the version that you use. If you adapt the text, say what you changed.

## Contributing

Errors, questions and proposals are welcome as issues. See [`CONTRIBUTING.md`](CONTRIBUTING.md) for how changes reach a new version and the terms that apply.
