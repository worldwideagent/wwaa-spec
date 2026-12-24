# WWAA v5.6.3, proposed integration edition

**Status: proposal for review, 23 December 2026. Nobody has ratified it, and it qualifies no product for production.** The current public edition is [v5.6](../v5.6/README.md). This edition adds the reviewed proposals to the [v5.6.2 economic review](../v5.6.2/README.md) and puts them where they apply. All 815 pages of v5.6.2 are in it unchanged.

[PDF](wwaa-master-specification-v5.6.3.pdf) · [Markdown in one file](wwaa-master-specification-v5.6.3.md) · [Chapters](chapters/README.md) · [What is new](CHANGES.md) · [Rebuild and check](BUILD.md) · [Checksums](SHA256SUMS)

## Where to start

- **The three shared rules on one page:** [charter overview](sources/charter.md), page 37c in the edition. CORE-101 stands on page 37a, CORE-102 and CORE-103 follow the overview.
- **What the evidence shows and what it cannot:** [fourteen areas and seven scenarios](../../composition/EVIDENCE.md)
- **What is tested and what is not:** [coverage of the 1,013 requirements](../../composition/coverage/README.md). Most have no direct test.
- **What two strangers can do with it today, and what not:** [final answer](../../composition/ANSWER.md)
- **What was corrected and what stays open:** [review of the whole candidate](../../composition/REVIEW-2026-12-23.md)
- **How to try it with a second operator:** [exchange trial](../../composition/downstream/EXCHANGE.md). No outside operator has run it yet.

## Registers

| File | Contents |
| --- | --- |
| [requirements.csv](requirements.csv) | 1,322 entries: the 1,013 candidate requirements, 226 decisions and 7 fixture labels of v5.6, and every proposed clause since then with the parties it binds |
| [conformance.csv](conformance.csv) | 69 rows of test cases with what they expect, the program that runs them and the kind of evidence this gives. A row can group several histories. "Partly" marks a row of which only a part runs |
| [reconciliation.csv](reconciliation.csv) | The branches of the three public repositories on 23 December 2026, with starting commit, conflicts and what became of each |

Folios keep their labels. New pages carry the next free letter, for example 37c. The footers of older pages still name the edition they were written for.

## Contributions and licence

Tim Zlomke, author of [*Does It Still Stand?*](https://studio.moralclarity.ai/does-it-still-stand), contributed Temporal Standing for CORE-102. The [challenges](../../challenges/README.md) name the people whose questions they answer. A name implies no endorsement.

© 2026 ryade76, publishing as The Higher Intelligence Agency. Text under [CC BY 4.0](../../LICENSE).
