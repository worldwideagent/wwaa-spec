"""CORE-103 finite example, never an authorization or wire verifier.

Question: did this operation allocate a room while open? The room's openness
is the only variable condition here. The permitted model includes a writer
that can sign a claim without performing it. Two separate test instruments can
observe a definitive slot and the ordered condition at that attempt.
"""

from dataclasses import dataclass
from itertools import product


@dataclass(frozen=True)
class Scope:
    operation: str = "stay-17"
    terms: str = "terms-1"
    resource: str = "tenant-a/room-4/night-6"
    revision: str = "attempt-2"
    audience: str = "guest-a"
    purpose: str = "status"


BOUND = Scope()
# Evidence comes from a trusted harness after verification and access checks.
# The policy, coverage check and common-control map are not supplied by senders.
# key -> (question, material control dependencies or unknown)
SOURCES = {
    "inn": ("report", frozenset({"inn"})),
    "mirror": ("allocation", frozenset({"inn"})),
    "monitor": ("allocation", frozenset({"inspector"})),
    "agent-copy": ("allocation", frozenset({"inspector"})),
    "calendar": ("open", frozenset({"registrar"})),
    "shared-calendar": ("open", frozenset({"inspector"})),
    "managed-calendar": ("open", frozenset({"inspector", "registrar"})),
    "outsourced": ("open", frozenset({"inn", "registrar"})),
    "unknown": ("open", None),
}
WORLDS = tuple(product((False, True), repeat=2))  # (allocated, open at attempt)


@dataclass(frozen=True)
class Observation:
    source: str
    yes: bool
    scope: Scope = BOUND
    complete: bool = True
    usable_until: int = 110  # first excluded tick, fixed local example clock


@dataclass(frozen=True)
class Assessment:
    tick: int
    report: str
    occurrence: str
    condition: str
    conclusion: str
    possible: tuple
    limits: tuple


def classify(values):
    if not values:
        return "GAP"
    if len(values) > 1:
        return "CONFLICT"
    return "YES" if True in values else "NO"


def assess(observations, tick=100):
    """Visit every admissible input, including dissent, with no last-writer wins."""
    if type(tick) is not int or tick < 100:
        raise ValueError("outside the model clock")
    votes = {k: set() for k in ("report", "allocation", "open")}
    controls = {k: set() for k in votes}
    limits = set()
    for item in observations:
        if (type(item) is not Observation or type(item.source) is not str
                or type(item.yes) is not bool or type(item.complete) is not bool
                or type(item.usable_until) is not int or type(item.scope) is not Scope):
            raise ValueError("invalid fixture observation")
        if item.scope != BOUND or item.source not in SOURCES:
            # No cross-tenant status, disclosure or veto from unrelated reports.
            continue
        field, group = SOURCES[item.source]
        if not item.complete or tick >= item.usable_until:
            limits.add("coverage" if not item.complete else "expired")
            continue
        if field != "report" and (not group or "inn" in group):
            limits.add("unproven independence")
            continue
        votes[field].add(item.yes)
        controls[field].add(group)

    report, allocation, condition = (classify(votes[k]) for k in votes)
    independent = any(a.isdisjoint(b) for a in controls["allocation"] for b in controls["open"])
    if allocation == "CONFLICT" or condition == "CONFLICT":
        # Contradictory observations cannot establish an arbitrary proposition.
        possible, conclusion = (), "CONFLICT"
    else:
        possible = tuple((a, o) for a, o in WORLDS
                         if (not votes["allocation"] or a in votes["allocation"])
                         and (not votes["open"] or o in votes["open"]))
        answers = {a and o for a, o in possible}
        conclusion = classify(answers) if len(answers) == 1 else "GAP"
        # Agreed sufficiency for a positive requires two distinct controls.
        if conclusion == "YES" and not independent:
            conclusion = "GAP"
            limits.add("shared control")
    if "CONFLICT" in (report, allocation, condition):
        limits.add("contradiction")
    if report in ("YES", "NO") and allocation in ("YES", "NO") and report != allocation:
        limits.add("issuer disagrees with observation")
    return Assessment(tick, report, allocation, condition, conclusion, possible, tuple(sorted(limits)))


@dataclass(frozen=True)
class Display:
    text: str
    assumptions: tuple = ()
    # The model never acquires authority over payment, even after a conclusive check.
    exposure: str = "retain eight units pending payment owner"


def display(assessment, policy, standing, *, tick=100, prior_unknown=False):
    """Only a status display. The account owner chose this policy before use."""
    if (type(assessment) is not Assessment or type(prior_unknown) is not bool
            or policy not in ("independent", "allow-provisional")
            or standing not in ("PRESERVED", "DEFEATED", "UNRESOLVED")):
        raise ValueError("unsupported fixture policy, input or standing")
    if type(tick) is not int or tick != assessment.tick:
        raise ValueError("reassess at the decision tick")
    if standing == "DEFEATED":
        return Display("refuse disclosure")
    if standing == "UNRESOLVED":
        return Display("hold disclosure")
    if prior_unknown:
        return Display("reconcile previous disclosure")
    if ("contradiction" in assessment.limits
            or "issuer disagrees with observation" in assessment.limits):
        return Display("refer discrepancy")
    if assessment.conclusion == "YES":
        return Display("observed allocation while open", ("monitor and calendar coverage",))
    if assessment.conclusion == "NO":
        return Display("allocation while open refuted", ("decisive observation coverage",))
    if policy == "allow-provisional" and assessment.report == "YES":
        return Display("provisional report, compliance unconfirmed", ("guest trusts inn for display only",))
    return Display("withhold conclusion")


if __name__ == "__main__":
    for evidence in ((Observation("inn", True),),
                     (Observation("inn", True), Observation("monitor", True)),
                     (Observation("inn", True), Observation("monitor", True), Observation("calendar", False))):
        appraisal = assess(evidence)
        print(appraisal)
        for agreed in ("independent", "allow-provisional"):
            print(agreed, display(appraisal, agreed, "PRESERVED"))
