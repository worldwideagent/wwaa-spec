"""CORE-103 discriminating histories. Test-only observations, no live credentials."""
import csv
from dataclasses import replace
from itertools import permutations, product
import json
from pathlib import Path
import re
import unittest

from reliance import BOUND, WORLDS, Observation, assess, display

HERE = Path(__file__).resolve().parent
DOC = HERE.parent / "docs/proposals/evidence-reliance"
REPORT = Observation("inn", True)
ROW = Observation("monitor", True)
OPEN = Observation("calendar", True)
BASE = (REPORT, ROW, OPEN)


def view(history, sources):
    """The hidden allocation and ordering NEVER enter assess() as truth labels."""
    allocated, opened = history
    signals = {"inn": True, "monitor": allocated, "calendar": opened}
    return tuple(Observation(source, signals[source]) for source in sources)


def witness(classifier):
    for history in WORLDS:
        if classifier(view(history, ["inn"])) == "YES" and not all(history):
            return history
    return None


class Histories(unittest.TestCase):
    def test_identical_views_with_opposite_answers(self):
        good, bad = (True, True), (True, False)
        for sources in [("inn",), ("inn", "monitor")]:
            self.assertEqual(view(good, sources), view(bad, sources))
            self.assertEqual(assess(view(good, sources)).conclusion, "GAP")
        for history in [good, bad]:
            result = assess(view(history, ("inn", "monitor", "calendar")))
            self.assertEqual(result.conclusion, "YES" if all(history) else "NO")
            self.assertEqual(result.occurrence, "YES")

    def test_detector_exposes_false_success(self):
        self.assertIsNotNone(witness(lambda seen: assess(seen).report))
        self.assertIsNone(witness(lambda seen: assess(seen).conclusion))

    def test_every_visible_subset_against_hidden_truth(self):
        names = ("inn", "monitor", "calendar")
        checked = 0
        for visible in product((False, True), repeat=len(names)):
            sources = tuple(s for s, use in zip(names, visible) if use)
            for history in WORLDS:
                seen = view(history, sources)
                peers = [w for w in WORLDS if view(w, sources) == seen]
                answers = {all(w) for w in peers}
                expected = "GAP" if len(answers) > 1 else "YES" if True in answers else "NO"
                result = assess(seen)
                self.assertEqual(result.possible, tuple(peers))
                self.assertEqual(result.conclusion, expected)
                checked += 1
        self.assertEqual(checked, 32)

    def test_conflicting_relay_never_wins_by_arrival(self):
        facts = BASE + (replace(OPEN, yes=False),)
        for order in permutations(facts):
            result = assess(order + order[:1])
            self.assertEqual(result.conclusion, "CONFLICT")
            self.assertEqual(display(result, "allow-provisional", "PRESERVED").text,
                             "refer discrepancy")

    def test_claim_does_not_override_missing_allocation(self):
        result = assess([REPORT, replace(ROW, yes=False)])
        self.assertEqual((result.report, result.occurrence, result.conclusion), ("YES", "NO", "NO"))
        self.assertEqual(display(result, "allow-provisional", "PRESERVED").text, "refer discrepancy")
        self.assertEqual(assess([REPORT, replace(ROW, yes=False, complete=False)]).occurrence, "GAP")

    def test_no_new_evidence_from_duplication_or_common_control(self):
        for source in ("shared-calendar", "managed-calendar", "outsourced", "unknown"):
            data = [REPORT, ROW, Observation("agent-copy", True), Observation(source, True)]
            self.assertEqual(assess(data * 3).conclusion, "GAP")
        self.assertEqual(assess([REPORT, Observation("mirror", True), OPEN]).conclusion, "GAP")
        self.assertEqual(assess(BASE * 3), assess(BASE))

    def test_rebinding_and_unrelated_accusation(self):
        for key in vars(BOUND):
            alien = replace(OPEN, scope=replace(BOUND, **{key: "another"}))
            self.assertEqual(assess([ROW, alien]).conclusion, "GAP")
            self.assertEqual(assess(BASE + (replace(alien, yes=False),)), assess(BASE))
        self.assertEqual(assess(BASE + (Observation("stranger", False),)), assess(BASE))

    def test_accepted_trust_cannot_change_the_underlying_check(self):
        appraisal = assess([REPORT])
        trusted = display(appraisal, "allow-provisional", "PRESERVED")
        strict = display(appraisal, "independent", "PRESERVED")
        self.assertEqual(trusted.assumptions, ("guest trusts inn for display only",))
        self.assertEqual(strict.text, "withhold conclusion")
        self.assertEqual((appraisal.report, appraisal.conclusion), ("YES", "GAP"))
        self.assertEqual(display(assess([]), "allow-provisional", "PRESERVED"), strict)
        self.assertEqual(trusted.exposure, strict.exposure)

    def test_no_display_without_current_permission(self):
        for facts in (BASE, [REPORT]):
            for policy in ("independent", "allow-provisional"):
                for standing, expected in (("UNRESOLVED", "hold disclosure"),
                                           ("DEFEATED", "refuse disclosure")):
                    d = display(assess(facts), policy, standing)
                    self.assertEqual((d.text, d.assumptions), (expected, ()))
                self.assertEqual(display(assess(facts), policy, "PRESERVED", prior_unknown=True).text,
                                 "reconcile previous disclosure")

    def test_assessment_never_releases_another_owners_exposure(self):
        for a, o in WORLDS:
            assessed = assess(view((a, o), ("inn", "monitor", "calendar")))
            for policy in ("independent", "allow-provisional"):
                result = display(assessed, policy, "PRESERVED")
                self.assertEqual(result.exposure, "retain eight units pending payment owner")

    def test_expiry_changes_new_reliance_only(self):
        past = assess(BASE, tick=109)
        later = assess(BASE, tick=110)
        self.assertEqual((past.conclusion, later.conclusion), ("YES", "GAP"))
        self.assertIn("expired", later.limits)
        self.assertEqual(assess([replace(ROW, usable_until=101), OPEN], 101).occurrence, "GAP")

    def test_recheck_and_decisive_counterexample(self):
        with self.assertRaises(ValueError):
            display(assess(BASE, tick=109), "independent", "PRESERVED", tick=110)
        closed = assess([replace(OPEN, yes=False)])
        self.assertEqual((closed.occurrence, closed.conclusion), ("GAP", "NO"))
        self.assertEqual(set(closed.possible), {(False, False), (True, False)})

    def test_malformed_values_and_unknown_policy(self):
        for edit in [dict(complete="false"), dict(yes=1), dict(usable_until=True)]:
            with self.assertRaises(ValueError):
                assess([replace(ROW, **edit)])
        with self.assertRaises(ValueError):
            display(assess(BASE), "new-default", "PRESERVED")
        with self.assertRaises(ValueError):
            display(assess(BASE), "independent", "APPROVED")


class Traceability(unittest.TestCase):
    def test_interaction_index(self):
        with (HERE / "interactions.psv").open() as f:
            topics = [r["topic"] for r in csv.DictReader(f, delimiter="|")]
        self.assertEqual(len(set(topics)), 28)
        matrix = re.findall(r"^\| ([A-Z]+) \| ", (DOC / "MATRIX.md").read_text(), re.M)
        self.assertEqual(matrix, topics)
        with (DOC / "pairs.psv").open() as f:
            cases = csv.DictReader(f, delimiter="|")
            self.assertEqual(cases.fieldnames, ("topic proposition same_view true_history false_history "
                                                "distinguishing_check safe_if_unknown").split())
            rows = list(cases)
        self.assertEqual([r["topic"] for r in rows], topics)
        for r in rows:
            self.assertNotIn(None, r)
            self.assertTrue(all(v and v.strip() for v in r.values()), r)
            self.assertNotEqual(r["true_history"], r["false_history"])
        # A document locator is not a passing conformance case.
        index = json.loads((HERE / "requirements.json").read_text())
        candidates = [x for x in index["identifiers"].values()
                      if x["category"] == "requirement candidate"]
        self.assertEqual(len(candidates), 1013)
        self.assertEqual(sum(bool(x["direct_register_links"]) for x in candidates), 89)
        keys = {f"CMP-{topic}-001" for topic in topics}
        for x in candidates:
            self.assertTrue(x["candidate_interactions"] and set(x["candidate_interactions"]) <= keys)


if __name__ == "__main__":
    unittest.main()
