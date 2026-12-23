"""Exercise policy boundaries on the actual register and synthetic, pre-bound facts."""
from dataclasses import replace
from itertools import permutations, product
from pathlib import Path
import json
import unittest

from uncertainty import (EXAMPLE, RULE, Evidence, Handoff, LossBook, binding, contract, divide, gate, handoff,
                         replacement_blockers)

ROOT = Path(__file__).resolve().parent


class Decisions(unittest.TestCase):
    def setUp(self):
        self.p = contract(EXAMPLE.read_text())
        self.facts = [Evidence(k, s, binding(self.p), 100, current=True) for k, s in self.p["required"].items()]

    def blockers(self, facts, t=100):
        return replacement_blockers(self.p, facts, t)

    def test_invalid_profile_cannot_downgrade_owner_requirements(self):
        for patch in (dict(review_end=100), dict(loss_cap=True), dict(funded_cover=11),
                      dict(temporary_hold_cap=11), dict(review_cost_cap=-1), dict(appeal_cost_cap=0), dict(appeal_end=110),
                      dict(next_check=0),
                      dict(on_unknown="ACCEPT"), dict(override=True), dict(required={}),
                      dict(required=dict(self.p["required"], payment="NOT_FOUND"))):
            with self.assertRaises(ValueError):
                contract(json.dumps(dict(self.p, **patch)))
        with self.assertRaises(ValueError):
            contract('{"loss_cap":1,' + EXAMPLE.read_text().lstrip()[1:])

    def test_signed_absence_and_other_owners_cannot_replace_fence(self):
        for status in ["NOT_FOUND", "QUOTE_EXPIRED", "VOID_REQUESTED", "CAPTURED", "UNKNOWN"]:
            facts = [replace(r, status=status) if r.owner == "payment" else r for r in self.facts]
            self.assertIn("payment", self.blockers(facts))
        self.assertFalse(self.blockers(self.facts))
        omitted = Evidence("payment", "FENCED_UNUSED", binding(self.p), 100)
        self.assertTrue(self.blockers([r for r in self.facts if r.owner != "payment"] + [omitted]))
        self.assertTrue(replacement_blockers(dict(self.p, evidence_max_age=10), self.facts, 100))
        self.assertTrue(self.blockers(self.facts, 106))  # fresh at evaluation, stale at use

    def test_delivery_order_prefix_and_conflicting_finality(self):
        for order in permutations(self.facts):
            for k in range(len(order)):
                self.assertTrue(self.blockers(order[:k]))
            self.assertFalse(self.blockers(order + order))
            conflict = Evidence("payment", "CAPTURED", binding(self.p), 100, current=True)
            for i in range(len(order)+1):
                reports = order[:i] + (conflict,) + order[i:]
                self.assertIn("CONFLICT", self.blockers(reports)["payment"])

    def test_wrong_scope_future_and_string_truth(self):
        for r in self.facts:
            other = [x for x in self.facts if x.owner != r.owner]
            for wrong in [replace(r, scope=()), replace(r, observed=101), replace(r, current="true"),
                          replace(r, status=None), replace(r, observed=True)]:
                self.assertIn(r.owner, self.blockers(other + [wrong]))

    def test_every_registered_link_under_partial_evidence(self):
        # This is a generated contract exercise, not a call into 401 live adapters.
        rows = json.loads((ROOT / "register.json").read_text())
        edges = json.loads((ROOT / "graph.json").read_text())
        topics = {r["interaction_id"]: r for r in rows}
        self.assertEqual(len(topics), 28)
        self.assertEqual(len(edges), 401)
        self.assertEqual(len(set(map(tuple, edges))), len(edges))
        matrix = (ROOT / "UNCERTAINTY.md").read_text().splitlines()
        matrix_rows = [line.split("|")[1:-1] for line in matrix if line.startswith("| CMP-")]
        for row in matrix_rows:
            self.assertEqual(len(row), 5)
            self.assertRegex(row[-1].strip(), r"^(PRESERVED|DEFEATED|UNRESOLVED) .+")
        keys = [row[0].strip() for row in matrix_rows]
        self.assertCountEqual(keys, list(topics))
        for a, b, resource, kind in edges:
            self.assertIn(resource, topics[a]["writes"])
            self.assertIn(resource, topics[b]["reads" if kind == "consume" else "writes"])
            # Two writers of one resource compete, even when the second one also reads it.
            self.assertEqual(kind == "shared write", resource in topics[b]["writes"])
            scope = (a, b, resource, "unit-1")
            # An author may supply a current read, or serialize a competing write.
            expected = "CURRENT" if kind == "consume" else "EXCLUSIVE"
            plan = {a: (expected, 1), b: ("LOCAL_AUTHORITY", 1)}
            src = Evidence(a, expected, scope, 100, current=True)
            dst = Evidence(b, "LOCAL_AUTHORITY", scope, 100, current=True)
            self.assertFalse(gate(plan, scope, [src, dst], 101))
            for incomplete in ([dst], [dst, replace(src, status="UNKNOWN")],
                               [dst, replace(src, observed=98)], [dst, replace(src, scope=scope[:-1])],
                               [dst, src, replace(src, status="REVOKED")],
                               [dst, replace(src, current=False)]):
                self.assertIn(a, gate(plan, scope, incomplete, 101))
            # The decision stays local. A ready independent unit can still be used.
            self.assertFalse(gate({b: plan[b]}, scope, [dst], 101))



class ParticipantChoice(unittest.TestCase):
    def setUp(self):
        self.plan = contract(EXAMPLE.read_text())
        self.source = self.plan["choice"]["primary"]
        self.transfer = Handoff(binding(self.plan), self.source, "engine-b/3", 4,
                                True, True, True, True, True, True)

    def result(self, **changes):
        return handoff(self.plan, replace(self.transfer, **changes), self.source, 4, unforeseen=False)

    def test_prior_consent_or_explicit_amendment(self):
        self.assertEqual(self.result(), "ELIGIBLE_FOR_OWNER_CAS")
        for parties in [(), ("guest", "host"), ("guest", "host", "host")]:
            self.assertEqual(self.result(destination="selected-c/1", amendment_signers=parties),
                             "AMEND_OR_DECLINE")
        self.assertEqual(self.result(destination="selected-c/1",
                                     amendment_signers=("guest", "host", "rights-owner")),
                         "ELIGIBLE_FOR_OWNER_CAS")

    def test_even_unanimous_choice_cannot_rewrite_history_or_duplicate_a_writer(self):
        for missing in ["history_complete", "obligations_preserved", "semantics_match",
                        "old_writer_fenced", "destination_accepted", "open_effects_resolved"]:
            for flag in (False, "false", None):
                self.assertEqual(self.result(**{missing: flag}, destination="other",
                                             amendment_signers=tuple(self.plan["choice"]["parties"])),
                                 "OBSERVE_ONLY")
        for wrong in (dict(scope=()), dict(generation=3), dict(source="unappointed"),
                      dict(generation=True)):
            self.assertEqual(self.result(**wrong), "OBSERVE_ONLY")
        self.assertEqual(handoff(self.plan, self.transfer, self.source, 4), "OBSERVE_ONLY")
        self.assertEqual(handoff(self.plan, replace(self.transfer, source="other"),
                                 "other", 4, unforeseen=False), "OBSERVE_ONLY")
        self.assertEqual(handoff(self.plan, self.transfer, self.source, 4, unforeseen=True),
                         "OBSERVE_ONLY")

    def test_unknown_failure_has_no_implied_vendor_or_authority(self):
        c = self.plan["choice"]
        for bad in (dict(unlisted_failure="PICK_DEFAULT"), dict(parties=[]),
                    dict(standby=[self.source]), dict(order=["seller"]*3),
                    dict(weights=[True,28,2]), dict(dispute="")):
            with self.assertRaises(ValueError):
                contract(json.dumps(dict(self.plan, choice=dict(c, **bad))))
        # Declining fallback entirely is a valid choice.
        self.plan["choice"]["standby"] = []
        self.assertEqual(self.result(), "OBSERVE_ONLY")  # old transfer no longer matches
        self.assertEqual(self.result(scope=binding(self.plan)), "AMEND_OR_DECLINE")


class Division(unittest.TestCase):
    def setUp(self):
        self.p = contract(EXAMPLE.read_text())
        self.rule = {k: self.p["choice"][k] for k in RULE}

    def test_an_engine_with_another_rule_divides_nothing(self):
        # Observed with real helpers: 3 units at 70/28/2 gave [2, 0, 1] and [2, 1, 0], and
        # both gave [70, 28, 2] for 100 units. See compare_allocation.py.
        for wrong in ({}, dict(self.rule, allocation="remainder-to-audit-pool/v1"),
                      dict(self.rule, residue="audit-pool"), dict(self.rule, round_at="each-order"),
                      dict(self.rule, residue=None), dict(self.rule, extra="x"),
                      {k: v for k, v in self.rule.items() if k != "residue"}):
            for units in (3, 100):
                with self.subTest(wrong=wrong, units=units), self.assertRaises(ValueError):
                    divide(self.p, units, wrong)

    def test_the_same_rule_divides_every_unit_once(self):
        self.assertEqual(list(divide(self.p, 3, self.rule).values()), [2, 1, 0])
        self.assertEqual(list(divide(self.p, 100, self.rule).values()), [70, 28, 2])
        for units in range(301):
            self.assertEqual(sum(divide(self.p, units, self.rule).values()), units)
        for wrong in (True, -1, 1.0, None):
            with self.assertRaises(ValueError):
                divide(self.p, wrong, self.rule)

    def test_the_accepted_order_breaks_a_tie_and_not_the_name(self):
        tie = dict(self.p, choice=dict(self.p["choice"], order=["B", "A"], weights=[1, 1]))
        self.assertEqual(divide(tie, 1, self.rule), {"B": 1, "A": 0})


class Recovery(unittest.TestCase):
    def setUp(self):
        self.p = contract(EXAMPLE.read_text())
        self.book = LossBook(self.p, 4)

    def call(self, event, action, ref, n, tick=101, **override):
        args = dict(tick=tick, epoch=4, group=self.p["loss_group"], approved=True)
        if action in ("review", "appeal"):
            args["party"] = "guest"
        args.update(override)
        return self.book.apply(event, action, ref, n, **args)

    def test_refiling_shares_cost_and_deadline(self):
        self.call("a", "review", "alias1", 2)
        self.assertEqual(self.call("a", "review", "alias1", 2), "REPLAY")
        self.call("b", "review", "other-forum", 1)
        with self.assertRaises(ValueError):
            self.call("c", "review", "alias2", 1)
        self.call("h", "hold", "alias1", 4)
        with self.assertRaises(ValueError):
            self.call("hh", "hold", "appeal", 1)
        self.call("x", "reserve", "fund", 6)
        with self.assertRaises(ValueError):
            self.call("d", "hold", "alias2", 1, 110)
        self.assertEqual((self.book.held, self.book.review_cost, self.book.position()["pending"]), (0,3,6))
        with self.assertRaises(ValueError):
            self.call("i", "hold", "alias1", 1, 109)
        self.assertEqual(self.book.position()["available"], 0)

    def test_no_party_can_use_up_the_appeal_of_another(self):
        for i in range(self.p["review_cost_cap"]):
            self.call(f"flood{i}", "review", f"alias{i}", 1, party="host")
        with self.assertRaises(ValueError):
            self.call("more", "review", "alias9", 1, party="host")
        self.call("answer", "review", "defence", self.p["review_cost_cap"], party="guest")
        # Reviews never use the appeal budget, and an appeal is possible after the review has ended.
        self.call("appeal", "appeal", "round2", self.p["appeal_cost_cap"], 115, party="guest")
        self.call("appeal2", "appeal", "round2-host", 1, 115, party="host")
        # The late one is last, because even a refused call moves the clock of the owner.
        for event, party, units, tick in (("over", "guest", 1, 116), ("stranger", "visitor", 1, 116),
                                          ("nobody", None, 1, 116), ("late", "host", 1, 120)):
            with self.assertRaises(ValueError):
                self.call(event, "appeal", "again", units, tick, party=party)
        with self.assertRaisesRegex(ValueError, "changed retry"):  # a replay for somebody else
            self.call("appeal", "appeal", "round2", self.p["appeal_cost_cap"], 121, party="host")

    def test_one_reference_is_reserved_once(self):
        self.call("r1", "reserve", "fund", 1)
        with self.assertRaises(ValueError):
            self.call("r2", "reserve", "fund", 1)
        self.assertEqual(self.book.position()["pending"], 1)

    def test_invalid_approval_group_writer_and_amount(self):
        for patch in [dict(approved="false"), dict(group="another"), dict(epoch=3), dict(epoch=True)]:
            with self.assertRaises(ValueError):
                self.call("r", "reserve", "fund", 1, **patch)
        for bad in (True, 0, -1, 3.5, "2"):
            with self.assertRaises(ValueError):
                self.call("r", "reserve", "fund", bad)
        self.assertFalse(self.book.history)

    def test_late_refund_cannot_release_an_uncertain_draw(self):
        self.call("x", "reserve", "fund", 6)
        self.call("y", "credit", "rail", 7)
        self.assertEqual(self.book.position()["at_risk"], 3)
        self.assertEqual(self.book.position()["available"], 0)
        self.call("z", "paid", "fund", 6)
        self.assertEqual(self.book.position()["excess"], 3)
        with self.assertRaises(ValueError):
            self.call("r", "reserve", "appeal", 1)
        with self.assertRaises(ValueError):
            self.call("v", "fenced", "fund", 6)

    def test_non_use_and_changed_retries(self):
        self.call("x", "reserve", "fund", 6)
        self.call("y", "credit", "rail", 7)
        for args in [("x","reserve","fund",4), ("r","credit","rail",7),
                     ("f","fenced","fund",3), ("t","credit","fund",6)]:
            with self.assertRaises(ValueError):
                self.call(*args)
        self.call("v", "fenced", "fund", 6)
        self.assertEqual(self.book.position()["available"], 3)
        self.call("r", "reserve", "appeal", 3)
        self.assertEqual(self.call("x", "reserve", "fund", 6), "REPLAY")
        self.assertEqual(self.book.position()["pending"], 3)

    def test_concurrent_serializations_respect_both_caps(self):
        # Independent ledger receipts represent disjoint sources for one loss.
        for credit, first, second in product(range(11), range(1,8), range(1,8)):
            for order in (("a", first, "b", second), ("b", second, "a", first)):
                self.book = LossBook(self.p, 4)
                if credit:
                    self.call("c", "credit", "rail", credit)
                remaining = min(6, 10-credit)
                for ref, amount in (order[:2], order[2:]):
                    if amount > remaining:
                        with self.assertRaises(ValueError):
                            self.call(ref, "reserve", ref, amount)
                    else:
                        self.call(ref, "reserve", ref, amount)
                        remaining -= amount
                    self.assertEqual(self.book.position()["available"], remaining)

    def test_review_deadline_and_credit_name_collision(self):
        # No review spend at or after review_end, even while the budget is not used up.
        self.call("a", "review", "alias1", 1, tick=101)
        with self.assertRaises(ValueError):
            self.call("b", "review", "alias2", 1, tick=110)
        self.assertEqual(self.book.review_cost, 1)

        # A draw cannot reuse a reference that a credit already has.
        book2 = LossBook(self.p, 4)
        book2.apply("c1", "credit", "shared-ref", 2, tick=101, epoch=4,
                    group=self.p["loss_group"], approved=True)
        with self.assertRaises(ValueError):
            book2.apply("r1", "reserve", "shared-ref", 1, tick=101, epoch=4,
                        group=self.p["loss_group"], approved=True)
        self.assertEqual(book2.position()["pending"], 0)

    def test_additional_unguarded_boundaries(self):
        # gate rejects an empty required-dependency plan.
        records = [Evidence(k, s, binding(self.p), 100, current=True)
                   for k, s in self.p["required"].items()]
        with self.assertRaises(ValueError):
            gate({}, binding(self.p), records, 100)
        # contract rejects next_check > evidence_max_age and all-zero allocation weights.
        with self.assertRaises(ValueError):
            contract(json.dumps(dict(self.p, next_check=self.p["evidence_max_age"] + 1)))
        with self.assertRaises(ValueError):
            contract(json.dumps(dict(self.p, choice=dict(self.p["choice"], weights=[0, 0, 0]))))
        # Another profile, effect or list of protected services is another agreement.
        for patch in (dict(profile="WWAA-UNCERTAINTY/9"), dict(effect="cancel"),
                      dict(preserve=["lookup", "appeal"]), dict(reviewer=" ")):
            with self.assertRaises(ValueError):
                contract(json.dumps(dict(self.p, **patch)))
        # handoff rejects self-handoff (destination == current), blank destination, bad generation.
        src = self.p["choice"]["primary"]
        t = Handoff(binding(self.p), src, src, 4, True, True, True, True, True, True,
                    amendment_signers=tuple(self.p["choice"]["parties"]))
        self.assertEqual(handoff(self.p, t, src, 4, unforeseen=False), "OBSERVE_ONLY")
        self.assertEqual(handoff(self.p, replace(t, destination=""), src, 4, unforeseen=False),
                         "OBSERVE_ONLY")
        self.assertEqual(handoff(self.p, replace(t, destination="engine-b/3", generation=1),
                                 src, True, unforeseen=False), "OBSERVE_ONLY")


if __name__ == "__main__":
    unittest.main()
