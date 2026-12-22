#!/usr/bin/env python3
"""Rebuild the proposed reading copy from named public inputs only."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass
import hashlib
from html import escape
from io import BytesIO
import json
from pathlib import Path
import re
import tempfile

from pypdf import PdfReader, PdfWriter
from pypdf.annotations import Link
from pypdf.generic import (
    ArrayObject, DecodedStreamObject, DictionaryObject, NameObject,
    NumberObject, TextStringObject,
)
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase.pdfmetrics import stringWidth

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "docs/v5.6"
OUT = ROOT / "docs/v5.6.1"
SOURCES = OUT / "sources"
INPUTS = ("contracts.md", "transitions.md", "assurance.md", "commerce.md", "figures.json")
EDITORIAL = ("BASELINE.md", "RELEASE.md", "BUILD.md")
MANIFEST = "7f55d1a92a8c58512b5c8cc9f171874b2a2d61f4af1728a02fb709ba231e87a7"
OLD = "wwaa-master-specification-v5.6"
NEW = "wwaa-master-specification-v5.6.1"
PAGE = re.compile(r'<a id="page-(\d+)"></a>')
N = NameObject
W, H = A4
LEFT = 46
SPAN = W - 2 * LEFT
NAVY, TEAL, INK, MUTED = "#13253b", "#087779", "#203b51", "#46637c"
PALE, BLUE, WHITE = "#e6f4f1", "#edf3f9", "#ffffff"
ALIAS = {"37a": ["core-composition", "core-101"], "745a": ["cls-t17"]}
CASE = re.compile(r"^(DEC-2(?:27|28|29|30)|CLS-T17-[A-I]) / ")
NOTES = (
    "[Release notes](RELEASE.md) · [Rebuild and check](BUILD.md) · "
    "[Public input audit](BASELINE.md) · [Interaction register](../../composition/README.md)"
)


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_source():
    listing = BASE / "SHA256SUMS"
    require(digest(listing) == MANIFEST, "Unexpected v5.6 release manifest")
    files = {}
    for line in listing.read_text(encoding="utf-8").splitlines():
        expected, name = line.split(maxsplit=1)
        require(digest(BASE / name) == expected, f"Source mismatch in {name}")
        files[name] = expected
    require(len(files) == 111, "Incomplete public input")
    return files


@dataclass(frozen=True)
class Leaf:
    label: str
    section: str
    title: str
    links: tuple[str, ...]
    blocks: tuple[str, ...]


def key(label):
    return int(re.match(r"\d+", label)[0]), "" if label.isdigit() else label[-1]


class Edition:
    def __init__(self):
        inputs = verify_source()
        self.figures = json.loads((SOURCES / "figures.json").read_text(encoding="utf-8"))
        leaves = {}
        for name in INPUTS[:-1]:
            source = (SOURCES / name).read_text(encoding="utf-8")
            for block in re.split(r"(?m)^# ", source)[1:]:
                header, references, *body = block.strip().splitlines()
                label, part, title = header.split(" | ")
                require(re.fullmatch(r"\d+[a-z]", label) and label not in leaves, header)
                require(references.startswith("@ "), f"Missing reference list on {label}")
                leaves[label] = Leaf(label, part, title, tuple(references[2:].split()),
                                     tuple(line.strip() for line in body if line.strip()))
        self.leaves = dict(sorted(leaves.items(), key=lambda pair: key(pair[0])))
        self.files = {}
        self.basename = {}
        for name in inputs:
            if "/" in name or not name.endswith(".md") or name in {"README.md", OLD + ".md"}:
                continue
            doc = (BASE / name).read_text(encoding="utf-8")
            self.files[name] = doc
            for page in PAGE.findall(doc):
                require(page not in self.basename, f"Duplicated source folio {page}")
                self.basename[page] = name
        require(set(self.basename) == {str(p) for p in range(1, 749)}, "Missing original folios")
        self.targets = defaultdict(list)
        self.after = defaultdict(list)
        for label, leaf in self.leaves.items():
            origin = str(key(label)[0])
            self.basename[label] = self.basename["1" if origin == "0" else origin]
            self.after[origin].append(label)
            for number in leaf.links:
                if number.isdigit():
                    self.targets[number].append(label)
        self.labels = sorted(self.basename, key=key)
        self.index = {label: n for n, label in enumerate(self.labels)}
        for leaf in self.leaves.values():
            require(set(leaf.links) <= self.index.keys(), f"Missing destination on {leaf.label}")
        covered = {self.basename[p] for p in self.targets}
        require(set(self.files) == covered, f"Unlinked parts: {set(self.files) - covered}")
        require(set(self.figures) == {
            b[2:] for leaf in self.leaves.values() for b in leaf.blocks if b.startswith("! ")
        }, "Figure list and manuscript differ")

    def ref(self, label, single=False, text=None):
        path = "" if single else self.basename[label]
        return f"[{text or label}]({path}#page-{label})"

    def preface(self, single):
        amended = []
        for label, leaf in self.leaves.items():
            amended.append(f"| {self.ref(label, single)} | {leaf.section} | {self.ref(label, single, leaf.title)} |")
        nav = "[Chapter files](README.md)" if single else f"[Complete Markdown]({NEW}.md)"
        return "\n".join([
            "# WWAA Master Specification v5.6.1 / Proposed edition", "",
            "Engineering Draft 0.1 · 21 December 2026 · Pending publisher incorporation", "",
            f"[Reading copy, {len(self.labels)} physical pages]({NEW}.pdf) · {nav} · [Checksums](SHA256SUMS)", "",
            "This proposal retains the 748 numbered leaves of the [published v5.6 edition](../v5.6/README.md). "
            "Lettered leaves insert the proposed text beside the applicable transitions. The original "
            "numbering and section keys remain stable. PDF links resolve to physical pages. "
            "The original publication remains authoritative for v5.6.", "", NOTES, "",
            "## Proposed insertions", "", "| Folio | Part | Topic |", "|---|---|---|", *amended, "",
            "## Original page map", "", "The map below uses the preserved v5.6 folio numbers.", "",
        ])

    def leaf_md(self, label, single):
        leaf = self.leaves[label]
        anchors = [f'<a id="page-{label}"></a>'] + [
            f'<a id="{alias}"></a>' for alias in ALIAS.get(label, [])
        ]
        lines = ["\n---\n", *anchors, "", f"## {leaf.title}", "",
                 f"<sub>Proposed v5.6.1 · {leaf.section} · [Folio {label}]({NEW}.pdf#page={self.index[label]+1}) "
                 f"· section key `v561_{label}`</sub>", ""]
        for block in leaf.blocks:
            if block.startswith("! "):
                name = block[2:]
                diagram = self.figures[name]
                lines.extend([f"![{diagram['title']}](figures/{name}.svg)", "",
                              f"**{diagram['title']}**", ""])
                lines.extend("- " + " → ".join(row) for row in diagram["rows"])
            elif block.startswith("## "):
                target = CASE.match(block[3:])
                if target:
                    lines.extend([f'<a id="{target[1].lower()}"></a>', ""])
                lines.append("#" + block)
            else:
                lines.append(block)
            lines.append("")
        lines.append("Related folios · " + " · ".join(self.ref(n, single) for n in leaf.links))
        if label in {"37a", "553a", "558a", "747a"}:
            lines.extend(["", NOTES])
        return "\n".join(lines) + "\n\n"

    def body(self, doc, single):
        def inject(m):
            n = m[1]
            before = "".join(self.leaf_md(label, single) for label in self.after["0"]) if n == "1" else ""
            links = " · ".join(
                self.ref(label, single, f"{label} / {self.leaves[label].title}")
                for label in self.targets.get(n, ())
            )
            note = f"\n\n**Proposed v5.6.1 application** · {links}" if links else ""
            return before + m[0] + note

        doc = re.sub(re.escape(OLD) + r"\.pdf#page=(\d+)",
                     lambda m: f"{NEW}.pdf#page={self.index[m[1]]+1}", doc)
        for n in sorted(self.after, key=int, reverse=True):
            if n == "0":
                continue
            here = doc.find(f'<a id="page-{n}"></a>')
            if here == -1:
                continue
            next_page = doc.find('<a id="page-', here + 1)
            next_chapter = doc.find("\n---\n\n# ", here + 1)
            nav = doc.find("\n[← ", here + 1)
            end = min(i for i in (next_page, next_chapter, nav, len(doc)) if i > here)
            addition = "".join(self.leaf_md(label, single) for label in self.after[n])
            doc = doc[:end].rstrip() + "\n" + addition + doc[end:].lstrip("\n")
        return re.sub(r'<a id="page-(\d+)"></a>.*?section key [^\n]+</sub>', inject, doc, flags=re.S)

    def markdown(self, out):
        for name, original in self.files.items():
            text = re.sub(r"WWAA Master Specification v5\.6 · Engineering Draft[^\n]+",
                          "WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026", original, count=1)
            text = re.sub(r"> The \[PDF\].*? is authoritative\.",
                          f"> [Proposed reading copy]({NEW}.pdf) · [Original authoritative edition](../v5.6/{OLD}.pdf) "
                          "· [Review status](RELEASE.md)", text, count=1)
            (out / name).write_text(self.body(text, False), encoding="utf-8")
        for single, name in ((True, OLD + ".md"), (False, "README.md")):
            text = (BASE / name).read_text(encoding="utf-8")
            text = text[text.index('<a id="contents"></a>'):]
            content = self.preface(single) + "\n" + (self.body(text, True) if single else text)
            target = NEW + ".md" if single else name
            (out / target).write_text(content, encoding="utf-8")


def svg_figures(figures, out):
    directory = out / "figures"
    directory.mkdir()
    for name, fig in figures.items():
        height = 50 + 54 * len(fig["rows"])
        svg = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {height}" role="img">',
            f'<title>{escape(fig["title"])}</title>',
            '<style>text{font:16px Helvetica,Arial,sans-serif}</style>',
            f'<rect width="900" height="{height}" fill="white"/>',
            f'<text x="10" y="26" fill="{TEAL}">{escape(fig["title"])}</text>',
        ]
        for i, row in enumerate(fig["rows"]):
            y = 40 + 54 * i
            for j, value in enumerate(row):
                x = 8 + 305*j
                bg, fg = [(NAVY, WHITE), (BLUE, INK), (PALE, INK)][j]
                svg.extend([
                    f'<rect x="{x}" y="{y}" width="272" height="44" rx="5" fill="{bg}"/>',
                    f'<text x="{x+136}" y="{y+28}" text-anchor="middle" fill="{fg}">{escape(value)}</text>',
                ])
                if j:
                    svg.append(f'<path d="M{x-28} {y+22}h22m-7 -6l7 6 -7 6" stroke="{TEAL}" stroke-width="2" fill="none"/>')
        (directory / f"{name}.svg").write_text("\n".join(svg + ["</svg>", ""]), encoding="utf-8")


def plate(c, fig, top):
    """Use the same labelled lanes as the accessible SVG and Markdown list."""
    c.setFillColor(HexColor(TEAL))
    c.setFont("Helvetica-Bold", 10)
    c.drawString(LEFT, top-5, fig["title"])
    col = (SPAN - 38) / 3
    for i, row in enumerate(fig["rows"]):
        y = top - 43 - i*34
        for j, value in enumerate(row):
            x = LEFT + j * (col + 19)
            bg, fg = [(NAVY, WHITE), (BLUE, INK), (PALE, INK)][j]
            c.setFillColor(HexColor(bg))
            c.roundRect(x, y, col, 28, 3, fill=1, stroke=0)
            font = "Helvetica" if j == 1 else "Helvetica-Bold"
            require(stringWidth(value, font, 9.3) < col - 8, f"Diagram overflow: {value}")
            c.setFont(font, 9.3)
            c.setFillColor(HexColor(fg))
            c.drawCentredString(x + col/2, y+10.5, value)
            if j:
                c.setStrokeColor(HexColor(TEAL))
                c.setLineWidth(1.1)
                c.lines([(x-16, y+14, x-3, y+14), (x-8, y+18, x-3, y+14), (x-8, y+10, x-3, y+14)])
    return top - 27 - 34 * len(fig["rows"])


def draw_body(c, ed, leaf, size, top):
    """Measure first. Reject an overflowing leaf instead of clipping its text."""
    cover = leaf.label == "0a"
    ink, teal = (WHITE, "#80ded4") if cover else (INK, TEAL)
    leading = size * 1.38
    for block in leaf.blocks:
        if block.startswith("! "):
            fig = ed.figures[block[2:]]
            top = plate(c, fig, top) if c else top - 27 - 34*len(fig["rows"])
            continue
        heading, quote = block.startswith("## "), block.startswith("> ")
        text = block[3:] if heading else block[2:] if quote else block
        font = "Helvetica-Bold" if heading else "Helvetica"
        points = size + 1.3 if heading else size - .3 if quote else size
        inset = 13 if quote else 0
        lines = simpleSplit(text, font, points, SPAN - 2 * inset)
        if heading:
            top -= 4
        if quote:
            if c:
                c.setFillColor(HexColor("#25445b" if cover else PALE))
                c.roundRect(LEFT, top - leading*len(lines)-11, SPAN, leading*len(lines)+15, 4, fill=1, stroke=0)
                c.setFillColor(HexColor("#49bbb7" if cover else TEAL))
                c.rect(LEFT, top-leading*len(lines)-11, 3, leading*len(lines)+15, fill=1, stroke=0)
            top -= 4
        for line in lines:
            require(stringWidth(line, font, points) <= SPAN - 2 * inset + .1, f"Long token on {leaf.label}")
            if c:
                c.setFillColor(HexColor(teal if heading else ink))
                c.setFont(font, points)
                c.drawString(LEFT + inset, top-points, line)
            top -= leading
        top -= 6 if heading else 19 if quote else 11
    return top


def render_leaves(ed):
    """Generate deterministic insertions. Internal links are attached after collation."""
    data = BytesIO()
    canvas = Canvas(data, pagesize=A4, invariant=1, pageCompression=1)
    links = defaultdict(list)
    for number, leaf in ed.leaves.items():
        cover = number == "0a"
        ink, teal = (WHITE, "#80ded4") if cover else (NAVY, TEAL)
        if cover:
            canvas.setFillColor(HexColor(NAVY))
            canvas.rect(0, 0, W, H, fill=1, stroke=0)
        canvas.setFillColor(HexColor(TEAL))
        canvas.rect(0, H-10, W, 10, fill=1, stroke=0)
        canvas.setFillColor(HexColor(teal))
        canvas.setFont("Helvetica-Bold", 9)
        canvas.drawString(LEFT, H-42, "WWAA  /  PROPOSED v5.6.1")
        canvas.drawRightString(W-LEFT, H-42, leaf.section.upper())
        canvas.setFillColor(HexColor(ink))
        if cover:
            canvas.setFont("Helvetica-Bold", 65)
            canvas.drawString(LEFT, H-126, "WWAA")
        canvas.setFont("Helvetica-Bold", 27 if cover else 20)
        canvas.drawString(LEFT, H-(170 if cover else 87), leaf.title)
        top = H-(207 if cover else 112)
        for size in (11.6, 11.3, 11, 10.6, 10.3, 10, 9.8):
            if draw_body(None, ed, leaf, size, top) >= 86:
                break
        require(draw_body(canvas, ed, leaf, size, top) >= 86, f"Overflow on folio {number}")
        canvas.setLineWidth(.6)
        canvas.setStrokeColor(HexColor("#426078" if cover else "#c1d6dc"))
        canvas.line(LEFT, 83, W-LEFT, 83)
        canvas.setFillColor(HexColor(teal))
        canvas.setFont("Helvetica-Bold", 8.5)
        canvas.drawString(LEFT, 65, "SEE ALSO")
        x = LEFT + 56
        for n in leaf.links:
            canvas.drawString(x, 65, n)
            width = stringWidth(n, "Helvetica-Bold", 8.5)
            links[number].append(((x-2, 60, x+width+2, 75), n))
            x += width + (6 if len(leaf.links) > 16 else 10)
        require(x < W-LEFT+10, f"Navigation overflow on {number}")
        for pos, (title, target) in enumerate([
                ("Guide", "0b"), ("CORE-101", "37a"), ("Audit", "553a"), ("CLS-T17", "745a")]):
            x = LEFT + pos*62
            canvas.drawString(x, 42, title)
            links[number].append(((x-2, 37, x+53, 54), target))
        canvas.setFillColor(HexColor(teal if cover else MUTED))
        canvas.setFont("Helvetica", 8.5)
        canvas.drawRightString(W-LEFT, 42, f"Section v561_{number}   /   Folio {number}")
        canvas.drawRightString(W-LEFT, 26, f"Physical page {ed.index[number]+1} of {len(ed.labels)}")
        canvas.showPage()
    canvas.save()
    data.seek(0)
    return PdfReader(data), links


def margin_note(writer, page, number, labels, links):
    """Add only review navigation beneath the existing footer, outside the retained text."""
    if not labels:
        return
    require(page["/Resources"]["/Font"]["/F1"]["/BaseFont"] == "/Helvetica", f"Font on {number}")
    ink = ".49 .9 .88" if number == "1" else ".03 .40 .42"
    start = "Proposed v5.6.1    /    Related folios"
    x = LEFT + stringWidth(start, "Helvetica", 8.5) + 16
    commands = [f"q {ink} rg BT /F1 8.5 Tf 1 0 0 1 {LEFT} 12 Tm ({start}) Tj"]
    for target in labels:
        commands.append(f"1 0 0 1 {x:.2f} 12 Tm ({target}) Tj")
        links[number].append(((x-3, 7, x+23, 21), target))
        x += 35
    require(x < W-LEFT, f"Margin overflow on {number}")
    stream = DecodedStreamObject()
    stream.set_data(("\n" + "\n".join(commands) + " ET Q\n").encode("ascii"))
    page[N("/Contents")] = ArrayObject([page.raw_get("/Contents"), writer._add_object(stream)])


def build_pdf(ed, out):
    leaves, links = render_leaves(ed)
    writer = PdfWriter(clone_from=BASE / (OLD + ".pdf"))
    require(len(writer.pages) == 748, "Expected the 748-page base")
    for i, label in enumerate(ed.leaves):
        writer.insert_page(leaves.pages[i], ed.index[label])
    nums = ArrayObject()
    # The original PDF uses one top-level item per page. Keep the original
    # titles and targets and put the review index before that long list.
    original = PdfReader(BASE / (OLD + ".pdf")).outline
    writer.root_object.pop("/Outlines")
    top = writer.add_outline_item("Proposed v5.6.1 / Read this edition", 0, bold=True)
    for label in ed.labels:
        number = ed.index[label]
        if label in ed.leaves:
            desc = DictionaryObject({N("/P"): TextStringObject(label)})
            writer.add_outline_item(f"{label}  /  {ed.leaves[label].title}", number, parent=top)
        else:
            writer.add_outline_item(original[int(label)-1]["/Title"], number)
            margin_note(writer, writer.pages[number], label, ed.targets.get(label), links)
            if int(label) != 1 and ed.labels[number-1].isdigit():
                continue
            desc = DictionaryObject({N("/S"): N("/D"), N("/St"): NumberObject(int(label))})
        nums.extend([NumberObject(number), desc])
    writer.root_object[N("/PageLabels")] = DictionaryObject({N("/Nums"): nums})
    for label, refs in links.items():
        for rect, target in refs:
            writer.add_annotation(ed.index[label], Link(rect=rect, target_page_index=ed.index[target]))
    writer.add_metadata({
        "/Title": "WWAA Master Specification v5.6.1 / Proposed reading copy",
        "/Author": "WWAA specification contributors",
        "/Creator": "WWAA public proposal builder",
        "/Subject": "Integrated review of the public v5.6 draft. Pending publisher incorporation.",
        "/Keywords": "WWAA, CORE-COMPOSITION, proposed v5.6.1",
        "/CreationDate": "D:20261221120000Z",
        "/ModDate": "D:20261221120000Z",
    })
    writer.write(out / (NEW + ".pdf"))
    writer.close()
    return links


def flatten(string):
    return "".join(string.split())


def verify_pdf(ed, out, links):
    old = PdfReader(BASE / (OLD + ".pdf"))
    pdf = PdfReader(out / (NEW + ".pdf"))
    require(pdf.page_labels == ed.labels, "Page sequence or labels changed")
    require("/EmbeddedFiles" not in pdf.root_object.get("/Names", {}), "Unexpected attachment")
    bookmarks = pdf.outline
    require(len(bookmarks) == 750 and len(bookmarks[1]) == len(ed.leaves), "Incomplete outline")
    for dest, label in zip(bookmarks[1], ed.leaves, strict=True):
        require(pdf.get_destination_page_number(dest) == ed.index[label], f"Bad review bookmark {label}")
    for n, dest in enumerate(bookmarks[2:], 1):
        require(pdf.get_destination_page_number(dest) == ed.index[str(n)], f"Bad original bookmark {n}")

    page_id = {p.indirect_reference.idnum: i for i, p in enumerate(pdf.pages)}
    old_id = {p.indirect_reference.idnum: ed.index[str(i+1)] for i, p in enumerate(old.pages)}
    total = 0
    for label in ed.labels:
        page = pdf.pages[ed.index[label]]
        if label.isdigit():
            original = old.pages[int(label) - 1]
            source = page["/Contents"]
            if ed.targets.get(label):
                require(len(source) == 2, f"Unexpected layers on {label}")
                source = source[0].get_object()
            require(source.get_data() == original["/Contents"].get_data(), f"Altered PDF content on {label}")
            require(page.mediabox == original.mediabox, f"Changed trim on {label}")
        else:
            # Extract the actual rendered text independently of the source writer.
            leaf = ed.leaves[label]
            text = flatten(page.extract_text())
            expected = [leaf.title]
            for block in leaf.blocks:
                if block.startswith("! "):
                    fig = ed.figures[block[2:]]
                    expected.extend([fig["title"], *(v for row in fig["rows"] for v in row)])
                else:
                    expected.append(block.removeprefix("## ").removeprefix("> "))
            require(flatten("".join(expected)) in text, f"PDF and manuscript diverge on {label}")
        actual = []
        for annotation in page.get("/Annots", []):
            entry = annotation.get_object()
            if "/Dest" in entry:
                actual.append(page_id[entry["/Dest"][0].idnum])
            else:
                action = entry["/A"]
                require(action["/S"] == "/URI" and action.get("/URI"), f"Unexpected action on {label}")
            total += 1
        required = []
        if label.isdigit():
            for annotation in original.get("/Annots", []):
                entry = annotation.get_object()
                if "/Dest" in entry:
                    required.append(old_id[entry["/Dest"][0].idnum])
        required.extend(ed.index[k] for _, k in links[label])
        require(actual == required, f"Invalid PDF navigation on {label}")
    print(f"PDF: {len(pdf.pages)} pages, {total} annotation targets, 748 retained content streams, "
          f"{len(ed.leaves)} verified insertions.")


def verify_markdown(ed, out):
    chapter_names = list(ed.files) + [NEW + ".md", "README.md"]
    docs = {name: (out / name).read_text(encoding="utf-8") for name in chapter_names}
    ids = {name: set(re.findall(r'<a id="([^"]+)">', text)) for name, text in docs.items()}
    single = docs[NEW + ".md"]
    require(re.findall(r'<a id="page-([0-9a-z]+)">', single) == ed.labels, "Single-file page order")
    source_anchor = re.compile(r'<a id="(page-\d+|ref-\d+)">')
    code = re.compile(r"^```.*?^```[ \t]*$", re.M | re.S)
    total, examples = 0, 0
    for name, text in docs.items():
        original_name = OLD + ".md" if name == NEW + ".md" else name
        original = (BASE / original_name).read_text(encoding="utf-8")
        require(source_anchor.findall(original) == source_anchor.findall(text), f"Original anchors in {name}")
        require(code.findall(original) == code.findall(text), f"Code sample change in {name}")
        if name in ed.files:
            examples += len(code.findall(text))
        # Aside from the edition header and PDF page indices, every original
        # line must survive in order, including table cells and examples.
        start = '<a id="page-' if name in ed.files else '<a id="contents">'
        old_lines = original[original.index(start):].splitlines()
        retained = iter(text.splitlines())
        for raw in old_lines:
            if raw.strip():
                expected = re.sub(re.escape(OLD) + r"\.pdf#page=(\d+)",
                                  lambda m: f"{NEW}.pdf#page={ed.index[m[1]]+1}", raw)
                require(expected in retained, f"Missing original text in {name}: {raw[:60]}")
        for link in re.findall(r"\]\(([^)\s]+)\)", text):
            if link.startswith(("http:", "https:")):
                continue  # Historical external resources retain the publisher's citations.
            file, _, anchor = link.partition("#")
            file = file or name
            if file in docs:
                require(not anchor or anchor in ids[file], f"{name} links to missing {link}")
            elif file == NEW + ".pdf":
                if anchor:
                    require(anchor.startswith("page=") and 1 <= int(anchor[5:]) <= len(ed.labels), link)
            elif file != "SHA256SUMS":
                require((out / file).is_file() or (OUT / file).is_file(), f"{name} links to missing {link}")
            total += 1
        for label, physical in re.findall(r"\[(?:PDF page |Folio )(\d+[a-z]?)\]\(" + re.escape(NEW) +
                                          r"\.pdf#page=(\d+)\)", text):
            require(ed.index[label] + 1 == int(physical), f"Wrong PDF page link for {label}")
    for label, leaf in ed.leaves.items():
        chapter = docs[ed.basename[label]]
        require(f'id="page-{label}"' in chapter, f"Missing chapter leaf {label}")
        for block in leaf.blocks:
            if block.startswith("! "):
                fig = ed.figures[block[2:]]
                block = "\n".join("- " + " → ".join(row) for row in fig["rows"])
            require(block in chapter and block in single, f"Missing content on {label}")
    print(f"Markdown: {len(ed.files)} parts, {total} local links, {examples} retained code fences.")


def publish(out, check):
    ed = Edition()
    for name in EDITORIAL + tuple("sources/" + name for name in INPUTS):
        path = out / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((OUT / name).read_bytes())
    ed.markdown(out)
    svg_figures(ed.figures, out)
    links = build_pdf(ed, out)
    verify_pdf(ed, out, links)
    verify_markdown(ed, out)
    files = [p.relative_to(out) for p in sorted(out.rglob("*")) if p.is_file()]
    extras = {p.relative_to(OUT) for p in OUT.rglob("*") if p.is_file()} - set(files) - {Path("SHA256SUMS")}
    require(not extras, f"Files outside publication inputs and outputs: {sorted(extras)}")
    hashes = "".join(f"{digest(out / name)}  {name.as_posix()}\n" for name in files)
    (out / "SHA256SUMS").write_bytes(hashes.encode("utf-8"))
    for name in files + [Path("SHA256SUMS")]:
        target = OUT / name
        if check or name.parts[0] == "sources" or name.name in EDITORIAL:
            require(target.is_file() and digest(target) == digest(out / name), f"Stale: {name}")
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes((out / name).read_bytes())
    print(f"{'Verified' if check else 'Published'} {len(files)} named files and SHA256SUMS.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Rebuild in temporary storage and compare bytes")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="wwaa-proposal-") as staging:
        publish(Path(staging), args.check)
