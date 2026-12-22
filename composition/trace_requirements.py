#!/usr/bin/env python3
"""Locate the v5.6 numbered clauses without promoting review routes to evidence.

Uses only checked-in public inputs and Python's standard library. No network,
product code, test execution or writes outside the two requested artifacts.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "docs/v5.6"
PIN = "7f55d1a92a8c58512b5c8cc9f171874b2a2d61f4af1728a02fb709ba231e87a7"

# The charter modules on p.38 own contract definitions, not each downstream
# effect. This routing is an editorial aid. The local enforcing parties in the
# register remain distinct from the modules, and from the reviewer.
MODULES = {
    "CHARTER-5.5": "CORE DEC CRY MOD RCH FRK",
    "EIGENVOUCH-2.0": "TRU FEV",
    "SPINE-2.0": "ATT",
    "VOUCH-2.0": "CLR HCE SYS BND IDX HLD CMS",
    "WWAP-2.0": "RGT SCA EXP PER BDR IBC CHN SIG RES PRV",
    "WWAAA-1.0": "CLI FLW",
    "WWAP-ROUTE-1.0": "NET",
    "WWAP-COMMERCE-1.0": "COM CLS CARE ELG ECO LAB MIG ENCL DSP RLK",
    "WWAP-LOGISTICS-1.0": "LOG",
}

# Appendix P scopes the handoffs. Refine the primary reviewer where a
# subfamily moves from shared syntax into a different module's decision.
PARTITION = {
    559: "NET CLI RES DSP",
    560: "ATT PRV BND",
    561: "FRK IBC RLK",
    562: "FLW CRY MOD",
    563: "RCH SIG CHN",
    564: "IDX HLD CMS",
}
HANDOFFS = {
    "NET": [(1, 12, "EIGENVOUCH-2.0")],
    "RES": [(10, 18, "VOUCH-2.0")],
    "ATT": [(15, 20, "WWAP-COMMERCE-1.0")],
    "PRV": [(17, 24, "WWAAA-1.0")],
    "FRK": [(5, 9, "WWAP-2.0"), (10, 14, "SPINE-2.0"), (15, 24, "VOUCH-2.0"),
            (25, 28, "WWAAA-1.0")],
    "IBC": [(13, 16, "VOUCH-2.0"), (21, 24, "VOUCH-2.0")],
    "RLK": [(5, 12, "WWAP-LOGISTICS-1.0")],
    "SIG": [(9, 12, "WWAP-COMPUTE-1.0")],
    "PER": [(33, 47, "EIGENVOUCH-2.0")],
    "BDR": [(7, 15, "VOUCH-2.0")],
    "MOD": [(5, 8, "VOUCH-2.0"), (9, 12, "EIGENVOUCH-2.0"), (13, 20, "VOUCH-2.0")],
}


def owner_route(modules, family, number):
    page = next((p for p, group in PARTITION.items() if family in group.split()), 554)
    owner = modules[family]
    for start, stop, reviewer in HANDOFFS.get(family, []):
        if start <= number <= stop:
            owner = reviewer
    return owner, f"../docs/v5.6/appendix-p-implementation-audit.md#page-{page}"


# Explicit clause routing. Adjacent owners are useful when the family alone
# does not locate a point of use. Each span is inclusive, 1-based.
CORE = """
1 GATEWAY IDENTITY
2-3 SPINE
4 RECONCILE GATEWAY COMPUTE
5 EXIT IDENTITY
6 RIGHTS GATEWAY
7 CLEAR HOLD
8 ROYALTY HOLD
9 COMMERCE RECONCILE RACE
10 COMMERCE ARCHIVE
11 TRUST
12 MIGRATION EXIT
13 RIGHTS
14 RIGHTS HOLD
15 RIGHTS GATEWAY
16 EXIT MIGRATION
17 ROUTE
18 RIGHTS CLIENT
19 TRUST ROYALTY
20 ROYALTY RIGHTS
21 HOLD ROYALTY
22 TRUST HOLD
23 PHYSICAL STEWARDSHIP
24 CUSTODY STEWARDSHIP
25 SPINE ROYALTY PHYSICAL
26 MIGRATION ARCHIVE
27 CARE TRUST
28 CARE CLIENT
29 CARE HOLD
30 CARE RIGHTS
31 CARE ARCHIVE
32 CARE TRUST
33 BORDER TRUST
34 BORDER RIGHTS
35 BORDER HOLD
36 BORDER CLEAR
37 EXIT RIGHTS
38 EXIT MIGRATION
39-40 EXIT ARCHIVE
41 EXIT IDENTITY
42 EXIT SPINE
43 EXIT TRUST
44 ROUTE TRUST
45 CLIENT HOLD
46 ARCHIVE EXIT
47 CLIENT RIGHTS
48 CLIENT BRANCH
49 ARCHIVE HOLD
50 ROUTE TRUST
51 CLIENT EXIT
52 IDENTITY ATTEST ROUTE
53 ATTEST
54-55 ATTEST HOLD
56-57 ATTEST IDENTITY
58 ATTEST RIGHTS
59 BRANCH IDENTITY
60-61 BRANCH HOLD
62 BRANCH BORDER
63 BRANCH ROYALTY
64 CUSTODY PHYSICAL
65 CARE BRANCH
66 CLIENT IDENTITY BRANCH
67-70 IDENTITY
71 IDENTITY MIGRATION
72 WORKFLOW TRUST
73 GATEWAY ROUTE
74 EXIT RIGHTS
75 ROYALTY TRUST HOLD
76 WORKFLOW MIGRATION
77-78 IDENTITY
79 IDENTITY MIGRATION
80-82 IDENTITY
83-84 MIGRATION IDENTITY
85-89 HOLD
90 HOLD CLIENT
91 HOLD CARE
92 HOLD ROYALTY
93 HOLD ATTEST
94 HOLD MIGRATION
95 COMMERCE CLIENT
96 RECONCILE COMMERCE
97 COMMERCE RACE
98 COMMERCE CUSTODY RACE
99 HOLD COMMERCE RACE
100 RACE CLIENT COMMERCE
"""

# Decisions record the disposition of an idea. Do not use the rejected idea
# in the left cell as if it were the operative rule.
DEC = """
1-2 WORKFLOW MIGRATION
3 HOLD
4 GATEWAY CLIENT
5 RIGHTS SPINE
6 COMPUTE EXIT
7-8 CLEAR
9 RECONCILE COMMERCE
10 ROYALTY HOLD
11-12 CUSTODY PHYSICAL
13-16 TRUST
17 TRUST HOLD
18 TRUST ARCHIVE
19-21 RIGHTS
22 ROYALTY RIGHTS
23-25 RIGHTS
26 RIGHTS TRUST
27-29 TRUST
30 ROYALTY
31-32 COMPUTE TRUST
33 CUSTODY
34 HOLD ROYALTY
35 TRUST IDENTITY
36-37 ROYALTY RIGHTS
38-39 PHYSICAL CUSTODY
40-41 ROYALTY PHYSICAL
42 SPINE HOLD
43-44 HOLD
45-46 TRUST
47-55 STEWARDSHIP
56 HOLD
57-58 MIGRATION
59-64 CARE
65-66 CARE HOLD
67-70 CARE
71-73 CARE ARCHIVE
74 CARE HOLD
75 PHYSICAL TRUST
76-78 BORDER
79 BORDER ROYALTY
80-82 BORDER CLEAR
83-88 EXIT TRUST
89-90 BORDER
91-92 EXIT BORDER
93-96 EXIT TRUST
97-99 EXIT ARCHIVE
100 EXIT IDENTITY
101-102 EXIT TRUST
103 EXIT MIGRATION
104 WORKFLOW
105-108 ROUTE TRUST
109 SPINE CLIENT
110 CLIENT GATEWAY
111 RIGHTS CLIENT
112 CLIENT EXIT
113-114 ARCHIVE
115 ARCHIVE HOLD
116 ARCHIVE SPINE
117-118 ARCHIVE TRUST
119 ROUTE HOLD
120 ROUTE ROYALTY
121-125 ATTEST IDENTITY
126 ATTEST ROYALTY
127-129 ATTEST
130-133 ATTEST IDENTITY
134-135 ATTEST HOLD
136 ATTEST CARE
137-141 BRANCH
142 BRANCH CLEAR
143-145 BRANCH
146 BRANCH RIGHTS
147 BRANCH ROYALTY
148 BRANCH CLEAR
149 BRANCH EXIT
150 BRANCH IDENTITY
151-153 CUSTODY BRANCH
154-155 BRANCH CARE
156 BRANCH ARCHIVE
157-160 WORKFLOW
161 EXIT RIGHTS
162 ROYALTY
163 TRUST
164-172 IDENTITY
173-176 IDENTITY MIGRATION
177 ROYALTY
178 TRUST
179 HOLD
180 CARE
181 TRUST ARCHIVE
182 WORKFLOW
183-195 IDENTITY
196 IDENTITY MIGRATION
197-203 HOLD
204 HOLD BORDER
205-206 HOLD ARCHIVE
207-208 HOLD ATTEST
209 HOLD CARE
210 HOLD ROYALTY
211-212 HOLD
213 HOLD MIGRATION
214 HOLD CLIENT
215 COMMERCE CLIENT
216 COMMERCE RACE
217 RECONCILE COMMERCE
218 COMMERCE HOLD
219 RACE COMMERCE
220 RACE CLIENT
221 COMMERCE CUSTODY
222 RACE HOLD COMMERCE
223 RACE CLIENT COMMERCE
224 HOLD COMMERCE
225 CLIENT EXIT
226 COMMERCE ARCHIVE
"""

# The earlier family assignment remains available beside these narrower routes.
OVERRIDES = {
    "CLS": """
1-2 COMMERCE CUSTODY
3-6 RECONCILE COMMERCE
7-12 COMMERCE RACE
13-14 RACE HOLD
15 HOLD COMMERCE
16 RACE CLIENT
17-18 RACE HOLD COMMERCE
19-20 CLIENT EXIT
21 RACE ARCHIVE
22-23 COMMERCE ARCHIVE
24 CLEAR RACE
25-30 COMMERCE IDENTITY
""",
    "COM": """
2 CLIENT COMMERCE
5 COMMERCE CUSTODY
6 RECONCILE COMMERCE
8 COMMERCE HOLD
10-13 TRUST COMMERCE
14-17 COMMERCE CUSTODY
18-20 CUSTODY CLIENT
21 RACE COMMERCE
""",
    "SYS": "9-12 HOLD\n13-19 TRUST\n20-22 TRUST ARCHIVE",
    "RLK": "1-12 CUSTODY BRANCH\n13-24 CARE BRANCH",
    "IBC": "13-16 BRANCH ROYALTY\n17-20 BRANCH RIGHTS\n21-24 BRANCH CLEAR\n25-28 BRANCH EXIT",
    "CLI": "1-4 CLIENT GATEWAY\n5-8 CLIENT HOLD\n13-16 CLIENT RIGHTS\n17-24 CLIENT EXIT",
    "HLD": "13-16 HOLD CLIENT\n21-24 HOLD ATTEST",
    "CMS": "5-8 CARE HOLD\n13-16 HOLD ROYALTY",
    "MOD": "1-4 WORKFLOW\n5-8 ROYALTY\n9-12 TRUST\n13-16 HOLD\n17-20 TRUST HOLD\n21-24 WORKFLOW",
    "EXP": "10-12 EXIT RIGHTS\n16-18 EXIT SPINE",
    "PER": "9-12 EXIT ARCHIVE\n29-32 EXIT SPINE\n33-47 EXIT TRUST",
    "RES": "10-18 ARCHIVE BRANCH",
    "DSP": "1-4 ARCHIVE COMMERCE\n10-18 ARCHIVE TRUST",
    "PRV": "13-16 ATTEST HOLD",
    "BND": "6-20 ATTEST HOLD",
    "BDR": "7-12 BORDER CLEAR\n16-18 BORDER RIGHTS",
    "FLW": "5-8 WORKFLOW ROUTE\n13-16 WORKFLOW TRUST\n21-24 WORKFLOW RIGHTS\n25-28 WORKFLOW ROYALTY",
    "LAB": "10-13 PHYSICAL ROYALTY\n14-16 PHYSICAL ARCHIVE\n17-20 PHYSICAL RIGHTS",
    "ECO": "3-5 STEWARDSHIP CUSTODY\n11-12 STEWARDSHIP HOLD",
    "RGT": "7-9 RIGHTS ROYALTY",
    "SCA": "5-9 RIGHTS HOLD",
    "CRY": "32-40 IDENTITY MIGRATION",
    "SIG": "13-16 IDENTITY MIGRATION",
    "CHN": "17-20 IDENTITY MIGRATION",
    "FRK": "10-24 BRANCH HOLD",
}


def insist(ok, detail):
    if not ok:
        raise ValueError(detail)


def clauses():
    routes = {}
    for family, spec in dict(OVERRIDES, CORE=CORE, DEC=DEC).items():
        for line in spec.strip().splitlines():
            indices, *topics = line.split()
            numbers = list(map(int, indices.split("-")))
            for n in range(numbers[0], numbers[-1] + 1):
                key = f"{family}-{n:02}" if family in {"CORE", "DEC"} else f"{family}-{n:03}"
                insist(topics and key not in routes, f"Bad route: {key}")
                routes[key] = topics
    return routes


@dataclass(frozen=True)
class Hit:
    page: int
    line: int
    part: str
    section: str
    kind: str
    text: str

    def anchor(self):
        return f"../docs/v5.6/{self.part}#page-{self.page}"


def classify(label, page, head, tail, next_line):
    """Only declaration syntax is eligible. Catch the known competing readings."""
    if head == "| T-":
        return "fixture-only"
    if label in ("LOG-005", "LOG-006") and page == 327:
        return "shared paragraph"
    if label == "SCA-005" and page == 569:
        return "secondary sketch"
    if label == "CLR-010" and page == 151:
        return "secondary equation"
    if label == "CLR-006" and page == 546:
        return "related verification example"
    if (head == "| " and tail.startswith((" | ", " / "))) or (
        head.startswith("| ") and head.endswith((" / ", " | ")) and tail.startswith((" | ", " / "))
    ):
        if next_line.startswith("| ---"):
            return "table heading"
        return "decision row" if label.startswith("DEC-") else "contract row"
    if head == "### " and tail.startswith(" / "):
        return "section heading"
    if head in ("**", "> **") and tail.startswith((" / ", " — ", "**")):
        if next_line.startswith("```"):
            return "code caption"
        return "section heading" if tail.endswith("**") else "labelled paragraph"
    if tail.startswith(":") and (head in ("", "> ") or head.endswith(("**", ". "))):
        return "labelled paragraph"
    return "reference"


def plain(text):
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return " ".join(unescape(text.replace("**", "").replace("`", "").strip(" >|")).split())


def short(text):
    """Avoid cutting prescriptive sentences in a way that implies new conditions."""
    compact = plain(text)
    if len(compact) <= 290:
        return compact
    stops = [m.start() for m in re.finditer(r"(?<=\.) (?=[A-Z])", compact) if 100 <= m.start() <= 285]
    return (compact[:stops[-1]] if stops else compact[:280].rsplit(" ", 1)[0]) + " …"


def excerpt(label, kind, line, match, lines, lineno):
    if kind in ("table heading", "code caption"):
        return plain(line)
    if kind in ("contract row", "decision row", "fixture-only"):
        cells = [plain(c) for c in line.strip("|").split("|")]
        # The first decision cell describes the issue, sometimes a rejected claim.
        # Its disposition in the next cell is the useful text for the reviewer.
        if kind == "decision row":
            return short(cells[1])
        title = cells[0].removeprefix("T-").replace(label, "", 1).strip(" /")
        return short((title + " | " if title else "") + cells[1])
    if kind == "section heading":
        body = next(content.strip(" >") for content in lines[lineno:] if content.strip(" >"))
        return short(line + " / " + body)
    if kind == "shared paragraph":
        return short(line.split(": ", 1)[1])
    if kind == "labelled paragraph":
        tail = line[match.end():]
        # Multiple independent definitions can occur in one source paragraph.
        fragment = re.split(r"\s+(?=(?:\*\*)?[A-Z]{2,6}-\d{2,3}(?:\*\*|:))", tail)[0]
        return short(fragment.lstrip(" :*/—"))
    return ""


SECONDARY = {"reference", "secondary sketch", "secondary equation", "related verification example"}


def scan(inv):
    manifest = SOURCE / "SHA256SUMS"
    insist(sha256(manifest.read_bytes()).hexdigest() == PIN, "Wrong source release")
    hashes = {name: h for h, name in (line.split(None, 1) for line in manifest.read_text().splitlines())}
    parts = {name for name in hashes if name.endswith(".md") and "/" not in name
             and not name.startswith(("README", "wwaa-master-"))}
    insist(parts == set(inv["sources"]), "Source set diverged from inventory")
    pattern = re.compile(r"\b(?:" + "|".join(sorted(inv["family_routes"])) + r")-\d{2,3}\b")
    pages = set()
    hits = defaultdict(list)
    for part in sorted(parts):
        data = (SOURCE / part).read_bytes()
        insist(sha256(data).hexdigest() == hashes[part], f"Changed baseline chapter: {part}")
        lines = data.decode("utf-8").splitlines()
        page = None
        for pos, line in enumerate(lines):
            if current := re.match(r'<a id="page-(\d+)"', line):
                page = int(current[1])
                insist(page not in pages, f"Duplicate page {page}")
                pages.add(page)
                section = None
            if page is None:
                continue
            if key := re.search(r"section key `([^`]+)`", line):
                section = key[1]
            for m in pattern.finditer(line):
                label = m[0]
                following = next((s for s in lines[pos+1:pos+4] if s), "")
                kind = classify(label, page, line[:m.start()], line[m.end():], following)
                quote = excerpt(label, kind, line, m, lines, pos + 1)
                hits[label].append(Hit(page, pos + 1, part, section, kind, quote))
    insist(pages == set(range(1, 749)), "Incomplete folio coverage")
    insist(hits.keys() == inv["identifiers"].keys(), "Missing or extra numbered identifiers")
    return hits


def interaction(topic):
    return f"CMP-{topic}-001"


def build(inv, register):
    located = scan(inv)
    curated = clauses()
    modules = {family: owner for owner, group in MODULES.items() for family in group.split()}
    insist(modules.keys() == inv["family_routes"].keys(), "Missing family lead")
    insist(set(modules.values()) <= inv["owners"].keys(), "Unknown charter module")
    insist(curated.keys() <= located.keys(), "Route to non-existent clause")
    listed = defaultdict(list)
    candidates = {}
    for interaction_row in register:
        name = interaction_row["interaction_id"]
        insist(name not in candidates, f"Duplicate interaction: {name}")
        for ref in interaction_row["requirement_refs"]:
            if ref == "CORE-101":  # belongs to the new proposal
                continue
            insist(ref in located, f"Register orphan: {ref}")
            listed[ref].append(name)
        candidates[name] = {field: interaction_row[field] for field in (
            "authorities", "assumption", "commit", "negative_control", "recovery",
            "test_refs", "applicability", "requirement_refs",
        )}
        insist(all(candidates[name].values()), f"Missing boundary information in {name}")
    records = {}
    by_kind = Counter()
    for label, item in sorted(inv["identifiers"].items()):
        family, digits = label.split("-")
        occurrences = located[label]
        insist(sorted({hit.page for hit in occurrences}) == item["occurrences"], f"Occurrence drift: {label}")
        primary = [h for h in occurrences if h.kind not in SECONDARY]
        insist(len(primary) == 1, f"Review missing or competing source for {label}: {primary}")
        lead = primary[0]
        insist(lead.text and lead.section, f"Incomplete definition: {label}")
        if lead.page != item["page"]:
            insist(label in {"CLR-010", "SCA-005"}, f"Investigate conflicting locator for {label}")
        if family in {"CORE", "DEC"}:
            insist(label in curated, f"No explicit route for {label}")
        direct = sorted(listed.get(label, ()))
        selected = curated.get(label, [item["topic"]])
        topics = [interaction(name) for name in selected]
        insist(topics and set(topics) <= candidates.keys(), f"Unknown route for {label}")
        if family == "DEC":
            category = "decision"
        elif lead.kind == "fixture-only":
            category = lead.kind
        else:
            category = "requirement candidate"
        insist(not direct or category == "requirement candidate", f"Unexpected challenge for {label}")
        by_kind[category] += 1
        owner, authority_map = owner_route(modules, family, int(digits))
        insist(owner in inv["owners"], f"Unknown module for {label}")
        record = {
            "category": category,
            "source": lead.anchor(), "line": lead.line, "section_key": lead.section,
            "locator": lead.kind, "excerpt": lead.text,
            "inventory_page": item["page"],
            "family_route": item["topic"],
            "contract_review_lead": owner, "review_basis": authority_map,
            "direct_register_links": direct,
            "candidate_interactions": topics,
            "basis": "specific review routing" if label in curated else "inventory family only",
            "other_occurrences": [
                {"page": h.page, "line": h.line, "kind": h.kind}
                for h in occurrences if h is not lead
            ],
        }
        if category == "fixture-only":
            record["source_label"] = "T-" + label
            record["note"] = "Test case in Appendix O. Do not equate the inventory label with a three-digit requirement."
        elif lead.kind == "shared paragraph":
            record["note"] = "LOG-005 and LOG-006 share one custody paragraph. Separate obligations need editorial review."
        elif lead.kind in {"code caption", "section heading", "table heading"}:
            record["note"] = "Read the entire accompanying block. A heading is not a self-contained requirement."
        elif lead.page != item["page"]:
            record["note"] = "Operational row selected over the inventory's later sketch or equation."
        elif category == "decision":
            record["note"] = "Disposition excerpt only. Review the original question in the same row."
        records[label] = record
    counts = dict(requirement_candidates=by_kind["requirement candidate"],
                  fixture_only=by_kind["fixture-only"], decisions=by_kind["decision"],
                  direct_links=len(listed), family_only=by_kind["requirement candidate"] - len(listed),
                  unlinked_including_fixtures=len(records) - by_kind["decision"] - len(listed))
    insist((counts["requirement_candidates"], counts["fixture_only"], counts["decisions"]) == (1013, 7, 226),
            "Public identifier partition changed")
    insist(sum(counts[k] for k in ("direct_links", "family_only", "fixture_only", "decisions")) == len(records),
            "Identifier partition lost records")
    insist(set(candidates) == {name for r in records.values()
                              for name in r["candidate_interactions"] + r["direct_register_links"]},
            "Interaction has no trace")
    return {
        "scope": "Public WWAA v5.6. Review locators and proposed challenges only. No test or release result.",
        "attribution": "2026 ryade76, publishing as The Higher Intelligence Agency. Excerpts under CC BY 4.0. See REQUIREMENTS.md.",
        "source_manifest_sha256": PIN,
        "counts": counts,
        "charter_owners": inv["owners"],
        "interactions": candidates,
        "identifiers": records,
    }



def sort_label(label):
    family, number = label.split("-")
    # Keep fixture names apart from the three-digit COM and LOG requirements.
    return family, len(number) == 2 and family in {"COM", "LOG"}, int(number)


def index_bytes(trace):
    """One record per line keeps the JSON navigable with stable line references."""
    def compact(value):
        return json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True)

    lines = ["{"]
    offsets = {}
    for key in sorted(trace.keys() - {"identifiers", "interactions"}):
        lines.append(f'  "{key}": {compact(trace[key])},')
    for group in ("interactions", "identifiers"):
        lines.append(f'  "{group}": {{')
        entries = trace[group]
        order = sorted(entries, key=sort_label if group == "identifiers" else None)
        for pos, name in enumerate(order):
            suffix = "," if pos + 1 < len(order) else ""
            offsets[name] = len(lines) + 1
            lines.append(f'    "{name}": {compact(entries[name])}{suffix}')
        lines.append("  }," if group == "interactions" else "  }")
    payload = ("\n".join(lines + ["}"]) + "\n").encode("utf-8")
    insist(json.loads(payload) == trace, "Malformed JSON output")
    return payload, offsets


def report(trace, offsets):
    n = trace["counts"]
    records = trace["identifiers"]
    examples = ("CORE-02", "CORE-09", "CORE-47", "CORE-90", "CORE-95", "CORE-96", "CORE-97",
                "CORE-98", "CORE-99", "CORE-100", "CLS-013", "CLS-018", "CLS-021")
    examples += tuple(f"DEC-{i}" for i in range(215, 227))
    text = f"""# Where the published requirements come from

This review locates **{n['requirement_candidates']:,} requirement candidates** and
**{n['decisions']} decisions** in the [public v5.6 edition](../docs/v5.6/README.md).
The [source inventory](inventory.json) also contains **{n['fixture_only']} labels from test cases**.
The v5.6.2 master includes [proposed CORE-101](../docs/v5.6.2/wwaa-master-specification-v5.6.2.md#page-37a)
and [DEC-227 through DEC-230](../docs/v5.6.2/wwaa-master-specification-v5.6.2.md#page-42a).
These additions and the [liquidity requirements](../docs/v5.6.2/research/requirements.csv)
fall outside the v5.6 baseline totals.

| Relationship to the interaction register | Count |
|---|---:|
| Requirement candidate named explicitly by a register challenge | {n['direct_links']} |
| Requirement candidate with review routing only | {n['family_only']} |
| Appendix O test labels captured as identifiers | {n['fixture_only']} |
| Prior reconciliation decisions | {n['decisions']} |

The earlier count of {n['unlinked_including_fixtures']} identifiers without direct links includes the seven
test labels. A direct challenge can be adjacent, partial or unimplemented.
A suggested interaction is a place to investigate. Neither establishes that
a requirement passed a test. See the [coverage report](REPORT.md) for the
separate status of the actual interactions.

## Follow one record

Open [the trace index](requirements.json) and search for the exact identifier.
`source` points to the original chapter and folio. `line` is one-based in
that Markdown file. `section_key` identifies the published section.
`locator` distinguishes operative rows, paragraphs, headings, captions and
fixtures. Excerpts are shortened for navigation. Read the linked page for
the full conditions, exceptions and surrounding table or code.

The [charter](../docs/v5.6/00-shared-contracts.md#page-38) defines module
responsibilities. `contract_review_lead` proposes where to start using the
[Appendix P partition](../docs/v5.6/appendix-p-implementation-audit.md#page-554).
The actual enforcement authorities depend on the operation. In particular,
the charter owns the common rule while each service retains its own effects.

`direct_register_links` comes solely from [register.json](register.json).
`candidate_interactions` adds editorial routing for every CORE and DEC entry
and selected cross-family clauses. Follow these IDs into `interactions` for
the relying assumption, authority, commit boundary, adverse case, recovery
and proposed test references. Where only the family supplies a route, the
implementation mapping remains open. A fixture reference names a proposed
challenge even when no adapter exists.

## Source exceptions

- [Appendix O.3](../docs/v5.6/appendix-o-commerce-and-logistics-contracts.md#page-551)
  uses T-COM-01 to T-COM-04 and T-LOG-01 to T-LOG-03. The inventory matches
  the suffixes COM-01 to COM-04 and LOG-01 to LOG-03. They remain fixture-only.
  They cannot supply definitions for the three-digit requirement names.
- [LOG-005 and LOG-006](../docs/v5.6/26-logistics-and-custody.md#page-327)
  share a paragraph. Assigning which individual sentence belongs to which
  label needs an editorial decision.
- [SCA-005](../docs/v5.6/06-information-scarcity-and-supply.md#page-131)
  names the transition to HELD. Page 569 has a related constraint sketch.
  [CLR-010](../docs/v5.6/08-multilateral-obligation-clearing.md#page-148)
  names application of the clearing decision. Page 151 supplies an accounting
  equation. Both secondary locations remain visible beside the original
  inventory choice. CLR-006 has two verification examples on page 546.
- `other_occurrences` retains literal mentions and their page and line.
  A bare mention, a citation or a range endpoint is insufficient to identify
  a definition. The index does not infer individual mentions inside ranges.
  Decisions use the disposition cell because a row title can describe a
  rejected idea. A caption locates the accompanying block and can be
  illustrative.

## Family index

Links open the corresponding block of [machine records](requirements.json).
Direct counts refer to distinct identifiers explicitly named in challenges.
The two fixture groups are counted separately at the bottom.

| Family | Candidates | Direct | Review only |
|---|---:|---:|---:|"""
    lines = [text]
    blocks = defaultdict(list)
    for ident in sorted(records, key=sort_label):
        record = records[ident]
        family = ident.split("-")[0]
        group = family if record["category"] == "requirement candidate" else record["category"]
        blocks[group].append(ident)

    def link(group):
        labels = blocks[group]
        start, stop = offsets[labels[0]], offsets[labels[-1]]
        insist(stop - start + 1 == len(labels), f"Noncontiguous group {group}")
        return f"[{group}](requirements.json#L{start}-L{stop})"

    # Fixture suffixes occur next to their actual families in the file.
    for group in sorted(blocks.keys() - {"fixture-only", "decision"}):
        labels = blocks[group]
        direct = sum(bool(records[k]["direct_register_links"]) for k in labels)
        lines.append(f"| {link(group)} | {len(labels)} | {direct} | {len(labels)-direct} |")
    lines.extend(["", f"Additional records include {len(blocks['decision'])} entries in the "
                  f"{link('decision')} register and the following fixture suffixes.", ""])
    for family in ("COM", "LOG"):
        labels = [k for k in blocks["fixture-only"] if k.startswith(family + "-")]
        a, b = labels[0], labels[-1]
        lines.append(f"- [{a} through {b}](requirements.json#L{offsets[a]}-L{offsets[b]})")
    lines.extend(["", "## Selected cross-references", "",
                  "Use the register column for explicit challenges. The review column gives",
                  "additional leads under the common CMP prefix and 001 suffix.", "",
                  "| Clause | Source | Register | Review |", "|---|---|---|---|"])
    for label in examples:
        r = records[label]
        def topics(k):
            return ", ".join(x[4:-4] for x in r[k]) or "None"
        lines.append(f"| [{label}](requirements.json#L{offsets[label]}) | "
                     f"[{r['section_key']}]({r['source']}) | {topics('direct_register_links')} | "
                     f"{topics('candidate_interactions')} |")
    lines.extend(["", """## Reproduce

From the repository root, use Python 3.9 or later. No dependencies or network
access are required.

```sh
python3 -B composition/trace_requirements.py
python3 -B composition/trace_requirements.py --check
```

The checker validates the source manifest and chapter hashes, page and
identifier inventory, declaration choices, reviewer and interaction links,
record counts and both generated artifacts. It rejects stale files without
rewriting them. Human review is still required for meaning, assumptions,
actual ownership and implementation coverage.

Original manuscript © 2026 ryade76, publishing as The Higher Intelligence
Agency. [CC BY 4.0](../LICENSE) covers the cited text. Formatting and excerpts
have been shortened for this locator. See the [repository terms](../README.md#licence).
"""])
    return "\n".join(lines).encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare both generated files without writing")
    args = parser.parse_args()
    inv = json.loads((HERE / "inventory.json").read_text(encoding="utf-8"))
    register = json.loads((HERE / "register.json").read_text(encoding="utf-8"))
    trace = build(inv, register)
    payload, offsets = index_bytes(trace)
    artifacts = {"requirements.json": payload, "REQUIREMENTS.md": report(trace, offsets)}
    for name, data in artifacts.items():
        target = HERE / name
        if args.check:
            if not target.is_file() or target.read_bytes() != data:
                parser.error(f"{name} missing or stale. Run python3 -B composition/trace_requirements.py")
        else:
            target.write_bytes(data)
    print("Published manuscript trace:", json.dumps(trace["counts"], sort_keys=True))


if __name__ == "__main__":
    main()
