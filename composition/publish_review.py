"""Build and check the PDF of the combined CORE-104 and CORE-105 review copy.

The Markdown comes from build_reliance.py --services. Both use one list of texts. Layout and
checks are those of tools/publish_563.py, and the pages of v5.6.3 stay as they are.
Needs reportlab 4.4.9 and pypdf 6.21.4.
"""
import argparse
from hashlib import sha256
from pathlib import Path
import sys
import tempfile

from build_reliance import CONTAINED, ROOT, SERVICE, SERVICE_INSERTS, SERVICE_OUTPUT, assemble

sys.path.insert(0, str(ROOT / "tools"))
import publish_563 as edition  # noqa: E402
from publish_563 import require  # noqa: E402

edition.OUT = SERVICE_OUTPUT.parent
edition.BASE = SERVICE.master.with_suffix("")
edition.NEW = SERVICE_OUTPUT.stem
edition.PINS = {"md": SERVICE.digest, "pdf": "c0ecb12e9419605930dd964c79d5895d1e1ed8d33801648b273c5847829dca05"}
edition.FOLIOS = SERVICE.folios
edition.INSERTS = [(after, path) for after, _, path in SERVICE_INSERTS]
edition.TITLE = "WWAA / CORE-104 and CORE-105 review candidate over v5.6.3"
edition.GROUP = "Review candidate / CORE-104 and CORE-105"
edition.HEADER = "WWAA   /   Review candidate"
edition.KEYWORDS = "WWAA, CORE-104, CORE-105, WWAP-SERVICE, review candidate"
edition.BLOB = ("https://github.com/worldwideagent/wwaa-spec/blob/review/core-104-inference-exchange/")


class Review(edition.Edition):
    def __init__(self):
        super().__init__()
        front = edition.Insert(edition.OUT / "candidate-index", self.cover())
        for n, page in enumerate(front.pages, 1):
            page.label = f"R{n}"
        self.books = {front.path: front, **self.books}
        self.new = {**{p.label: p for p in front.pages}, **self.new}
        self.labels = [p.label for p in front.pages] + self.labels
        self.index = {label: n for n, label in enumerate(self.labels)}

    def cover(self):
        """The first pages say what this document is and where the proposed texts stand."""
        rows = "\n".join(f"| {after} | [{b.pages[0].label} to {b.pages[-1].label}](#page-{b.pages[0].label}) | {b.title} |"
                         for after, path in edition.INSERTS for b in [self.books[path]])
        return f"""# {edition.TITLE}

**Review candidate of 25 December 2026. Pending approval.**

Vertical 10 adds distributed inference and compute exchange to the nine original examinations. This document shows the proposed integration edition v5.6.3 with CORE-104, its profile WWAP-SERVICE/0.1 and CORE-105 at the places where they would apply. The {len(self.original)} pages of v5.6.3 are unchanged and keep their folio numbers. New pages have a header that says review candidate. This page and the bookmark at the top lead to them.

The Markdown copy {edition.NEW}.md holds the same pages and the same proposals in the same order.

## Proposed texts

| After folio | Folios here | Text |
| --- | --- | --- |
{rows}

## How to read it

- A proposal binds nobody until it has been approved.
- Where a proposal and an inherited folio disagree, the change record names both places. The inherited folio stays in force until a decision.
- CORE-102 builds on the Temporal Standing work of Tim Zlomke. The attribution stands in that text.
- Companies and projects named as examples are possible participants. None of them has tested or endorsed this work.
- The qualification matrix says for each capability what was examined and what was not. A result covers only the versions that it names."""

    def target(self, book, url, pdf=False):
        if url.startswith("#page-"):
            require(url[6:] in self.index, f"Missing folio: {url}")
            return url
        path = (book.path.parent / url.partition("#")[0]).resolve()
        return "#page-" + CONTAINED[path] if path in CONTAINED else super().target(book, url, pdf)


def verify_markdown(ed):
    """The Markdown copy holds the same folios and each proposal line for line."""
    data = assemble(True)
    require(SERVICE_OUTPUT.is_file() and SERVICE_OUTPUT.read_bytes() == data,
            "Rebuild the Markdown first: composition/build_reliance.py --services")
    text = data.decode().replace("\\\n", "  \n")
    require(edition.PAGE.findall(text) == ed.original, "The Markdown has other folios")

    def plain(part):
        return [edition.URL.sub("](link)", line).rstrip() for line in part.split("\n")
                if not line.startswith('<a id="insert-')]
    lines, position = [x for x in plain(text) if x], 0
    for after, path in edition.INSERTS:
        body = [x for x in plain(path.read_text(encoding="utf-8")) if x]
        found = next((i for i in range(len(lines)) if lines[i:i + len(body)] == body), None)
        require(found is not None, f"The Markdown lacks {path.name}")
        position += len(body)
    print(f"Markdown: {len(ed.original)} folios and {len(edition.INSERTS)} proposals agree, {position} lines")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="rebuild and compare without writing")
    args = parser.parse_args()
    dest = SERVICE_OUTPUT.with_suffix(".pdf")
    try:
        with tempfile.TemporaryDirectory() as stage:
            built = Path(stage) / dest.name
            ed = Review()
            edition.verify_pdf(ed, built, edition.build_pdf(ed, built))
            verify_markdown(ed)
            data = built.read_bytes()
        if args.check:
            require(dest.is_file() and dest.read_bytes() == data, f"Missing or stale: {dest.name}")
        else:
            dest.write_bytes(data)
    except (OSError, ValueError, KeyError) as exc:
        parser.error(str(exc))
    print("Matched" if args.check else "Built", dest.name, "SHA256", sha256(data).hexdigest())


if __name__ == "__main__":
    main()
