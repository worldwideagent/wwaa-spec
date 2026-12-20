"""Finite booking-recovery model. Run with Python 3.10+ and no dependencies.

python booking_model.py > booking_results.json

One pre-approved operation and its replacement share one slot and mandate.
Owner state is separate from delivered evidence. Arbitrarily delayed messages
and retries are modeled as enabled transitions, including self-loops.
"""
from collections import deque
from dataclasses import dataclass, replace
import json


OWNERS = ("host", "inventory", "payment")
COMMIT = ("confirm original booking", "reserve original inventory", "authorize original payment")
UNDO = ("confirm contracted cancellation", "confirm capacity release", "confirm final void")
ALL = 0b111
CLOSED = ("sealed_unused", "undone")
MODES = ("fenced", "signed_absence", "expiry_only", "ignore_inventory",
         "ignore_payment", "stale_writer", "duplicate_release")


@dataclass(frozen=True)
class State:
    owners: tuple = ("open", "open", "open")
    evidence: int = 0
    expired: bool = False
    releases: int = 0
    replacement: bool = False


def update(s, i, state):
    return replace(s, owners=s.owners[:i] + (state,) + s.owners[i+1:])


def steps(s, mode):
    if not s.expired:
        yield "quote deadline passes", replace(s, expired=True)
    for i, owner in enumerate(OWNERS):
        state = s.owners[i]
        # A quote deadline blocks fresh host acceptance. Previously dispatched
        # work at other owners can still arrive. Every effect is an atomic
        # check-and-write at its owner. The reply can be lost indefinitely.
        if i != 0 or not s.expired:
            if state == "open" or (mode == "stale_writer" and i == 0 and state in CLOSED):
                yield COMMIT[i] + " (reply lost)", update(s, i, "live")
            else:
                yield "duplicate or delayed request at " + owner, s
        if state == "open":
            yield "persist unused closure at " + owner, update(s, i, "sealed_unused")
        if state == "live":
            # Each undo assumes the relevant contract allows a zero-cost,
            # final cancellation. A request alone never causes this event.
            yield UNDO[i], update(s, i, "undone")
            if i == 2:
                yield "capture original payment (reply lost)", update(s, i, "captured")
        if state in CLOSED or (mode == "signed_absence" and state == "open"):
            kind = "terminal receipt" if state in CLOSED else "signed NOT_FOUND"
            yield f"deliver {owner} {kind}", replace(s, evidence=s.evidence | (1 << i))
    required = {"ignore_inventory": 0b101, "ignore_payment": 0b011}.get(mode, ALL)
    ready = s.expired if mode == "expiry_only" else (s.evidence & required) == required
    if ready:
        # The reservation journal normally deduplicates the release by
        # original reservation and scope, including when evidence is replayed.
        n = min(s.releases + 1, 2 if mode == "duplicate_release" else 1)
        yield "apply closure to original mandate", replace(s, releases=n)
    if s.releases:
        yield "accept replacement for the same stay", replace(s, replacement=True)


def check(s):
    closed = all(v in CLOSED for v in s.owners)
    return {
        "premature_release": bool(s.releases and not closed),
        "replacement_without_full_closure": bool(s.replacement and not closed),
        "duplicate_booking": bool(s.replacement and s.owners[0] == "live"),
        "old_payment_exposure_after_replacement":
            bool(s.replacement and s.owners[2] in ("live", "captured")),
        "duplicate_release": s.releases > 1,
        "live_effect_despite_evidence_counted_as_terminal":
            any(s.evidence & (1 << i) and v in ("live", "captured")
                for i, v in enumerate(s.owners)),
    }


def trace(parent, end):
    path = []
    while parent[end] is not None:
        end, label = parent[end]
        path.append(label)
    return list(reversed(path))


def explore(mode):
    initial = State()
    queue = deque([initial])
    parent = {initial: None}
    bad = {k: 0 for k in check(initial)}
    first = {}
    examples = {}
    transitions = loops = replacements = 0
    while queue:
        s = queue.popleft()
        replacements += int(s.replacement)
        for key, violation in check(s).items():
            if violation:
                bad[key] += 1
                if key not in first:
                    first[key] = trace(parent, s)
        if mode == "fenced" and s.replacement:
            if s.owners == ("sealed_unused",) * 3 and not s.expired:
                examples["all_unused"] = trace(parent, s)
            if s.owners == ("undone",) * 3 and not s.expired:
                examples["confirmed_then_finally_undone"] = trace(parent, s)
        for label, nxt in steps(s, mode):
            transitions += 1
            loops += int(nxt == s)
            if nxt not in parent:
                parent[nxt] = (s, label)
                queue.append(nxt)
    return dict(reachable_states=len(parent), labelled_transitions=transitions,
                self_loops=loops, replacement_states=replacements,
                violating_states_by_property=bad, shortest_witnesses=first,
                positive_traces=examples)


def scenario(mode, labels, expected):
    """Verify a chosen event order independently of BFS tie breaking."""
    s = State()
    for label in labels:
        s = dict(steps(s, mode))[label]
    failures = sorted(k for k, failed in check(s).items() if failed)
    if failures != sorted(expected):
        raise RuntimeError(f"Unexpected trace result for {mode}: {failures}")
    return dict(mode=mode, events=labels, owners=s.owners, evidence_mask=s.evidence,
                releases=s.releases, replacement=s.replacement, failures=failures)


def run():
    results = {mode: explore(mode) for mode in MODES}
    good = results["fenced"]
    if any(good["violating_states_by_property"].values()) or len(good["positive_traces"]) != 2:
        raise RuntimeError("Safe path failed or was vacuous")
    for mode, key in (
            ("signed_absence", "duplicate_booking"), ("expiry_only", "duplicate_booking"),
            ("ignore_inventory", "premature_release"),
            ("ignore_payment", "old_payment_exposure_after_replacement"),
            ("stale_writer", "duplicate_booking"), ("duplicate_release", "duplicate_release")):
        if key not in results[mode]["shortest_witnesses"]:
            raise RuntimeError(f"Expected negative control missing for {mode}")
    release = "apply closure to original mandate"
    rebook = "accept replacement for the same stay"
    snapshots = [f"deliver {owner} signed NOT_FOUND" for owner in OWNERS]
    barriers = ["persist unused closure at host", "deliver host terminal receipt",
                "persist unused closure at inventory", "deliver inventory terminal receipt"]
    cases = {
        "delayed_original_after_replacement": scenario(
            "signed_absence", snapshots + [release, rebook, "confirm original booking (reply lost)"],
            ["duplicate_booking", "replacement_without_full_closure", "premature_release",
             "live_effect_despite_evidence_counted_as_terminal"]),
        "late_payment_then_final_void": scenario(
            "fenced", barriers + ["authorize original payment (reply lost)", "confirm final void",
                                  "deliver payment terminal receipt", release,
                                  "deliver payment terminal receipt", release, rebook,
                                  "duplicate or delayed request at host",
                                  "duplicate or delayed request at payment"], []),
        "late_payment_then_capture": scenario(
            "fenced", barriers + ["quote deadline passes", "authorize original payment (reply lost)",
                                  "capture original payment (reply lost)"], []),
    }
    if cases["late_payment_then_capture"]["releases"] or cases["late_payment_then_final_void"]["releases"] != 1:
        raise RuntimeError("Unexpected mandate release count")
    return {"version": 1, "scope": "Finite isolated model of one original booking and one replacement",
            "initial": "Original mandate held, replies unknown, requests may still arrive",
            "owner_order": OWNERS, "modes": results, "scenarios": cases}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
