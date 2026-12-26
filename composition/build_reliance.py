"""Assemble the review copies without editing a source edition.

Without an option this is CORE-103 over v5.6.2. With --services it is CORE-104 and CORE-105
over v5.6.3, which already holds CORE-101 to CORE-103.
"""
import argparse
from dataclasses import dataclass, field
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
SERVICES = PROPOSALS / "service-discovery"
INDEPENDENT = PROPOSALS / "independent-implementation"
SERVICE_MASTER = ROOT / "docs/v5.6.3/wwaa-master-specification-v5.6.3.md"
SERVICE_OUTPUT = SERVICES / "WWAA-CORE-104-review.md"
SERVICE_INSERTS = (
    ("37m", "core-104", SERVICES / "README.md"),
    ("37m", "core-105", INDEPENDENT / "README.md"),
    ("42e", "independent-integration", INDEPENDENT / "INTEGRATION.md"),
    ("265", "service-profile", SERVICES / "PROFILE.md"),
    ("279a", "inference", SERVICES / "INFERENCE.md"),
    ("558h", "service-cases", SERVICES / "CONFORMANCE.md"),
    ("558h", "qualification", ROOT / "conformance/independent-implementation/QUALIFICATION-MATRIX.md"),
)
# First folio of each proposal that v5.6.3 already contains.
CONTAINED = {PROPOSALS / name: folio for name, folio in (
    ("temporal-standing/README.md", "37d"), ("evidence-reliance/README.md", "37i"),
    ("uncertainty/README.md", "39b"), ("evidence-reliance/INTEGRATION.md", "42c"),
    ("uncertainty/REVIEW.md", "395a"), ("evidence-reliance/MATRIX.md", "553c"),
    ("temporal-standing/CONFORMANCE.md", "558b"), ("evidence-reliance/CONFORMANCE.md", "558f"),
    ("evidence-reliance/RESEARCH.md", "748e"))}


@dataclass(frozen=True)
class Copy:
    master: Path
    digest: str
    folios: int
    output: Path
    title: str
    index: str
    about: str
    inserts: tuple
    same: tuple = ()  # Documents whose folios this copy contains.
    contained: dict = field(default_factory=dict)
    anchors: dict = field(init=False)

    def __post_init__(self):
        object.__setattr__(self, "anchors", {path: "#insert-" + label for _, label, path in self.inserts})


RELIANCE = Copy(
    MASTER, MASTER_SHA256, 815, OUTPUT, "WWAA / CORE-103 review working copy", "review-index",
    "**For integration review only.** This copy combines the v5.6.2 economic review "
    "draft with proposed changes. It creates no release or new wire authority.", INSERTS)
SERVICE = Copy(
    SERVICE_MASTER, "7dde3569966f92312ecb41d7be31b1dde5e322c17babbf619a0b4716e5ce121b", 865, SERVICE_OUTPUT,
    "WWAA / CORE-104 and CORE-105 review candidate", "candidate-index",
    "**For integration review only.** This copy combines the proposed integration edition v5.6.3, "
    "which holds CORE-101 to CORE-103, with the proposed CORE-104, the profile WWAP-SERVICE/0.1 and "
    "CORE-105. Vertical 10 supplements the nine original examples with distributed inference and compute exchange. "
    "It creates no release, no ratified rule and no new wire authority.",
    SERVICE_INSERTS, (MASTER, OUTPUT), CONTAINED)


def relative(path, output=OUTPUT):
    return Path(os.path.relpath(path, output.parent)).as_posix()


def relocate(source, text, copy=RELIANCE):
    """Rebase inline links in these Markdown sources, including image and PDF links."""
    def link(match):
        target = match[1]
        if target.startswith("/") or re.match(r"[a-zA-Z][\w+.-]*:", target):
            return match[0]
        name, sep, anchor = target.partition("#")
        dest = (source.parent / name).resolve() if name else source
        if dest in (copy.master, copy.output, *copy.same):
            url = "#" + (anchor or copy.index)
        elif dest in copy.anchors:
            url = copy.anchors[dest] + ("-" + anchor if anchor else "")
        elif dest in copy.contained:
            url = "#" + (copy.contained[dest] + "-" + anchor if anchor else "page-" + copy.contained[dest])
        else:
            url = relative(dest, copy.output) + sep + anchor
        return "](" + url + ")"
    return INLINE.sub(link, text)


def slug(title):
    # The identifier that GitHub derives from a heading.
    title = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", title).lower()
    return re.sub(r"[^\w\- ]", "", title).strip().replace(" ", "-")


def headings(text):
    # Headings inside a fenced block are no headings.
    return re.findall(r"^#{1,6} (.+)$", re.sub(r"^```.*?^```", "", text, flags=re.M | re.S), re.M)


def assemble(services=False):
    copy = SERVICE if services else RELIANCE
    raw = copy.master.read_bytes()
    if hashlib.sha256(raw).hexdigest() != copy.digest:
        raise ValueError(f"Review the changed {copy.master.name} before repinning")
    master = relocate(copy.master, raw.decode("utf-8"), copy)
    # The inherited chapter 40 repeats three register IDs. Leave the first
    # destination and all decision text intact. Disambiguate the applications.
    for decision in () if services else ("228", "229", "230"):
        prefix, sep, suffix = master.rpartition(f'<a id="dec-{decision}"></a>')
        if not sep or prefix.count(sep) != 1:
            raise ValueError("Check decision anchors against the pinned edition")
        master = prefix + f'<a id="dec-{decision}-application"></a>' + suffix
    pages = FOLIO.findall(master)
    if len(pages) != copy.folios or len(set(pages)) != copy.folios:
        raise ValueError(f"Expected {copy.folios} distinct source folios")
    front = [
        f'<a id="{copy.index}"></a>', "", f"# {copy.title}", "", copy.about, "",
        f"[Original Markdown]({relative(copy.master, copy.output)}) · "
        f"[Original PDF]({relative(copy.master.with_suffix('.pdf'), copy.output)})", "",
        f"The original {copy.folios} folios keep their order and identifiers. PDF references open "
        "the original edition. Review inserts have separate labels and source links.", "",
        "| After folio | Review insert | Source |", "| --- | --- | --- |",
    ]
    after = {}
    linked = "\n".join(relocate(s, s.read_text(encoding="utf-8"), copy) for _, _, s in copy.inserts)
    for page, label, source in copy.inserts:
        body = relocate(source, source.read_text(encoding="utf-8"), copy).rstrip("\n")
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
        url = relative(source, copy.output)
        front.append(f"| [{page}](#page-{page}) | [{title}](#insert-{label}) | [Markdown]({url}) |")
        insert = (f'\n---\n\n<a id="insert-{label}"></a>\n\n'
                  f'**Review insert after folio {page}** · [Source]({url}) · [Index](#{copy.index})\n\n'
                  f'{body}\n\n**End of review insert** · [Index](#{copy.index})\n\n---\n\n')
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
            destination = (copy.output.parent / name).resolve()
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
    parser.add_argument("--services", action="store_true", help="CORE-104 and CORE-105 over v5.6.3")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--stdout", action="store_true", help="emit only the review Markdown")
    mode.add_argument("--check", action="store_true", help="require an exact match to the checked-in review copy")
    args = parser.parse_args()
    copy = SERVICE if args.services else RELIANCE
    data = assemble(args.services)
    if args.stdout:
        sys.stdout.buffer.write(data)
        return
    if args.check:
        if not copy.output.is_file() or copy.output.read_bytes() != data:
            option = " --services" if args.services else ""
            parser.error(f"Missing or stale review copy. Rebuild with composition/build_reliance.py{option}")
        status = "Matched"
    else:
        copy.output.write_bytes(data)
        status = "Built"
    print(f"{status} {copy.output.name} · {copy.folios} folios · {len(copy.inserts)} inserts · SHA256 {hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    main()
