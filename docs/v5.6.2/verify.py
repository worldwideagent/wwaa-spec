"""Read-only verification of the proposed edition and its two inputs.

Run python verify.py from the edition directory. Requires PyMuPDF.
"""
import csv
from hashlib import sha256
from pathlib import Path
import re

import pymupdf as pdf


HERE = Path(__file__).resolve().parent
MASTER = "wwaa-master-specification-v5.6.2"
ECON = "WWAA-KNC-economics"
BASE = "wwaa-master-specification-v5.6.1"
PARENT = HERE.parent / "v5.6.1"


def require(condition, explanation):
    if not condition:
        raise SystemExit(f"FAIL: {explanation}")


def manifest():
    paths = set()
    for line in (HERE / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        expected, file = line.split("  ", 1)
        path = (HERE / file).resolve()
        require(HERE in path.parents and file not in paths, file)
        require(sha256(path.read_bytes()).hexdigest() == expected, file)
        paths.add(file)
    for name in (MASTER, ECON):
        require({name + ".pdf", name + ".md"} <= paths, name)
    for ext, digest in [
        (".pdf", "0e658b933be6c5a4176644e3729dbd7085aa6c1883d6759373a71ea7ba39e1e0"),
        (".md", "9dd46ede28d19d04a2572d1de9590102fd9580c4b0ea744aa3b38cba1de12ed5"),
    ]:
        require(sha256((PARENT / (BASE + ext)).read_bytes()).hexdigest() == digest,
                "parent " + ext)
    print(f"Checked {len(paths)} files and both pinned parent hashes")


def links(doc, page):
    for item in page.get_links():
        if item["kind"] == pdf.LINK_NAMED:
            yield doc[int(item["page"]) - 1].get_label()
        elif item["kind"] == pdf.LINK_GOTO:
            yield doc[item["page"]].get_label()
        else:
            yield item.get("uri", item["kind"])


def read_markdown(stem, doc, expected, folder=HERE):
    text = (folder / (stem + ".md")).read_text(encoding="utf-8")
    labels = [page.get_label() for page in doc]
    anchors = re.findall(r'<a id="page-([^"]+)"></a>', text)
    require(len(labels) == len(set(labels)) == expected and anchors == labels, stem)
    missing = set(re.findall(r'\]\(#([^)]+)\)', text)) - set(re.findall(r'<a id="([^"]+)"', text))
    require(not missing, f"unresolved anchors in {stem} {missing}")
    targets = []
    for dest, index in re.findall(r'\]\(([^()\s]+\.pdf)#page=(\d+)\)', text):
        if dest.startswith(("https://","http://")):
            continue
        require(dest == stem + ".pdf" and 1 <= int(index) <= expected,
                f"{dest}#page={index}")
        targets.append(labels[int(index) - 1])
    return text, labels, targets


def verify():
    manifest()
    master = pdf.open(HERE / (MASTER + ".pdf"))
    before = pdf.open(PARENT / (BASE + ".pdf"))
    inserts = pdf.open(HERE / (ECON + ".pdf"))
    text, labels, targets = read_markdown(MASTER, master, 815)
    _, originals, old_links = read_markdown(BASE, before, 781, PARENT)
    review, extra, new_links = read_markdown(ECON, inserts, 34)
    require(not master.embfile_count() and not inserts.embfile_count(), "attachments")
    require(set(labels) == set(originals) | set(extra), "page sets")
    require([t for t in targets if t in originals] == old_links, "original PDF targets")
    require([t for t in targets if t in extra] == new_links, "new PDF targets")
    require(len(master.get_toc()) == len(before.get_toc()) + 35, "outline count")
    for (_, title, pos), (_, original, page) in zip(master.get_toc()[35:], before.get_toc()):
        require(title == original and labels[pos-1] == originals[page-1], title)
    total = 0
    for source in (before, inserts):
        for page in source:
            label = page.get_label()
            copy = master[labels.index(label)]
            require(copy.rect == page.rect and copy.read_contents() == page.read_contents(),
                    f"{label} page stream")
            require(copy.get_text() == page.get_text(), f"{label} text")
            destinations = list(links(source, page))
            require(destinations == list(links(master, copy)), f"{label} links")
            total += len(destinations)
    with (HERE / "research/requirements.csv").open(encoding="utf-8", newline="") as table:
        rows = list(csv.DictReader(table))
    require([r["rule"] for r in rows] == [f"LIQ-{i:03}" for i in range(1, 26)], "rules")
    for row in rows:
        folio = row["folio"]
        require(folio in extra, folio)
        value = row["rule"] + "   " + row["rule_paragraph"]
        for version in (text, review):
            body = version.split(f'<a id="page-{folio}">', 1)[1].split('<a id="page-', 1)[0]
            require(value in body.replace(r"\*", "*"), row["rule"])
    cases = review.split('<a id="page-745c">')[1].split('<a id="page-747b">')[0]
    require(re.findall(r'^\| (\d\d)  ', cases, re.M) == [f"{n:02}" for n in range(1, 13)],
            "LIQ-T case index")
    print(f"PASS: 781 retained + 34 new folios, {total} PDF links, {len(targets)} "
          "Markdown page targets, 25 requirements and 12 case descriptions")


if __name__ == "__main__":
    verify()
