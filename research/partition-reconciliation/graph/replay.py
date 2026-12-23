"""Offline counterfactuals for one pinned cohort. No settlement or signing API."""
from collections import Counter, defaultdict, deque
from dataclasses import asdict, dataclass
from hashlib import sha256
import heapq
import json
from types import MappingProxyType


class Incomplete(ValueError):
    """Stop this calculation. Keep the original records and seek evidence."""


@dataclass(frozen=True)
class Fact:
    revision: str
    # Any one clause can support the revision. A clause requires all its members.
    # Only a source has no clauses.
    support: tuple[tuple[str, ...], ...] = ()


@dataclass(frozen=True)
class Split:
    node: str
    # A destination beginning with @ is a final beneficiary; others are split IDs.
    # A node receives its total ONCE per use. Distinct paths that round separately
    # must use distinct node IDs. Never coalesce identical policies by content.
    legs: tuple[tuple[str, int], ...]
    rounding: str = "policy_order"


@dataclass(frozen=True)
class Use:
    # Owner-canonical origin + operation + delivered unit, shared by branch mirrors.
    uid: str
    artifact: str
    root: str
    units: int


@dataclass(frozen=True)
class Trace:
    incoming: object
    outgoing: object
    paid: object


def require(ok, why):
    if not ok:
        raise Incomplete(why)


def _rows(rows, attr):
    result = {}
    for row in rows:
        key = getattr(row, attr)
        require(type(key) is str and key and not key.startswith("@"), "invalid key")
        require(result.setdefault(key, row) == row, "same identity, different payload")
    return result


def addresses(legs):
    return {dest for dest, _ in legs if not dest.startswith("@")}


def _valid(rule):
    require(rule.rounding in {"policy_order", "account_order", "audit_residue"},
            "unknown rounding profile")
    require(type(rule.legs) is tuple and rule.legs, "empty split")
    seen = set()
    for leg in rule.legs:
        require(type(leg) is tuple and len(leg) == 2, "bad split leg")
        dest, weight = leg
        require(type(dest) is str and dest and dest != "@" and dest not in seen,
                "invalid or repeated leg")
        require(type(weight) is int and weight >= 0, "bad weight")
        seen.add(dest)
    require(any(w for _, w in rule.legs), "zero denominator")
    if rule.rounding == "audit_residue":
        require("@audit" in seen, "missing audit destination")


def _order(parents):
    """Kahn traversal with explicit cycle and missing-parent stops."""
    pending = {x: len(p) for x, p in parents.items()}
    down = defaultdict(list)
    for child, pp in parents.items():
        for p in pp:
            require(p in parents, "missing parent")
            down[p].append(child)
    ready = deque(k for k, degree in pending.items() if not degree)
    rank = {}
    while ready:
        current = ready.popleft()
        rank[current] = len(rank)
        for child in down[current]:
            pending[child] -= 1
            if not pending[child]:
                ready.append(child)
    require(len(rank) == len(parents), "cycle requires separate semantics")
    return MappingProxyType(rank), MappingProxyType({k: tuple(v) for k, v in down.items()})


def _split(amount, rule):
    """Use wire-order ties or a separately pinned account/residue profile."""
    require(type(amount) is int and amount >= 0, "negative split")
    den = sum(w for _, w in rule.legs)
    out = {d: amount * w // den for d, w in rule.legs}
    left = amount - sum(out.values())
    if rule.rounding == "audit_residue":
        out["@audit"] += left
    elif left:
        # stable sort retains wire order for equal remainders
        order = sorted(rule.legs, key=lambda p: (
            -(amount * p[1] % den), p[0] if rule.rounding == "account_order" else ""))
        for d, _ in order[:left]:
            out[d] += 1
    require(sum(out.values()) == amount, "nonconserving split")
    return out


def _seal(groups):
    # Local test serialization, not a network canonicalization or authenticity proof.
    h = sha256(b"simulation/cohort/1\0")
    for group in groups:
        h.update(b"\n")
        for key in sorted(group):
            body = json.dumps(asdict(group[key]), sort_keys=True,
                              separators=(",", ":")).encode()
            h.update(len(body).to_bytes(8, "big") + body)
    return h.hexdigest()


def pin(facts, splits, uses):
    """Generate expected snapshot identifier at the fixture producer."""
    return _seal((_rows(facts, "revision"), _rows(splits, "node"), _rows(uses, "uid")))


def _freeze(multi):
    return MappingProxyType({k: frozenset(v) for k, v in multi.items()})


class Cohort:
    """Build one read-only view from externally checked facts, uses and plans."""

    def __init__(self, facts, splits, uses, *, expected):
        ff = _rows(facts, "revision")
        ss = _rows(splits, "node")
        uu = _rows(uses, "uid")
        require(_seal((ff, ss, uu)) == expected, "incomplete or altered cohort")
        self.pin = expected
        for f in ff.values():
            require(type(f.support) is tuple and all(
                type(c) is tuple and c and all(type(k) is str for k in c)
                for c in f.support), "missing or mutable support")
        _, self.dependents = _order({
            k: {v for c in f.support for v in c} for k, f in ff.items()
        })
        incoming = {k: set() for k in ss}
        for rule in ss.values():
            _valid(rule)
            for dest in addresses(rule.legs):
                require(dest in ss, "missing cash split")
                incoming[dest].add(rule.node)
        self.rank, _ = _order(incoming)
        self.facts, self.splits, self.uses = map(MappingProxyType, (ff, ss, uu))
        by_rev, by_split, traces = defaultdict(set), defaultdict(set), {}
        for uid, use in uu.items():
            require(use.artifact in ff and use.root in ss, "missing use binding")
            require(type(use.units) is int and use.units >= 0, "invalid integer units")
            trace = self.full(uid)
            traces[uid] = trace
            by_rev[use.artifact].add(uid)
            for k in trace.incoming:
                by_split[k].add(uid)
        self.by_rev, self.by_split = _freeze(by_rev), _freeze(by_split)
        self.traces = MappingProxyType(traces)

    def impact(self, withdrawn):
        """Conservative review frontier. No automatic promotion or repricing."""
        roots = set(withdrawn)
        require(all(r in self.facts for r in roots), "missing withdrawal target")
        hit, pending = set(roots), deque(roots)
        while pending:
            for v in self.dependents.get(pending.popleft(), ()):
                if v not in hit:
                    hit.add(v)
                    pending.append(v)
        # A clause is independent here only if *every* parent is outside the cone.
        # Fresh local adjudication is still required before new use.
        alternatives = {k for k in hit - roots if any(
            hit.isdisjoint(clause) for clause in self.facts[k].support)}
        ids = {u for k in hit for u in self.by_rev.get(k, ())}
        return {"withdrawn": roots, "needs_new_support": hit - roots - alternatives,
                "recheck_alternative": alternatives, "review_uses": ids}

    def _patch(self, changes):
        patch = _rows(changes, "node")
        for key, updated in patch.items():
            _valid(updated)
            require(key in self.splits, "new cash node requires a new full view")
            old = self.splits[key]
            require(addresses(updated.legs) == addresses(old.legs) and
                    updated.rounding == old.rounding, "unsupported topology or rule change")
        return patch

    def full(self, uid, changes=()):
        """Baseline/reference: replay all reachable split contexts for one use."""
        rule_changes = self._patch(changes)
        use = self.uses[uid]
        amounts, outgoing, paid = {use.root: use.units}, {}, Counter()
        queue = [(self.rank[use.root], use.root)]
        while queue:
            _, k = heapq.heappop(queue)
            legs = _split(amounts[k], rule_changes.get(k, self.splits[k]))
            outgoing[k] = MappingProxyType(legs)
            for dest, value in legs.items():
                if dest.startswith("@"):
                    paid[dest] += value
                else:
                    if dest not in amounts:
                        heapq.heappush(queue, (self.rank[dest], dest))
                        amounts[dest] = 0
                    amounts[dest] += value
        require(sum(paid.values()) == use.units, "invalid use conservation")
        return Trace(*map(MappingProxyType, (amounts, outgoing, paid)))

    def propose(self, changes, *, scope):
        """An explicit comparison set grants no power over the underlying book."""
        patch = self._patch(changes)
        selected = set(scope)
        require(all(uid in self.uses for uid in selected), "unknown scoped use")
        seeds = defaultdict(list)
        for key in patch:
            for uid in self.by_split.get(key, ()):
                if uid in selected:
                    seeds[uid].append(key)
        results = {}
        for uid in sorted(seeds):
            base = self.traces[uid]
            queue = [(self.rank[k], k) for k in seeds[uid]]
            heapq.heapify(queue)
            queued, moved, paid, visited = set(seeds[uid]), Counter(), Counter(), 0
            while queue:
                _, node = heapq.heappop(queue)
                if not moved[node] and node not in patch:
                    continue
                visited += 1
                before = base.outgoing[node]
                amount = base.incoming[node] + moved[node]
                after = _split(amount, patch.get(node, self.splits[node]))
                for dest in before.keys() | after.keys():
                    d = after.get(dest, 0) - before.get(dest, 0)
                    if not d:
                        continue
                    if dest.startswith("@"):
                        paid[dest] += d
                    else:
                        moved[dest] += d
                        if dest not in queued:
                            heapq.heappush(queue, (self.rank[dest], dest))
                            queued.add(dest)
            require(sum(paid.values()) == 0 and all(
                base.paid.get(k, 0) + d >= 0 for k, d in paid.items()), "invalid delta")
            results[uid] = {"changed_or_recomputed_splits": visited,
                            "delta": {k: paid[k] for k in sorted(paid) if paid[k]}}
        return {"cohort": self.pin, "mode": "COUNTERFACTUAL", "posting_authority": False,
                "by_use": results}
