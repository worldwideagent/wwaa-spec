"""Generate and run the optional CORE-104 inference discovery trial offline."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


SUITE = Path(__file__).resolve().parents[1]
DOCS = SUITE.parents[1] / "docs/proposals/service-discovery"
PROFILE = "WWAP-SERVICE/0.1"
SERVICE, SETTLER = "demo:service", "demo:settlement"
RAIL = dict(rail_id="demo:member-book", asset_id="MEMBER-CREDIT", exponent=6,
            proof_policy="book-v1", finality="booked")
OPS = ["reserve", "status", "reconcile", "refund"]
NOW = 1900000000
TEXT = "inference.text.generate"
RESERVE = "compute.capacity.reserve"
RELEASE = "compute.capacity.release"
STATUS = "compute.capacity.status"


def offer(capability):
    settlement = capability == "payment.settle"
    inference = capability == TEXT
    role = "settlement" if settlement else "service"
    kind = "inference" if inference else "settlement" if settlement else "capacity"
    effect = "settle" if settlement else "observe" if capability == STATUS else "execute"
    rail = dict(RAIL, operations=OPS, allowed_issuers=[] if settlement else [SETTLER])
    return dict(profile=PROFILE, issuer=SETTLER if settlement else SERVICE,
                role=role, capability=capability, release="model-a:r1" if inference else "v1",
                audience="demo", sequence=1, expires=2000000000, transport="HTTPS",
                endpoint=f"https://{role}.example/api", terms=kind+"-terms-v1",
                proof=kind+"-proof-v1", effect=effect, sponsored=False, rails=[rail])


def ingest(body):
    key = "settlement_a" if body["role"] == "settlement" else "service_a"
    return {"ingest": {"$sign": {"body": json.dumps(body), "key": key}}, "source": "local"}


def withdraw(body):
    return {k: body[k] for k in ("profile", "issuer", "role", "capability", "audience")} | {
        "sequence": 2, "withdrawn": True}


def cases(keys):
    """The expected outcomes follow PROFILE.md, independently of either program."""
    text = (DOCS / "PROFILE.md").read_text(encoding="utf-8")
    records = []

    def add(name, kind, section, quote, op, inputs, expected):
        if quote not in text:
            raise ValueError(f"Recheck PROFILE.md for {name}")
        records.append(dict(id="INF-"+name, kind=kind, clause="PROFILE.md section "+section,
                            quote=quote, op=op, input=inputs, expect=expected))

    trust = [dict(issuer=issuer, public_key=keys[role+"_a"]["public_key"],
                  roles=[role], audiences=["demo"])
             for issuer, role in [(SERVICE, "service"), (SETTLER, "settlement")]]
    job, reserve, release, status, book = map(offer, [TEXT, RESERVE, RELEASE, STATUS, "payment.settle"])
    all_services = [job, reserve, release, status]
    hard = "Apply every hard requirement before ranking and before truncation."
    paid = "Its operations contain every operation that the service rail and the need name."
    old = "A lower sequence than the held one is stale. Nothing changes."

    def search(name, need, bodies, quote=hard, *, found=False, complete=True, **overrides):
        query = {k: need[k] for k in ("role", "capability", "audience", "effect", "release", "terms", "proof")}
        query.update(RAIL, paid="paid", operations=OPS, issuers=[SERVICE], settlers=[SETTLER])
        query.update(overrides)
        candidate = dict(issuer=SERVICE, sequence=need["sequence"], release=need["release"],
                         settler=SETTLER, settler_sequence=1, rail=RAIL, sponsored=False)
        value = dict(candidates=[candidate] if found else [], complete=complete)
        inputs = dict(now=NOW, trust=trust, steps=list(map(ingest, bodies)), query=query)
        kind = "unresolved" if not complete else "positive" if found else "negative"
        add(name, kind, "2" if quote == old else "3", quote, "directory.run",
            inputs, dict(status="ok", value=value))

    for name, body in zip(["TEXT", "RESERVE", "RELEASE", "STATUS"], all_services):
        search(name, body, [*all_services, book], paid, found=True)
    search("NO-RESERVE", reserve, [job, book])
    search("NO-RELEASE", release, [reserve, status, book])
    search("OBSERVE-ONLY", reserve, [reserve | dict(effect="observe"), book])
    search("NO-SETTLER", job, [job], "A paid candidate joins one rail of the service or adapter with one rail of a settlement offer for the same audience.")
    search("NO-REFUND", job, [job, book | dict(rails=[book["rails"][0] | dict(operations=OPS[:-1])])], paid)
    search("WRONG-ASSET", job, [job, book], asset_id="KNC-GENESIS")
    search("WRONG-PRECISION", job, [job, book], exponent=2)
    search("FREE", job, [job | dict(rails=[]), book],
           "An offer with an empty rail list is a free candidate.")
    search("OTHER-PROVIDER", job, [job, book], issuers=["demo:other"])
    search("STALE-PROOF", job, [job, book], proof="inference-proof-v0")
    search("NEW-MODEL", job, [job, book, job | dict(sequence=2, release="model-a:r2")])
    changed = job | dict(sequence=2, terms="different-route-v2")
    search("NO-FALLBACK", job, [job, book, changed, job], old)
    search("NEW-TERMS", changed, [job, book, changed, job], old, found=True)
    search("RESERVE-WITHDRAWN", reserve, [book, reserve, withdraw(reserve), reserve], old)
    search("RELEASE-REMAINS", release, [book, reserve, release, withdraw(reserve)], found=True)
    search("CONFLICT", job, [job, book, job | dict(terms="different-route-v2")],
           "A known conflict, a failed source, a refused key or an authentic newer record that the reader cannot use makes an answer incomplete when it could hide a candidate.",
           complete=False)

    for name, body in [("EXTRA-FIELD", job | dict(fallback=True)),
                       ("NO-STATUS", book | dict(rails=[book["rails"][0] | dict(operations=["reconcile"])]))]:
        quote = ("A body, a withdrawal and a rail with a member that this profile does not name MUST be refused."
                 if name == "EXTRA-FIELD" else "`operations` MUST contain `status` and `reconcile`.")
        add(name, "negative", "2", quote, "offer.check", {"raw": json.dumps(body)},
            {"status": "refused", "class": ["MALFORMED"]})

    # Restricted to ASCII keys and safe integers here, so this encoding is canonical.
    body = {k: v for k, v in job.items() if k not in ("sequence", "expires")}
    data = json.dumps([body, RAIL], sort_keys=True, separators=(",", ":")).encode("ascii")
    digest = hashlib.sha256(b"WWAP-SERVICE/0.1/basis\x00" + data).hexdigest()
    subject = dict(issuer=SERVICE, role="service", capability=TEXT,
                   release=job["release"], basis="sha256:"+digest)
    row = dict(subject=subject, observer="demo:observer", scope="trial", authority=SETTLER,
               operation="job-1", unit="result-1", series="MEMBER-CREDIT", revision="r1",
               corrects=None, observed=NOW-2, mature=NOW-1, expires=NOW+3600, outcome="useful",
               independent=True, disputed=False, payment_disputed=False, funding="other",
               funder="demo:member", net="29500", final=True)
    for name, independent in [("CREDIT", True), ("RECEIPT-ONLY", False)]:
        one = row | dict(independent=independent)
        inputs = dict(observer=row["observer"], scope=row["scope"], now=NOW, rows=[one, one])
        expected = dict(subject=subject, useful=int(independent), adverse=0, unknown=int(not independent),
                        expired=0, funders=0, net="0")
        add(name, "positive" if independent else "unresolved", "4",
            "An outcome that is disputed or was not checked independently counts as unknown, also when it is adverse.",
            "evidence.assess", inputs, dict(status="ok", value=[expected]))
    return records


def observations():
    """Reproduce all three controls, then vary every field in isolation."""
    vector = json.loads((DOCS / "inference-vectors.json").read_text(encoding="utf-8"))["inference"]
    comparison = (DOCS / "CONFORMANCE.md").read_text(encoding="utf-8")
    examples = vector["examples"]
    expected = {item["field"]: item["expected"] for item in vector["required"]}
    if expected != examples["MATCH"] or expected["debited_microcredits"] != 29500:
        raise ValueError("Review the inference observations and the economic example together.")

    def control(name, facts, result):
        kind, quote = {
            "MATCH": ("positive", "Otherwise the result is `MATCH`."),
            "CONTRADICTION": ("negative", "One established field that differs from the expected value gives `CONTRADICTION`"),
            "INCONCLUSIVE": ("unresolved", "Otherwise a missing field gives `INCONCLUSIVE`."),
            "MALFORMED": ("negative", "Any other field, or a value of another JSON type than the expected one, MUST be refused as malformed."),
        }[result]
        if quote not in comparison:
            raise ValueError("Recheck CONFORMANCE.md for "+name)
        answer = ({"status": "refused", "class": ["MALFORMED"]} if result == "MALFORMED"
                  else dict(status="ok", value=dict(result=result)))
        return dict(id="INF-CASE-"+name, kind=kind, clause="CONFORMANCE.md comparison rule",
                    quote=quote, op="case.evaluate", input=dict(slug="inference", facts=facts),
                    expect=answer)

    for result in ("MATCH", "CONTRADICTION", "INCONCLUSIVE"):
        yield control(result, examples[result], result)
    for field, value in expected.items():
        label = field.upper().replace("_", "-")
        different = (not value if type(value) is bool else value+1 if type(value) is int else value+"-other")
        yield control(label+"-CHANGE", expected | {field: different}, "CONTRADICTION")
        yield control(label+"-GAP", expected | {field: None}, "INCONCLUSIVE")
    yield control("MIXED", expected | dict(debits_through_retry=2, useful_result=None), "CONTRADICTION")
    yield control("WRONG-TYPE", expected | dict(leases_granted=True), "MALFORMED")
    yield control("EXTRA", expected | dict(unrecognized=True), "MALFORMED")


def augmented_digest(section, field, files):
    """Bind the base runner's digest and the files specific to this add-on."""
    base = section[field]
    if not base:
        raise ValueError("The base suite needs its full specification checkout.")
    section["base_"+field] = base
    section["additional_files"] = {
        path.relative_to(SUITE.parents[1]).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in files
    }
    manifest = [base, section["additional_files"]]
    data = json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode("ascii")
    section[field] = "sha256:" + hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--impl", action="append", default=[], metavar="NAME=COMMAND")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--revision")
    parser.add_argument("--export", type=Path, help="Write inputs to a new folder")
    args = parser.parse_args()
    names = {item.split("=", 1)[0].strip() for item in args.impl}
    if len(names) != len(args.impl):
        parser.error("Each driver needs its own name.")
    if not names and (not args.export or args.out or args.revision):
        parser.error("Use --export alone or give --impl, --out and --revision.")
    if names and not (args.out and args.revision):
        parser.error("Running drivers requires --out and --revision.")

    with tempfile.TemporaryDirectory() as directory:
        folder = Path(directory)
        shutil.copyfile(SUITE / "fixtures/KEYS.json", folder / "KEYS.json")
        inputs = cases(json.loads((folder / "KEYS.json").read_text())["keys"])
        inputs.extend(observations())
        pack = dict(schema="WWAA-IMPL-FIXTURES/0.1", profile=PROFILE, cases=inputs)
        (folder / "cases.json").write_text(json.dumps(pack, indent=2)+"\n", encoding="utf-8")
        if args.export:
            shutil.copytree(folder, args.export)
        if not names:
            return 0
        cmd = [sys.executable, "-B", SUITE / "runners/run.py", "--fixtures", folder,
               "--signer", "all", "--expect-open", "0", "--out", folder / "result.json",
               "--revision", args.revision]
        for item in args.impl:
            cmd.extend(["--impl", item])
        code = subprocess.run(cmd).returncode
        if not (folder / "result.json").is_file():
            return code or 1
        result = json.loads((folder / "result.json").read_text(encoding="utf-8"))
        augmented_digest(result["specification"], "digest",
                         [DOCS / "INFERENCE.md", DOCS / "inference-vectors.json"])
        augmented_digest(result["examiner"], "tool_digest", [Path(__file__).resolve()])
        result["examiner"]["tool"] = "conformance/independent-implementation/inference/examine.py"
        result["limits"].append("Discovery and synthetic observations only. No compute, billing or operators examined.")
        count = len(names)
        signed = sum(case["op"] == "directory.run" for case in inputs)
        expected = signed * count**2 + (len(inputs)-signed) * count
        handovers = signed * count**2 * (count-1)
        if (set(result["inputs"]["signers"]) != names
                or result["summary"]["pass"] != expected
                or result["summary"]["handover_pass"] != handovers):
            print("Incomplete examination. Check signers, outcomes and handovers.", file=sys.stderr)
            code = 1
        if count == 1:
            warning = "Single implementation only. No independent exchange or handover examined."
            print(warning)
            result["limits"].append(warning)
        result["summary"]["exit_code"] = code
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
        print(f"Inference report written to {args.out}")
        return code


if __name__ == "__main__":
    sys.exit(main())
