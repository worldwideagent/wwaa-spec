"""Explicit-state extension to the published three-role model. No product code imports."""

import json
from collections import defaultdict, deque
from typing import NamedTuple


class State(NamedTuple):
    payment: str = "pending"
    observed: str = "missing"
    closed: int = 0  # order, inventory, sealed child
    adjustment: int = 0
    lease: int = 0
    admitted: int = 0  # bitset B and C
    dispatched: int = 0
    conflict: bool = False


def edges(s, mutant):
    if s.payment == "pending":
        for result in ("capture", "void"):
            yield result, s._replace(payment=result)
    if s.payment == "capture":
        yield "start refund", s._replace(payment="refunding")
    if s.payment == "refunding":
        for n in (6, 8):
            yield f"refund {n}", s._replace(payment=f"refund{n}")
    if s.payment != "pending" and not s.conflict:
        label = "capture" if s.payment == "refunding" else s.payment
        amount = {"void": 8, "refund6": 6, "refund8": 8}.get(label, 0)
        yield "deliver", s._replace(observed=label, adjustment=amount)
        if label == s.observed and amount and mutant == "credit":
            yield "double-post", s._replace(adjustment=amount * 2)
        if label.startswith("refund"):
            # An old capture can arrive either side of the refund.
            yield "stale charge", s if s.observed.startswith("refund") else s._replace(observed="capture")
        if s.observed in {"void", "refund6", "refund8"}:
            yield "contradiction", s._replace(conflict=True)
    for bit, title in [(1, "order"), (2, "inventory"), (4, "child")]:
        yield title, s._replace(closed=s.closed | bit)
    if s.lease == 0:
        yield "cutover", s._replace(lease=1)
    complete = s.closed == 7 or (mutant == "child" and s.closed == 3)
    for writer in (0, 1):
        if writer != s.lease and mutant != "lease":
            continue
        if s.conflict and mutant != "conflict":
            continue
        if complete and s.adjustment and (not s.admitted or mutant == "generation"):
            for bit in (1, 2):
                yield f"claim {writer}/{bit}", s._replace(admitted=s.admitted | bit)
        if s.admitted:
            yield f"send {writer}", s._replace(dispatched=s.admitted)


def oracle(before, action, s):
    # The payment owner commits independently of the broker's message stream.
    # Detect inconsistent history even if neither decision has been delivered.
    allowed = {
        "pending": {"capture", "void"},
        "capture": {"refunding"},
        "refunding": {"refund6", "refund8"},
    }
    if s.payment != before.payment and s.payment not in allowed.get(before.payment, set()):
        return "payment history rewritten"
    if before.admitted & ~s.admitted or before.dispatched & ~s.dispatched:
        return "lost history"
    if action.startswith(("claim", "send")) and (
        int(action.split()[1][0]) != before.lease or before.conflict
    ):
        return "lost writer or disputed"
    if s.admitted not in (0, 1, 2) or s.dispatched & ~s.admitted:
        return "multiple or unauthorized successors"
    if s.admitted and (s.closed != 7 or s.observed not in ("void", "refund6", "refund8")):
        return "premature replacement"
    expected = {"void": 8, "refund6": 6, "refund8": 8}.get(s.observed, 0)
    if expected != s.adjustment:
        return "duplicate economic adjustment"
    if s.observed == "void" and s.payment != "void":
        return "resurrection"
    if before.observed.startswith("refund") and before.observed != s.observed:
        return "stale evidence"
    return None


def explore(start, transitions, check, goal, excluded, mutant=""):
    seen = {start: []}
    todo = deque([start])
    reverse = defaultdict(set)
    count = 0
    while todo:
        old = todo.popleft()
        for action, new in transitions(old, mutant):
            count += 1
            issue = check(old, action, new)
            if issue:
                return {"violation": issue, "prefix": seen[old] + [action]}
            if new not in seen:
                seen[new] = seen[old] + [action]
                todo.append(new)
            if not excluded(new):
                reverse[new].add(old)
    reachable = {s for s in seen if goal(s) and not excluded(s)}
    todo.extend(reachable)
    while todo:
        for pre in reverse[todo.popleft()] - reachable:
            reachable.add(pre)
            todo.append(pre)
    return {
        "states": len(seen),
        "transitions": count,
        "unsafe": 0,
        "waiting_for_review": sum(map(excluded, seen)),
        "no_progress_path": sum(1 for s in seen if not excluded(s) and s not in reachable),
    }


class Knowledge(NamedTuple):
    current: int = 1
    cached: int = 1
    staged: int = 0
    approved: int = 0
    earned: bool = False


def knowledge(s, mutant):
    if s.current == 1:
        yield "retract", s._replace(current=0, approved=0)
    if not s.current:
        yield "correct", s._replace(current=2)
    yield "catch up", s._replace(cached=s.current)
    yield "restore index", s._replace(cached=1)
    if s.cached:
        yield "stage", s._replace(staged=s.cached)
    if s.staged and s.staged == (s.cached if mutant == "projection" else s.current):
        yield "approve", s._replace(approved=s.staged)
    if s.approved:
        yield "pay", s._replace(earned=True)


def kcheck(old, _, s):
    if s.approved and s.approved != s.current:
        return "stale projection used for current approval"
    if old.earned and not s.earned:
        return "vested claim lost"


def results():
    args = (State(), edges, oracle, lambda s: s.dispatched, lambda s: s.conflict)
    spine = (Knowledge(), knowledge, kcheck, lambda s: s.approved == 2, lambda _: False)
    controls = {key: explore(*args, key) for key in ("generation", "child", "credit", "lease", "conflict")}
    controls["projection"] = explore(*spine, "projection")
    rows = {"commerce": explore(*args), "spine": explore(*spine)}
    if any(r.get("unsafe") != 0 or r["no_progress_path"] for r in rows.values()):
        raise AssertionError(rows)
    if any("violation" not in v for v in controls.values()):
        raise AssertionError("insensitive oracle")
    return {**rows, "negative_controls": controls}


if __name__ == "__main__":
    print(json.dumps(results(), indent=2, sort_keys=True))
