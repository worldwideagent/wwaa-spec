import itertools
import json
from copy import deepcopy
from pathlib import Path
import unittest

from reconcile import (Book, Refusal, act, compare, eligible_net, evaluate,
                       fund, panel, run)

HERE = Path(__file__).parent
DATA = json.loads((HERE/"scenario.json").read_text())


def book():
    return Book("X", 10, "A", "USD:6:X", {"F/U": ("X", "A", "B", 4, "USD:6:X")})


class Model(unittest.TestCase):
    def test_ten_year_reconnection(self):
        result = json.loads(json.dumps(run(DATA)))
        self.assertEqual(result, json.loads((HERE/"expected.json").read_text()))
        self.assertEqual(result["future_quote"], "INDETERMINATE")
        self.assertEqual(result["during_outage"]["in_flight"]["send2"][1], 120)
        for key, residual in (("FINAL", 160), ("FENCED_NONEXECUTION", 40)):
            self.assertEqual(result[key]["separate_award"]["unfunded"], residual)
            self.assertEqual(sum(result[key]["paid"].values())+
                             sum(result[key]["payable"].values()), 630)

    def test_unavailable_owner_and_duplicate_recovery(self):
        b = book()
        act(b, "1", "reserve", ["A", 10, "IBC"])
        for i in range(100):
            act(b, str(i+2), "resolve", ["1", "IBC", ("ACK", "TIMEOUT", "UNKNOWN")[i%3]])
            self.assertRaises(Refusal, act, b, "redirect", "reserve", ["A", 1, "CLEAR"])
        self.assertFalse(b.paid)
        self.assertEqual(b.free["A"], 0)
        act(b, "102", "resolve", ["1", "IBC", "FINAL"])
        self.assertEqual(act(b, "103", "resolve", ["1", "IBC", "FINAL"]), "ALREADY_RECORDED")
        self.assertRaises(Refusal, act, b, "104", "resolve", ["1", "IBC", "FENCED_NONEXECUTION"])
        self.assertEqual(b.paid["A"], 10)

    def test_two_rails_two_clients_all_orders(self):
        for order in itertools.permutations(["DIRECT", "CLEAR", "IBC"]):
            b = book()
            act(b, order[0], "reserve", ["A", 10, order[0]])
            for other in order[1:]:
                self.assertRaises(Refusal, b.apply, other, "reserve", ["A", 10, other],
                                  expected=0, witness=1)
                self.assertRaises(Refusal, act, b, other, "reserve", ["A", 10, other])
            self.assertRaises(Refusal, act, b, "ack", "resolve", [order[0],order[1],"FINAL"])
            b.check()

    def test_delayed_and_repeated_recovery(self):
        msgs = [("try","reserve",["A",10,"DIRECT"]),
                ("answer","resolve",["try","DIRECT","FINAL"]),
                ("answer","resolve",["try","DIRECT","FINAL"]),
                ("other","reserve",["A",10,"CLEAR"])]
        for schedule in itertools.permutations(msgs):
            b = book()
            for command in schedule+tuple(msgs):
                try:
                    act(b,*command)
                except Refusal:
                    pass
                b.check()
            self.assertTrue((b.paid == {"A":10}) ^ ("other" in b.in_flight))
            self.assertEqual(b.free["A"],0)

    def test_proof_scope_and_allegation_do_not_pay(self):
        b = book()
        self.assertRaises(Refusal, act, b, "case", "finding", ["ALL","A","B",4])
        for args in (["F/other", "A", "B", 4], ["F/U","A","B",5], ["F/U","B","A",4]):
            self.assertRaises(Refusal, act, b, "case", "remap", args)
        self.assertEqual(b.generation, 0)
        args = ["F/U","A","B",4]
        act(b, "case", "remap", args)
        act(b, "case", "remap", args)
        self.assertRaises(Refusal, act, b, "second", "remap", args)
        self.assertRaises(Refusal, act, b, "case", "remap", ["F/U","A","B",2])
        self.assertEqual(b.free, {"A":6,"B":4})
        self.assertFalse(b.paid)

    def test_unrecognized_ruling_changes_nothing_in_the_book(self):
        b = book()
        before = deepcopy(b)
        seats = {str(i): i for i in range(4)}
        ruling = panel(["0", "1"], ["2", "3"], seats, 2, notice=True, evidence=True, recognized=False)
        self.assertEqual(ruling, "UNRECOGNIZED")
        # The panel is complete and the ruling is well formed. This owner has not recognized it.
        for action, args in (("remap", ["foreign-forum/ruling-1", "A", "B", 4]),
                             (ruling, ["A", "B", 4])):
            self.assertRaises(Refusal, act, b, "foreign", action, args)
        self.assertEqual(b, before)

    def test_two_copies_counterexample_and_fence(self):
        original = book()
        copied = deepcopy(original)
        act(original,"p","reserve",["A",10,"IBC"])
        self.assertRaises(Refusal, copied.apply,"q","reserve",["A",10,"DIRECT"],
                          expected=0,witness=original.generation)
        # Negative control: both copies accept if each trusts its own stale floor.
        act(copied,"q","reserve",["A",10,"DIRECT"])
        self.assertEqual(sum(x[1] for t in [original,copied] for x in t.in_flight.values()),20)

    def test_correction_is_neither_authority_nor_liquidity(self):
        original, proposed = DATA["original"], DATA["proposed"]
        for triple in itertools.product([False,True],repeat=3):
            kwargs = dict(zip(["terms_allow","rule_same","evidence_complete"], triple))
            if all(triple):
                self.assertEqual(sum(compare(original,proposed,**kwargs).values()),0)
            else:
                self.assertRaises(Refusal, compare,original,proposed,**kwargs)
        self.assertRaises(Refusal, compare, original, dict(proposed,D=629), **kwargs)
        self.assertRaises(Refusal, fund, 330,[("one",90),("one",90)])
        self.assertEqual(fund(330,[])["funded"],0)
        self.assertEqual(fund(330,[("bond",100),("cover",300)])["funded"],330)

    def test_honest_reliance_and_known_breach_evidence(self):
        args = dict(time=9,expires=10,accepted=True,mandate=True,known=True,
                    fresh_required=False,fresh=False)
        self.assertEqual(evaluate(**args),"ALLOW")
        for patch,expected in [({"known":False},"INDETERMINATE"),
                               ({"fresh_required":True},"INDETERMINATE"),
                               ({"effective_revocation":True},"DENY"),
                               ({"clock_uncertain":True},"INDETERMINATE"),
                               ({"time":10},"DENY"), ({"mandate":False},"DENY")]:
            self.assertEqual(evaluate(**(args|patch)),expected)

    def test_only_consensual_recognized_netting(self):
        a = dict(asset="USD",unit=6,domain="X",creditor="P",debtor="Q",
                 consent=True,mature=True,free=True,recognized=True)
        b = dict(a,creditor="Q",debtor="P")
        self.assertTrue(eligible_net(a,b))
        for field,value in (("asset","KNC"),("unit",2),("domain","Y"),
                            ("mature",False),("free",False),("consent",False),
                            ("recognized",False)):
            self.assertFalse(eligible_net(a,b|{field:value}))

    def test_panel_independence_and_deleted_evidence(self):
        seats = {str(i): i for i in range(4)}
        opts = dict(first=["0","1"],appeal=["2","3"],eligible=seats,required=2,
                    notice=True,evidence=True,recognized=True)
        self.assertEqual(panel(**opts),"REVIEW_ELIGIBLE")
        for patch, expected in [({"eligible":seats|{"3":0}},"RESELECT_OR_ESCALATE"),
                                ({"appeal":["4","2"]},"RESELECT_OR_ESCALATE"),
                                ({"evidence":False},"INCONCLUSIVE"),
                                ({"notice":False},"INCONCLUSIVE"),
                                ({"recognized":False},"UNRECOGNIZED")]:
            self.assertEqual(panel(**(opts|patch)),expected)

    def test_authority_flags_are_not_coerced(self):
        args = dict(time=0, expires=1, accepted=True, mandate=True, known=True,
                    fresh_required=False, fresh=False, effective_revocation=False,
                    clock_uncertain=False)
        for key in args:
            bad = (-1, False, 1.0, "1") if key in ("time", "expires") else ("false", 1, None)
            for value in bad:
                with self.subTest(key=key, value=value):
                    self.assertRaises(Refusal, evaluate, **(args | {key:value}))
        guards = dict(terms_allow=True, rule_same=True, evidence_complete=True)
        for key in guards:
            self.assertRaises(Refusal, compare, {"A":1}, {"B":1}, **(guards | {key:"false"}))

    def test_no_quorum_from_invalid_counts_or_ambiguous_groups(self):
        opts = dict(first=["A"], appeal=["B"], eligible={"A":"x","B":"y"}, required=1,
                    notice=True, evidence=True, recognized=True)
        self.assertEqual(panel(**opts), "REVIEW_ELIGIBLE")
        for value in (-1, 0, True, 1.0, "1", None):
            for seats in ({}, {"first":[], "appeal":[]}):
                self.assertEqual(panel(**(opts | seats | {"required":value})), "RESELECT_OR_ESCALATE")
        for value in (None, "", " ", "x ", False, 1, [], {}):
            self.assertEqual(panel(**(opts | {"eligible":{"A":"x","B":value}})), "RESELECT_OR_ESCALATE")
        for key in ("notice", "evidence", "recognized"):
            self.assertNotEqual(panel(**(opts | {key:"false"})), "REVIEW_ELIGIBLE")
        self.assertEqual(panel(**(opts | {"first":"A"})), "RESELECT_OR_ESCALATE")

    def test_netting_requires_exact_positive_evidence(self):
        a = dict(asset="USD", unit=1, domain="X", creditor="P", debtor="Q",
                 consent=True, mature=True, free=True, recognized=True)
        b = dict(a, creditor="Q", debtor="P")
        for key in a:
            self.assertFalse(eligible_net(a, {k:v for k,v in b.items() if k != key}))
        for key in ("consent", "mature", "free", "recognized"):
            for value in (1, "false", None):
                self.assertFalse(eligible_net(a | {key:value}, b))
        self.assertFalse(eligible_net(a, b | {"unit":True}))
        self.assertFalse(eligible_net(a | {"domain":""}, b | {"domain":""}))

    def test_generation_and_disposition_type_confusion_cannot_move_units(self):
        b = book()
        args = ["A", 1, "IBC"]
        for value in (False, 0.0, -1, "0"):
            self.assertRaises(Refusal, b.apply, "op", "reserve", args, expected=value, witness=0)
            self.assertRaises(Refusal, b.apply, "op", "reserve", args, expected=0, witness=value)
        self.assertEqual(b, book())
        b.authorized["bad"] = ("X", "A", "B", True, "USD:6:X")
        self.assertRaises(Refusal, act, b, "op", "remap", ["bad", "A", "B", 1])
        self.assertEqual(b.free, {"A":10})
        self.assertEqual(act(b, "op", "reserve", args), "PREPARED")
        self.assertRaises(Refusal, b.apply, "op", "reserve", args, expected=1, witness=True)
        self.assertEqual(b.generation, 1)

    def test_mass_claims_exception_and_budget(self):
        # One common finding, independent local dispositions. Every 10th
        # member excepts. Reserve is a separate capped illustrative subsidy.
        units, free, used, excepted = 100_000, 50_000, set(), set()
        for _ in range(2):
            for i in range(units):
                if i%10 == 0:
                    excepted.add(i)
                elif i not in used and free:
                    used.add(i)
                    free -= 1
        self.assertEqual((len(used), len(excepted), units-len(used)-len(excepted)),
                         (50_000,10_000,40_000))
        self.assertTrue(used.isdisjoint(excepted))


if __name__ == "__main__":
    unittest.main()
