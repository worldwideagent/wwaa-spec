"""Finite transition checks. Independent observations survive journal-state changes.

An action is one atomic authority decision. Absence of an enabling fact means
the operation must wait, not that a reply or recovery will eventually arrive.
No product or runtime policy imports. All mutations run exclusively in this model.
"""

import json
from collections import defaultdict, deque
from dataclasses import dataclass, replace
from pathlib import Path

TOPICS = frozenset(
    [
        "ROYALTY",
        "RIGHTS",
        "ROUTE",
        "WORKFLOW",
        "COMPUTE",
        "CLEAR",
        "HOLD",
        "TRUST",
        "BORDER",
        "EXIT",
        "ATTEST",
        "CLIENT",
        "BRANCH",
        "CUSTODY",
        "PHYSICAL",
        "CARE",
        "STEWARDSHIP",
        "ARCHIVE",
        "IDENTITY",
        "MIGRATION",
    ]
)


def tokens(s):
    return frozenset(s.split())


@dataclass(frozen=True)
class State:
    facts: frozenset
    events: frozenset = frozenset()

    def has(self, names):
        return tokens(names) <= self.facts

    def saw(self, names):
        return tokens(names) <= self.events


@dataclass(frozen=True)
class Step:
    name: str
    need: str = ""
    put: str = ""
    drop: str = ""
    forbid: str = ""
    emit: str = ""

    def apply(self, state):
        if not state.has(self.need) or state.facts.intersection(self.forbid.split()):
            return None
        facts = (state.facts - tokens(self.drop)) | tokens(self.put)
        return State(facts, state.events | tokens(self.emit))


@dataclass(frozen=True)
class Case:
    topic: str
    initial: str
    rules: tuple
    oracle: object  # (before, step name, after) -> bool
    normal: str
    adverse: str  # "!action" is a required refusal
    recovery: str
    goal: str  # all named external observations must be achievable
    weaken: str  # action and one omitted premise (prefix "-" for inhibitor)
    limits: str


class Violation(ValueError):
    def __init__(self, kind, path):
        self.path = path
        self.kind = kind
        super().__init__(f"{kind} at {' '.join(path)}")


def check_step(case, before, rule, after, path):
    # Check actual emission even for replay self-loops and before state deduplication.
    if before.events.intersection(rule.emit.split()):
        raise Violation("duplicate effect", path)
    if not case.oracle(before, rule.name, after):
        raise Violation("unsafe prefix", path)


def explore(case, bound=4096):
    initial = State(tokens(case.initial))
    queue = deque([initial])
    paths = {initial: ()}
    reverse = defaultdict(set)
    transitions = 0
    reached = set()
    while queue:
        before = queue.popleft()
        for rule in case.rules:
            after = rule.apply(before)
            if after is None:
                continue
            transitions += 1
            reached.add(rule.name)
            path = paths[before] + (rule.name,)
            check_step(case, before, rule, after, path)
            reverse[after].add(before)
            if after not in paths:
                if len(paths) >= bound:
                    raise ValueError(f"{case.topic} exceeded state bound")
                paths[after] = path
                queue.append(after)
    if reached != {r.name for r in case.rules}:
        raise ValueError(f"{case.topic} unreachable rule")
    # Existential progress from every reached state, under the listed repairs.
    live = {s for s in paths if s.saw(case.goal)}
    goals = len(live)
    queue.extend(live)
    while queue:
        for source in reverse[queue.popleft()] - live:
            live.add(source)
            queue.append(source)
    if len(live) != len(paths):
        lost = next(s for s in paths if s not in live)
        raise ValueError(f"{case.topic} no path to goal after {paths[lost]}")
    return {"states": len(paths), "transitions": transitions, "goals": goals, "can_recover": len(live)}


def replay(case, path):
    rules = {r.name: r for r in case.rules}
    state = State(tokens(case.initial))
    for word in path.split():
        rule = rules[word.removeprefix("!")]
        after = rule.apply(state)
        if (after is None) != word.startswith("!"):
            raise ValueError(f"{case.topic} unexpected decision for {word} in {path}")
        if after is not None:
            check_step(case, state, rule, after, path.split())
            state = after
    return state


def mutant(case):
    name, premise = case.weaken.split()
    (rule,) = [r for r in case.rules if r.name == name]
    field = "forbid" if premise.startswith("-") else "need"
    reduced = getattr(rule, field).split()
    reduced.remove(premise.removeprefix("-"))
    changed = replace(rule, **{field: " ".join(reduced)})
    return replace(case, rules=tuple(changed if r == rule else r for r in case.rules))


def verify(case):
    if len({r.name for r in case.rules}) != len(case.rules) or not case.goal:
        raise ValueError("ambiguous rules or goal")
    if "!" not in case.adverse or replay(case, case.adverse).saw(case.goal):
        raise ValueError(f"{case.topic} challenge must stall before final effect")
    for trace in (case.normal, case.adverse + " " + case.recovery):
        if not replay(case, trace).saw(case.goal):
            raise ValueError(f"{case.topic} missing recovery or positive observation")
    result = explore(case)
    try:
        explore(mutant(case))
    except Violation as error:
        result.update(counterexample=" ".join(error.path), detected=error.kind)
    else:
        raise ValueError(f"{case.topic} insensitive oracle")
    return dict(
        **result,
        positive=case.normal,
        adverse=case.adverse,
        recovery=case.recovery,
        goal=case.goal,
        removed=case.weaken,
        assumptions=case.limits,
    )


def results():
    from boundary_cases import cases

    CASES = cases(Case, Step)
    if len(CASES) != len(TOPICS) or {c.topic for c in CASES} != TOPICS:
        raise ValueError("missing, duplicate or unexpected boundary")
    return {case.topic: verify(case) for case in CASES}


def markdown(data):
    lines = [
        "# Verification of the twenty outstanding interactions",
        "",
        (
            "Each row passes a finite specification model. [Product coverage](REPORT.md) is separate. "
            "The [machine results](boundary-results.json) record positive, adverse and recovery schedules. "
            "Run `python -B composition/boundaries.py` to reproduce them."
        ),
        "",
        (
            "Each rule commits at one authority. Independent observations track irreversible effects by identity. "
            "Breadth-first search checks every enabled decision including replay before collapsing equal states. "
            "Removing one premise must expose the shortest failing prefix shown below. "
            "A leading ! means the challenge requires refusal."
        ),
        "",
        "| Topic | States | Decisions | Goal reachable from | Omitted premise | Rejected counterexample |",
        "|---|---:|---:|---:|---|---|",
    ]
    for topic, row in data.items():
        lines.append(
            f"| {topic} | {row['states']} | {row['transitions']} | "
            f"{row['can_recover']} | {row['removed']} | {row['counterexample']} |"
        )
    lines.extend(
        [
            "",
            "## Recovery assumptions",
            "",
            (
                "Recovery means some path to the named observations exists from every reachable state. "
                "There is no fairness assumption or guarantee against perpetual silence. Recovery actions "
                "require the named evidence, people, or funding to be available. A stalled authority may "
                "leave the operation waiting indefinitely. Each model covers one bounded slice and "
                "abstracts message loss as a withheld action or retry. It assumes durable atomic local steps. "
                "It does not test storage, clocks, authentication, or a live provider."
            ),
            "",
        ]
    )
    for topic, row in data.items():
        lines.append(
            f"- **{topic}** {row['assumptions']} "
            f"Exercise `{row['adverse']}` then `{row['recovery']}` for `{row['goal']}`."
        )
    return "\n".join(lines) + "\n"


def artifacts():
    data = results()
    return {
        "boundary-results.json": json.dumps(data, indent=2, sort_keys=True) + "\n",
        "BOUNDARIES.md": markdown(data),
    }


if __name__ == "__main__":
    import sys

    for name, content in artifacts().items():
        path = Path(__file__).with_name(name)
        if sys.argv[1:] == ["--write"]:
            path.write_text(content)
        elif path.read_text() != content:
            raise SystemExit(f"stale {name}")
    print(f"Checked {len(TOPICS)} finite models, recoveries and negative controls.")
