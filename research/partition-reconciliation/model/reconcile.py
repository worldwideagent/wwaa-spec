"""Offline reference transition system. Synthetic integer atoms, no transport or keys.

One Book is one serializable resource owner. Every mutation in apply is a
single abstract transition. An external monotone witness is modeled explicitly.
The code cannot post to WWAA. An upstream verifier supplies all trust decisions.
"""
from copy import deepcopy
from dataclasses import dataclass, field
import json


class Refusal(ValueError):
    pass


def need(check, reason):
    if not check:
        raise Refusal(reason)


def atoms(n):
    need(type(n) is int and 0 < n <= 2**63 - 1, "invalid amount")
    return n


def compare(original, proposed, *, terms_allow, rule_same, evidence_complete):
    """Proposal only. No mutation. Separate execution costs and external awards."""
    need(all((terms_allow, rule_same, evidence_complete)), "comparison blocked")
    for row in (original, proposed):
        need(all(type(v) is int and 0 <= v < 2**63 for v in row.values()), "bad units")
    need(sum(original.values()) == sum(proposed.values()), "different pool")
    return {k: proposed.get(k, 0) - original.get(k, 0)
            for k in sorted(original.keys() | proposed.keys())}


def evaluate(*, time, expires, accepted, mandate, known, fresh_required,
             fresh, effective_revocation=False, clock_uncertain=False):
    """Use-specific scoped evidence only. 'known' means the required data exists."""
    if not known or clock_uncertain or (fresh_required and not fresh):
        return "INDETERMINATE"
    if not (accepted and mandate) or time >= expires or effective_revocation:
        return "DENY"
    return "ALLOW"


def panel(first, appeal, eligible, required, *, notice, evidence, recognized):
    """Known common controllers are not distinct seats. Unknowns fail closed."""
    if not recognized:
        return "UNRECOGNIZED"
    if not (notice and evidence):
        return "INCONCLUSIVE"
    a, b = ([eligible.get(k) for k in seats] for seats in (first, appeal))
    if (not required or min(len(a), len(b)) < required or None in a+b
            or len(set(a+b)) != len(a+b)):
        return "RESELECT_OR_ESCALATE"
    return "REVIEW_ELIGIBLE"


@dataclass
class Book:
    identity: str
    face: int
    owner: str
    asset: str
    authorized: dict  # fixture of pre-verified per-slice decisions
    generation: int = 0
    free: dict = field(default_factory=dict)
    in_flight: dict = field(default_factory=dict)
    paid: dict = field(default_factory=dict)
    remedies: set = field(default_factory=set)
    history: dict = field(default_factory=dict)
    terminal: dict = field(default_factory=dict)

    def __post_init__(self):
        self.free = {self.owner: atoms(self.face)}

    def check(self):
        amounts = [*self.free.values(), *self.paid.values(),
                   *(n for who, n, route in self.in_flight.values())]
        need(all(type(n) is int and n >= 0 for n in amounts), "negative balance")
        need(sum(amounts) == self.face, "lost funding")

    def apply(self, op, action, payload, *, expected, witness):
        # The witness models a serialized, independently recoverable source cut.
        # A copied witness or two unfenced writers would invalidate this premise.
        need(witness == self.generation, "writer fenced")
        key = json.dumps([self.identity, self.asset, action, payload], sort_keys=True)
        if op in self.history:
            prior, result = self.history[op]
            need(prior == key, "conflicting operation bytes")
            return result
        need(expected == self.generation, "stale version")
        after = deepcopy(self)
        result = after._next(op, action, payload)
        after.generation += 1
        after.history[op] = (key, result)
        after.check()
        self.__dict__.update(after.__dict__)
        return result

    def _next(self, op, action, args):
        if action == "reserve":
            who, qty, route = args
            n = atoms(qty)
            need(route in ("DIRECT", "IBC", "CLEAR"), "unexpected route")
            need(self.free.get(who, 0) >= n, "slice unavailable")
            self.free[who] -= n
            self.in_flight[op] = (who, n, route)
            return "PREPARED"
        if action == "remap":
            case, old, new, qty = args
            n = atoms(qty)
            need(case not in self.remedies, "decision already applied")
            need(self.authorized.get(case) == (self.identity, old, new, n, self.asset),
                 "no exact disposition")
            need(self.free.get(old, 0) >= n, "no free unpaid amount")
            self.free[old] -= n
            self.free[new] = self.free.get(new, 0) + n
            self.remedies.add(case)
            return "REASSIGNED"
        if action == "resolve":
            ref, route, decision = args
            if ref in self.terminal:
                need(self.terminal[ref] == (route, decision), "contradictory owner result")
                return "ALREADY_RECORDED"
            need(ref in self.in_flight, "missing predecessor")
            who, n, expected_route = self.in_flight[ref]
            need(route == expected_route, "wrong route")
            if decision in ("ACK", "UNKNOWN", "TIMEOUT"):
                return "IN_DOUBT"
            need(decision in ("FINAL", "FENCED_NONEXECUTION"), "owner proof required")
            del self.in_flight[ref]
            self.terminal[ref] = (route, decision)
            dest = self.paid if decision == "FINAL" else self.free
            dest[who] = dest.get(who, 0) + n
            return decision
        raise Refusal("non-executable record")


def act(book, op, action, args):
    return book.apply(op, action, args, expected=book.generation, witness=book.generation)


def fund(award, sources):
    """Separate authorized loss account. Sources are disjoint free units only."""
    remaining, applied = atoms(award), {}
    for ref, n in sources:
        need(ref not in applied, "duplicate recovery source")
        applied[ref] = min(remaining, atoms(n))
        remaining -= applied[ref]
    return {"authorized": award, "funded_by": applied,
            "funded": award-remaining, "unfunded": remaining}


def eligible_net(a, b):
    # Admission only. There is no automatic discharge here.
    return (a["asset"] == b["asset"] and a["unit"] == b["unit"]
            and a["domain"] == b["domain"] and a["debtor"] == b["creditor"]
            and b["debtor"] == a["creditor"] and
            all(r["consent"] and r["mature"] and r["free"] and r["recognized"]
                for r in (a,b)))


def run(data):
    result = {}
    t = data["partition"]
    result["years"] = t["years"]
    result["known_then"] = t["old"]
    result["known_now"] = t["new"]
    result["unqualified_path"] = "BLOCKED" if t["old"] in t["withdrawals"] else "REVIEW"
    result["alternate_path"] = "NEW_REVISION_REVIEW" if t["alternate"] else "STALE"
    result["future_quote"] = evaluate(time=t["years"]*365, expires=t["grant_days"],
                                      accepted=True, mandate=True, known=True,
                                      fresh_required=True, fresh=False)
    before, after = data["original"], data["proposed"]
    result["delta_if_authorized"] = compare(before, after, terms_allow=True,
                                            rule_same=True, evidence_complete=True)
    m = data["slice"]
    auth = {m["disposition"]: (m["id"],"C","D",m["free"],m["asset"])}
    b = Book(m["id"], before["C"], "C", m["asset"], auth)
    for op, action, args in data["ordered_events"]:
        act(b, op, action, args)
    result["during_outage"] = {"free":dict(b.free), "in_flight": dict(b.in_flight),
                                "paid":dict(b.paid)}
    # Preserve both counterfactual outcomes. A separate liability never
    # arises by arithmetic. Here a distinct accepted decision is stipulated.
    for outcome, due in data["adjudicated_if"].items():
        fork = deepcopy(b)
        act(fork, "rail-result", "resolve", ["send2","IBC",outcome])
        if outcome == "FENCED_NONEXECUTION":
            fork.authorized["case-2"] = (m["id"],"C","D",m["pending"],m["asset"])
            act(fork, "amend-2", "remap", ["case-2","C","D",m["pending"]])
        result[outcome] = {"paid":fork.paid, "payable":fork.free,
                           "separate_award":fund(due, data["recovery"])}
    return result


if __name__ == "__main__":
    import pathlib
    path = pathlib.Path(__file__).with_name("scenario.json")
    print(json.dumps(run(json.loads(path.read_text())), sort_keys=True, indent=2))
