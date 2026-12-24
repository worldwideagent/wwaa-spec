"""Policy oracle for a fictional dispute. No signing, decryption, deployment or money.

A trusted intake has already bound the accepted policy, one case per underlying
loss, cut, issuer proofs and actor/control evidence. A verified external draw
supplies one ordered roster. Test these assumptions separately in a real system.
"""
from dataclasses import dataclass
from uncertainty import check, count, name

N, Q = 7, 5
OUTCOMES = ("SUPPORTED", "REFUTED", "ABSTAIN")
STATEMENTS = ("VERIFIED", "DISPROVED", "INCONCLUSIVE")


@dataclass(frozen=True)
class Candidate:
    seat: str
    # Scoped, verified control domains. Unknown relationships cannot satisfy a cap.
    operator: str
    model_family: str
    pipeline: str
    eligible: bool
    conflicted: bool


@dataclass(frozen=True)
class Draw:
    case: str
    round_id: int
    evidence_cut: str
    policy: str
    randomness: str  # identifies the public random value that ordered the roster
    ranked: tuple
    verified: bool
    frozen_before_randomness: bool


def select(d, previous=()):
    """Example diversity requirements. No attempt to infer controllers from keys."""
    check(d.verified is True and d.frozen_before_randomness is True and count(d.round_id)
          and d.round_id in (1, 2) and name(d.case) and name(d.policy) and name(d.evidence_cut)
          and name(d.randomness),
          "unverified draw")
    check(type(d.ranked) is tuple and all(isinstance(c, Candidate) and name(c.seat)
          for c in d.ranked) and len({c.seat for c in d.ranked}) == len(d.ranked),
          "invalid roster")
    check((d.round_id == 1 and not previous) or (d.round_id == 2 and len(previous) == N),
          "prior panel required for appeal")
    panel = []
    for c in d.ranked:
        if c.eligible is not True or c.conflicted is not False:
            continue
        if not all(name(x) for x in (c.operator, c.model_family, c.pipeline)):
            continue
        if any(x.seat == c.seat or x.operator == c.operator for x in (*previous, *panel)):
            continue
        if any(sum(getattr(x, k) == getattr(c, k) for x in panel) >= 2
               for k in ("model_family", "pipeline")):
            continue
        panel.append(c)
        if len(panel) == N:
            return tuple(panel)
    return ()  # insufficient eligible diversity, never relax the threshold


@dataclass(frozen=True)
class Vote:
    draw: Draw
    seat: str
    answer: str
    committed_before_close: bool
    opening_verified: bool


class Review:
    """One serialized, durably pinned case is assumed. No live authority."""
    def __init__(self, case, policy):
        self.case, self.policy = case, policy
        self.rounds = {}
        self.closed = set()  # rounds whose ballot has ended

    def freeze(self, d):
        check(d.case == self.case and d.policy == self.policy, "scope")
        if d.round_id in self.rounds:
            check(d == self.rounds[d.round_id][0], "no redraw")
            return self.rounds[d.round_id][1]
        if d.round_id == 2:
            # Otherwise a party could know the appeal panel before the first result.
            check(1 in self.closed, "first round still open")
            check(d.randomness != self.rounds[1][0].randomness, "appeal needs a fresh draw")
        prior = self.rounds.get(1, (None, ()))[1]
        panel = select(d, prior)
        self.rounds[d.round_id] = (d, panel)
        return panel

    def tally(self, d, votes, *, closed, admissible, coverage):
        # A single close transcript is authenticated and retained by the case owner.
        # This function checks a candidate result. It never finalizes the transcript.
        check(count(d.round_id) and d.round_id in self.rounds, "unselected")
        pinned, panel = self.rounds[d.round_id]
        check(pinned == d, "different draw")
        if closed is True:
            self.closed.add(d.round_id)
        if not panel or closed is not True or admissible is not True or coverage is not True:
            return "INCONCLUSIVE"
        ballots = {c.seat: set() for c in panel}
        for vote in votes:
            if (vote.draw == d and vote.seat in ballots and vote.answer in OUTCOMES
                    and vote.committed_before_close is True and vote.opening_verified is True):
                ballots[vote.seat].add(vote.answer)
        # Missing, equivocal, late and abstaining seats cannot reduce Q.
        for answer in OUTCOMES[:2]:
            if sum(opinions == {answer} for opinions in ballots.values()) >= Q:
                return "FINDING_" + answer
        return "INCONCLUSIVE"


@dataclass(frozen=True)
class Grant:
    scope: tuple  # case, round, recipient, purpose, question, evidence cut, method
    start: int
    end: int
    verified: bool
    current: bool


def reviewer_view(grant, scope, tick, *, verified_result, method_approved, budget_reserved):
    """Result-only synthetic view. No raw input, identity, arbitrary string or key."""
    check(isinstance(grant, Grant) and grant.verified is True and grant.current is True
          and type(scope) is tuple and len(scope) == 7 and all(name(x) for x in scope)
          and grant.scope == scope and scope[3:5] == ("review", "payment-fenced")
          and scope[6] == "predicate-v1", "no disclosure")
    check(all(map(count, (grant.start, grant.end, tick))) and grant.start <= tick < grant.end
          and method_approved is True and budget_reserved is True, "no release")
    check(type(verified_result) is str and verified_result in STATEMENTS, "invalid output")
    return {"question": "payment-fenced", "answer": verified_result}
