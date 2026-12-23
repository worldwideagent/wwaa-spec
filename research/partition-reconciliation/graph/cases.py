"""Synthetic evidence only. No delegated authority, secrets or real money."""
from replay import Cohort, Fact, Split, Use, pin


def load(facts, splits, uses):
    return Cohort(facts, splits, uses, expected=pin(facts, splits, uses))


def chain(n):
    facts = [Fact("f0")] + [
        Fact(f"f{i}", ((f"f{i-1}",),)) for i in range(1, n+1)
    ]
    splits = [Split(f"s{i}", ((f"s{i+1}", 1),)) for i in range(n)]
    splits.append(Split(f"s{n}", (("@old", 1),)))
    return facts, splits, [Use("u", f"f{n}", "s0", 17)]


def fanout(n):
    facts = [Fact("source"), Fact("other")]
    splits = [Split("original", (("@old", 1),)), Split("unchanged", (("@peer", 1),))]
    uses = []
    for i in range(n):
        branches = (("source",), ("other",)) if i % 4 == 0 else (("source",),)
        facts.append(Fact(f"d{i}", branches))
        uses.append(Use(f"u{i}", f"d{i}", "original" if i % 100 == 0 else "unchanged", 1))
    return facts, splits, uses
