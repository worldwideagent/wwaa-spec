"""Assemble the CORE-103 review copy without editing the source edition."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "docs/v5.6.2/wwaa-master-specification-v5.6.2.md"
MASTER_SHA256 = "395ed45bc77590aa34dba83c70440bb9cea0929b2c40daf66455fca1ee250cff"
PROPOSALS = ROOT / "docs/proposals"
HERE = PROPOSALS / "evidence-reliance"
OUTPUT = HERE / "WWAA-CORE-103-review.md"
# Original folio after which to insert each proposal. No new folio numbers.
INSERTS = (
    ("37a", "core-103", HERE / "README.md"),
    ("39a", "choice", PROPOSALS / "uncertainty/README.md"),
    ("42b", "integration", HERE / "INTEGRATION.md"),
    ("51a", "core-102", PROPOSALS / "temporal-standing/README.md"),
    ("395", "private-review", PROPOSALS / "uncertainty/REVIEW.md"),
    ("438a", "partitions", ROOT / "research/partition-reconciliation/PROPOSAL.md"),
    ("553a", "matrix", HERE / "MATRIX.md"),
    ("558a", "standing-cases", PROPOSALS / "temporal-standing/CONFORMANCE.md"),
    ("558a", "reliance-cases", HERE / "CONFORMANCE.md"),
    ("748d", "research", HERE / "RESEARCH.md"),
)
FOLIO = re.compile(r'^<a id="page-([0-9]+[a-z]?)"></a>$', re.M)
INLINE = re.compile(r'\]\(([^()\s]+)\)')
ANCHORS = {path: "#insert-" + label for _, label, path in INSERTS}


def relative(path):
    return Path(os.path.relpath(path, HERE)).as_posix()


def relocate(source, text):
    """Rebase inline links in these Markdown sources, including image and PDF links."""
    def link(match):
        target = match[1]
        if target.startswith("/") or re.match(r"[a-zA-Z][\w+.-]*:", target):
            return match[0]
        name, sep, anchor = target.partition("#")
        dest = (source.parent / name).resolve() if name else source
        if dest == MASTER or dest == OUTPUT:
            url = "#" + anchor if anchor else "#review-index"
        elif dest in ANCHORS:
            url = ANCHORS[dest] + ("-" + anchor if anchor else "")
        else:
            url = relative(dest) + sep + anchor
        return "](" + url + ")"
    return INLINE.sub(link, text)


def slug(title):
    # The identifier that GitHub derives from a heading.
    title = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", title).lower()
    return re.sub(r"[^\w\- ]", "", title).strip().replace(" ", "-")


def headings(text):
    # Headings inside a fenced block are no headings.
    return re.findall(r"^#{1,6} (.+)$", re.sub(r"^```.*?^```", "", text, flags=re.M | re.S), re.M)


def assemble():
    raw = MASTER.read_bytes()
    if hashlib.sha256(raw).hexdigest() != MASTER_SHA256:
        raise ValueError("Review the changed v5.6.2 source before repinning")
    master = relocate(MASTER, raw.decode("utf-8"))
    # The inherited chapter 40 repeats three register IDs. Leave the first
    # destination and all decision text intact. Disambiguate the applications.
    for decision in ("228", "229", "230"):
        prefix, sep, suffix = master.rpartition(f'<a id="dec-{decision}"></a>')
        if not sep or prefix.count(sep) != 1:
            raise ValueError("Check decision anchors against the pinned edition")
        master = prefix + f'<a id="dec-{decision}-application"></a>' + suffix
    pages = FOLIO.findall(master)
    if len(pages) != 815 or len(set(pages)) != 815:
        raise ValueError("Expected 815 distinct source folios")
    front = [
        '<a id="review-index"></a>', "", "# WWAA / CORE-103 review working copy", "",
        "**For integration review only.** This copy combines the v5.6.2 economic review "
        "draft with proposed changes. It creates no release or new wire authority.", "",
        f"[Original Markdown]({relative(MASTER)}) · [Original PDF]({relative(MASTER.with_suffix('.pdf'))})", "",
        "The original 815 folios keep their order and identifiers. PDF references open "
        "the original edition. Review inserts have separate labels and source links.", "",
        "| After folio | Review insert | Source |", "| --- | --- | --- |",
    ]
    after = {}
    linked = "\n".join(relocate(s, s.read_text(encoding="utf-8")) for _, _, s in INSERTS)
    for page, label, source in INSERTS:
        body = relocate(source, source.read_text(encoding="utf-8")).rstrip("\n")
        heading = re.search(r"^#{1,3} (.+)$", body, re.M)
        if not heading:
            raise ValueError(f"Missing heading in {source.name}")
        # Several proposals have equal headings. Give each linked one its own identifier.
        for name in re.findall(r"\]\(#insert-" + label + r"-([^)\s]+)\)", linked):
            found = [h for h in headings(body) if slug(h) == name]
            if len(found) != 1:
                raise ValueError(f"No single heading {name} in {source.name}")
            line = re.compile(r"^(#{1,6} " + re.escape(found[0]) + r")$", re.M)
            if f'<a id="insert-{label}-{name}"></a>' not in body:
                body = line.sub(lambda m: f'<a id="insert-{label}-{name}"></a>\n\n{m[1]}', body, count=1)
        title = heading[1].strip().replace("|", r"\|")
        url = relative(source)
        front.append(f"| [{page}](#page-{page}) | [{title}](#insert-{label}) | [Markdown]({url}) |")
        insert = (f'\n---\n\n<a id="insert-{label}"></a>\n\n'
                  f'**Review insert after folio {page}** · [Source]({url}) · [Index](#review-index)\n\n'
                  f'{body}\n\n**End of review insert** · [Index](#review-index)\n\n---\n\n')
        after.setdefault(page, []).append(insert)
    chunks = FOLIO.split(master)
    out = ["\n".join(front), "\n\n---\n\n", chunks[0]]
    for page, body in zip(chunks[1::2], chunks[2::2]):
        out.extend((f'<a id="page-{page}"></a>', body, *after.pop(page, ())))
    result = "".join(out).rstrip("\n") + "\n"
    if after or FOLIO.findall(result) != pages:
        raise ValueError("Unplaced insert or changed folio order")
    identifiers = re.findall(r'<a id="([^"]+)">', result)
    unique = set(identifiers)
    if len(unique) != len(identifiers):
        raise ValueError("Duplicate review anchor")
    for link in set(INLINE.findall(result)):
        if link.startswith("#"):
            if link[1:] not in unique:
                raise ValueError("Review target missing " + link)
        elif not link.startswith(("https://", "http://")):
            name, _, anchor = link.partition("#")
            destination = (HERE / name).resolve()
            if ROOT not in destination.parents or not destination.is_file():
                raise ValueError("Missing local document " + link)
            if anchor and destination.suffix == ".md":
                text = destination.read_text(encoding="utf-8")
                if f'id="{anchor}"' not in text and anchor not in map(slug, headings(text)):
                    raise ValueError("Missing section " + link)
    # Preserve the source bibliography’s hard line breaks in backslash form.
    return result.replace("  \n", "\\\n").encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--stdout", action="store_true", help="emit only the review Markdown")
    mode.add_argument("--check", action="store_true", help="require an exact match to the checked-in review copy")
    args = parser.parse_args()
    data = assemble()
    if args.stdout:
        sys.stdout.buffer.write(data)
        return
    if args.check:
        if not OUTPUT.is_file() or OUTPUT.read_bytes() != data:
            parser.error("Missing or stale review copy. Rebuild with composition/build_reliance.py")
        status = "Matched"
    else:
        OUTPUT.write_bytes(data)
        status = "Built"
    print(f"{status} {OUTPUT.name} · 815 folios · {len(INSERTS)} inserts · SHA256 {hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    main()
