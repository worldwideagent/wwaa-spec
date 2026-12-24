"""Offline conformance oracle. Inputs are pre-verified facts, never raw wire authority.

All times are integer ticks on one trusted fixture clock. One book represents
one pre-funded, pre-adjudicated loss group at its sole serialized owner.
"""
from dataclasses import dataclass, field
import json
from pathlib import Path

EXAMPLE = Path(__file__).resolve().parents[1] / "docs/proposals/uncertainty/booking.json"
REQUIRED = {"order": "CLOSED_UNUSED", "inventory": "RELEASED",
            "payment": "FENCED_UNUSED", "delegation": "NO_ACTIVE_CHILD"}


def check(ok, error):
    if not ok:
        raise ValueError(error)


def count(n):
    return type(n) is int and 0 <= n < 2**63


def name(s):
    return type(s) is str and bool(s) and s == s.strip()


def pairs(items):
    result = {}
    for k, v in items:
        check(k not in result, "duplicate field")
        result[k] = v
    return result


def contract(text):
    """Closed example grammar. A real receiver selects trusted terms independently."""
    p = json.loads(text, object_pairs_hook=pairs)
    labels = "operation terms scope loss_group asset reviewer escalation".split()
    units = ("exponent evidence_max_age next_check review_start review_end "
             "review_cost_cap appeal_end appeal_cost_cap temporary_hold_cap loss_cap "
             "funded_cover").split()
    check(type(p) is dict and set(p) == set(labels + units +
          "profile effect required preserve on_unknown choice".split()), "contract keys")
    check(all(name(p[k]) for k in labels) and all(count(p[k]) for k in units), "type")
    check(p["profile"] == "WWAA-UNCERTAINTY/0.1-draft" and p["effect"] == "replace"
          and p["required"] == REQUIRED and p["on_unknown"] == "WITHHOLD_DEPENDENT_ACTION"
          and p["preserve"] == ["lookup", "appeal", "independent-care"], "unsafe scope")
    check(0 < p["next_check"] <= p["evidence_max_age"]
          and p["review_start"] < p["review_end"] < p["appeal_end"]
          and p["appeal_cost_cap"] > 0
          and p["temporary_hold_cap"] <= p["loss_cap"]
          and p["funded_cover"] <= p["loss_cap"], "bounds")
    choice(p["choice"])
    return p


def reserve(grants, used, grant, units):
    """Count units against every grant from the actor up to the root, or against none.

    grants: name -> (parent or None, limit, current). The owner of the limits runs
    this in one step. Returns the new counts.
    """
    check(count(units) and units, "units")
    chain, step = [], grant
    while step is not None:
        check(step in grants and step not in chain, "unknown or circular delegation")
        parent, limit, current = grants[step]
        check(current is True, "authority of " + step)
        check(used.get(step, 0) + units <= limit, "limit of " + step)
        chain.append(step)
        step = parent
    return {**used, **{k: used.get(k, 0) + units for k in chain}}


@dataclass(frozen=True)
class Evidence:
    owner: str
    status: str
    scope: tuple
    observed: int
    current: bool = False


def binding(p):
    # Bind the full normalized fixture, including all negotiated procedures.
    # A deployed profile must instead use its negotiated immutable term encoding.
    return (p["operation"], p["terms"], p["scope"], p["effect"],
            json.dumps(p, sort_keys=True, separators=(",", ":"), allow_nan=False))


def gate(required, scope, records, now):
    """Classify each required dependency, preserving simultaneous blockers."""
    check(count(now), "clock")
    records = tuple(records)
    blocked = {}
    for key, (wanted, age) in required.items():
        items = [r for r in records if r.owner == key and r.scope == scope]
        reasons = set()
        if not items:
            reasons.add("MISSING")
        if any(r.current is not True for r in items):
            reasons.add("UNVERIFIED")
        if any(not count(r.observed) or not 0 <= now - r.observed <= age for r in items):
            reasons.add("STALE_OR_CLOCK")
        statuses = {r.status for r in items if name(r.status)}
        if any(not name(r.status) for r in items):
            reasons.add("MALFORMED")
        if len(statuses) > 1:
            reasons.add("CONFLICT")
        if statuses and statuses != {wanted}:
            reasons.add("UNSATISFIED")
        if reasons:
            blocked[key] = sorted(reasons)
    check(bool(required), "empty plan")
    return blocked


def replacement_blockers(p, records, now):
    return gate({k: (s, p["evidence_max_age"]) for k, s in p["required"].items()},
                binding(p), records, now)


@dataclass
class LossBook:
    """Finite review window and remedy reservations. No spend or revocation API.

    An authenticated external credit is a fact even if it exceeds the cap.
    A pending route remains live until its own owner proves its final state.
    """
    plan: dict
    epoch: int
    spent: dict = field(default_factory=dict)  # (review or appeal, party): units
    held: int = 0
    draws: dict = field(default_factory=dict)
    credits: dict = field(default_factory=dict)
    history: dict = field(default_factory=dict)

    def __post_init__(self):
        check(count(self.epoch), "epoch")
        self.plan = contract(json.dumps(self.plan))
        self.clock = self.plan["review_start"]

    @property
    def review_cost(self):
        return sum(self.spent.values())

    def position(self):
        pending = sum(n for n, state in self.draws.values() if state == "UNKNOWN")
        paid = sum(n for n, state in self.draws.values() if state == "PAID")
        received = paid + sum(self.credits.values())
        remaining = self.plan["loss_cap"] - received
        return dict(pending=pending, received=received, excess=max(0, -remaining),
                    at_risk=max(0, pending - max(0, remaining)),
                    available=max(0, min(remaining, self.plan["funded_cover"] - paid) - pending))

    def apply(self, event, action, ref, units, *, tick, epoch, group, approved, party=None):
        """External calls and proofs are abstracted. Event and ref are owner IDs.
        The caller has already resolved aliases and checked the exact plan and asset.
        Reviews and appeals name the party that asks. Each party has its own budget for
        both, so no party can use up the appeal of another one.
        """
        p = self.plan
        check(approved is True and group == p["loss_group"], "no authority for this loss")
        check(count(tick) and tick >= self.clock and count(epoch) and epoch == self.epoch,
              "clock or writer")
        check(name(event) and name(ref) and count(units) and units > 0, "malformed")
        self.clock = tick
        if tick >= p["review_end"]:
            self.held = 0  # only the extra local restraint
        command = (action, ref, units, party)
        if event in self.history:
            check(self.history[event] == command, "changed retry")
            return "REPLAY"
        if action in ("review", "appeal"):
            check(party in p["choice"]["parties"], "not a party")
            spent = self.spent.get((action, party), 0) + units
            check(tick < p[action + "_end"] and spent <= p[action + "_cost_cap"],
                  "escalate without extending review")
            self.spent[action, party] = spent
        elif action == "hold":
            check(tick < p["review_end"] and self.held + units <= p["temporary_hold_cap"],
                  "hold cap or deadline")
            self.held += units
        elif action == "reserve":
            check(ref not in self.draws and ref not in self.credits and units <= self.position()["available"],
                  "duplicate or uncovered remedy")
            self.draws[ref] = (units, "UNKNOWN")
        elif action in ("paid", "fenced"):
            check(self.draws.get(ref) == (units, "UNKNOWN"), "inconsistent disposition")
            self.draws[ref] = (units, action.upper())
        elif action == "credit":
            # Independent refund/chargeback, never an echo of a local draw.
            check(ref not in self.credits and ref not in self.draws, "duplicate credit")
            self.credits[ref] = units
        else:
            raise ValueError("unknown transition")
        self.history[event] = command
        return "RECORDED"


def choice(c):
    """Check the negotiated terms for this one operation, not a global allowlist."""
    keys = ("parties primary standby settlement dispute appeal allocation order weights "
            "round_at residue export unlisted_failure").split()
    check(type(c) is dict and set(c) == set(keys), "missing choice")
    lists = ("parties", "standby", "order")
    for k in lists:
        v = c[k]
        check(type(v) is list and all(map(name, v)) and len(v) == len(set(v)), "identity")
    check(c["parties"] and c["primary"] not in c["standby"], "ambiguous parties or fallback")
    check(all(name(c[k]) for k in keys if k not in (*lists, "weights")), "unbound procedure")
    w = c["weights"]
    check(type(w) is list and len(w) == len(c["order"]) and all(map(count, w)) and sum(w) > 0,
          "weights")
    check(c["unlisted_failure"] == "OBSERVE_ONLY", "unsafe exception default")


RULE = ("allocation", "round_at", "residue")


def divide(p, units, engine):
    """Divide by ordered largest remainder, or refuse. `engine` names the rule this engine implements.

    Two engines with the same weights can give the last unit to different people. So the
    whole rule must agree, and a refusal divides nothing. The amount stays reserved.
    """
    c = p["choice"]
    check(type(engine) is dict and set(engine) == set(RULE) and all(map(name, engine.values())),
          "unnamed allocation rule")
    check(all(engine[k] == c[k] for k in RULE), "different allocation rule")
    check(count(units), "units")
    total = sum(c["weights"])
    parts = [units * w // total for w in c["weights"]]
    order = sorted(range(len(parts)), key=lambda i: (-(units * c["weights"][i] % total), i))
    for i in order[:units - sum(parts)]:
        parts[i] += 1
    return dict(zip(c["order"], parts, strict=True))


@dataclass(frozen=True)
class Handoff:
    scope: tuple
    source: str
    destination: str
    generation: int
    # Facts below abstract verified, mutually consistent proofs for this handoff.
    history_complete: bool
    obligations_preserved: bool
    semantics_match: bool
    old_writer_fenced: bool
    destination_accepted: bool
    open_effects_resolved: bool
    amendment_signers: tuple = ()


def handoff(p, event, current, generation, *, unforeseen=None):
    """One-step decision for the original contract. No transfer or execution here.

    Assume authority over each bound role, approved historical policy and
    holder consent are checked independently. A real owner must CAS the result.
    """
    c = p["choice"]
    if (unforeseen is not False or not name(event.destination) or current != c["primary"]
            or not count(event.generation) or not count(generation)
            or event.scope != binding(p) or event.generation != generation
            or event.source != current or event.destination == current):
        return "OBSERVE_ONLY"
    if event.destination not in c["standby"]:
        parties = event.amendment_signers
        if (type(parties) is not tuple or not all(map(name, parties))
                or sorted(parties) != sorted(c["parties"])):
            return "AMEND_OR_DECLINE"
    if any(v is not True for v in (event.history_complete, event.obligations_preserved,
                                   event.semantics_match, event.old_writer_fenced,
                                   event.destination_accepted, event.open_effects_resolved)):
        return "OBSERVE_ONLY"
    return "ELIGIBLE_FOR_OWNER_CAS"
