# SPDX-License-Identifier: Apache-2.0
"""Convert the WWAA v5.3 PDF, as extracted by extract_pdf.swift, into Markdown.

Input: the JSON written by extract_pdf.swift: document attributes, one outline
entry per page, the plain text of every page, and every page's text layout
(visual lines with font size, position and cell segments, plus link
annotations). Output: one Markdown file per part (opening, shared contracts,
37 chapters, appendices, glossaries, reference register) and a contents page.

The conversion is mechanical and driven by the PDF's own layout:

- font size and indent classify each line: page title, lead, body, callout
  box, small-print note, table cell, figure caption, code-box caption, code,
  and text drawn inside a figure (listed under "Text in the figure");
- vertical gaps separate paragraphs, table rows and blank lines in code;
- table columns come from the header row's cell positions;
- code keeps its indentation and alignment, measured from glyph positions;
- link annotations rejoin URLs that wrap across lines;
- each PDF page gets an anchor (#page-N), page numbers in the document maps
  link to their pages, and bracketed citations link to the reference register.

Checks run on every page and fail the run on any difference: the multiset of
letters and digits, and the multiset of words, must equal the PDF text's; and
the words of every text fragment (a line of prose, a table-cell piece, a code
segment) must appear together and in order. These checks do not prove that
table structure or reading order across fragments is right; the PDF is the
authoritative text. Figures are not converted; their captions and the text
drawn inside them are.

Usage: python3 -I pdf_to_markdown.py <extract.json> <output-dir>
"""
from __future__ import annotations

import json
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

FOOTER = re.compile(r"WWAA v5\.3 \| Draft 0\.1 \| Section: (\S+) (\d+) / (\d+)\s*$")
URL = re.compile(r"https?://[^\s<>\"]+")
REF_START = re.compile(r"^\[(\d{1,3})\] ")
CITE = re.compile(r"(?<![\w\]\\>])\\\[(\d{1,3}(?:\s*[-–,]\s*\d{1,3})*)\\\]")
ACRONYMS = {
    "WWAA", "WWAAA", "WWAP", "SPINE", "VOUCH", "STREETS", "HCE", "ZK-PER", "PER",
    "PQ", "HIA", "NANDA", "IBC", "AI", "ZK", "WWAA/P",
}
FIGURE_INTRO = "*Text in the figure:*"
HOLDER = "ryade76, publishing as The Higher Intelligence Agency"
LICENCE_LINE = (
    f"© 2026 {HOLDER}. Text licensed under "
    "[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); the code boxes "
    "are also dedicated to the public domain under "
    "[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). "
    "See [Licence](../../README.md#licence)."
)


# ---------------------------------------------------------------- names and grouping

def smartcase(text: str) -> str:
    words = []
    for i, w in enumerate(text.split()):
        if w in ACRONYMS:
            words.append(w)
        elif re.fullmatch(r"V\d+(\.\d+)*", w):
            words.append(w.lower())
        else:
            words.append(w.lower().capitalize() if i == 0 else w.lower())
    return " ".join(words)


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def group_pages(pages: list[str]) -> list[dict]:
    """Assign every page to a part using the running header on its first line."""
    groups: list[dict] = []
    pending: list[int] = []  # orientation pages that introduce the next part

    def open_group(key: str, title: str, fname: str) -> dict:
        if groups and groups[-1]["key"] == key:
            return groups[-1]
        g = {"key": key, "title": title, "file": fname, "pages": []}
        groups.append(g)
        return g

    for i, text in enumerate(pages):
        n = i + 1
        header = text.split("\n", 1)[0].strip()
        if n <= 32:
            g = open_group("opening", "Opening and orientation", "00-opening-and-orientation.md")
        elif header.startswith("ORIENTATION"):
            pending.append(n)
            continue
        elif header == "MASTER V5.3 / SHARED CONTRACTS":
            g = open_group("shared", "Master v5.3 shared contracts", "00-shared-contracts.md")
        elif m := re.match(r"^(\d\d) / (.+)$", header):
            num, rest = m.groups()
            g = open_group(f"ch{num}", f"Chapter {int(num)} — {smartcase(rest)}",
                           f"{num}-{slug(rest)}.md")
        elif header == "APPENDICES / CONCRETE CONTRACTS":
            g = open_group("app-a-g", "Appendices A–G — Concrete contracts",
                           "appendices-a-g-concrete-contracts.md")
        elif m := re.match(r"^APPENDIX ([A-Z]{1,2}) / (.+)$", header):
            letter, rest = m.groups()
            g = open_group(f"app-{letter}", f"Appendix {letter} — {smartcase(rest)}",
                           f"appendix-{letter.lower()}-{slug(rest)}.md")
        elif header.startswith(("APPENDICES / READING REFERENCE", "GLOSSARY")):
            g = open_group("glossary", "Reading reference and glossaries", "glossary.md")
        elif header == "REFERENCE REGISTER":
            g = open_group("refs", "Reference register", "references.md")
        else:
            raise SystemExit(f"page {n}: unrecognised running header {header!r}")
        g["pages"].extend(pending)
        pending.clear()
        g["pages"].append(n)
    if pending:
        raise SystemExit(f"pages {pending} were never assigned to a part")
    return groups


# ---------------------------------------------------------------- escaping

def _escape_plain(s: str) -> str:
    s = s.replace("\\", "\\\\")
    for ch in "`*_[]<|~$":
        s = s.replace(ch, "\\" + ch)
    return re.sub(r"&(?=[A-Za-z#][A-Za-z0-9]*;)", "&amp;", s)


def escape(text: str) -> str:
    """Escape Markdown syntax; URLs become autolinks and are left unescaped."""
    out = []
    pos = 0
    for m in URL.finditer(text):
        out.append(_escape_plain(text[pos:m.start()]))
        url = m.group(0)
        trail = ""
        while url and url[-1] in ".,;:)]" and not (url[-1] == ")" and url.count("(") >= url.count(")")):
            trail = url[-1] + trail
            url = url[:-1]
        out.append(f"<{url}>" + _escape_plain(trail))
        pos = m.end()
    out.append(_escape_plain(text[pos:]))
    s = "".join(out)
    s = re.sub(r"^(\s*)([#>+=-])", r"\1\\\2", s)
    s = re.sub(r"^(\s*\d+)([.)])(\s|$)", r"\1\\\2\3", s)
    return s


ID_LEFT = re.compile(r"[A-Z0-9]+(?:[_/][A-Z0-9]+)+$")
ID_RIGHT = re.compile(r"^[A-Z0-9]+(?:[_/][A-Z0-9]+)*(?=[\s.,;:)]|$)")


KNOWN_WORDS: set = set()  # every word in the PDF text, filled in by main()


def join_text(parts: list, joins: list | None = None) -> str:
    """Join wrapped lines with spaces. A hyphen at a line end is kept and joined to the
    next line. An upper-case identifier that the PDF broke without a hyphen
    (CONDITIONAL_ACCEPTE / D, ENCL/B / DR/EXP) is rejoined; `joins` records it."""
    text = ""
    for piece in parts:
        left = ID_LEFT.search(text)
        right = ID_RIGHT.match(piece)
        if not text:
            text = piece
        elif text.endswith("-") and not text.endswith(" -") and piece[:1].isalnum():
            text += piece
        elif left and right and ("_" in left.group(0) or "/" in right.group(0) or len(right.group(0)) <= 2) \
                and (re.findall(r"[A-Za-z0-9]+", left.group(0))[-1]
                     + re.findall(r"[A-Za-z0-9]+", right.group(0))[0]) in KNOWN_WORDS:
            if joins is not None:
                joins.append((re.findall(r"[A-Za-z0-9]+", left.group(0))[-1],
                              re.findall(r"[A-Za-z0-9]+", right.group(0))[0]))
            text += piece
        else:
            text += " " + piece
    return text


def is_label(text: str) -> bool:
    """An all-capitals line such as a box label (THE PROPOSITION)."""
    letters = re.sub(r"[^A-Za-z]", "", text)
    return len(letters) >= 4 and letters.isupper() and len(text) < 90


def words(s: str) -> list[str]:
    return re.findall(r"[A-Za-z0-9]+", s)


# ---------------------------------------------------------------- line classes

def line_text(line: dict) -> str:
    return " ".join(seg[2] for seg in line["segs"])


def classify(line: dict) -> str:
    size, x = line["size"], line["x0"]
    text = line_text(line)
    if line["y"] > 790:
        return "header"
    if FOOTER.search(text):
        return "footer"
    if size >= 20:
        return "title"
    if 11.9 <= size < 20:
        return "subhead"
    if 10.6 <= size < 11.9:
        return "lead" if x < 55 else "figure"
    if 9.5 <= size < 10.6:
        if x < 55 and line["h"] >= 11.5 and len(text) < 60 and not re.search(r"[.:;,]$", text):
            return "subhead"
        return "callout" if x >= 55 else "body"
    if 8.9 <= size < 9.5:
        return "figure"
    if 8.45 <= size < 8.6:
        return "note"
    if 8.6 <= size < 8.9 or 8.2 <= size < 8.45:
        return "table"
    if x < 50:
        return "caption" if size >= 7.9 else "fine"
    if 8.05 <= size < 8.2:
        return "figure"
    letters = re.sub(r"[^A-Za-z]", "", text)
    if 7.2 <= size < 7.35 and letters and sum(c.isupper() for c in letters) >= 0.7 * len(letters):
        return "codecap"
    if size < 8.05:
        return "code"
    return "body"


# ---------------------------------------------------------------- page rendering

class Page:
    def __init__(self, n: int, title: str, layout: dict, page_file: dict, in_refs: bool):
        self.n = n
        self.title = " ".join(title.split())
        self.links = [l[0] for l in layout.get("links", [])]
        self.page_file = page_file
        self.in_refs = in_refs
        self.key = ""
        self.joins: list[tuple[str, str]] = []
        self.source_parts: list[str] = [self.title]
        self.title_parts: list[str] = []
        lines = []
        for line in layout.get("lines", []):
            kind = classify(line)
            if kind == "header":
                continue
            if kind == "footer":
                m = FOOTER.search(line_text(line))
                self.key = m.group(1)
                if int(m.group(2)) != n:
                    raise SystemExit(f"page {n}: footer names page {m.group(2)}")
                continue
            line = dict(line, kind=kind)
            lines.append(line)
            if kind == "title":
                self.title_parts.append(line_text(line))
            else:
                self.source_parts.append(line_text(line))
        self._mark_figures(lines)
        self.lines = self._merge_same_line(lines)

    @staticmethod
    def _mark_figures(lines: list) -> None:
        """Text drawn inside a figure: code-sized lines outside any captioned code box,
        and indented small print next to other figure text."""
        for k in range(1, len(lines)):
            if (lines[k]["kind"] == "figure" and 8.05 <= lines[k]["size"] < 8.2
                    and lines[k - 1]["kind"] in ("code", "codecap")):
                lines[k]["kind"] = "code"
        i = 0
        while i < len(lines):
            if lines[i]["kind"] == "code":
                j = i
                while j < len(lines) and lines[j]["kind"] == "code":
                    j += 1
                if i == 0 or lines[i - 1]["kind"] not in ("code", "codecap"):
                    for line in lines[i:j]:
                        line["kind"] = "figure"
                i = j
            else:
                i += 1
        changed = True
        while changed:
            changed = False
            for k, line in enumerate(lines):
                if line["kind"] == "note" and line["x0"] >= 55:
                    near = [lines[m]["kind"] for m in (k - 1, k + 1) if 0 <= m < len(lines)]
                    if "figure" in near:
                        line["kind"] = "figure"
                        changed = True

    @staticmethod
    def _merge_same_line(lines: list) -> list:
        """PDFKit sometimes returns one visual line as several lines: a trailing code
        comment, inline monospace text, a final word or period, a page number in a
        right-hand column, or the cells of one table row. Put them back together."""
        out: list = []
        for line in lines:
            t = line_text(line)
            mid = (line["y"] + line["top"]) / 2
            page_number = (len(line["segs"]) == 1 and re.fullmatch(r"\d{1,3}", t) and line["x0"] > 480
                           and line["kind"] in ("body", "callout", "table", "note"))
            target = None
            for prev in reversed(out):
                if abs((prev["y"] + prev["top"]) / 2 - mid) > (4 if page_number else 2.2):
                    continue
                if any(a[0] < b[1] - 0.5 and b[0] < a[1] - 0.5 for a in prev["segs"] for b in line["segs"]):
                    continue
                if page_number and prev["x1"] < line["x0"]:
                    target = prev
                    break
                if prev["kind"] != line["kind"] or line["kind"] in ("figure", "title", "subhead", "codecap"):
                    continue
                gap = min(abs(b[0] - a[1]) if b[0] >= a[1] else abs(a[0] - b[1])
                          for a in prev["segs"] for b in line["segs"])
                if line["kind"] in ("code", "table") or gap < 2.5 * line["size"]:
                    target = prev
                    break
            if target is None:
                out.append(dict(line, segs=[list(s) for s in line["segs"]]))
                continue
            segs = sorted(target["segs"] + [list(s[:3]) + [True] for s in line["segs"]], key=lambda s: s[0])
            if target["kind"] not in ("code", "table") and not page_number:
                merged = [segs[0]]
                for seg in segs[1:]:
                    last = merged[-1]
                    if seg[0] - last[1] < 2.5 * line["size"]:
                        sep = "" if re.match(r"[.,;:)\]]", seg[2]) else " "
                        merged[-1] = [last[0], seg[1], last[2] + sep + seg[2], True]
                    else:
                        merged.append(seg)
                segs = merged
            target["segs"] = segs
            target["x0"] = min(target["x0"], line["x0"])
            target["x1"] = max(target["x1"], line["x1"])
            target["top"] = max(target["top"], line["top"])
            target["y"] = min(target["y"], line["y"])
        return out

    def _page_ref(self, seg: list):
        t = seg[2]
        if seg[0] > 480 and re.fullmatch(r"\d{1,3}", t) and 1 <= int(t) <= len(self.page_file):
            return f"[{t}]({self.page_file[int(t)]}#page-{t})"
        return None

    def _url_join(self, left: str, right: str) -> bool:
        """True if a link annotation shows that `left` ends a URL that `right` continues."""
        m = re.search(r"https?://\S+$", left)
        first = right.split(" ", 1)[0]
        if not m or not first:
            return False
        joined = m.group(0) + first
        if any(u == joined or u.startswith(joined) for u in self.links):
            self.joins.append((m.group(0), first))
            return True
        return False

    def _render_line(self, line: dict) -> str:
        segs = line["segs"]
        parts = []
        for seg in segs:
            ref = self._page_ref(seg) if len(segs) > 1 else None
            parts.append(ref if ref else escape(seg[2]))
        return " · ".join(parts) if len(parts) > 1 else parts[0]

    @staticmethod
    def _paragraphs(lines: list, labels: bool = False) -> list:
        paras: list = []
        for line in lines:
            if paras:
                prev = paras[-1][-1]
                gap = prev["y"] - line["y"]
                same = (0 < gap <= 1.75 * line["size"] and abs(prev["x0"] - line["x0"]) < 10
                        and len(prev["segs"]) == 1 and len(line["segs"]) == 1
                        and not (labels and (is_label(line_text(prev)) or is_label(line_text(line)))))
                if same:
                    paras[-1].append(line)
                    continue
            paras.append([line])
        return paras

    def _join_lines(self, texts: list) -> list:
        merged: list = []
        for t in texts:
            if merged and self._url_join(merged[-1], t):
                merged[-1] += t
            else:
                merged.append(t)
        return merged

    def _render_refs(self, lines: list) -> list:
        """Reference register: title line, description, URL, with hard breaks between them."""
        entries: list = []
        for line in lines:
            if not entries or REF_START.match(line_text(line)):
                entries.append([])
            entries[-1].append(line)
        blocks = []
        for entry in entries:
            entry.sort(key=lambda l: -l["top"])
            texts = [line_text(l) for l in entry]
            n_title = 0
            if REF_START.match(texts[0]):
                n_title = 1
                while (n_title < len(entry) and not URL.match(texts[n_title])
                       and entry[n_title - 1]["top"] - entry[n_title]["top"] < 13):
                    n_title += 1
            if n_title > 1:
                texts = [join_text(texts[:n_title], self.joins)] + texts[n_title:]
            pieces = self._join_lines(texts)
            parts: list = []
            prose: list = []
            for i, piece in enumerate(pieces):
                if (i == 0 and REF_START.match(piece)) or URL.match(piece):
                    if prose:
                        parts.append(escape(join_text(prose, self.joins)))
                        prose = []
                    parts.append(escape(piece))
                else:
                    prose.append(piece)
            if prose:
                parts.append(escape(join_text(prose, self.joins)))
            md = "\\\n".join(parts)
            m = REF_START.match(pieces[0])
            if m:
                md = f'<a id="ref-{m.group(1)}"></a>' + md
            blocks.append(md)
        return blocks

    def _render_prose(self, lines: list) -> list:
        if self.in_refs and lines[0]["kind"] == "note":
            return self._render_refs(lines)
        blocks = []
        for para in self._paragraphs(lines):
            if len(para) == 1 and len(para[0]["segs"]) > 1:
                blocks.append(self._render_line(para[0]))
                continue
            pieces = self._join_lines([line_text(l) for l in para])
            blocks.append(escape(join_text(pieces, self.joins)))
        return blocks

    def _render_code(self, lines: list) -> list:
        blocks: list = []
        for c in (l for l in lines if l["kind"] == "codecap"):
            blocks.append("**" + escape(line_text(c)) + "**")
        body = sorted((l for l in lines if l["kind"] == "code"), key=lambda l: -l["y"])
        if not body:
            return blocks
        widths = [(seg[1] - seg[0]) / len(seg[2]) for l in body for seg in l["segs"] if len(seg[2]) >= 6]
        cw = statistics.median(widths) if widths else 4.5
        x0 = min(l["x0"] for l in body)
        pitches = [a["y"] - b["y"] for a, b in zip(body, body[1:]) if a["y"] > b["y"]]
        pitch = statistics.median(pitches) if pitches else 11
        out: list = []
        for i, l in enumerate(body):
            if i:
                gap = body[i - 1]["y"] - l["y"]
                if gap > pitch * 1.5:
                    out.extend([""] * (2 if gap > pitch * 3.2 else 1))
            text = " " * max(0, round((l["segs"][0][0] - x0) / cw)) + l["segs"][0][2]
            for prev, seg in zip(l["segs"], l["segs"][1:]):
                if len(prev) > 3 or len(seg) > 3:  # pieces PDFKit returned as separate lines
                    sep = "" if re.match(r"[,;:)\]}]", seg[2]) else " "
                    text += sep + seg[2]
                else:
                    text += " " * max(0, round((seg[0] - prev[1]) / cw)) + seg[2]
            out.append(text.rstrip())
        fence = "````" if any("```" in t for t in out) else "```"
        blocks.append(fence + "text\n" + "\n".join(out) + "\n" + fence)
        return blocks

    def _render_table(self, lines: list) -> list:
        frags = [{"top": l["top"], "x0": seg[0], "text": seg[2], "size": l["size"]}
                 for l in lines for seg in l["segs"]]
        header_lines = [l for l in lines if 8.2 <= l["size"] < 8.45]
        if header_lines:
            band = [l for l in header_lines if header_lines[0]["top"] - l["top"] < 18]
            xs = sorted(seg[0] for l in band for seg in l["segs"])
            anchors = [xs[0]] + [b for a, b in zip(xs, xs[1:]) if b - a > 20]
        else:
            anchors = sorted(seg[0] for seg in max(lines, key=lambda l: len(l["segs"]))["segs"])
        if len(anchors) < 2:
            xs = sorted({round(f["x0"]) for f in frags})
            anchors = [xs[0]] + [b for a, b in zip(xs, xs[1:]) if b - a > 40]
        if len(anchors) < 2:
            return self._render_prose(lines)
        frags.sort(key=lambda f: (-f["top"], f["x0"]))
        rows: list = []
        last_top = None
        for f in frags:
            if last_top is None or last_top - f["top"] > 18:
                rows.append([])
            rows[-1].append(f)
            last_top = f["top"]

        def column(x: float) -> int:
            col = 0
            for i, a in enumerate(anchors):
                if x + 6 >= a:
                    col = i
            return col

        table = []
        for row in rows:
            cells: list = [[] for _ in anchors]
            for f in row:
                cells[column(f["x0"])].append(f["text"])
            table.append([escape(join_text(c, self.joins)) for c in cells])
        has_header = bool(header_lines) and all(8.2 <= f["size"] < 8.45 for f in rows[0])
        head, body = (table[0], table[1:]) if has_header else ([""] * len(anchors), table)
        md = ["| " + " | ".join(head) + " |", "|" + "---|" * len(anchors)]
        md += ["| " + " | ".join(r) + " |" for r in body]
        return ["\n".join(md)]

    def _render_figure(self, lines: list) -> list:
        top = max(l["size"] for l in lines)
        heads = top >= 8.9  # labelled boxes: the largest labels head the items
        items: list = []
        prev = None
        for line in lines:
            text = escape(line["segs"][0][2])
            for a, b in zip(line["segs"], line["segs"][1:]):
                text += (" " if b[0] - a[1] < 3 * line["size"] else " · ") + escape(b[2])
            far = prev is not None and prev["y"] - line["y"] > 2.5 * line["size"]
            prev = line
            if far and heads and line["size"] < top - 0.05:
                items.append([text])
            elif not heads or not items or line["size"] >= top - 0.05:
                items.append(["**" + text + "**" if heads and line["size"] >= top - 0.05 else text])
            else:
                items[-1].append(text)
        body = "\n".join("- " + (it[0] + (": " + "; ".join(it[1:]) if len(it) > 1 else "")) for it in items)
        return [FIGURE_INTRO + "\n\n" + body]

    def render(self) -> str:
        blocks: list = []
        runs: list = []
        for line in self.lines:
            kind = line["kind"]
            group = "code" if kind in ("code", "codecap") else kind
            new_box = kind == "codecap" and runs and runs[-1][1][-1]["kind"] == "code"
            if (kind == "table" and runs and runs[-1][0] == "table" and 8.2 <= line["size"] < 8.45
                    and any(l["size"] >= 8.6 for l in runs[-1][1])
                    and line["top"] < min(l["y"] for l in runs[-1][1])):
                new_box = True
            if runs and runs[-1][0] == group and not new_box:
                runs[-1][1].append(line)
            else:
                runs.append((group, [line]))
        title_ok = Counter(words(" ".join(self.title_parts))) == Counter(words(self.title))
        if not title_ok:
            self.source_parts.extend(self.title_parts)
        for group, lines in runs:
            if group == "title":
                if not title_ok:
                    blocks.extend(self._render_prose(lines))
            elif group == "subhead":
                if lines[0]["size"] >= 14:  # display lines on the cover
                    blocks.extend("### " + escape(line_text(l)) for l in lines)
                else:
                    blocks.append("### " + escape(join_text([line_text(l) for l in lines], self.joins)))
            elif group == "code":
                blocks.extend(self._render_code(lines))
            elif group == "table":
                blocks.extend(self._render_table(lines))
            elif group == "callout":
                inner = []
                paras = self._paragraphs(lines, labels=True)
                for para in paras:
                    t = join_text(self._join_lines([line_text(l) for l in para]), self.joins)
                    if len(para) == 1 and is_label(t):
                        inner.append("**" + escape(t) + "**")
                    else:
                        inner.append(escape(t))
                if is_label(join_text([line_text(l) for l in paras[0]])):
                    blocks.append("\n>\n".join("> " + b for b in inner))
                else:  # an indented list with no box label
                    blocks.append("\n".join("- " + b for b in inner))
            elif group == "figure":
                blocks.extend(self._render_figure(lines))
            elif group == "caption":
                blocks.extend("*" + b + "*" for b in self._render_prose(lines))
            else:
                blocks.extend(self._render_prose(lines))
        return "\n\n".join(blocks)

    def source_words(self) -> Counter:
        c = Counter(words(" ".join(self.source_parts)))
        for left, right in self.joins:
            c.subtract(Counter(words(left)))
            c.subtract(Counter(words(right)))
            c.update(Counter(words(left + right)))
        return +c

    def order_errors(self, plain: str) -> list:
        """Words of each text fragment (a table cell piece, a code segment, a line of
        prose) must appear together and in order in the output."""
        out = "\0" + "\0".join(words(plain)) + "\0"
        bad = []
        for line in self.lines:
            if line["kind"] == "title":
                continue
            for seg in line["segs"]:
                text = seg[2]
                if any(text.endswith(a) or text.startswith(b) for a, b in self.joins):
                    continue
                w = words(text)
                if w and "\0" + "\0".join(w) + "\0" not in out:
                    bad.append(text[:60])
        return bad

    def source_chars(self) -> Counter:
        return Counter(re.findall(r"[A-Za-z0-9]", " ".join(self.source_parts)))


def link_citations(md: str, ref_ids: set, in_refs: bool) -> str:
    target = "" if in_refs else "references.md"

    def link_numbers(m: re.Match) -> str:
        inner = m.group(1)
        nums = [int(x) for x in re.findall(r"\d+", inner)]
        if not all(n in ref_ids for n in nums):
            return m.group(0)
        linked = re.sub(r"\d+", lambda d: f"[{d.group(0)}]({target}#ref-{d.group(0)})", inner)
        return f"\\[{linked}\\]"

    out = []
    for part in re.split(r"(^```+text\n.*?\n```+$)", md, flags=re.S | re.M):
        out.append(part if part.startswith("```") else CITE.sub(link_numbers, part))
    return "".join(out)


def strip_markup(md: str) -> str:
    md = md.replace(FIGURE_INTRO, "")
    md = re.sub(r'<a id="[^"]+"></a>', "", md)
    md = re.sub(r"\]\([^)\s]*\)", "]", md)
    md = re.sub(r"^<sub>PDF page \d+ · section key `[^`]*`</sub>$", "", md, flags=re.M)
    md = re.sub(r"^```+(text)?$", "", md, flags=re.M)
    md = re.sub(r"^\|(---\|)+$", "", md, flags=re.M)
    return md


# ---------------------------------------------------------------- main

def main(src: str, out_dir: str) -> None:
    data = json.loads(Path(src).read_text(encoding="utf-8"))
    pages: list = data["pages"]
    layout: list = data["layout"]
    titles = [e["title"] for e in data["outline"]]
    total = data["page_count"]
    if len(titles) != total or [e["page"] for e in data["outline"]] != list(range(total)):
        raise SystemExit("expected exactly one outline entry per page, in page order")
    groups = group_pages(pages)
    assert sorted(p for g in groups for p in g["pages"]) == list(range(1, total + 1))
    page_file = {n: g["file"] for g in groups for n in g["pages"]}

    for text in pages:
        KNOWN_WORDS.update(words(text))
    ref_ids = set()
    for n in next(g for g in groups if g["key"] == "refs")["pages"]:
        for line in pages[n - 1].split("\n"):
            if m := REF_START.match(line.strip()):
                ref_ids.add(int(m.group(1)))

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    errors = []
    stats: Counter = Counter()
    for gi, g in enumerate(groups):
        in_refs = g["key"] == "refs"
        first, last = g["pages"][0], g["pages"][-1]
        nav = ["[Contents](README.md)"]
        if gi > 0:
            nav.insert(0, f"[← {groups[gi - 1]['title']}]({groups[gi - 1]['file']})")
        if gi + 1 < len(groups):
            nav.append(f"[{groups[gi + 1]['title']} →]({groups[gi + 1]['file']})")
        span = f"PDF page {first}" if first == last else f"PDF pages {first}–{last}"
        parts = [
            f"# {g['title']}",
            f"WWAA Master Specification v5.3, Engineering Draft 0.1 (public edition) · {span} of {total}",
            "> Converted mechanically from the PDF, which is the authoritative text. Figures appear "
            "only in the [PDF](wwaa-master-specification-v5.3.pdf).\n>\n> " + LICENCE_LINE,
            " · ".join(nav),
        ]
        for n in g["pages"]:
            page = Page(n, titles[n - 1], layout[n - 1], page_file, in_refs)
            body = link_citations(page.render(), ref_ids, in_refs)
            heading = escape(page.title)
            sub = f"<sub>PDF page {n} · section key `{page.key or 'cover'}`</sub>"
            parts.append(f'<a id="page-{n}"></a>\n\n## {heading}\n\n{sub}\n\n{body}'.rstrip())
            plain = strip_markup(heading + "\n" + body)
            got_w, want_w = Counter(words(plain)), page.source_words()
            got_c, want_c = Counter(re.findall(r"[A-Za-z0-9]", plain)), page.source_chars()
            if got_w != want_w or got_c != want_c:
                errors.append((n, (want_w - got_w).most_common(5), (got_w - want_w).most_common(5)))
            for frag in page.order_errors(plain):
                errors.append((n, "fragment out of order", frag))
            stats["code blocks"] += len(re.findall(r"^```+text$", body, flags=re.M))
            stats["tables"] += len(re.findall(r"^\|(---\|)+$", body, flags=re.M))
            stats["callouts"] += len(re.findall(r"^> ", body, flags=re.M)) and 1
            stats["rejoined URLs and identifiers"] += len(page.joins)
            for a, b in page.joins:
                if not a.startswith("http"):
                    print(f"page {n}: rejoined {a} + {b}")
        parts.append(" · ".join(nav))
        (out / g["file"]).write_text("\n\n".join(parts) + "\n", encoding="utf-8")

    rows = ["| Part | PDF pages | File |", "|---|---|---|"]
    for g in groups:
        a, b = g["pages"][0], g["pages"][-1]
        rows.append(f"| [{g['title']}]({g['file']}) | {a if a == b else f'{a}–{b}'} | `{g['file']}` |")
    index = [
        "# WWAA Master Specification v5.3 — Markdown edition",
        "Engineering Draft 0.1, public edition, 647 pages. "
        "[The PDF](wwaa-master-specification-v5.3.pdf) is the authoritative text; "
        "these files are a mechanical conversion for reading, searching and linking on GitHub.",
        LICENCE_LINE,
        "- Each PDF page has an anchor: `<file>#page-N`, for example "
        f"[page 100]({page_file[100]}#page-100).",
        "- Page numbers in the document maps link to their pages, and bracketed citations such as "
        "[\\[325\\]](references.md#ref-325) link to the reference register.",
        "- Tables, code examples and callout boxes are rebuilt from the PDF's layout. Figures are drawn "
        "only in the PDF; their captions and the text inside them are kept, the latter under "
        "\"Text in the figure\".",
        "## Contents",
        "\n".join(rows),
    ]
    (out / "README.md").write_text("\n\n".join(index) + "\n", encoding="utf-8")
    print(f"{len(groups)} files, {total} pages, {len(ref_ids)} references; "
          + ", ".join(f"{v} {k}" for k, v in stats.items()))
    if errors:
        for e in errors[:15]:
            print("text mismatch on page", e)
        raise SystemExit(f"{len(errors)} problems found by the text check")
    print("text check: every page keeps the PDF text's letters, digits and words, "
          "and each text fragment's words in order")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2])
