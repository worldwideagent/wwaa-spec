"""Assemble the CORE-103 or combined CORE-104 review without editing the source edition."""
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
SERVICES = PROPOSALS / "service-discovery"
SERVICE_OUTPUT = SERVICES / "WWAA-CORE-104-review.md"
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
SERVICE_INSERTS = (
    ("37a", "core-104", SERVICES / "README.md"),
    ("265", "service-profile", SERVICES / "PROFILE.md"),
    ("558a", "service-cases", SERVICES / "CONFORMANCE.md"),
)
FOLIO = re.compile(r'^<a id="page-([0-9]+[a-z]?)"></a>$', re.M)
INLINE = re.compile(r'\]\(([^()\s]+)\)')
ANCHORS = {path: "#insert-" + label for _, label, path in INSERTS}


def relative(path, output=OUTPUT):
    return Path(os.path.relpath(path, output.parent)).as_posix()


def relocate(source, text, output=OUTPUT, anchors=ANCHORS):
    """Rebase inline links in these Markdown sources, including image and PDF links."""
    def link(match):
        target = match[1]
        if target.startswith("/") or re.match(r"[a-zA-Z][\w+.-]*:", target):
            return match[0]
        name, sep, anchor = target.partition("#")
        dest = (source.parent / name).resolve() if name else source
        if dest == MASTER or dest == output:
            url = "#" + anchor if anchor else "#review-index"
        elif dest in anchors and not sep:
            url = anchors[dest]
        else:
            # Section links into other inserts retain the precise source heading.
            url = relative(dest, output) + sep + anchor
        return "](" + url + ")"
    return INLINE.sub(link, text)


def assemble(services=False):
    edition = "CORE-104" if services else "CORE-103"
    output = SERVICE_OUTPUT if services else OUTPUT
    inserts = INSERTS + SERVICE_INSERTS if services else INSERTS
    anchors = ANCHORS.copy()
    if services:
        anchors.update({path: "#insert-" + label for _, label, path in SERVICE_INSERTS})
    raw = MASTER.read_bytes()
    if hashlib.sha256(raw).hexdigest() != MASTER_SHA256:
        raise ValueError("Review the changed v5.6.2 source before repinning")
    master = relocate(MASTER, raw.decode("utf-8"), output, anchors)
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
        '<a id="review-index"></a>', "", f"# WWAA / {edition} review working copy", "",
        "**For integration review only.** This copy combines the v5.6.2 economic review "
        "draft with proposed changes. It creates no release or new wire authority.", "",
        f"[Original Markdown]({relative(MASTER, output)}) · [Original PDF]({relative(MASTER.with_suffix('.pdf'), output)})", "",
        "The original 815 folios keep their order and identifiers. PDF references open "
        "the original edition. Review inserts have separate labels and source links.", "",
        "| After folio | Review insert | Source |", "| --- | --- | --- |",
    ]
    after = {}
    for page, label, source in sorted(inserts, key=lambda item: pages.index(item[0])):
        body = relocate(source, source.read_text(encoding="utf-8"), output, anchors).rstrip("\n")
        heading = re.search(r"^#{1,3} (.+)$", body, re.M)
        if not heading:
            raise ValueError(f"Missing heading in {source.name}")
        title = heading[1].strip().replace("|", r"\|")
        url = relative(source, output)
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
            destination = (output.parent / link.split("#")[0]).resolve()
            if ROOT not in destination.parents or not destination.is_file():
                raise ValueError("Missing local document " + link)
    # Preserve the source bibliography’s hard line breaks in backslash form.
    return result.replace("  \n", "\\\n").encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--services", action="store_true", help="include CORE-104 service discovery in a separate review")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--stdout", action="store_true", help="emit only the review Markdown")
    mode.add_argument("--check", action="store_true", help="require an exact match to the checked-in review copy")
    args = parser.parse_args()
    output = SERVICE_OUTPUT if args.services else OUTPUT
    data = assemble(args.services)
    if args.stdout:
        sys.stdout.buffer.write(data)
        return
    if args.check:
        if not output.is_file() or output.read_bytes() != data:
            option = " --services" if args.services else ""
            parser.error(f"Missing or stale review copy. Rebuild with composition/build_reliance.py{option}")
        status = "Matched"
    else:
        output.write_bytes(data)
        status = "Built"
    count = len(INSERTS) + (len(SERVICE_INSERTS) if args.services else 0)
    print(f"{status} {output.name} · 815 folios · {count} inserts · SHA256 {hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    main()
