# WWAA v5.6.2 economic review

21 December 2026 · Proposed edition · VOUCH-LIQUIDITY/0.1

[Master PDF, 815 pages](wwaa-master-specification-v5.6.2.pdf) · [Complete Markdown](wwaa-master-specification-v5.6.2.md) · [SHA-256 checksums](SHA256SUMS)

[Economics insert, 34 pages](WWAA-KNC-economics.pdf) · [Browse the insert](WWAA-KNC-economics.md) · [Requirements register](research/requirements.csv) · [Annotated sources](research/sources.csv)

The proposed observer measures working capital, service access and settlement delay. It cannot authorize any posting. **Epoch-0 retains 10 million KNC, its existing index and protected endowment rules.** The 12 KNC benchmark remains a research scenario. It does not replace the 10 KNC sponsored consultation.

## Where to start

| Review question | Folios |
| --- | --- |
| What can an observer conclude? | [37b](WWAA-KNC-economics.md#page-37b) and [six proposed decisions](WWAA-KNC-economics.md#page-42b) |
| Is the bottleneck funding, settlement or available workers? | [153a](WWAA-KNC-economics.md#page-153a) through [156f](WWAA-KNC-economics.md#page-156f) |
| What happens to a disputed payment, bond or buyer claim? | [178b](WWAA-KNC-economics.md#page-178b) and [505b](WWAA-KNC-economics.md#page-505b) |
| Which time and rounding rules apply? | [495a](WWAA-KNC-economics.md#page-495a) through [496b](WWAA-KNC-economics.md#page-496b) |
| What evidence and tests are required? | [Observation cut](WWAA-KNC-economics.md#page-531a), [LIQ-T01 through LIQ-T12](WWAA-KNC-economics.md#page-745c) and [release criteria](WWAA-KNC-economics.md#page-747b) |

## Publication history

The master integrates the [v5.6.1 review](https://github.com/worldwideagent/wwaa-spec/tree/883172921d555d7c9c12002237cd92ab3a8e4e06/docs/v5.6.1) with [34 additional folios](research/profile.txt). The 748 numbered leaves of [published v5.6](../v5.6/README.md) and the 33 prior review leaves keep their labels. Links to the PDF use physical page positions. Download the single Markdown file with GitHub's **Raw** option if the large-file viewer truncates the page.

The inherited edition notices identify their original releases. Prior editions, accepted terms, and their checksums remain unchanged. This review proposes LIQ-001 through LIQ-025 and DEC-231 through DEC-236. The publisher retains responsibility for authoritative incorporation. No approval to change supply follows from publishing the review or running the examples.

## Verify the publication

Run from this directory. The reference check used Python 3 and PyMuPDF 1.26.6. The verifier reads the local files and requires no network.

```sh
sha256sum -c SHA256SUMS
python3 -B verify.py
```

The default check verifies the release hashes, master folios, Markdown targets, the 34-page insert, requirements and acceptance cases. To compare every inherited page and bookmark, pass the directory of the [pinned parent](https://github.com/worldwideagent/wwaa-spec/tree/883172921d555d7c9c12002237cd92ab3a8e4e06/docs/v5.6.1) with `python3 -B verify.py --parent /path/to/docs/v5.6.1`. When both versions are present, this check runs automatically. The verifier does not evaluate third-party sites.

## Reproduce the economic examples

Run the Python 3.10+ standard-library models in a disposable directory. They use synthetic inputs and write only local model results. They require no live account, signing key or node.

```sh
work=$(mktemp -d)
cp research/*.py "$work/"
(
  cd "$work"
  python3 -B replay.py
  python3 -B settlement_lab.py
  python3 -B policy_lab.py
)
```

The examples cover fixed-point arithmetic, 11 settlement scenarios, 1,681 pairs of price and stock indicators, and delayed distribution. SDK integration and cross-authority behavior require separate evidence from the [SDK](https://github.com/worldwideagent/wwaa). The examples cannot establish a safe issuance rate or certify an external payment rail.

## Attribution

© 2026 ryade76, publishing as The Higher Intelligence Agency. Adapted to add the economic review and reindex the reading copies. Specification text and figures are under [CC BY 4.0](../../LICENSE). Code and data examples in the specification also carry [CC0 1.0](../../LICENSES/CC0-1.0.txt). Third-party sources retain their own terms. See the [contribution process](../../CONTRIBUTING.md).
