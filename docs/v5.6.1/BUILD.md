# Build the public review copy

Use the public, versioned input directories in this repository. The publisher's
authoring pipeline is unavailable here. [Release status](RELEASE.md) and the
[baseline matrix](BASELINE.md) explain that distinction.

## Reproduce the edition

Run from the repository root in an isolated environment. The reference run
used CPython 3.12.14, zlib 1.2.12 and the package versions below. Installation
needs access to the packages. Generation and verification run offline.
For a disconnected build, install from an approved local wheel directory
with `--no-index --find-links`.

```sh
python3.12 -m venv .venv-publication
. .venv-publication/bin/activate
python -m pip install 'reportlab==4.4.9' 'pypdf==6.21.4' 'pillow==13.0.0' 'charset-normalizer==3.5.3'
python -B tools/publish_561.py --check
```

To regenerate after an intentional source change, run the following.

```sh
python -B tools/publish_561.py
python -B tools/publish_561.py --check
(cd docs/v5.6.1 && shasum -a 256 -c SHA256SUMS)
```

The [builder](../../tools/publish_561.py) validates the pinned v5.6
manifest and all 111 files before assembly. It reads only named editorial
inputs. Normal mode stages and checks the outputs in temporary storage
before writing the proposed edition. The check mode compares a second
assembly with the checked-in bytes. A different compressor or font library
can change PDF bytes. Investigate differences before updating a manifest.

## Edit the proposal

The four Markdown files and one figure file under [sources](sources/) are
the source for the added leaves. The header names the folio, part and title.
The next line lists related folios in reading order. Each blank-separated
paragraph occupies one source line. A double heading marks a subheading,
a quote marks a callout and an exclamation followed by a figure name
selects one entry in [figures.json](sources/figures.json).
The same labels feed the vector diagram in the PDF, the standalone SVG
and the text alternative in both Markdown editions.

Ordinary numbers retain the v5.6 printed folios. A lettered insertion
immediately follows its numeric parent. The two opening folios precede
the retained title page. The PDF page labels and outline preserve this
mapping for viewers that support them. Markdown links to the PDF use its
physical page index. Chapter files keep the earlier stable reference
anchors. The [interaction register](../../composition/README.md) has its
own build and evidence checks.

## Review checks

- Verify the content stream and dimensions of each retained PDF leaf against
  the published PDF. Preserve the ordered body lines, code fences and page and reference
  anchors from both original Markdown editions. Remap PDF targets to their
  new physical positions. Historical links continue to
  describe the corresponding public edition.
- Extract and compare the new text and diagram labels from the assembled
  PDF. Require the same prose and diagram transcripts in the single and
  chapter Markdown. Check page order, section links, local files, PDF
  annotations and bookmarks. External citations are retained without
  fetching them. Link checking cannot establish future availability.
- The compositor rejects overflow in the new body, diagram cells and
  navigation. Render the cover, representative inherited tables, the
  change of chapter, each added diagram and dense review pages. Check the
  original footer against the new navigation and inspect wrapped lines
  and arrow directions. This visual review remains a human release task.
- Keep new release evidence separate from the historical conformance
  examples. Do not treat a preserved pseudocode sample as an executable
  adapter. The [release gate](appendix-p-implementation-audit.md#page-558a)
  also requires direct adverse and recovery evidence.

For example, use Poppler to inspect the cover, the shared rule, the
obligation table, the payment diagram and the joint case in a temporary
directory. These are physical positions for this 781-page proposal.

```sh
preview=$(mktemp -d)
for p in 1 39 40 42 111 574 760 762 765 773 776 777 781
do
  pdftoppm -f "$p" -l "$p" -singlefile -scale-to 1450 -png \
    docs/v5.6.1/wwaa-master-specification-v5.6.1.pdf "$preview/leaf-$p"
done
```

The publisher must review and incorporate accepted changes in the original
source system before any authoritative release.
