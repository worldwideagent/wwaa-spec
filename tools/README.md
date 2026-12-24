# Conversion tools

These scripts turn the v5.3 PDF into the Markdown files in `docs/v5.3/`. The part names, title and page count of v5.3 are written into `pdf_to_markdown.py`, so a later version will need small changes to it. The scripts are licensed under the Apache License 2.0 ([`LICENSE`](LICENSE)).

| Script | What it does | Needs |
|---|---|---|
| `extract_pdf.swift` | Reads the PDF with Apple's PDFKit. Writes one JSON file with the document attributes, the outline, each page's text and each page's layout: every visual line with its font size, position and cell segments, plus link annotations | macOS with the Swift toolchain (Xcode or its command-line tools) |
| `pdf_to_markdown.py` | Writes one Markdown file per part, plus a contents page | Python 3.8 or later, standard library only |

The conversion is mechanical and driven by the PDF's layout:

- **Grouping.** Pages are grouped into parts by their running header, which is removed along with the footer.
- **Line classes.** Font size and indent classify each line: page title, lead, body, callout box, note, small print, table cell, figure caption, code-box caption, code, or text drawn inside a figure.
- **Repairs.** Pieces of one visual line that PDFKit returns separately (a trailing code comment, inline monospace text, a final word, a page number in a right-hand column) are put back together. Link annotations rejoin URLs that wrap across lines, and upper-case identifiers that wrap without a hyphen are rejoined.
- **Spacing.** Vertical gaps separate paragraphs and table rows, and mark blank lines in code.
- **Structure.** Table columns come from every cell of the header row, including header cells that wrap; a header row below a table starts a new table. Code keeps its indentation and alignment. Text inside a figure is listed under "Text in the figure", grouped under the figure's largest labels.
- **Links.** Every page gets an anchor, `#page-N`, document-map page numbers link to their pages, and bracketed citations link to the reference register.

The script fails unless every page keeps exactly the letters, digits and words of the PDF text, and the words of every text fragment (a line of prose, a table-cell piece, a code segment) appear together and in order. These checks do not prove that every table's structure or the reading order across fragments is right: the PDF is the authoritative text.

## Other tools

| Script | What it does | Needs |
|---|---|---|
| `publish_561.py` | Rebuilds the v5.6.1 review copy | See [its build notes](../docs/v5.6.1/BUILD.md) |
| `registers_563.py` | Writes the requirements register and the list of test cases of v5.6.3 | Python 3.10 or later, standard library only |
| `publish_563.py` | Builds the v5.6.3 PDF, Markdown and checksums from v5.6.2 and the proposals. `test_publish_563.py` tests it | See [its build notes](../docs/v5.6.3/BUILD.md) |
| `challenge_examples.py` | Checks the ten open challenges | Python 3.10 or later, standard library only |

## Regenerate v5.3

From the repository root, on macOS:

```bash
swiftc -O -o /tmp/extract_pdf tools/extract_pdf.swift
```

```bash
/tmp/extract_pdf docs/v5.3/wwaa-master-specification-v5.3.pdf /tmp/wwaa-v5.3.json
```

```bash
python3 -I tools/pdf_to_markdown.py /tmp/wwaa-v5.3.json docs/v5.3
```

Extraction takes about a minute. The last command ends with `text check: every page keeps the PDF text's letters, digits and words, and each text fragment's words in order`.

`docs/v5.3` was generated on macOS 15.8.1 with Swift 6.2.4 and Python 3.9.6. PDFKit in other macOS versions may extract text slightly differently.
