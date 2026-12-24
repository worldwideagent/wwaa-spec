"""Offline mutation checks. Run with python -B composition/test_checker.py."""

import copy
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

import boundaries
import economic_checks
import model
import product_checks
from boundary_cases import cases
from check import (
    SPEC,
    check_order,
    check_packages,
    check_products,
    check_schedules,
    check_workflow,
    workflow_text,
)
from register import compile_register, load_rows, read, validate


class BoundaryChecks(unittest.TestCase):
    def setUp(self):
        self.cases = {c.topic: c for c in cases(boundaries.Case, boundaries.Step)}

    def test_every_omitted_premise_has_a_replayable_counterexample(self):
        self.assertEqual(self.cases.keys(), boundaries.TOPICS)
        for name, case in self.cases.items():
            with self.subTest(name=name):
                result = boundaries.verify(case)
                self.assertEqual(result["can_recover"], result["states"])
                with self.assertRaises(boundaries.Violation):
                    boundaries.replay(boundaries.mutant(case), result["counterexample"])

    def test_missing_recovery_is_detected_even_when_the_happy_path_works(self):
        case = self.cases["EXIT"]
        broken = replace(case, rules=tuple(x for x in case.rules if x.name != "fetch"))
        self.assertTrue(boundaries.replay(broken, broken.normal).saw("copy"))
        with self.assertRaisesRegex(ValueError, "no path to goal"):
            boundaries.explore(broken)

    def test_repeated_effect_on_a_self_loop_is_observed(self):
        case = boundaries.mutant(self.cases["HOLD"])
        with self.assertRaisesRegex(boundaries.Violation, "duplicate effect"):
            boundaries.replay(case, "credit credit")

    def test_sender_pass_cannot_cover_an_absent_receiver_check(self):
        peer = product_checks.PEER_REQUIRED
        self.assertEqual(len(set(peer)), 4)
        self.assertEqual(
            [r.removeprefix("poc:") for r in product_checks.required("ROUTE") if r.startswith("poc:")],
            peer,
        )
        for missing in peer:
            log = "".join(node + " PASSED [100%]\n" for node in peer if node != missing)
            with self.assertRaises(ValueError):
                product_checks.check_output(log, peer)

    def test_empty_skipped_or_duplicated_node_ids_do_not_qualify(self):
        node = product_checks.required("HOLD")[0].removeprefix("sdk:")
        line = node + " PASSED [100%]\n"
        product_checks.check_output(line, [node])
        for log in ("", line.replace("PASSED", "SKIPPED"), line + line, line.replace("[lien]", "[other]")):
            with self.assertRaises(ValueError):
                product_checks.check_output(log, [node])

    def test_vacuous_monitor_is_rejected(self):
        case = replace(self.cases["ROUTE"], oracle=lambda *args: True)
        with self.assertRaisesRegex(ValueError, "insensitive"):
            boundaries.verify(case)


class ScheduleChecks(unittest.TestCase):
    def test_hidden_owner_conflicts_and_admission_loss(self):
        for prior, later in (("void", "capture"), ("capture", "void"), ("refund6", "capture")):
            before = model.State(payment=prior)
            self.assertEqual(
                model.oracle(before, later, before._replace(payment=later)), "payment history rewritten"
            )
        before = model.State(payment="void", observed="void", adjustment=8, admitted=1, closed=7)
        self.assertEqual(model.oracle(before, "restore", before._replace(admitted=0)), "lost history")

    def test_retry_must_match_signed_dispatch(self):
        row = self.examples["CBR"]
        other = "B" if row["winner"] == "C" else "C"
        fake = dict(row, winner=other, retry_claims={other: "RESERVED", row["winner"]: "REFUSED"})
        with self.assertRaises(ValueError):
            check_order(fake)
        with self.assertRaises(ValueError):
            check_order(dict(row, retry_claims={}))

    def setUp(self):
        self.stress = read("schedules.json")
        self.examples = {row["transactions"]: row for row in self.stress["schedules"]}

    def test_all_orders_and_aggregate_counters(self):
        check_schedules(self.stress)
        self.assertEqual(set(self.examples), {"RBC", "RCB", "BRC", "CRB", "BCR", "CBR"})
        with self.assertRaises(ValueError):
            check_schedules(dict(self.stress, seed=self.stress["seed"] + 1))
        self.stress["distribution"]["retry"]["True"] += 1
        with self.assertRaises(ValueError):
            check_schedules(self.stress)

    def test_each_order_requires_observed_results_and_consistent_claims(self):
        for order, row in self.examples.items():
            for claims in ({"B": "RESERVED", "C": "RESERVED"}, {}):
                with self.subTest(order=order, claims=claims), self.assertRaises(ValueError):
                    check_order(dict(row, claims=claims))
            with self.subTest(order=order, field="retry"), self.assertRaises(ValueError):
                check_order(dict(row, retry=not row["retry"]))
            for index in range(3):
                for field, value in (("result", "PENDING"), ("generation", True), ("purchase", "SETTLED")):
                    wrong = copy.deepcopy(row)
                    wrong["observed"][index][field] = value
                    with self.subTest(order=order, index=index, field=field), self.assertRaises(ValueError):
                        check_order(wrong)

    def test_one_refusal_can_never_become_a_retry_winner_before_release(self):
        row = self.examples["BRC"]
        with self.assertRaises(ValueError):
            check_order(dict(row, winner="B"))
        claims = {"B": "RESERVED", "C": "REFUSED"}
        with self.assertRaises(ValueError):
            check_order(dict(row, claims=claims))


class ObservationChecks(unittest.TestCase):
    def test_check_values_order_and_explicit_omissions(self):
        good = read("product-results.json")
        vectors = read("journeys.json")
        check_products(good, vectors)
        for name in good:
            wrong = copy.deepcopy(good)
            wrong[name]["observations"].clear()
            with self.subTest(name=name), self.assertRaises(ValueError):
                check_products(wrong, vectors)
        for mutation in (
            lambda report: report["observations"].reverse(),
            lambda report: report["observations"][0].update(evidence=" "),
            lambda report: report["observations"][0].update(checked={}),
            lambda report: report["observations"][2]["checked"].update(cad=0),
            lambda report: report["observations"][2]["checked"].update(seats=1),
            lambda report: report.update(scope="production-qualified"),
            lambda report: report.update(unobserved_events=[]),
        ):
            wrong = copy.deepcopy(good)
            mutation(wrong["JNY-01"])
            with self.assertRaises(ValueError):
                check_products(wrong, vectors)


class RegisterChecks(unittest.TestCase):
    def setUp(self):
        self.evidence = read("evidence.json")
        self.candidate = read("candidate.json")
        self.requirements = read("inventory.json")["identifiers"]

    def validate(self, raw, evidence):
        validate(compile_register(raw, evidence), evidence, self.candidate, self.requirements)

    def test_results_for_a_different_manuscript_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "wrong manuscript"):
            self.validate(load_rows(), dict(self.evidence, manuscript="0" * 40))

    def test_recompilation_cannot_hide_a_weakened_contract(self):
        self.validate(load_rows(), self.evidence)
        for key, change in (
            ("tests", "sdk:wwaa_core/spine_journal.py"),
            ("tests", "sdk:tests/test_compute_scope.py"),
            ("writes", "watermark"),
        ):
            raw = load_rows()
            next(r for r in raw if r["topic"] == "SPINE")[key] = change
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.validate(raw, self.evidence)

    def test_new_failures_and_stale_package_reports_are_rejected(self):
        summary = read("openstay-results.json")
        with self.assertRaises(ValueError):
            check_packages(summary, "other-revision")
        summary["packages"]["NODE"]["failed"] = 1
        with self.assertRaises(ValueError):
            check_packages(summary, self.evidence["commits"]["poc"])

    def test_model_only_entry_cannot_inherit_product_verdict(self):
        rows = compile_register(load_rows(), self.evidence)
        row = next(r for r in rows if r["interaction_id"] == "CMP-CARE-001")
        row["evidence_strength"].append("locally-tested")
        with self.assertRaises(ValueError):
            validate(rows, self.evidence, self.candidate, self.requirements)

    def test_removed_product_observation_is_detected(self):
        changed = copy.deepcopy(self.evidence)
        changed["runs"]["HOLD"]["cases"].pop()
        with self.assertRaises(ValueError):
            self.validate(load_rows(), changed)

    def test_evidence_is_specific_to_the_command(self):
        for change in (
            {"command": "false", "observed": "never executed"},
            {"command": self.evidence["runs"]["GATEWAY"]["command"]},
            {"command": "python -B -m pytest tests/test_spine_composition.py || true"},
            {"observed": " "},
        ):
            bad = copy.deepcopy(self.evidence)
            bad["runs"]["SPINE"].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.validate(load_rows(), bad)

    def test_every_observer_family_has_an_independent_pass(self):
        nodes = economic_checks.REQUIRED
        lines = [node + " PASSED" for node in nodes]
        product_checks.check_output("\n".join(lines), nodes)
        for line in lines:
            with self.assertRaises(ValueError):
                product_checks.check_output("\n".join(x for x in lines if x != line), nodes)
        report = economic_checks.inventory(self.candidate["sdk"]["revision"])
        self.assertEqual(len(report["rules"]), 25)
        self.assertEqual(len(report["tests"]), 12)
        self.assertFalse(report["posting_authority"])
        self.assertFalse(report["production_qualified"])

    def test_observer_checks_pin_cannot_authorize_a_posting(self):
        families = economic_checks.inventory("fixture")["tests"]
        rows = [{"case": case, "test": tests[0], "result": "passed"} for case, tests in families.items()]
        expected = {"source": "fixture"}
        report = {
            "profile": "VOUCH-LIQUIDITY/0.1", "sdk": "5.6.2", "mode": "OBSERVE", "posting_authority": False,
            "results": {"tests": 12, "failures": 0, "errors": 0, "skipped": 0},
            "scenarios": rows, "sha256": expected,
            "command": "python -m pytest -q tests/test_liquidity*.py -k liq_t",
            "edition": (
                "https://github.com/worldwideagent/wwaa-spec/blob/a6e9373dbdadba383ea21aafdfb647f85a77ea82/"
                "docs/v5.6.2/WWAA-KNC-economics.md#page-745c"
            ),
        }
        economic_checks.check_report(report, expected)
        # The fresh rerun includes two other files. Their cases cannot stand
        # in for the narrower observation command in the archived report.
        substitute = copy.deepcopy(rows)
        substitute[5]["test"] = families["LIQ-T06"][-1]
        for wrong in (
            dict(report, posting_authority=True),
            dict(report, sha256={}),
            dict(report, scenarios=rows[1:]),
            dict(report, scenarios=[dict(rows[0], test=rows[-1]["test"]), *rows[1:]]),
            dict(report, scenarios=substitute),
            dict(report, command="pytest -k unrelated"),
            dict(report, edition="v5.6"),
            dict(report, results=dict(report["results"], errors=False)),
        ):
            with self.assertRaises(ValueError):
                economic_checks.check_report(wrong, expected)

    def test_commented_pins_and_disabled_steps_do_not_count(self):
        workflow = workflow_text(SPEC)
        commits = self.evidence["commits"]
        check_workflow(workflow, commits)
        for bad in (
            "\n".join("# " + line for line in workflow.splitlines()),
            workflow.replace("ref: " + commits["sdk"], "# ref: " + commits["sdk"]),
            workflow.replace(
                "run: python -B composition/check.py full", "# run: python -B composition/check.py full"
            ),
            workflow.replace(
                "run: python -B composition/check.py release",
                "# run: python -B composition/check.py release",
            ),
            workflow.replace("python -B docs/v5.6.2/verify.py", "# missing verifier"),
            workflow.replace(" --parent docs/v5.6.1", ""),
            workflow.replace(" --wire", ""),
            workflow.replace(" --benchmark", ""),
            workflow.replace("python -B tools/challenge_examples.py", "# missing challenge cases"),
            workflow.replace("python -B policy_lab.py", "# missing economic checks"),
            workflow.replace("python -B composition/test_standing_sdk.py", "# missing standing check"),
            workflow.replace("--false-hook veto", "--false-hook historical"),
            workflow.replace("python -B composition/test_downstream.py", "# missing receiver"),
            workflow.replace("path: sdk-evidence", "path: other"),
            workflow.replace('node-version: "24"', 'node-version: "18"'),
            workflow.replace("tests/test_commerce_effects.py", "tests/other.py"),
            workflow.replace("git diff --exit-code", "git diff"),
            workflow.replace("    steps:", "    if: false\n    steps:"),
            workflow.replace("  peer:", "  peer:\n    needs: review"),
            workflow.replace("run: python -B composition/check.py peer", "# peer"),
            workflow.replace("  peer:", "  peer:\n    continue-on-error: true"),
            workflow.split("  peer:")[0],
        ):
            with self.assertRaises(ValueError):
                check_workflow(bad, commits)

    def test_an_active_workflow_is_the_reviewed_template(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            template, active = root / "ci/composition.yml", root / ".github/workflows/composition.yml"
            active.parent.mkdir(parents=True)
            active.write_text("name: only here\n")
            with self.assertRaises(ValueError):
                workflow_text(root)
            template.parent.mkdir()
            template.write_text("name: reviewed\n")
            with self.assertRaises(ValueError):
                workflow_text(root)
            active.write_bytes(template.read_bytes())
            self.assertEqual(workflow_text(root), "name: reviewed\n")
            active.unlink()
            self.assertEqual(workflow_text(root), "name: reviewed\n")


if __name__ == "__main__":
    unittest.main()
