"""Build and validate the proposed integration edition from public sources."""
import argparse
from collections import defaultdict
from dataclasses import dataclass, field
from hashlib import sha256
from io import BytesIO
import os
from pathlib import Path
import re
import tempfile

from pypdf import PdfReader, PdfWriter
from pypdf.annotations import Link
from pypdf.generic import ArrayObject, DictionaryObject, NameObject as N, NumberObject, TextStringObject
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/v5.6.3"
BASE = ROOT / "docs/v5.6.2/wwaa-master-specification-v5.6.2"
NEW = "wwaa-master-specification-v5.6.3"
PINS = {"md": "395ed45bc77590aa34dba83c70440bb9cea0929b2c40daf66455fca1ee250cff",
        "pdf": "c7a3e5c3462c2c96545d4aaa350bdff8a289bdfc8e2ed3761329d61308d4fd58"}
INSERTS = [
    ("37b", "docs/v5.6.3/sources/charter.md"),
    ("37b", "docs/proposals/temporal-standing/README.md"),
    ("37b", "docs/proposals/evidence-reliance/README.md"),
    ("39a", "docs/proposals/uncertainty/README.md"),
    ("42b", "docs/proposals/evidence-reliance/INTEGRATION.md"),
    ("395", "docs/proposals/uncertainty/REVIEW.md"),
    ("438a", "research/partition-reconciliation/PROPOSAL.md"),
    ("553a", "docs/proposals/evidence-reliance/MATRIX.md"),
    ("553a", "composition/EVIDENCE.md"),
    ("558a", "docs/proposals/temporal-standing/CONFORMANCE.md"),
    ("558a", "docs/proposals/evidence-reliance/CONFORMANCE.md"),
    ("748d", "docs/proposals/evidence-reliance/RESEARCH.md"),
]
EDITORIAL = ("README.md", "CHANGES.md", "BUILD.md", "requirements.csv", "reconciliation.csv",
             "conformance.csv", "sources/charter.md")
W, H = A4
LEFT, TOP, BOTTOM = 46, H - 61, 67
WIDTH = W - 2 * LEFT
NAVY, TEAL, INK, PALE = "#13253b", "#087779", "#203b51", "#e6f4f1"
REG, BOLD = "Helvetica", "Helvetica-Bold"
TITLE = "WWAA Master Specification v5.6.3 / Proposed integration edition"
GROUP = "Proposed v5.6.3 / Read this edition"
HEADER = "WWAA   /   Proposed v5.6.3"
KEYWORDS = "WWAA, CORE-101, CORE-102, CORE-103"
BLOB = "https://github.com/worldwideagent/wwaa-spec/blob/main/"
FOLIOS = 815
PAGE = re.compile(r'^<a id="page-(\d+[a-z]*)"></a>$', re.M)
ID = re.compile(r'<a id="([^"]+)">')
URL = re.compile(r'\]\(([^()\s]+)\)')
INLINE = re.compile(r'\[([^\]]+)\]\(([^()\s]+)\)|`([^`]+)`|\*\*(.+?)\*\*|\*([^*]+)\*|(?<!\w)_([^_]+)_(?!\w)')
REPLACE = str.maketrans({"•": "·", "→": "->", "←": "<-", "≤": "<=", "≥": ">=", "≠": "!=", "−": "-"})


def require(ok, message):
    if not ok:
        raise ValueError(message)


def pinned(path, digest):
    data = path.read_bytes()
    require(sha256(data).hexdigest() == digest, f"Changed input: {path}")
    return data


def printable(text):
    text = text.translate(REPLACE).expandtabs(4)
    for c in set(text):
        require(c.isprintable() and c.encode("cp1252", "ignore"), f"Unsupported character U+{ord(c):04X} {c!r}")
    return text


def inline(text, font=REG, link=None):
    start = 0
    for m in INLINE.finditer(text):
        if m.start() > start:
            yield printable(text[start:m.start()]), font, link
        if m[1]:
            yield from inline(m[1], font, m[2])
        elif m[3]:
            yield printable(m[3]), "Courier", link
        else:
            yield from inline(m[4] or m[5] or m[6], BOLD if m[4] else "Helvetica-Oblique", link)
        start = m.end()
    if start < len(text):
        yield printable(text[start:]), font, link


def wrap(runs, size, width):
    """Keep words together where possible. Split even unspaced identifiers safely."""
    lines, used = [[]], 0
    for text, font, url in runs:
        for word in re.findall(r'\s+|\S+', text):
            space = word.isspace()
            while word:
                room = width - used
                if stringWidth(word, font, size) > room:
                    if space:
                        break
                    if used:
                        lines.append([])
                        used = 0
                        continue
                    end = 0
                    for ch in word:
                        room -= stringWidth(ch, font, size)
                        if room < 0:
                            break
                        end += 1
                    require(end, f"Column too narrow for {word[:20]}")
                else:
                    end = len(word)
                part, word = word[:end], word[end:]
                if lines[-1] and lines[-1][-1][1:] == (font, url):
                    part0, _, _ = lines[-1].pop()
                    lines[-1].append((part0 + part, font, url))
                else:
                    lines[-1].append((part, font, url))
                used += stringWidth(part, font, size)
    return lines


@dataclass
class Leaf:
    start: int
    label: str = ""
    runs: list = field(default_factory=list)
    fills: list = field(default_factory=list)
    sources: list = field(default_factory=list)
    top: float = TOP

    def line(self, runs, x, y, size, color, source=None):
        for text, font, link in runs:
            width = stringWidth(text, font, size)
            if text.strip():
                self.sources.append(source)
                self.runs.append((x, y, text, font, size, TEAL if link else color, link))
            x += width


def slug(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


class Insert:
    def __init__(self, path, source):
        self.path, self.raw = path, source.splitlines()
        require(self.raw, f"Empty insert: {path}")
        self.title = printable(self.raw[0].removeprefix("# "))
        require(self.raw[0].startswith("# "), f"Missing title in {path}")
        self.pages, self.headings, self.repeat = [Leaf(0)], {}, {}
        self.layout()
        if len(self.pages) > 1 and self.pages[-1].top > TOP-150:
            # Keep a short closing section together.
            start = self.pages[-2].start
            candidates = [i for i, p in self.headings.values() if p is self.pages[-2] and i > start]
            if candidates:
                self.pages, self.headings, self.repeat = [Leaf(0)], {}, {}
                self.layout(max(candidates))

    def layout(self, break_at=None):
        self.block(0, self.title, 19, BOLD)
        i = 1
        while i < len(self.raw):
            if i == break_at:
                self.pages.append(Leaf(i))
            line = self.raw[i]
            if line.startswith("|"):
                end = i + 1
                while end < len(self.raw) and self.raw[end].startswith("|"):
                    end += 1
                self.table(i, end)
                i = end
                continue
            if line.startswith("```"):
                end = self.raw.index("```", i+1)
                self.block(i, "\n".join(self.raw[i+1:end]), 9.4, "Courier", shade=True)
                i = end
            elif line.startswith("#"):
                title = line.lstrip("# ")
                page = self.block(i, title, 14 if line.startswith("## ") else 12, BOLD)
                self.headings[slug(title)] = (i, page)
            elif line.strip():
                marker = re.match(r"([-*+] |\d+[.)] )", line)
                quote = line.startswith("> ")
                self.block(i, line[marker.end():] if marker else line.removeprefix("> "), 10.4,
                           shade=quote, marker=marker[1].strip() if marker else "")
            i += 1

    def block(self, i, text, size, font=REG, shade=False, marker=""):
        gap, inset = size * 1.37, 12 if shade else 23 if marker else 0
        runs = [[(printable(s), font, None)] for s in text.split("\n")] if font == "Courier" else [list(inline(text, font))]
        lines = [line for row in runs for line in wrap(row, size, WIDTH-inset-(12 if shade else 0))]
        page = self.pages[-1]
        height = gap * len(lines) + (14 if shade else 0)
        if page.runs and page.top - height < BOTTOM + (58 if font == BOLD else 0):
            page = Leaf(i)
            self.pages.append(page)
        first = page
        while lines:
            n = min(len(lines), int((page.top-BOTTOM-(14 if shade else 0))/gap))
            require(n > 0, f"Block cannot fit in {self.path}")
            if shade:
                page.fills.append((LEFT, page.top-n*gap-14, WIDTH, n*gap+14, PALE))
                page.fills.append((LEFT, page.top-n*gap-14, 3, n*gap+14, TEAL))
                page.top -= 7
            if marker and page is first:
                page.line([(marker if marker[0].isdigit() else "·", BOLD, None)], LEFT, page.top-size, size, TEAL)
            color = NAVY if i == 0 else TEAL if font == BOLD else INK
            for row in lines[:n]:
                page.line(row, LEFT+inset, page.top-size, size, color, (i, 0))
                page.top -= gap
            page.top -= 9 + (7 if shade else 0)
            lines = lines[n:]
            if lines:
                page = Leaf(i)
                self.pages.append(page)
        return first

    def table(self, start, end):
        size, gap = 8.3, 11.4
        require(end >= start+3 and re.fullmatch(r"[| :\-]+", self.raw[start+1]), f"Malformed table at {start+1}")
        rows = [[list(inline(cell.strip(), BOLD if i == start else REG))
                 for cell in self.raw[i].strip()[1:-1].split("|")]
                for i in range(start, end) if i != start+1]
        columns = list(zip(*rows, strict=True))
        weights = []
        for col in columns:
            lengths = [sum(stringWidth(t, f, size) for t, f, _ in cell) for cell in col]
            weights.append((sum(lengths)/len(col) + max(lengths)*.25)**.65)
        base = min(44, WIDTH/len(columns)*.65)
        widths = [base + (WIDTH-base*len(columns))*w/sum(weights) for w in weights]
        grid = [[wrap(cell, size, w-10) for cell, w in zip(row, widths)] for row in rows]
        header = max(map(len, grid[0]))
        require(header*gap+24+gap < TOP-BOTTOM, f"Oversize table header in {self.path}")

        def draw(cells, n, color, row):
            x, height = LEFT, n*gap+8
            for col, (cell, w) in enumerate(zip(cells, widths)):
                page.fills.append((x, page.top-height, w-.7, height-.6, color))
                for j, line in enumerate(cell[:n]):
                    page.line(line, x+5, page.top-4-size-j*gap, size, INK, (row, col))
                x += w
            page.top -= height

        page = self.pages[-1]
        for k, cells in enumerate(grid[1:]):
            i = start+k+2
            count = max(map(len, cells))
            need = count*gap+8
            if need > TOP-BOTTOM-header*gap-8:
                need = 3*gap+8
            fresh = page.top - BOTTOM < need + (header*gap+8 if not k else 0)
            while count:
                if fresh:
                    page = Leaf(i if k else start)
                    self.pages.append(page)
                    if k:
                        self.repeat[i] = self.raw[start:start+2]
                if fresh or not k:
                    draw(grid[0], header, PALE, start)
                n = min(count, int((page.top-BOTTOM-8)/gap))
                require(n > 0, f"Row cannot fit in {self.path}")
                draw(cells, n, "#eef3f8" if k%2 else "#f7f9fb", i)
                cells, count, fresh = [cell[n:] for cell in cells], count-n, True
        page.top -= 12


def letters(n):
    return (letters((n-1)//26) + chr(97+(n-1)%26)) if n else ""


def anchor(label):
    return f'<a id="{label}"></a>'


def relative(path, base=OUT):
    return Path(os.path.relpath(path, base)).as_posix()


class Edition:
    def __init__(self):
        data = {ext: pinned(Path(f"{BASE}.{ext}"), pin) for ext, pin in PINS.items()}
        self.old = PdfReader(BytesIO(data["pdf"]))
        self.master = data["md"].decode()
        self.original = self.old.page_labels
        require(PAGE.findall(self.master) == self.original and len(set(self.original)) == len(self.original) == FOLIOS,
                f"Expected the same {FOLIOS} distinct PDF and Markdown folios")
        self.books, self.after, self.new = {}, defaultdict(list), {}
        taken = set(self.original)
        for after, name in INSERTS:
            path = ROOT / name
            require(after in self.original and path not in self.books, f"Invalid insert {after}: {name}")
            book = self.books[path] = Insert(path, path.read_text(encoding="utf-8"))
            self.after[after].append(book)
            prefix, suffix = re.fullmatch(r"(\d+)([a-z]*)", after).groups()
            n = 0
            for page in book.pages:
                while prefix+letters(n) in taken or (len(letters(n)), letters(n)) <= (len(suffix), suffix):
                    n += 1
                page.label = prefix+letters(n)
                taken.add(page.label)
                self.new[page.label] = page
        self.labels = []
        for label in self.original:
            self.labels.append(label)
            self.labels.extend(p.label for b in self.after[label] for p in b.pages)
        self.index = {label: n for n, label in enumerate(self.labels)}

    def target(self, book, url, pdf=False):
        if url.startswith(("http:", "https:", "mailto:")):
            return url
        name, sep, key = url.partition("#")
        path = (book.path.parent / name).resolve() if name else book.path
        if path in self.books:
            other = self.books[path]
            first = other.pages[0].label
            if key and key != slug(other.title):
                require(key in other.headings, f"Missing heading: {url}")
                return "#" + ("page-"+other.headings[key][1].label if pdf else first+"-"+key)
            return "#page-"+first
        if key.startswith("page-") and path.is_relative_to(ROOT / "docs") and path.is_file():
            require(key[5:] in self.index, f"Missing folio: {url}")
            return "#"+key
        if path == Path(str(BASE)+".md") or path.name == "WWAA-CORE-103-review.md":
            return "#page-"+self.original[0] if pdf else "#"+(key or "review-index")
        require(path.is_relative_to(ROOT) and path.is_file(), f"Missing public file: {url}")
        return (BLOB+relative(path, ROOT) if pdf else relative(path)) + sep + key

    def insert_md(self, book):
        first = book.pages[0].label
        before = defaultdict(list)
        for p in book.pages:
            before[p.start].extend(["", anchor("page-"+p.label), "",
                f"[Folio {p.label}]({NEW}.pdf#page={self.index[p.label]+1}) · [Insert index](#review-index)", ""])
        for key, (i, _) in book.headings.items():
            before[i].extend([anchor(first+"-"+key), ""])
        lines = ["", "---", ""]
        for i, line in enumerate(book.raw):
            lines.extend(before[i])
            for raw in [*book.repeat.get(i, []), line]:
                lines.append(URL.sub(lambda m: "]("+self.target(book, m[1])+")", raw))
        return "\n".join(lines)+"\n\n---\n\n"

    def markdown(self):
        head = [anchor("review-index"), "", "# "+TITLE, "",
                "Proposed for review only. This edition has not been ratified. "
                f"[PDF, {len(self.labels)} pages]({NEW}.pdf) · [Chapters](chapters/README.md)", "",
                "| After | New folios | Insert |", "| --- | --- | --- |"]
        for after, name in INSERTS:
            b = self.books[ROOT/name]
            first, last = b.pages[0].label, b.pages[-1].label
            span = first if first == last else first+"–"+last
            head.append(f"| [{after}](#page-{after}) | {span} | [{b.title}](#page-{first}) |")
        def remap(m):
            return NEW+".pdf"+(f"#page={self.index[self.original[int(m[1])-1]]+1}" if m[1] else "")
        text = re.sub(re.escape(BASE.name)+r"\.pdf(?:#page=(\d+))?", remap, self.master)
        for n in ("228", "229", "230"):
            a, _, z = text.rpartition(anchor("dec-"+n))
            text = a + anchor("dec-"+n+"-application") + z
        chunks = PAGE.split(text)
        out = ["\n".join(head), "\n\n", chunks[0]]
        for page, body in zip(chunks[1::2], chunks[2::2], strict=True):
            out.extend([anchor("page-"+page), body])
            out.extend(self.insert_md(b) for b in self.after[page])
        return "".join(out)


def chapters(text):
    names = {"Opening and orientation": "00-opening-and-orientation",
             "Master v5.6 shared contracts": "00-shared-contracts",
             "Reading reference and glossaries": "glossary", "Reference register": "references"}
    parts = re.split(r"(?m)(?=^---\n\n# )", text)
    files = {"README.md": parts[0]}
    for part in parts[1:]:
        title = part.splitlines()[2][2:]
        name = re.sub(r"^chapter-(\d+)-", lambda m: m[1].zfill(2)+"-", slug(title))
        files[names.get(title, name)+".md"] = part
    require(len(files) == 97, "Unexpected chapter split")
    owners = {key: name for name, body in files.items() for key in ID.findall(body)}
    def relocate(m):
        url = m[1]
        if url.startswith("#"):
            dest = owners[url[1:]]
            return "](" + ("" if dest == name else dest) + url + ")"
        return m[0] if ":" in url else "](../"+url+")"
    for name, body in files.items():
        yield "chapters/"+name, URL.sub(relocate, body)


def render(ed):
    data, links = BytesIO(), defaultdict(list)
    c = Canvas(data, pagesize=A4, invariant=1, pageCompression=1)
    for b in ed.books.values():
        for page in b.pages:
            label = page.label
            c.setFillColor(HexColor(TEAL))
            c.rect(0, H-7, W, 7, fill=1, stroke=0)
            for y in (H-47, 54):
                c.setFillColor(HexColor("#bdcfd8"))
                c.rect(LEFT, y, WIDTH, .65, fill=1, stroke=0)
            for x, y, w, h, color in page.fills:
                c.setFillColor(HexColor(color))
                c.rect(x, y, w, h, fill=1, stroke=0)
            for x, y, text, font, size, color, url in page.runs:
                c.setFillColor(HexColor(color))
                c.setFont(font, size)
                c.drawString(x, y, text)
                if url:
                    right = x+stringWidth(text, font, size)
                    rect = (x, y-size*.23, right, y+size*.85)
                    links[label].append((rect, ed.target(b, url, pdf=True)))
                    c.rect(x, y-1.9, right-x, .4, fill=1, stroke=0)
            c.setFillColor(HexColor(TEAL))
            c.setFont(BOLD, 9)
            c.drawString(LEFT, H-34, HEADER)
            c.drawRightString(W-LEFT, H-34, b.title)
            c.drawString(LEFT, 33, f"Folio {label}")
            c.setFillColor(HexColor(INK))
            c.setFont(REG, 9)
            c.drawRightString(W-LEFT, 33, f"Physical page {ed.index[label]+1} of {len(ed.labels)}")
            c.showPage()
    c.save()
    return PdfReader(data), links


def build_pdf(ed, path):
    leaves, links = render(ed)
    writer = PdfWriter(clone_from=ed.old)
    for label, page in zip(ed.new, leaves.pages, strict=True):
        writer.insert_page(page, ed.index[label])
    nums = ArrayObject()
    for i, label in enumerate(ed.labels):
        nums.extend([NumberObject(i), DictionaryObject({N("/P"): TextStringObject(label)})])
    writer.root_object[N("/PageLabels")] = DictionaryObject({N("/Nums"): nums})
    tree = writer.get_outline_root()
    first, last = tree.raw_get("/First"), tree.raw_get("/Last")
    top = writer.add_outline_item(GROUP, ed.index[next(iter(ed.new))], bold=True)
    # pypdf 6.21 appends even with before=first. Move the new sibling to the front.
    last.get_object().pop("/Next")
    top.get_object().pop("/Prev")
    tree[N("/Last")], tree[N("/First")] = last, top
    top.get_object()[N("/Next")], first.get_object()[N("/Prev")] = first, top
    for book in ed.books.values():
        label = book.pages[0].label
        writer.add_outline_item(f"{label}  /  {book.title}", ed.index[label], parent=top)
    for label, refs in links.items():
        for rect, url in refs:
            annotation = (Link(rect=rect, target_page_index=ed.index[url[6:]]) if url.startswith("#page-")
                          else Link(rect=rect, url=url))
            writer.add_annotation(ed.index[label], annotation)
    writer.add_metadata({"/Title": TITLE, "/Author": "WWAA specification contributors",
                         "/CreationDate": "D:20261223120000Z", "/ModDate": "D:20261223120000Z",
                         "/Subject": GROUP, "/Keywords": KEYWORDS})
    writer.write(path)
    writer.close()
    return links


def streams(page):
    contents = page["/Contents"]
    return [s.get_object()._data for s in (contents if isinstance(contents, list) else [contents])]


def outline(pdf, items):
    return [outline(pdf, item) if isinstance(item, list) else
            (item.title, pdf.get_destination_page_number(item)) for item in items]


def navigation(pdf):
    ids = {p.indirect_reference.idnum: i for i, p in enumerate(pdf.pages)}
    for page in pdf.pages:
        refs = []
        for obj in page.get("/Annots", []):
            annot = obj.get_object()
            action = annot.get("/A", {})
            if action.get("/S") == "/URI":
                refs.append(str(action["/URI"]))
            else:
                dest = annot.get("/Dest") or action["/D"]
                require(dest[0].idnum in ids, f"Dangling destination {dest}")
                refs.append(ids[dest[0].idnum])
        yield refs


def flat(text):
    return "".join(text.split())


def check_layout(page, leaf, number, total):
    boxes = []
    def visit(text, cm, tm, font, size):
        text = text.rstrip("\n")
        if not text.strip():
            return
        x, y = tm[4:6]
        right = x + stringWidth(text, str(font["/BaseFont"])[1:], size)
        lo, hi = y-.25*size, y+.9*size
        msg = f"{leaf.label} at ({x:.2f}, {y:.2f}): {text[:55]}"
        require(size >= 7.5 and LEFT-.01 <= x and right <= W-LEFT+.01
                and 25 <= lo and hi <= H-24, "Margin or size violation "+msg)
        for l, b, r, t in boxes:
            require(min(right,r)-max(x,l) < .01 or min(hi,t)-max(lo,b) < .01, "Overlap "+msg)
        if len(boxes) < len(leaf.runs):
            require(lo >= BOTTOM and hi <= TOP, "Body outside margins "+msg)
        boxes.append((x, lo, right, hi))

    text = flat(page.extract_text(visitor_text=visit))
    require(len(boxes) == len(leaf.runs)+4, f"Unexpected text count on {leaf.label}")
    body = flat("".join(run[2] for run in leaf.runs))
    require(text.startswith(body+flat(HEADER)) and
            text.endswith(f"Folio{leaf.label}Physicalpage{number}of{total}"), f"Text mismatch on {leaf.label}")
    return len(boxes), text[:len(body)]


def verify_words(book, extracted):
    """Rejoin wrapped runs by source block and cell, including rows split across pages."""
    code = None
    for i, line in enumerate(book.raw):
        if line.startswith("```"):
            if code is None:
                code = i
            else:
                value = flat("".join(printable(s) for s in book.raw[code+1:i]))
                require(extracted[code, 0] == value, f"Code mismatch in {book.path}:{code+1}")
                code = None
        elif code is None and line.strip() and not re.fullmatch(r"[| :\-]+", line):
            table = line.startswith("|")
            cells = line.strip()[1:-1].split("|") if table else [re.sub(r"^(?:#+ |[-*+] |\d+[.)] |> )", "", line)]
            for j, cell in enumerate(cells):
                value = flat("".join(t for t, _, _ in inline(cell)))
                actual = extracted[i, j]
                require(actual == value or (table and value and actual.replace(value, "") == "" and actual),
                        f"Text mismatch in {book.path}:{i+1}, column {j+1}")


def verify_pdf(ed, path, links):
    pdf = PdfReader(path)
    require(pdf.metadata.title == TITLE and pdf.metadata.author == "WWAA specification contributors",
            "Incorrect PDF metadata")
    require(pdf.page_labels == ed.labels and len(pdf.pages) == len(ed.labels), "Wrong PDF page sequence")
    moved = [ed.index[label] for label in ed.original]
    entries = [(b.pages[0].label+"  /  "+b.title, ed.index[b.pages[0].label]) for b in ed.books.values()]
    old = outline(ed.old, ed.old.outline)
    def shift(item):
        return [shift(i) for i in item] if isinstance(item, list) else (item[0], moved[item[1]])
    require(outline(pdf, pdf.outline) == [(GROUP, entries[0][1]), entries]+shift(old), "Wrong bookmarks")
    refs = list(navigation(pdf))
    for i, targets in enumerate(navigation(ed.old)):
        label = ed.original[i]
        old_page, copy = ed.old.pages[i], pdf.pages[moved[i]]
        require(streams(old_page) == streams(copy) and old_page.mediabox == copy.mediabox,
                f"Altered inherited page {label}")
        require(refs[moved[i]] == [moved[t] if isinstance(t, int) else t for t in targets],
                f"Changed links on {label}")
    boxes = 0
    for book in ed.books.values():
        extracted = defaultdict(str)
        for leaf in book.pages:
            i = ed.index[leaf.label]
            expect = [ed.index[url[6:]] if url.startswith("#page-") else url for _, url in links[leaf.label]]
            require(refs[i] == expect, f"Wrong inserted links on {leaf.label}")
            n, body = check_layout(pdf.pages[i], leaf, i+1, len(ed.labels))
            boxes += n
            offset = 0
            for key, run in zip(leaf.sources, leaf.runs, strict=True):
                end = offset + len(flat(run[2]))
                extracted[key] += body[offset:end]
                offset = end
        verify_words(book, extracted)
    print(f"PDF: {FOLIOS} retained, {len(ed.new)} new, {len(pdf.pages)} pages, "
          f"{sum(map(len, refs))} links, {boxes} text boxes")


def verify_markdown(ed, stage):
    docs = {OUT / p.relative_to(stage): p.read_text(encoding="utf-8") for p in stage.rglob("*.md")}
    ids = {p: set(ID.findall(s)) for p, s in docs.items()}
    master = OUT / (NEW+".md")
    text = docs[master]
    require(PAGE.findall(text) == ed.labels and len(ids[master]) == len(ID.findall(text)),
            "Wrong Markdown folio sequence or duplicate ID")
    ordered = iter(text.splitlines())
    for line in ed.master.splitlines():
        if not line.strip():
            continue
        line = re.sub(re.escape(BASE.name)+r"\.pdf#page=(\d+)",
                      lambda m: f"{NEW}.pdf#page={ed.index[ed.original[int(m[1])-1]]+1}", line)
        line = line.replace(BASE.name+".pdf", NEW+".pdf")
        if re.fullmatch(r'<a id="dec-(228|229|230)"></a>', line):
            continue
        require(line in ordered, f"Missing inherited Markdown: {line[:70]}")
    parts = []
    for name, _ in chapters(text):
        part = docs[OUT/name]
        def restore(m):
            url = m[1]
            if url.startswith("../"):
                return "]("+url[3:]+")"
            if re.match(r"^[\w-]+\.md#", url):
                return "](#"+url.partition("#")[2]+")"
            return m[0]
        parts.append(URL.sub(restore, part))
    require("".join(parts) == text, "Rejoined chapters differ from the master")
    original = re.findall(re.escape(BASE.name)+r"\.pdf#page=(\d+)", ed.master)
    actual = re.findall(re.escape(NEW)+r"\.pdf#page=(\d+)", text)
    labels = [ed.labels[int(n)-1] for n in actual]
    require([k for k in labels if k not in ed.new] == [ed.original[int(n)-1] for n in original],
            "Inherited PDF links changed")
    require([k for k in labels if k in ed.new] == list(ed.new), "Incorrect new PDF page links")
    count = 0
    for path, body in docs.items():
        for url in URL.findall(body):
            if url.startswith(("https:", "http:", "mailto:")):
                continue
            count += 1
            name, _, key = url.partition("#")
            dest = (path.parent/name).resolve() if name else path
            if dest == OUT/(NEW+".pdf"):
                ok = not key or (re.fullmatch(r"page=\d+", key) and 1 <= int(key[5:]) <= len(ed.labels))
            elif dest in docs:
                ok = not key or key in ids[dest]
            elif dest.is_relative_to(OUT):
                # The manifest is written after this check.
                ok = not key and (dest == OUT/"SHA256SUMS" or (stage/dest.relative_to(OUT)).is_file())
            else:
                ok = dest.is_relative_to(ROOT) and dest.is_file()
                if ok and key:
                    src = dest.read_text(encoding="utf-8")
                    ok = key in ID.findall(src) or key in map(slug, re.findall(r"^#+ (.*)", src, re.M))
            require(ok, f"{path.name} links to missing {url}")
    print(f"Markdown: {len(original)} remapped inherited PDF links, {count} local links checked")


def files(root):
    return {p.relative_to(root) for p in root.rglob("*") if p.is_file()}


def publish(stage, check):
    for name in EDITORIAL:
        data = (OUT/name).read_bytes()
        require(data.strip(), f"Empty editorial file: {name}")
        (stage/name).parent.mkdir(parents=True, exist_ok=True)
        (stage/name).write_bytes(data)
    ed = Edition()
    text = ed.markdown()
    (stage/(NEW+".md")).write_bytes(text.encode())
    (stage/"chapters").mkdir()
    for name, part in chapters(text):
        (stage/name).write_bytes(part.encode())
    pdf = stage/(NEW+".pdf")
    links = build_pdf(ed, pdf)
    verify_pdf(ed, pdf, links)
    verify_markdown(ed, stage)
    manifest = "".join(f"{sha256((stage/p).read_bytes()).hexdigest()}  {p.as_posix()}\n"
                       for p in sorted(files(stage)))
    (stage/"SHA256SUMS").write_bytes(manifest.encode())
    expected = files(stage)
    extra = files(OUT)-expected
    require(not extra, f"Unexpected files in edition: {sorted(extra)}")
    for p in sorted(expected, key=lambda p: (p.name == "SHA256SUMS", p)):
        dest = OUT/p
        if not check and p.as_posix() not in EDITORIAL:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes((stage/p).read_bytes())
        require(dest.is_file() and dest.read_bytes() == (stage/p).read_bytes(), f"Missing or stale: {p}")
    print("Verified" if check else "Published", len(expected), "files including SHA256SUMS")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Rebuild and compare without writing the edition")
    args = parser.parse_args()
    try:
        with tempfile.TemporaryDirectory(dir=ROOT) as stage:
            publish(Path(stage), args.check)
    except (OSError, ValueError, KeyError) as exc:
        parser.error(str(exc))

