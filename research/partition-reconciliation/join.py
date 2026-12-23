"""Join the offline evidence probes. Separate the three monetary fixtures.

They deliberately use different amounts and authorities. No conversion or
aggregation across the independent examples is permitted.
"""
from pathlib import Path
from itertools import permutations
import json
from challenges.ec_replay import replay
from graph.replay import Fact, Use, Split, Cohort, pin
from model.reconcile import run, Book, act, Refusal

ROOT = Path(__file__).parent


def verdict(revisions):
    # Two authorities, neither privileged. A and E disagree about the replacement.
    if not {"A", "E"}.issubset(revisions):
        return "GAP"
    return "CONTESTED" if len(set(revisions.values())) > 1 else "LOCAL_REVIEW"


def combined():
    assert __debug__, "use Python without optimization"
    e = replay()
    t = e["EC-01"]["source_views"]
    assert t["tuesday"]["witnesses"] == ["w1"] and not t["friday"]["witnesses"]
    # Miniature JNY-02 analogue: valid at the cut, already eight final, two
    # reserved. Later permission to quote is independent of the earlier debt.
    results = {}
    for name, grant in e["EC-04"].items():
        b = Book("old-use", 10, "worker", "test:units", {})
        act(b,"base","reserve",["worker",8,"DIRECT"])
        act(b,"base-ack","resolve",["base","DIRECT","FINAL"])
        act(b,"late","reserve",["worker",2,"IBC"])
        decision = grant["uses"]["u2"]["decision"]
        assert b.paid == {"worker":8} and b.in_flight["late"][1] == 2
        assert decision != "ALLOW" or t["friday"]["witnesses"] == []
        # New assertion needs a new witness under this example's local policy.
        allow = bool(t["friday"]["witnesses"]) and decision == "ALLOW"
        assert not allow
        for _ in range(2):
            act(b,"late-ack","resolve",["late","IBC","FINAL"])
        assert b.paid == {"worker":10}
        results[name] = {"right":decision,"approved_new_use":allow,
                         "prior_final":8,"prior_held":2,"after_late_reply":10,
                         "after_new_witness_if_all_other_checks_pass":decision=="ALLOW"}
    scenario = json.loads((ROOT/"model/scenario.json").read_text())
    u = "ledger-X/use7/item1"
    facts = [Fact("r1"), Fact("independent"), Fact("p1",(("r1",),)),
             Fact("p2",(("p1",),("independent",)))]
    policy = [Split("sale", (("@publisher",70),("authors",28),("@audit",2))),
              Split("authors",(("a-node",60),("@B",40))),
              Split("a-node",(("@A",75),("@C",25)))]
    uses = [Use(u,"p1","sale",15000)]
    # The repeated use reference is a duplicate. A second use needs a new ID.
    view = Cohort(facts, policy, uses*2, expected=pin(facts,policy,uses))
    impact = view.impact(["r1"])
    assert impact["review_uses"] == {u} and impact["recheck_alternative"] == {"p2"}
    assert {k[1:]:v for k,v in view.traces[u].paid.items()} == scenario["original"]
    change = [Split("a-node",(("@A",75),("@D",25)))]
    assert not view.propose(change,scope=[])["by_use"]
    proposal = view.propose(change,scope=[u])
    status = run(scenario)
    assert proposal["posting_authority"] is False
    assert proposal["by_use"][u]["delta"] == {
        "@"+k:d for k,d in status["delta_if_authorized"].items() if d}
    for order in permutations([("A","r2"),("E","r3")]):
        assert verdict(dict(order[:1])) == "GAP" and verdict(dict(order)) == "CONTESTED"
    # No cross-grant authority. In particular the stale derivative cannot consume
    # an unrelated reservation despite a favorable allocation difference.
    try:
        act(b,"bogus","remap",["proposal","worker","D",2])
    except Refusal:
        pass
    else:
        raise AssertionError("proposal spent an unrelated slice")
    return {"separate_right_and_admission":results,
            "incompatible_replacements":"CONTESTED",
            "impact":{k:sorted(v) for k,v in impact.items()},
            "counterfactual":proposal,"accounting":status,
            "real_postings":0}


if __name__ == "__main__":
    print(json.dumps(combined(),sort_keys=True,indent=2))
