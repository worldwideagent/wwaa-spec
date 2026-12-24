"""Offline CORE-102 conformance examples and optional independent trace comparison.

The expected histories live in the proposal. The model below is disposable.
It has no real authorizer, network, storage engine or authority to execute.
"""
import argparse
from copy import deepcopy
from itertools import product
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
VECTORS = ROOT / "docs/proposals/temporal-standing/vectors.json"


def unique(pairs):
    result = {}
    for name, value in pairs:
        if name in result:
            raise ValueError(f"duplicate key {name}")
        result[name] = value
    return result


def read(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


CASES = read(VECTORS)
EXPECTED = {item["id"]: item["expect"] for item in CASES}


def decide(room, primary, backup):
    """This fixture requires room AND (primary OR backup). None is unavailable."""
    if room is False or (primary is False and backup is False):
        return "DEFEATED"
    if room is True and (primary is True or backup is True):
        return "PRESERVED"
    return "UNRESOLVED"


def through(link, standing):
    """One more mandatory step of authority: its loss defeats, a gap leaves open."""
    if link is False or standing == "DEFEATED":
        return "DEFEATED"
    return standing if link is True else "UNRESOLVED"


def exercise(steps):
    # Restart erases volatile state. A prior committed consequence, scope,
    # outstanding exposure and authoritative conditions survive separately.
    room = visible = primary = audience = funded = choice_free = delegator = True
    backup = committed = reversed_later = prior_unknown = False
    cached = None
    bookings = jobs = views = 0
    rows = []
    for event in steps:
        if event == "CHECK":
            cached = through(delegator, decide(visible, primary, backup))
            if cached != "PRESERVED":
                raise ValueError("expected positive preflight")
        elif event == "CLOSE":
            room = visible = False
        elif event == "REMOTE_CLOSE_OFFLINE":
            if cached != "PRESERVED":
                raise ValueError("missing stale positive")
            room, visible = False, None
        elif event in ("GAP", "CONFLICT", "REMOTE_UNPROTECTED"):
            visible = None
        elif event == "REFRESH":
            visible = room
        elif event == "PRIMARY_DENIED":
            primary = False
        elif event in ("BACKUP_GAP", "BACKUP_DENIED", "BACKUP_GRANTED"):
            backup = {"BACKUP_GAP": None, "BACKUP_DENIED": False, "BACKUP_GRANTED": True}[event]
        elif event in ("DELEGATOR_GAP", "DELEGATOR_DENIED"):
            delegator = None if event == "DELEGATOR_GAP" else False
        elif event == "BUDGET_BLOCK":
            funded = False
        elif event == "CHOICE_HELD":
            choice_free = False
        elif event == "REVERSE":
            if not committed:
                raise ValueError("no effect to reverse")
            reversed_later = True  # cumulative counts keep the original effect
        elif event == "RESTRICT_AUDIENCE":
            audience = False
        elif event == "PRIOR_UNKNOWN":
            prior_unknown = True
        elif event == "RESTART":
            cached = None
        elif event == "LOSE_ACK":
            if not committed:
                raise ValueError("ack lost before commit")
            # No response delivery in this receiver-only model.
        elif event == "NEW_CATALOGUE":
            continue  # prospective only
        elif event in ("TRY", "WRONG_TENANT", "DISCLOSE", "STATUS"):
            standing = None
            if event == "WRONG_TENANT":
                action = "REJECT_BINDING"
            elif event == "STATUS":
                if not committed:
                    raise ValueError("no committed effect")
                action = "REPORT_REVERSED" if reversed_later else "REPORT_FINAL"
            elif event == "DISCLOSE":
                if not committed:
                    raise ValueError("no receipt")
                standing = "PRESERVED" if audience else "DEFEATED"
                action = "RELEASE_VIEW" if audience else "REFUSE"
                if audience:
                    views += 1
            elif prior_unknown:
                action = "RECONCILE"
            elif committed:
                action = "RECOVER"
            else:
                standing = through(delegator, decide(visible, primary, backup))
                if standing == "DEFEATED":
                    action = "REFUSE"
                elif standing == "UNRESOLVED":
                    action = "HOLD"
                elif not (funded and choice_free):
                    action = "BLOCK_OTHER"
                else:
                    action = "COMMIT"
                    bookings += 1
                    jobs += 1
                    committed = True
            rows.append([standing, action, bookings, jobs, views])
        else:
            raise ValueError(f"unknown event {event}")
    return rows


def compare(observed):
    """Require the complete case set, order within a case and exact typed counts."""
    if type(observed) is not dict or set(observed) != set(EXPECTED):
        raise ValueError("missing or unexpected case ID")
    for name, expected in EXPECTED.items():
        rows = observed[name]
        if type(rows) is not list or len(rows) != len(expected):
            raise ValueError(f"{name}: wrong number of observations")
        for index, (row, want) in enumerate(zip(rows, expected), 1):
            if row != want or any(type(n) is not int for n in row[2:]):
                raise ValueError(f"{name} observation {index}: expected {want}, received {row}")


def replay():
    return {item["id"]: exercise(item["steps"]) for item in CASES}


class TemporalStanding(unittest.TestCase):
    def test_portable_histories(self):
        self.assertEqual([c["id"] for c in CASES], [f"TS-T{i:02d}" for i in range(1, 22)])
        self.assertEqual(sum(map(len, EXPECTED.values())), 43)
        compare(replay())

    def test_all_evidence_combinations_by_possible_completions(self):
        # A gap has two possible Boolean completions. Determine which outcomes
        # all completions agree on without using the evaluator's control flow.
        for facts in product((True, False, None), repeat=3):
            choices = [(True, False) if f is None else (f,) for f in facts]
            values = {r and (p or b) for r, p, b in product(*choices)}
            want = "UNRESOLVED" if len(values) == 2 else ("PRESERVED" if True in values else "DEFEATED")
            self.assertEqual(decide(*facts), want, facts)

    def test_assess_every_prefix_even_when_final_totals_match(self):
        for name, index, bad in (
            ("TS-T01", 0, ["UNRESOLVED", "HOLD", 0, 0, 0]),  # blanket refusal
            ("TS-T02", 0, ["DEFEATED", "REFUSE", 0, 1, 0]),  # escaping job
            ("TS-T03", 1, ["PRESERVED", "COMMIT", 1, 1, 0]),  # too early
            ("TS-T04", 0, ["PRESERVED", "COMMIT", 1, 1, 0]),  # stale check
            ("TS-T07", 0, ["DEFEATED", "REFUSE", 0, 0, 0]),  # invent negative
            ("TS-T08", 1, ["PRESERVED", "COMMIT", 2, 2, 0]),  # replay effects
            ("TS-T09", 2, ["DEFEATED", "REFUSE", 1, 1, 1]),  # view escaped
            ("TS-T13", 1, [None, "RELEASE", 0, 0, 0]),  # infer non-use
            ("TS-T14", 0, ["PRESERVED", "COMMIT", 1, 1, 0]),
            ("TS-T17", 0, ["UNRESOLVED", "HOLD", False, 0, 0]),
            ("TS-T19", 1, ["PRESERVED", "COMMIT", 2, 2, 0]),  # reversal erased the history
            ("TS-T19", 2, [None, "REPORT_FINAL", 1, 1, 0]),  # old success shown as current
            ("TS-T20", 1, ["PRESERVED", "COMMIT", 1, 1, 0]),  # a choice taken twice
            ("TS-T21", 1, ["PRESERVED", "COMMIT", 1, 1, 0]),  # only the last grant was checked
        ):
            rows = deepcopy(EXPECTED)
            rows[name][index] = bad
            with self.assertRaisesRegex(ValueError, name):
                compare(rows)

    def test_partial_or_ambiguous_trace_fails(self):
        for bad in ({}, dict(EXPECTED, extra=[]), dict(EXPECTED, **{"TS-T08": EXPECTED["TS-T08"][:1]})):
            with self.assertRaises(ValueError):
                compare(bad)
        with self.assertRaises(ValueError):
            unique([("TS-T08", []), ("TS-T08", [])])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", type=Path, help="check normalized observations from an adapter")
    parser.add_argument("-q", "--quiet", action="store_true")
    args = parser.parse_args()
    if args.trace:
        compare(read(args.trace))
        print(f"Matched {len(CASES)} normalized histories. Boundary evidence still required.")
    else:
        tests = unittest.defaultTestLoader.loadTestsFromTestCase(TemporalStanding)
        result = unittest.TextTestRunner(verbosity=0 if args.quiet else 2).run(tests)
        if result.wasSuccessful():
            print(f"CORE-102: {len(CASES)} histories, {sum(map(len, EXPECTED.values()))} observations.")
        raise SystemExit(0 if result.wasSuccessful() and not result.skipped else 1)
