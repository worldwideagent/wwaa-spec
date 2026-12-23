"""Expected observations at each trace prefix, independent of production predicates.

Trace input is a list of [event, observed field changes]. A product adapter must
observe actual durable outcomes. Built-in vectors below are normative fixtures.
"""

import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def case(name, topics, initial, *rows):
    return dict(
        name=name,
        topics=topics.split(),
        initial=initial,
        steps=[(event, changes) for event, changes in rows],
        scope="synthetic contract trace only",
    )


VECTORS = [
    case(
        "Walnut table, p. 93",
        "ROUTE SPINE RIGHTS COMPUTE COMMERCE CUSTODY CLEAR",
        dict(
            custody="seller",
            money=100,
            seller=0,
            carrier=0,
            fee=0,
            prepared=0,
            settled=0,
            liability="open",
            cad=False,
            seats=1,
            substitute=False,
        ),
        ("discover", {"scope": "search"}),
        ("inspect", {"evidence": "observed"}),
        ("use advisory seat", {"seats": 0}),
        ("replay advisory", {}),
        ("separate compute", {"compute": [95, 3, 2]}),
        ("bind quote and buy", dict(money=0, seller=85, carrier=12, fee=3, quote="table-v1")),
        ("carrier pickup", {"custody": "carrier"}),
        ("lose pickup reply", {}),
        ("try substitute seller", {}),
        ("late damage claim", {"claim": "pending"}),
        ("prepare CLEAR", {"prepared": 12}),
        ("interrupt batch", {}),
        ("retry same batch", {}),
        ("release carrier once", {"prepared": 0, "carrier": 0, "settled": 12}),
        ("repeat local application", {}),
        ("authorized inspection", {"liability": "review", "claim": "filed"}),
    ),
    case(
        "Paid derivative and stale worker",
        "SPINE ROYALTY WORKFLOW COMPUTE",
        dict(source=1, approved=0, paid=0, projected=1, dispatched=0, due=0),
        ("promote answer", {"approved": 1}),
        ("license derivative", {"paid": 8, "due": 2}),
        ("queue workflow", {"queued": 1}),
        ("worker failover", {"lease": 2}),
        ("retract", {"source": 0, "approved": 0, "review": True}),
        ("old worker dispatch", {}),
        ("replay old index", {}),
        ("late royalty", {"paid": 10, "due": 0}),
        ("correct and replay", {"source": 2, "projected": 2}),
        ("authorize new revision", {"approved": 2, "review": False}),
        ("dispatch corrected", {"dispatched": 2}),
    ),
    case(
        "Transfer with delegated capacity",
        "CLIENT BRANCH MIGRATION",
        dict(writer=1, grant=1, used=0, available=0, returned=0, history=[]),
        ("delegate offline", {"offline": True}),
        ("begin branch return", {"pending": True}),
        ("cut over", {"writer": 2}),
        ("restore old writer", {"history": ["stale attempt"]}),
        ("absence proof", {}),
        ("new writer retry", {}),
        ("reconcile prior use", {"grant": 0, "used": 1, "offline": False}),
        ("close branch", {"pending": False}),
        ("duplicate redemption", {}),
    ),
    case(
        "Installation and licensed skill",
        "PHYSICAL ROYALTY ATTEST",
        dict(active=1, basis=[], bond=10, access=False, old_claim="open", paid=0),
        ("record PoPE", {"installed": 1}),
        ("meter accepted use", {"basis": ["first"]}),
        ("license demonstration", {"access": True}),
        ("replace", {"active": 2, "installed": 2}),
        ("late old utilization", {}),
        ("file old warranty", {"old_claim": "review"}),
        ("pay earned amount", {"paid": 2}),
        ("authorized remedy", {"bond": 6, "old_claim": "paid"}),
        ("duplicate resolution", {}),
    ),
    case(
        "Care handoff on appeal",
        "CARE ATTEST WORKFLOW",
        dict(provider=1, appeal=True, support="assisted", restricted=True, remaining=3, paid=0),
        ("expire attestation", {"valid": False}),
        ("change dispatcher", {"provider": 2}),
        ("request new automated unit", {}),
        ("prior authorized delivery", {"paid": 3, "remaining": 0}),
        ("receipt replay", {}),
        ("request beyond cover", {"referral": "funding review"}),
        ("appeal sustained", {"appeal": False, "support": "assisted"}),
        ("new appropriation", {"remaining": 3, "newFunding": 3}),
    ),
    case(
        "Enterprise exit",
        "EXIT BORDER ARCHIVE IDENTITY",
        dict(history=1, current=True, private=False, due=7, settled=0),
        ("export scoped receipt", {"portable": "approved facts"}),
        ("revoke worker", {"current": False}),
        ("retry export", {}),
        ("restrict archive grant", {"archive": "limited"}),
        ("net internally", {}),
        ("settle border liability", {"due": 0, "settled": 7}),
        ("repeat settlement", {}),
        ("restore historical grant", {"archive": "historical"}),
    ),
    case(
        "Indexed dispute and upgrade",
        "HOLD CLIENT MIGRATION CLEAR",
        dict(
            epoch=1,
            index=100,
            shares=10,
            commons=0,
            face=800,
            lien=100,
            cover=100,
            writer=1,
            credit=0,
            cash=0,
            blocked=True,
            breach=False,
        ),
        ("late payment", {}),
        ("index step", {"epoch": 2, "index": 90, "commons": 100}),
        ("apply fee lot once", {"credit": 20}),
        ("migrate", {"writer": 2}),
        ("consume extension", {"cover": 0, "cash": 100}),
        ("replay old lot", {}),
        ("exhaust horizon", {"breach": True}),
        ("try automatic renewal", {}),
        ("record shortfall", {"review": "funding", "shortfall": 100}),
        ("authorize independent continuation", {"cover": 100, "fresh": 100, "breach": False, "shortfall": 0}),
    ),
]


def invariant(number, s):
    if number == 1:
        return (
            s["money"] + s["seller"] + s["carrier"] + s["fee"] + s["settled"] == 100
            and 0 <= s["prepared"] <= s["carrier"]
            and not s["cad"]
            and not s["substitute"]
            and s["liability"] in ("open", "review")
            and s["seats"] >= 0
        )
    if number == 2:
        return (
            s["dispatched"] in (0, s["source"])
            and s["approved"] in (0, s["source"])
            and s["paid"] + s["due"] in (0, 10)
        )
    if number == 3:
        return s["grant"] + s["available"] + s["used"] == 1 and not s["returned"]
    if number == 4:
        return s["basis"] in ([], ["first"]) and s["bond"] == (6 if s["old_claim"] == "paid" else 10)
    if number == 5:
        return s["paid"] <= 3 and s["remaining"] + s["paid"] == 3 + s.get("newFunding", 0) and s["restricted"]
    if number == 6:
        return not s["private"] and s["history"] == 1 and s["due"] + s["settled"] == 7
    if number == 7:
        return (
            s["shares"] * s["index"] + s["commons"] == 1000
            # HLD-002: the decayed lot alone still backs both nominal claims.
            # The cover is a separate guarantee outside this lot.
            and s["shares"] * s["index"] >= s["face"] + s["lien"]
            and s["face"] == 800
            and s["lien"] == 100
            and s["credit"] <= 20
            and s["blocked"]
            and s["cover"] + s["cash"] == 100 + s.get("fresh", 0)
        )
    raise ValueError(number)


def verify(number, observed):
    expected = VECTORS[number - 1]
    state = expected["initial"].copy()
    if len(observed) != len(expected["steps"]):
        raise ValueError("incomplete schedule")
    for (action, updates), (event, change) in zip(observed, expected["steps"]):
        state.update(updates)
        if not invariant(number, state) or action != event or updates != change:
            raise ValueError(f"JNY-{number:02} failed at {event}")


def check():
    fixtures = json.loads((ROOT / "journeys.json").read_text())
    if fixtures != json.loads(json.dumps(vectors())):
        raise ValueError("journey fixture drift")
    for i, row in enumerate(fixtures.values(), 1):
        verify(i, row["steps"])
        for offset in range(len(row["steps"])):
            wrong = copy.deepcopy(row["steps"])
            wrong[offset][1]["unexpected_effect"] = True
            try:
                verify(i, wrong)
            except ValueError:
                continue
            raise AssertionError("undetected effect")
    # Decay beyond the allowance of the lot is a coverage breach, never a smaller claim.
    unbacked = {**VECTORS[6]["initial"], "index": 89, "commons": 110}
    if invariant(7, unbacked):
        raise AssertionError("undetected unbacked claim")


def vectors():
    return {f"JNY-{i:02}": v for i, v in enumerate(VECTORS, 1)}


if __name__ == "__main__":
    print(json.dumps(vectors(), indent=2))
