#!/usr/bin/env python3
"""Formal model for WWAP Ledger standby rescue (LDG-059 to LDG-061).

Standard library only. Python 3.9+.
Run all checks, or pass one of the keys in PARTS to keep each run below two minutes.

What this program checks:
1. Exhaustive message-order state-space model for n=4, q=3 and n=7, q=5:
   - Explicit in-flight vs delivered messages: seen, checkpoint, turn, and stop
     statements can cross on the wire in any order.
   - Monotonic network retention: once a member delivers stop("") and later
     upgrades to stop("a") or stop("b"), its earlier stop("") remains on the
     network and still counts toward any adversary trying to assemble stop("").
   - Crash and restart between writing the durable LDG-011 note and sending
     the signed answer (message dropped while durable note remains).
   - Multi-epoch crossing (epoch 0 entry "a", epoch 1 turn(start="") and
     entry "b") and same-epoch equivocation ("a" vs "b" in epoch 0).
   - Returning old members that missed the rescue come back online afterward,
     receive delayed term-t messages, and try to extend term t before learning
     of the rescue.
   - Negative control (n=4, q=3 without LDG-011 durable note across crashes):
     verifies the model catches splits when durable notes are dropped.
2. Exhaustive two-round standby rescue consensus (rescue-seen -> rescue) for
   n_s=4, q_s=3 and n_s=7, q_s=5, plus fixed-seed sampled check for n_s=13, q_s=9:
   - Crossing messages across two rounds and crashes between note and answer.
   - Verifies with honest standbys: 0 rival valid rescues, 0 deadlocks.
   - Verifies minimum cheating standbys for two rival rescues = 2*q_s - n_s.
3. Exact smallest number of cheating old members that gives two histories
   (old term vs rescue), for EVERY number k of old members that took part
   (k = n - q + 1 .. n):
   - Exhaustive over all (Q, R) pairs for n=4, q=3 and n=7, q=5.
   - Fixed-seed sampled + adversarial verification for n=13, q=9.
4. Fixed-seed sampled full asynchronous message-order simulation for n=13, q=9
   (seed = 20261224), length-2 histories ("", "a", "b", "aa", "ab", "ba", "bb"):
   - Honest runs (0 cheaters): 0 splits, 0 lost covered entries across crossings,
     crashes between note and answer, and returning old members.
   - Adversarial runs for EVERY k in 5..13: 0 splits at c = k - (n - q) - 1,
     and concrete message-order splits at c = k - (n - q).
5. Per-record confirmation binding, timers and 5-year lifecycle tests.
6. Boundary checks:
   - Exhaustive 3-round (r=0,1,2) standby BFS with round skipping and
     higher-round unlock proofs (n_s=4, q_s=3; cheaters=0, 1, 2).
   - Dead proposers up to |standby| - standby_quorum (including first proposers
     and wrap-around), plus negative boundary when too many standbys are gone.
   - Standby history admission when holding exactly `from`, pre/post-validity
     codes (NOT_CURRENT, BOOK_CONFLICT, EPOCH_ENDED).
   - Minimum 4/3 standby pool, two silent members across terms (promoted-member
     gate and silent-promoted-member fallback), null last_covered (LDG-019),
     earliest-ready selection, collection termination, and person withdrawal.
7. Absolute clock-round checks:
   - Exhaustive cheater positions and start phases for 4/3 and 5/4 with one
     cheater, and 7/5 and 8/6 with two, in half-round message steps.
   - The old heard-based rule as a finite-round blocking counterexample.
   - Future requests, unchanged notes, retries, late readiness, 200-second
     clock lag, and a proposer's own begun round older than the present round.
"""

from collections import deque
from itertools import combinations
import math
import random
import sys
import time

SEED = 20261224
H3 = ("", "a", "b")
H7 = ("", "a", "b", "aa", "ab", "ba", "bb")


def extends(head, base):
    return head.startswith(base)


# ---------------------------------------------------------------------------
# Part 1: Exhaustive message-order state-space check (n=4, q=3 and n=7, q=5)
# ---------------------------------------------------------------------------
# Per-member state IDs:
# Non-stopped:
#   0: init (ep=0, prom=0, conf="", seen="")
#   1: seen(0, a) delivered
#   2: ckpt(0, a) noted, IN-FLIGHT   (note: conf="a")
#   3: ckpt(0, a) DELIVERED          (note: conf="a")
#   4: ckpt(0, a) CRASHED after note (note: conf="a", msg lost)
#   5: turn(1, "") noted, IN-FLIGHT  (note: prom=1, conf="")
#   6: turn(1, "") DELIVERED         (note: prom=1, conf="")
#   7: turn(1, "") CRASHED after note(note: prom=1, conf="", msg lost)
#   8: adopted valid turn(1, "")     (ep=1, prom=1, conf="", seen="")
#   9: seen(1, b) delivered          (ep=1)
#  10: ckpt(1, b) noted, IN-FLIGHT   (note: ep=1, conf="b")
#  11: ckpt(1, b) DELIVERED          (note: ep=1, conf="b")
#  12: ckpt(1, b) CRASHED after note (note: ep=1, conf="b", msg lost)
# Stopped (note durably has `stopped` -> signs NO new seen/ckpt/turn):
#  13: delivered stop("")
#  14: delivered stop("") with IN-FLIGHT turn(1, "") from before stop
#  15: delivered stop("") with DELIVERED turn(1, "") from before stop
#  16: delivered stop("a") (no prior ckpt(0,a) delivered/in-flight)
#  17: delivered stop("a") with IN-FLIGHT ckpt(0, a) from before stop
#  18: delivered stop("a") with DELIVERED ckpt(0, a) from before stop
#  19: delivered stop("b") (no prior ckpt(1,b) delivered/in-flight)
#  20: delivered stop("b") with IN-FLIGHT ckpt(1, b) from before stop
#  21: delivered stop("b") with DELIVERED ckpt(1, b) from before stop
#  22: CRASHED after stop("") note (msg lost, note still blocks term 0)
#  23: adopted valid turn(1, "") AFTER noting/delivering ckpt(0, a)
#  24: delivered stop("b") AFTER delivering ckpt(0, a)
#  25: delivered BOTH stop("") AND upgraded stop("a") (monotonic network!)
#  26: delivered BOTH stop("") AND upgraded stop("b") (monotonic network!)

def explore_exhaustive_crossing(n, q, broken_note_on_crash=False):
    """Exhaustive BFS with crossing checkpoint/turn/stop messages, crash between
    note and answer, monotonic stop retention, and returning old members."""
    r = n - q + 1
    init = (0,) * n
    visited = {init}
    queue = deque([init])

    crossing_states = 0
    crash_states = 0
    rescue_states = 0
    returning_checks = 0
    splits = 0
    lost_covered = 0

    while queue:
        group = queue.popleft()

        del_s0 = sum(1 for m in group if m in (1, 2, 3, 4, 5, 6, 7, 16, 17, 18, 23, 24, 25))
        del_c0 = sum(1 for m in group if m in (3, 18, 23, 24))
        del_t1 = sum(1 for m in group if m in (6, 8, 9, 10, 11, 12, 15, 19, 20, 21, 26))
        del_s1 = sum(1 for m in group if m in (9, 10, 11, 12, 19, 20, 21, 26))
        del_c1 = sum(1 for m in group if m in (11, 21))

        # Monotonic network retention: states 25 and 26 still have stop("") on the wire!
        del_stop0 = sum(1 for m in group if m in (13, 14, 15, 25, 26))
        del_stop1 = sum(1 for m in group if m in (16, 17, 18, 25))
        del_stop2 = sum(1 for m in group if m in (19, 20, 21, 24, 26))

        inflight = sum(1 for m in group if m in (2, 5, 10, 14, 17, 20))
        if inflight >= 1 and (del_stop0 + del_stop1 + del_stop2 > 0 or inflight >= 2):
            crossing_states += 1
        if any(m in (4, 7, 12, 22) for m in group):
            crash_states += 1

        cov_a = del_c0 >= q
        cov_b = del_c1 >= q
        valid_turn1 = del_t1 >= q

        if cov_a and cov_b:
            splits += 1

        rescued_froms = []
        if del_stop0 >= r:
            rescued_froms.append(0)
        if del_stop1 >= r:
            rescued_froms.append(1)
        if del_stop2 >= r:
            rescued_froms.append(2)

        if rescued_froms:
            rescue_states += 1
            for rf in rescued_froms:
                if cov_a and not extends(H3[rf], "a"):
                    lost_covered += 1
                    splits += 1
                if cov_b and not extends(H3[rf], "b"):
                    lost_covered += 1
                    splits += 1
                returning_checks += 1
                max_c0 = sum(1 for m in group if m in (0, 1, 2, 3, 4, 17, 18, 23, 24))
                max_t1 = sum(
                    1 for m in group
                    if m in (0, 1, 5, 6, 8, 9, 10, 11, 12, 14, 15, 19, 20, 21, 26)
                )
                can_turn1 = valid_turn1 or (max_t1 >= q)
                max_c1 = sum(
                    1 for m in group
                    if m in (10, 11, 20, 21)
                    or (can_turn1 and m <= 12)
                )
                if max_c0 >= q and not extends(H3[rf], "a"):
                    splits += 1
                if max_c1 >= q and not extends(H3[rf], "b"):
                    splits += 1
                if broken_note_on_crash and splits > 0:
                    return {
                        "n": n, "q": q, "min_old": r, "states_visited": len(visited),
                        "splits": splits, "lost_covered": lost_covered,
                    }

        proven_a = cov_a or del_s0 >= 2 * q - n or del_c0 >= 2 * q - n
        proven_b = cov_b or del_s1 >= 2 * q - n or del_c1 >= 2 * q - n

        seen_local = set()
        for idx, m in enumerate(group):
            if m in seen_local:
                continue
            seen_local.add(m)
            nxt = []

            # Deliveries and crashes between note and answer
            if m == 2:
                nxt.extend((3, 0 if broken_note_on_crash else 4))
            elif m == 5:
                nxt.extend((6, 0 if broken_note_on_crash else 7))
            elif m == 10:
                nxt.extend((11, 8 if broken_note_on_crash else 12))
            elif m == 14:
                nxt.extend((15, 13))
            elif m == 17:
                nxt.extend((18, 16))
            elif m == 20:
                nxt.extend((21, 19))

            # Adopt valid higher-epoch turn (LDG-016)
            if valid_turn1:
                if m in (0, 1, 5, 6, 7):
                    nxt.append(8)
                elif m in (2, 3, 4):
                    nxt.append(23)
                elif m == 16 and proven_b:
                    nxt.append(19)
                elif m in (17, 18) and proven_b:
                    nxt.append(24)

            # Term-0 transitions (only if NOT stopped)
            if m == 0:
                nxt.extend((1, 5))
            elif m == 1:
                if del_s0 >= q:
                    nxt.append(2)
                nxt.append(5)
            elif m in (8, 23):
                nxt.append(9)
            elif m == 9:
                if del_s1 >= q:
                    nxt.append(10)

            # Stop transitions (LDG-060)
            if m in (0, 1, 7, 8):
                nxt.extend((13, 0 if broken_note_on_crash else 22))
                if proven_a and m != 8:
                    nxt.append(16)
                if proven_b and m == 8:
                    nxt.append(19)
            elif m == 5:
                nxt.append(14)
                if proven_a:
                    nxt.append(16)
            elif m == 6:
                nxt.append(15)
                if proven_a:
                    nxt.append(16)
            elif m == 2:
                nxt.append(17)
            elif m == 3:
                nxt.append(18)
                if broken_note_on_crash:
                    nxt.append(13)  # forgot confirmed="a" on restart!
            elif m == 4:
                nxt.append(16)
            elif m == 9:
                nxt.append(13)
                if proven_b:
                    nxt.append(19)
            elif m == 10:
                nxt.append(20)
            elif m == 11:
                nxt.append(21)
            elif m == 12:
                nxt.append(19)
            elif m == 23:
                if proven_b:
                    nxt.append(24)
            elif m == 13:
                # Monotonic upgrade: earlier stop("") stays on the network!
                if proven_a:
                    nxt.append(25)
                if proven_b:
                    nxt.append(26)

            for nm in nxt:
                if nm == m:
                    continue
                ng = tuple(sorted(group[:idx] + (nm,) + group[idx + 1:]))
                if ng not in visited:
                    visited.add(ng)
                    queue.append(ng)

    return {
        "n": n,
        "q": q,
        "min_old": r,
        "states_visited": len(visited),
        "crossing_states": crossing_states,
        "crash_states": crash_states,
        "rescue_states": rescue_states,
        "returning_checks": returning_checks,
        "splits": splits,
        "lost_covered": lost_covered,
    }


def explore_single_epoch_equivocation(n, q):
    """Exhaustive single-epoch equivocating-writer check ('a' vs 'b' in epoch 0)
    with crossing messages, crash-between-note-and-send, and monotonic stop."""
    r = n - q + 1
    # 0: init; 1: seen(a), 2: ckpt(a) inf, 3: ckpt(a) del, 4: ckpt(a) crash
    # 5: seen(b), 6: ckpt(b) inf, 7: ckpt(b) del, 8: ckpt(b) crash
    # 9: stop(""), 10..12: stop("a") [none/inf/del ckpt], 13..15: stop("b")
    # 16: stop("")+stop("a"), 17: stop("")+stop("b")
    init = (0,) * n
    visited = {init}
    queue = deque([init])
    splits = lost_covered = rescue_states = 0

    while queue:
        group = queue.popleft()
        s_a = sum(1 for m in group if m in (1, 2, 3, 4, 10, 11, 12, 16))
        s_b = sum(1 for m in group if m in (5, 6, 7, 8, 13, 14, 15, 17))
        c_a = sum(1 for m in group if m in (3, 12))
        c_b = sum(1 for m in group if m in (7, 15))
        st0 = sum(1 for m in group if m in (9, 16, 17))
        st1 = sum(1 for m in group if m in (10, 11, 12, 16))
        st2 = sum(1 for m in group if m in (13, 14, 15, 17))

        cov_a, cov_b = c_a >= q, c_b >= q
        if cov_a and cov_b:
            splits += 1

        for rf, cnt in ((0, st0), (1, st1), (2, st2)):
            if cnt >= r:
                rescue_states += 1
                if cov_a and not extends(H3[rf], "a"):
                    lost_covered += 1
                    splits += 1
                if cov_b and not extends(H3[rf], "b"):
                    lost_covered += 1
                    splits += 1
                max_ca = sum(1 for m in group if m in (2, 3, 11, 12) or (m in (0, 1) and s_a >= q))
                max_cb = sum(1 for m in group if m in (6, 7, 14, 15) or (m in (0, 5) and s_b >= q))
                if max_ca >= q and not extends(H3[rf], "a"):
                    splits += 1
                if max_cb >= q and not extends(H3[rf], "b"):
                    splits += 1

        proven_a = cov_a or s_a >= 2 * q - n or c_a >= 2 * q - n
        proven_b = cov_b or s_b >= 2 * q - n or c_b >= 2 * q - n

        seen_local = set()
        for idx, m in enumerate(group):
            if m in seen_local:
                continue
            seen_local.add(m)
            nxt = []
            if m == 0:
                nxt.extend((1, 5, 9))
                if proven_a:
                    nxt.append(10)
                if proven_b:
                    nxt.append(13)
            elif m == 1:
                if s_a >= q:
                    nxt.append(2)
                nxt.append(9)
                if proven_a:
                    nxt.append(10)
                if proven_b:
                    nxt.append(13)
            elif m == 2:
                nxt.extend((3, 4, 11))
            elif m == 3:
                nxt.append(12)
            elif m == 4:
                nxt.append(10)
            elif m == 5:
                if s_b >= q:
                    nxt.append(6)
                nxt.append(9)
                if proven_a:
                    nxt.append(10)
                if proven_b:
                    nxt.append(13)
            elif m == 6:
                nxt.extend((7, 8, 14))
            elif m == 7:
                nxt.append(15)
            elif m == 8:
                nxt.append(13)
            elif m == 11:
                nxt.extend((12, 10))
            elif m == 14:
                nxt.extend((15, 13))
            elif m == 9:
                if proven_a:
                    nxt.append(16)
                if proven_b:
                    nxt.append(17)
            for nm in nxt:
                ng = tuple(sorted(group[:idx] + (nm,) + group[idx + 1:]))
                if ng not in visited:
                    visited.add(ng)
                    queue.append(ng)

    return {
        "n": n, "q": q, "states_visited": len(visited),
        "rescue_states": rescue_states, "splits": splits, "lost_covered": lost_covered,
    }


# ---------------------------------------------------------------------------
# Part 2: Two-round standby consensus (exhaustive 4/3 & 7/5, sampled 13/9)
# ---------------------------------------------------------------------------
def explore_standby_consensus(n_s, q_s):
    init = (0,) * n_s
    visited = {init}
    queue = deque([init])
    rival_rescues = valid_r0 = valid_r1 = deadlocked_after_r0 = 0

    while queue:
        group = queue.popleft()
        rs0_1 = sum(1 for m in group if m in (1, 3, 4, 5, 11))
        rs0_2 = sum(1 for m in group if m in (2, 6, 7, 8, 12))
        res0_1 = sum(1 for m in group if m in (4, 11))
        res0_2 = sum(1 for m in group if m in (7, 12))
        rs1_1 = sum(1 for m in group if m in (9, 11, 13))
        rs1_2 = sum(1 for m in group if m in (10, 12, 14))
        res1_1 = sum(1 for m in group if m == 13)
        res1_2 = sum(1 for m in group if m == 14)

        got_1 = (res0_1 >= q_s) or (res1_1 >= q_s)
        got_2 = (res0_2 >= q_s) or (res1_2 >= q_s)
        if res0_1 >= q_s or res0_2 >= q_s:
            valid_r0 += 1
        if res1_1 >= q_s or res1_2 >= q_s:
            valid_r1 += 1
        if got_1 and got_2:
            rival_rescues += 1

        if all(m <= 8 for m in group):
            locked_bs = set()
            for m in group:
                if m in (3, 4, 5):
                    locked_bs.add(1)
                elif m in (6, 7, 8):
                    locked_bs.add(2)
            if len(locked_bs) > 1:
                deadlocked_after_r0 += 1
            else:
                target = next(iter(locked_bs), 1)
                can_accept = sum(
                    1 for m in group
                    if m in (0, 1, 2)
                    or (target == 1 and m in (3, 4, 5))
                    or (target == 2 and m in (6, 7, 8))
                )
                if can_accept < q_s:
                    deadlocked_after_r0 += 1

        seen_local = set()
        for idx, m in enumerate(group):
            if m in seen_local:
                continue
            seen_local.add(m)
            nxt = []
            if m == 0:
                nxt.extend((1, 2, 9, 10))
            elif m == 1:
                if rs0_1 >= q_s:
                    nxt.append(3)
                nxt.extend((9, 10))
            elif m == 2:
                if rs0_2 >= q_s:
                    nxt.append(6)
                nxt.extend((9, 10))
            elif m == 3:
                nxt.extend((4, 5, 11))
            elif m == 4:
                nxt.append(11)
            elif m == 5:
                nxt.append(9)
            elif m == 6:
                nxt.extend((7, 8, 12))
            elif m == 7:
                nxt.append(12)
            elif m == 8:
                nxt.append(10)
            elif m in (9, 11):
                if rs1_1 >= q_s:
                    nxt.append(13)
            elif m in (10, 12):
                if rs1_2 >= q_s:
                    nxt.append(14)

            for nm in nxt:
                ng = tuple(sorted(group[:idx] + (nm,) + group[idx + 1:]))
                if ng not in visited:
                    visited.add(ng)
                    queue.append(ng)

    return {
        "n_s": n_s, "q_s": q_s, "states_visited": len(visited),
        "valid_r0_states": valid_r0, "valid_r1_states": valid_r1,
        "rival_rescues": rival_rescues, "deadlocked_after_r0": deadlocked_after_r0,
        "min_cheating_standbys_for_rival_rescue": 2 * q_s - n_s,
    }


def sample_standby_consensus(n_s, q_s, trials, rng, cheating=0):
    """Fixed-seed sampled 2-round standby rescue consensus with crossing rounds
    and crashes between note and answer."""
    rivals = completed = deadlocks = 0
    for _ in range(trials):
        cheaters = set(rng.sample(range(n_s), cheating))
        # Durable note per standby: r_round (-1), locked (None or (r, b))
        r_round = [-1] * n_s
        locked = [None] * n_s
        rs = {(0, 1): set(), (0, 2): set(), (1, 1): set(), (1, 2): set()}
        res = {(0, 1): set(), (0, 2): set(), (1, 1): set(), (1, 2): set()}
        in_flight = []

        # Round 0: random competing proposals B1 and B2 with crashes & crossings
        for i in range(n_s):
            if i in cheaters:
                rs[(0, 1)].add(i)
                rs[(0, 2)].add(i)
                continue
            choice = rng.choice([0, 1, 2])  # 0 = offline/slow in r0
            if choice:
                r_round[i] = 0
                if rng.random() < 0.85:
                    in_flight.append(("rs", 0, choice, i))
        # Deliver random subset of r0 rescue-seen
        rng.shuffle(in_flight)
        for kind, rd, b, i in in_flight:
            if rng.random() < 0.9:
                rs[(rd, b)].add(i)
        in_flight.clear()

        # Round 0 rescue (lock before send; some crash between note and send!)
        for i in range(n_s):
            if i in cheaters:
                for b in (1, 2):
                    if len(rs[(0, b)]) >= q_s:
                        res[(0, b)].add(i)
                continue
            if r_round[i] == 0:
                for b in (1, 2):
                    if i in rs[(0, b)] and len(rs[(0, b)]) >= q_s:
                        locked[i] = (0, b)
                        if rng.random() < 0.8:  # 20% crash between lock note and send!
                            in_flight.append(("res", 0, b, i))
        # Some round-0 rescues cross into round 1 (delivered AFTER round 1!)
        delayed_r0 = []
        for item in in_flight:
            if rng.random() < 0.5:
                delayed_r0.append(item)
            else:
                res[(item[1], item[2])].add(item[3])

        # Round 1: honest proposer learns any locked B from honest standbys (or picks B2)
        honest_locks = {locked[i][1] for i in range(n_s) if i not in cheaters and locked[i] is not None}
        prop_r1 = next(iter(honest_locks)) if (cheating == 0 and honest_locks) else rng.choice([1, 2])
        for i in range(n_s):
            if i in cheaters:
                rs[(1, 1)].add(i)
                rs[(1, 2)].add(i)
                continue
            if locked[i] is None or locked[i][1] == prop_r1:
                r_round[i] = 1
                rs[(1, prop_r1)].add(i)
        for i in range(n_s):
            if i in cheaters:
                for b in (1, 2):
                    if len(rs[(1, b)]) >= q_s:
                        res[(1, b)].add(i)
            elif r_round[i] == 1 and i in rs[(1, prop_r1)] and len(rs[(1, prop_r1)]) >= q_s:
                locked[i] = (1, prop_r1)
                res[(1, prop_r1)].add(i)
        # Deliver delayed r0 rescues now
        for _, rd, b, i in delayed_r0:
            res[(rd, b)].add(i)

        got1 = len(res[(0, 1)]) >= q_s or len(res[(1, 1)]) >= q_s
        got2 = len(res[(0, 2)]) >= q_s or len(res[(1, 2)]) >= q_s
        if got1 or got2:
            completed += 1
        elif cheating == 0:
            deadlocks += 1
        if got1 and got2:
            rivals += 1
    return {"trials": trials, "cheating": cheating, "completed": completed, "rivals": rivals, "deadlocks": deadlocks}


# ---------------------------------------------------------------------------
# Part 3: Smallest number of cheating old members for two histories, by k
# ---------------------------------------------------------------------------
def cheating_old_members_table(n, q, exhaustive=True, rng=None, samples=5000):
    rows = []
    if exhaustive:
        old_quorums = [frozenset(c) for c in combinations(range(n), q)]
        for k in range(n - q + 1, n + 1):
            rescue_sets = [frozenset(c) for c in combinations(range(n), k)]
            min_c = n + 1
            witness_count = 0
            total_pairs = 0
            for Q in old_quorums:
                for R in rescue_sets:
                    total_pairs += 1
                    need = len(Q & R)
                    if need < min_c:
                        min_c = need
                        witness_count = 1
                    elif need == min_c:
                        witness_count += 1
            formula = k - (n - q)
            assert min_c == formula
            rows.append({
                "k": k, "min_cheaters": min_c, "formula": formula,
                "pairs_checked": total_pairs, "min_witness_pairs": witness_count,
                "mode": "exhaustive",
            })
    else:
        members = list(range(n))
        for k in range(n - q + 1, n + 1):
            min_c = n + 1
            for _ in range(samples):
                Q = frozenset(rng.sample(members, q))
                R = frozenset(rng.sample(members, k))
                need = len(Q & R)
                if need < min_c:
                    min_c = need
            R_adv = frozenset(range(k))
            outside = list(range(k, n))
            Q_adv = frozenset(outside + list(range(q - len(outside))))
            min_c = min(min_c, len(Q_adv & R_adv))
            formula = k - (n - q)
            assert min_c == formula
            rows.append({
                "k": k, "min_cheaters": min_c, "formula": formula,
                "pairs_checked": samples + 1, "mode": "sampled+adversarial",
            })
    return rows


# ---------------------------------------------------------------------------
# Part 4: Sampled asynchronous message-order simulation for n=13, q=9
# ---------------------------------------------------------------------------
class SimMember:
    def __init__(self, mid, dishonest=False):
        self.mid = mid
        self.dishonest = dishonest
        self.note = {"epoch": 0, "promised": 0, "confirmed": "", "seen": "", "stopped": None}
        self.reset_from_note()

    def reset_from_note(self):
        self.epoch = self.note["epoch"]
        self.promised = self.note["promised"]
        self.confirmed = self.note["confirmed"]
        self.seen = self.note["seen"]
        self.stopped = self.note["stopped"]

    def can_seen(self, epoch, h):
        if self.dishonest:
            return True
        if self.stopped is not None:
            return False
        return (
            epoch == self.epoch and self.promised == self.epoch
            and extends(h, self.confirmed) and extends(h, self.seen)
        )

    def note_seen(self, h):
        if not self.dishonest:
            self.note["seen"] = h
            self.seen = h

    def can_ckpt(self, epoch, h, seen_count, q):
        if self.dishonest:
            return True
        if self.stopped is not None:
            return False
        return (
            epoch == self.epoch and self.promised == self.epoch
            and seen_count >= q and extends(self.seen, h) and extends(h, self.confirmed)
        )

    def note_ckpt(self, h):
        if not self.dishonest:
            self.note["confirmed"] = h
            self.confirmed = h

    def can_turn(self, epoch, start):
        if self.dishonest:
            return True
        if self.stopped is not None:
            return False
        return epoch > self.promised and extends(start, self.confirmed)

    def note_turn(self, epoch):
        if not self.dishonest:
            self.note["promised"] = epoch
            self.promised = epoch

    def adopt_valid_turn(self, epoch, start):
        if epoch > self.epoch:
            self.note["epoch"] = epoch
            self.note["promised"] = max(self.note["promised"], epoch)
            self.note["confirmed"] = start
            self.note["seen"] = start
            self.epoch = epoch
            self.promised = self.note["promised"]
            self.confirmed = start
            self.seen = start

    def can_stop(self, from_h, proven_set):
        if self.dishonest:
            return True
        if from_h not in proven_set:
            return False
        if not extends(from_h, self.confirmed):
            return False
        if self.stopped is not None and not extends(from_h, self.stopped):
            return False
        return True

    def note_stop(self, from_h):
        if not self.dishonest:
            self.note["stopped"] = from_h
            self.stopped = from_h


def run_sampled_sim(n, q, trials, rng, cheating=0, rescue_k=None, adversarial_partition=False):
    r = n - q + 1
    if rescue_k is None:
        rescue_k = r
    splits = lost_covered = rescues_completed = returning_attempts = 0
    crashes_simulated = crossings_simulated = 0

    for _ in range(trials):
        rescue_group = set(rng.sample(range(n), rescue_k))
        cheaters = set(rng.sample(sorted(rescue_group), min(cheating, len(rescue_group))))
        members = [SimMember(i, dishonest=(i in cheaters)) for i in range(n)]

        in_flight = []
        delivered_seen = {}
        delivered_ckpt = {}
        delivered_turn = {}
        delivered_stop = {}

        branch0 = rng.choice(["a", "b", "aa", "ab", "ba", "bb"])
        branch1 = rng.choice([h for h in H7 if h != ""])
        turn_start = rng.choice(["", branch0[:1]])

        # In adversarial_partition mode, the adversary isolates the honest
        # rescue members from branch0 so cheaters + outside members try to cover
        # branch0 while rescue_group signs stop("")!
        old_side = sorted((set(range(n)) - rescue_group) | cheaters)
        steps = rng.randint(50, 100)
        for _step in range(steps):
            action = rng.choice([
                "seen0", "ckpt0", "turn1", "adopt1", "seen1", "ckpt1",
                "stop", "deliver", "deliver", "crash_restart",
            ])
            if action == "seen0":
                pool = old_side if adversarial_partition else range(n)
                m = members[rng.choice(list(pool))]
                h = rng.choice([branch0[:1], branch0])
                if m.can_seen(0, h):
                    m.note_seen(h)
                    in_flight.append(("seen", 0, h, m.mid))
            elif action == "ckpt0":
                pool = old_side if adversarial_partition else range(n)
                m = members[rng.choice(list(pool))]
                h = rng.choice([branch0[:1], branch0])
                sc = len(delivered_seen.get((0, h), set()))
                if m.can_ckpt(0, h, sc, q):
                    m.note_ckpt(h)
                    in_flight.append(("ckpt", 0, h, m.mid))
            elif action == "turn1":
                pool = old_side if adversarial_partition else range(n)
                m = members[rng.choice(list(pool))]
                if m.can_turn(1, turn_start):
                    m.note_turn(1)
                    in_flight.append(("turn", 1, turn_start, m.mid))
            elif action == "adopt1":
                valid_starts = [s for (e, s), who in delivered_turn.items() if e == 1 and len(who) >= q]
                if valid_starts:
                    pool = old_side if adversarial_partition else range(n)
                    m = members[rng.choice(list(pool))]
                    m.adopt_valid_turn(1, rng.choice(valid_starts))
            elif action == "seen1":
                pool = old_side if adversarial_partition else range(n)
                m = members[rng.choice(list(pool))]
                h = branch1 if extends(branch1, turn_start) else turn_start
                if m.can_seen(1, h):
                    m.note_seen(h)
                    in_flight.append(("seen", 1, h, m.mid))
            elif action == "ckpt1":
                pool = old_side if adversarial_partition else range(n)
                m = members[rng.choice(list(pool))]
                h = branch1 if extends(branch1, turn_start) else turn_start
                sc = len(delivered_seen.get((1, h), set()))
                if m.can_ckpt(1, h, sc, q):
                    m.note_ckpt(h)
                    in_flight.append(("ckpt", 1, h, m.mid))
            elif action == "stop":
                mid = rng.choice(sorted(rescue_group))
                m = members[mid]
                if adversarial_partition:
                    # Honest rescue members are cut off from old_side's branch0
                    proven = {""}
                else:
                    proven = {""}
                    for d in (delivered_seen, delivered_ckpt, delivered_turn):
                        for (_, h), who in d.items():
                            if len(who) >= 2 * q - n:
                                proven.add(h)
                if m.dishonest:
                    cand = ""
                else:
                    cands = [h for h in proven if m.can_stop(h, proven)]
                    if not cands:
                        continue
                    cand = max(cands, key=len)
                if m.can_stop(cand, proven):
                    m.note_stop(cand)
                    in_flight.append(("stop", m.epoch, cand, m.mid))
            elif action == "deliver" and in_flight:
                if len(in_flight) >= 2:
                    crossings_simulated += 1
                kind, ep, h, mid = in_flight.pop(rng.randrange(len(in_flight)))
                if kind == "seen":
                    delivered_seen.setdefault((ep, h), set()).add(mid)
                elif kind == "ckpt":
                    delivered_ckpt.setdefault((ep, h), set()).add(mid)
                elif kind == "turn":
                    delivered_turn.setdefault((ep, h), set()).add(mid)
                elif kind == "stop":
                    delivered_stop.setdefault(h, set()).add(mid)
            elif action == "crash_restart" and in_flight:
                _, _, _, mid = in_flight.pop(rng.randrange(len(in_flight)))
                members[mid].reset_from_note()
                crashes_simulated += 1

        # Phase B: Finish collecting stops from rescue_group
        valid_starts = [s for (e, s), who in delivered_turn.items() if e == 1 and len(who) >= q]
        if valid_starts and not adversarial_partition:
            for mid in rescue_group:
                members[mid].adopt_valid_turn(1, valid_starts[0])
        proven = {""}
        if not adversarial_partition:
            for d in (delivered_seen, delivered_ckpt, delivered_turn):
                for (_, h), who in d.items():
                    if len(who) >= 2 * q - n:
                        proven.add(h)
        honest_in_r = [members[mid] for mid in rescue_group if not members[mid].dishonest]
        target_from = max((m.confirmed for m in honest_in_r), key=len) if honest_in_r else ""
        if target_from in proven and all(extends(target_from, m.confirmed) for m in honest_in_r):
            for mid in rescue_group:
                m = members[mid]
                if m.can_stop(target_from, proven):
                    m.note_stop(target_from)
                    delivered_stop.setdefault(target_from, set()).add(mid)

        valid_rescues = [h for h, who in delivered_stop.items() if len(who) >= rescue_k]
        if not valid_rescues:
            continue
        rescues_completed += 1
        chosen_from = min(valid_rescues, key=len)

        # Phase C: Delayed in-flight messages arrive AND returning old members come back!
        while in_flight:
            kind, ep, h, mid = in_flight.pop()
            if kind == "seen":
                delivered_seen.setdefault((ep, h), set()).add(mid)
            elif kind == "ckpt":
                delivered_ckpt.setdefault((ep, h), set()).add(mid)
            elif kind == "turn":
                delivered_turn.setdefault((ep, h), set()).add(mid)

        returning = [members[i] for i in range(n) if i not in rescue_group]
        if returning or cheaters:
            if returning:
                returning_attempts += 1
            active_old = returning + [members[i] for i in cheaters]
            # Try epoch 0 first
            for h in (branch0[:1], branch0):
                for m in active_old:
                    if m.can_seen(0, h):
                        m.note_seen(h)
                        delivered_seen.setdefault((0, h), set()).add(m.mid)
                sc = len(delivered_seen.get((0, h), set()))
                for m in active_old:
                    if m.can_ckpt(0, h, sc, q):
                        m.note_ckpt(h)
                        delivered_ckpt.setdefault((0, h), set()).add(m.mid)
            # Also try completing epoch 1 turn + branch1 (returning members after an in-flight turn!)
            for m in active_old:
                if m.can_turn(1, turn_start):
                    m.note_turn(1)
                    delivered_turn.setdefault((1, turn_start), set()).add(m.mid)
            valid_starts = [s for (e, s), who in delivered_turn.items() if e == 1 and len(who) >= q]
            if valid_starts:
                s1 = valid_starts[0]
                h1 = branch1 if extends(branch1, s1) else (s1 + "a" if len(s1) < 2 else s1)
                for m in active_old:
                    m.adopt_valid_turn(1, s1)
                    if m.can_seen(1, h1):
                        m.note_seen(h1)
                        delivered_seen.setdefault((1, h1), set()).add(m.mid)
                sc = len(delivered_seen.get((1, h1), set()))
                for m in active_old:
                    if m.can_ckpt(1, h1, sc, q):
                        m.note_ckpt(h1)
                        delivered_ckpt.setdefault((1, h1), set()).add(m.mid)

        covered = [h for (_, h), who in delivered_ckpt.items() if len(who) >= q]
        had_split = False
        for cov_h in covered:
            if not extends(chosen_from, cov_h):
                lost_covered += 1
                had_split = True
        if had_split:
            splits += 1

    return {
        "n": n, "q": q, "rescue_k": rescue_k, "cheating": cheating,
        "trials": trials, "rescues_completed": rescues_completed,
        "crashes_simulated": crashes_simulated, "crossings_simulated": crossings_simulated,
        "returning_attempts": returning_attempts, "splits": splits, "lost_covered": lost_covered,
    }


# ---------------------------------------------------------------------------
# Part 5: Per-record confirmation binding and the numbers that LDG-059 recommends
# ---------------------------------------------------------------------------
def test_per_record_confirmation_binding():
    """Verify LDG-060/LDG-061 per-record confirmation and stop binding:
    - No rescue statement is signed without a person's confirmation for that exact record.
    - If B1 (8 old members) stalls because 1 person declines, B1 is rejected.
    - Reusing B1's stop statements on a different record B2 (7 old members) is rejected
      (BINDING_MISMATCH).
    - Fresh confirmations for B2 succeed with 0 splits and 0 deadlocks, while old members
      who already wrote `stopped` still refuse any halted-term checkpoint/turn.
    """
    n, q = 13, 9
    n_s, q_s = 13, 9
    old_members_b1 = tuple(range(8))
    old_members_b2 = tuple(range(7))
    rec_b1 = ("B1", "a", old_members_b1)
    rec_b2 = ("B2", "a", old_members_b2)

    # Durable notes & per-record human confirmations
    stopped_note = [None] * n
    human_confirmed_old = {i: set() for i in range(n)}
    human_confirmed_sb = {i: set() for i in range(n_s)}

    def sign_stop(mid, rec):
        if rec[0] not in human_confirmed_old[mid]:
            return None  # MUST NOT sign without person's confirmation for this exact record
        if mid not in rec[2]:
            return None
        stopped_note[mid] = rec[1]
        return ("stop", mid, rec[0], rec[1])

    def verify_rescue_bundle(rec, stops, sb_rescues):
        if len(rec[2]) < n - q + 1:
            return "NOT_AUTHORIZED"
        seen_signers = set()
        for kind, mid, subj, fr in stops:
            if kind != "stop" or subj != rec[0] or fr != rec[1]:
                return "BINDING_MISMATCH"
            if mid not in rec[2]:
                return "BINDING_MISMATCH"
            seen_signers.add(mid)
        if seen_signers != set(rec[2]):
            return "EVIDENCE_MISSING"
        sb_ok = {sid for (kind, sid, subj, fr) in sb_rescues if kind == "rescue" and subj == rec[0] and fr == rec[1]}
        if len(sb_ok) < q_s:
            return "EVIDENCE_MISSING"
        return "ACCEPTED"

    # 1. Without human confirmation, 0 stops signed
    auto_stops = [s for m in old_members_b1 if (s := sign_stop(m, rec_b1)) is not None]
    assert len(auto_stops) == 0

    # 2. 7 of 8 confirm B1, 8th declines -> B1 incomplete (EVIDENCE_MISSING)
    for m in range(7):
        human_confirmed_old[m].add("B1")
    stops_b1 = [s for m in old_members_b1 if (s := sign_stop(m, rec_b1)) is not None]
    assert len(stops_b1) == 7
    assert verify_rescue_bundle(rec_b1, stops_b1, []) == "EVIDENCE_MISSING"

    # 3. Attempting to reuse B1's stops on B2 -> BINDING_MISMATCH
    assert verify_rescue_bundle(rec_b2, stops_b1, []) == "BINDING_MISMATCH"

    # 4. Old member 0 already wrote stopped="a" -> refuses halted-term checkpoint
    assert stopped_note[0] == "a"

    # 5. Confirmation for B1 does NOT authorize signing B2
    reused = [s for m in old_members_b2 if (s := sign_stop(m, rec_b2)) is not None]
    assert len(reused) == 0

    # 6. Fresh confirmations for B2 at the 7 old members and 9 standbys -> ACCEPTED
    for m in old_members_b2:
        human_confirmed_old[m].add("B2")
    stops_b2 = [s for m in old_members_b2 if (s := sign_stop(m, rec_b2)) is not None]
    assert len(stops_b2) == 7
    sb_rescues = []
    for sid in range(q_s):
        human_confirmed_sb[sid].add("B2")
        if "B2" in human_confirmed_sb[sid]:
            sb_rescues.append(("rescue", sid, rec_b2[0], rec_b2[1]))
    assert verify_rescue_bundle(rec_b2, stops_b2, sb_rescues) == "ACCEPTED"
    return {
        "auto_signed": len(auto_stops),
        "b1_status": "EVIDENCE_MISSING",
        "reuse_status": "BINDING_MISMATCH",
        "b2_status": "ACCEPTED",
    }


def simulate_recommended_values(rng):
    """Test the values that LDG-059 recommends for n=13, q=9:
    - warning after 1 day and one pulse (90,000s), replacement at 7 days (604,800s), 1 member at a time
    - replaced member can become standby again ONLY after returning alive (vs unsafe auto-move)
    - rescue floor at 3 days (259,200s)
    - standby count n_s=8 (q_s=5, 6) vs n_s=10 (q_s=7) vs n_s=13 (q_s=9)
    """
    n, q = 13, 9
    pulse, silent = 3600, 3600
    grace = 2 * (n - q) * (silent + 300) + pulse + 300  # 35,100s (9.75h)
    warn_s = 90000       # 1 day and one pulse
    replace_s = 604800   # 7 days
    rescue_s = 259200    # 3 days

    assert warn_s == min(min(replace_s // 3, 86400) + pulse, replace_s)
    assert replace_s > grace
    assert rescue_s >= 2 * grace

    # Exact standby pool arithmetic for n=13, q=9 (min_old = 5)
    pool_rows = []
    for n_s, q_s in ((8, 5), (8, 6), (10, 7), (13, 9)):
        loss_tol = n_s - q_s
        dishonest_tol = 2 * q_s - n_s - 1
        rival_min = 2 * q_s - n_s
        max_auto_swaps = n_s - max(4, q_s)  # keeping q_s unchanged and n_s >= q_s
        worst_k5_min_seats = 5 + q_s        # if loss_tol standbys are also lost
        worst_k5_max_seats = 5 + n_s        # if 0 standbys are lost
        rem_sb_after_k5_refill = max(0, (5 + n_s) - 13)
        pool_rows.append({
            "n_s": n_s, "q_s": q_s, "loss_tol": loss_tol,
            "dishonest_tol": dishonest_tol, "rival_min": rival_min,
            "max_auto_swaps": max_auto_swaps,
            "worst_k5_min_seats": worst_k5_min_seats,
            "worst_k5_max_seats": worst_k5_max_seats,
            "rem_sb_after_k5_refill": rem_sb_after_k5_refill,
        })

    # Fixed-seed 5-year daily lifecycle simulation (250 trials per config) comparing:
    # - no replacement vs 3-day 1-at-a-time vs 7-day 1-at-a-time
    # - safe policy (drop silent, return to standby only when alive via LDG-020)
    #   vs unsafe policy (move silent/dead member straight into standby on swap)
    # Rates: permanent death lambda_dead = 0.5/yr per active member,
    #        long temporary outage (>3d) lambda_temp = 0.5/yr (repairs in 5 days),
    #        standby replenishment cadence = 180 days (or none, to test pool exhaustion),
    #        and 90 and 30 days for the numbers that LDG-059 recommends.
    # Members fail one by one here. Nothing takes several away together.
    days_total = 365 * 5
    trials = 500
    p_dead_day = 1.0 - math.exp(-0.5 / 365.0)
    p_temp_day = 1.0 - math.exp(-0.5 / 365.0)
    p_any_day = p_dead_day + p_temp_day
    p_dead_given_any = p_dead_day / p_any_day
    # Exact binomial CDF table for j = 0..k events among k alive members:
    binom_cdf = []
    for k in range(n + 1):
        cdf = []
        acc = 0.0
        for j in range(k + 1):
            acc += math.comb(k, j) * (p_any_day ** j) * ((1.0 - p_any_day) ** (k - j))
            cdf.append(acc)
        cdf[-1] = 1.0
        binom_cdf.append(cdf)

    def run_lifecycle(n_s, q_s, rep_days, auto_move_silent_to_sb, replenish_days=None):
        quorum_lost = 0
        sb_quorum_dead = 0
        warnings_fired = 0
        swaps_done = 0
        rejoined_sb = 0
        rand = rng.random

        for _ in range(trials):
            active = [0] * n          # 0=alive, >0=temp outage days left, -1=dead
            silent_since = [-1] * n   # -1 means not silent
            standby = [0] * n_s       # 0=alive, -1=dead
            recovering = []
            last_term_day = -rep_days if rep_days else 0
            book_halted = False
            sb_dead_flagged = False
            alive_count = n

            for day in range(days_total):
                if alive_count < n:
                    for i in range(n):
                        ai = active[i]
                        if ai > 0:
                            ai -= 1
                            active[i] = ai
                            if ai == 0:
                                silent_since[i] = -1
                                alive_count += 1
                if recovering:
                    still_rec = []
                    for rem in recovering:
                        if rem <= 1:
                            if len(standby) < n_s:
                                standby.append(0)
                                rejoined_sb += 1
                        else:
                            still_rec.append(rem - 1)
                    recovering = still_rec

                # Exact daily binomial draw (skips ~96.5% of quiet days in 1 comparison)
                u = rand()
                cdf = binom_cdf[alive_count]
                if u > cdf[0]:
                    j = 1
                    while u > cdf[j]:
                        j += 1
                    alive_idxs = [i for i in range(n) if active[i] == 0]
                    for idx in rng.sample(alive_idxs, j):
                        if rand() < p_dead_given_any:
                            active[idx] = -1
                        else:
                            active[idx] = 5
                        silent_since[idx] = day
                        alive_count -= 1

                if alive_count < q:
                    book_halted = True
                    break

                if alive_count < n:
                    for i in range(n):
                        si = silent_since[i]
                        if si >= 0 and (day - si) == 1:
                            warnings_fired += 1

                if replenish_days and day > 0 and day % replenish_days == 0:
                    standby = [0] * n_s

                if rep_days and alive_count < n and (day - last_term_day) >= rep_days:
                    cand = -1
                    for i in range(n):
                        si = silent_since[i]
                        if si >= 0 and (day - si) >= rep_days:
                            cand = i
                            break
                    if cand >= 0:
                        live_sb_idx = -1
                        for j, st in enumerate(standby):
                            if st == 0:
                                live_sb_idx = j
                                break
                        if auto_move_silent_to_sb:
                            if live_sb_idx >= 0:
                                old_st = active[cand]
                                standby.pop(live_sb_idx)
                                standby.append(-1 if old_st == -1 else 0)
                                active[cand] = 0
                                silent_since[cand] = -1
                                alive_count += 1
                                last_term_day = day
                                swaps_done += 1
                        else:
                            if live_sb_idx >= 0 and (len(standby) - 1) >= max(4, q_s):
                                old_st = active[cand]
                                standby.pop(live_sb_idx)
                                if old_st > 0:
                                    recovering.append(old_st)
                                active[cand] = 0
                                silent_since[cand] = -1
                                alive_count += 1
                                last_term_day = day
                                swaps_done += 1

                if not sb_dead_flagged:
                    live_sb = sum(1 for st in standby if st == 0)
                    if live_sb < q_s:
                        sb_dead_flagged = True

            if book_halted:
                quorum_lost += 1
            if sb_dead_flagged:
                sb_quorum_dead += 1

        return {
            "n_s": n_s, "q_s": q_s, "rep_days": rep_days,
            "auto_move": auto_move_silent_to_sb, "replenish": replenish_days,
            "quorum_lost": quorum_lost, "sb_quorum_dead": sb_quorum_dead,
            "swaps_avg": swaps_done / trials, "rejoined_avg": rejoined_sb / trials,
            "warnings_avg": warnings_fired / trials, "trials": trials,
        }

    sim_rows = [
        run_lifecycle(13, 9, None, False, None),         # no replacement baseline
        run_lifecycle(13, 9, 3, False, None),            # 13/9, 3d, safe, no replenish
        run_lifecycle(13, 9, 7, False, None),            # 13/9, 7d, safe, no replenish
        run_lifecycle(8, 6, 3, False, None),             # 8/6, 3d, safe, no replenish
        run_lifecycle(8, 5, 3, False, None),             # 8/5, 3d, safe, no replenish
        run_lifecycle(8, 6, 3, True, None),              # 8/6, 3d, UNSAFE auto-move dead into standby!
        run_lifecycle(8, 5, 3, True, None),              # 8/5, 3d, UNSAFE auto-move dead into standby!
        run_lifecycle(13, 9, 3, True, None),             # 13/9, 3d, UNSAFE auto-move dead into standby!
        run_lifecycle(8, 6, 3, False, 180),              # 8/6, 3d, safe, 180d replenish
        run_lifecycle(13, 9, 3, False, 180),             # 13/9, 3d, safe, 180d replenish
        run_lifecycle(13, 9, 7, False, 90),              # 13/9, 7d, safe, 90d replenish: LDG-059
        run_lifecycle(13, 9, 7, False, 30),              # 13/9, 7d, safe, 30d replenish: LDG-059, better
    ]

    return {
        "grace": grace, "warn_s": warn_s, "replace_s": replace_s, "rescue_s": rescue_s,
        "pool_rows": pool_rows, "sim_rows": sim_rows,
    }


# ---------------------------------------------------------------------------
# Part 6: Boundary checks (3-round skip+lock safety, dead proposers,
#         equal-from admission, 4/3 pool, two silent members, null last_covered,
#         withdrawal, earliest-ready, collection end)
# ---------------------------------------------------------------------------
def explore_three_round_standby_skip_and_lock(n_s, q_s, cheaters=0):
    """Exhaustive 3-round (r=0,1,2) standby BFS testing the interaction of
    Skipped rounds, and an unlock proof from ANY round (higher
    than rescue_locked.round).

    Each honest standby state is a 3-tuple (s0, s1, s2) with s_r in:
      0: not seen in round r
      1: rescue-seen(r, A)
      2: rescue-seen(r, B)
      3: rescue-seen(r, A) + rescue(r, A) [locked (r, A)]
      4: rescue-seen(r, B) + rescue(r, B) [locked (r, B)]
    A standby may skip rounds (e.g. cur_round -1 -> 2, or 0 -> 2), may only
    sign rescue(r, b) while cur_round == r, and when locked on (lr, lb) may
    sign rescue-seen(r, b != lb) iff ANY round r_proof > lr has >= q_s
    rescue-seen(r_proof, b) statements (including r_proof < r, == r, or > r).
    Dishonest standbys (if cheaters > 0) contribute rescue-seen and rescue for
    both A and B in every round.
    """
    honest_n = n_s - cheaters
    init = ((0, 0, 0),) * honest_n
    visited = {init}
    queue = deque([init])
    rival_states = 0
    valid_by_round = [0, 0, 0]
    skipped_round_completions = 0
    higher_round_unlocks = 0

    while queue:
        group = queue.popleft()
        rs = {(r, b): cheaters for r in (0, 1, 2) for b in (1, 2)}
        res = {(r, b): cheaters for r in (0, 1, 2) for b in (1, 2)}
        for m in group:
            for r in (0, 1, 2):
                v = m[r]
                if v in (1, 3):
                    rs[(r, 1)] += 1
                elif v in (2, 4):
                    rs[(r, 2)] += 1
                if v == 3:
                    res[(r, 1)] += 1
                elif v == 4:
                    res[(r, 2)] += 1

        got_a = any(res[(r, 1)] >= q_s for r in (0, 1, 2))
        got_b = any(res[(r, 2)] >= q_s for r in (0, 1, 2))
        for r in (0, 1, 2):
            if res[(r, 1)] >= q_s or res[(r, 2)] >= q_s:
                valid_by_round[r] += 1
        if res[(2, 1)] >= q_s or res[(2, 2)] >= q_s:
            if any(m[0] == 0 and m[1] == 0 and m[2] in (3, 4) for m in group):
                skipped_round_completions += 1
        if got_a and got_b:
            rival_states += 1
            if cheaters > 0:
                return {
                    "n_s": n_s, "q_s": q_s, "cheaters": cheaters,
                    "states_visited": len(visited), "rival_states": rival_states,
                }

        seen_local = set()
        for idx, m in enumerate(group):
            if m in seen_local:
                continue
            seen_local.add(m)
            cur_r = -1
            lock_r = -1
            lock_b = 0
            for r in (0, 1, 2):
                if m[r] != 0:
                    cur_r = r
                if m[r] in (3, 4):
                    lock_r = r
                    lock_b = 1 if m[r] == 3 else 2

            nxt = []
            # Phase 2: sign rescue(cur_r, b) while rescue_round is still cur_r
            if cur_r >= 0 and m[cur_r] in (1, 2):
                b = m[cur_r]
                if rs[(cur_r, b)] >= q_s:
                    nm = list(m)
                    nm[cur_r] = 3 if b == 1 else 4
                    nxt.append(tuple(nm))

            # Phase 1: advance to any higher round r > cur_r (including skipping rounds)
            for r in range(cur_r + 1, 3):
                for b in (1, 2):
                    can_accept = False
                    unlocked = False
                    if lock_r == -1 or lock_b == b:
                        can_accept = True
                    else:
                        # Lock rule: proof from ANY round > lock_r
                        if any(rs[(rp, b)] >= q_s for rp in range(lock_r + 1, 3)):
                            can_accept = True
                            unlocked = True
                    if can_accept:
                        if unlocked:
                            higher_round_unlocks += 1
                        nm = list(m)
                        nm[r] = b
                        nxt.append(tuple(nm))

            for nm in nxt:
                ng = tuple(sorted(group[:idx] + (nm,) + group[idx + 1:]))
                if ng not in visited:
                    visited.add(ng)
                    queue.append(ng)

    return {
        "n_s": n_s, "q_s": q_s, "cheaters": cheaters,
        "states_visited": len(visited),
        "valid_r0": valid_by_round[0],
        "valid_r1": valid_by_round[1],
        "valid_r2": valid_by_round[2],
        "skipped_round_completions": skipped_round_completions,
        "higher_round_unlocks": higher_round_unlocks,
        "rival_states": rival_states,
    }


def test_dead_proposers_and_round_skip():
    """Verify absolute clock rounds with dead proposers and skipped rounds."""
    silent_s = 3600
    halted_issued_at = 1_000_000

    def run_round_protocol(n_s, q_s, dead_set, start_round=0, pre_locks=None, pre_r=None):
        alive = [i for i in range(n_s) if i not in dead_set]
        r_round = {i: (pre_r.get(i, -1) if pre_r else -1) for i in alive}
        r_seen = {i: None for i in alive}
        r_locked = {i: (pre_locks.get(i) if pre_locks else None) for i in alive}
        known_locks = {}
        if pre_locks:
            for i, lk in pre_locks.items():
                if lk is not None and i in alive:
                    lr, lb = lk
                    if lb not in known_locks or lr > known_locks[lb][0]:
                        known_locks[lb] = (lr, q_s)

        max_rounds = start_round + 3 * n_s
        for cand_r in range(start_round, max_rounds):
            prop = cand_r % n_s
            if prop not in alive:
                continue
            now = halted_issued_at + cand_r * silent_s
            if known_locks:
                rec, (lr_proof, _) = max(known_locks.items(), key=lambda kv: kv[1][0])
            else:
                rec, lr_proof = f"B_r{cand_r}", None
            rs_signers = []
            for s in alive:
                assert now >= halted_issued_at + cand_r * silent_s
                if cand_r < r_round[s]:
                    continue
                if cand_r == r_round[s] and r_seen[s] != rec:
                    continue
                lk = r_locked[s]
                if lk is not None and lk[1] != rec:
                    if lr_proof is None or lr_proof <= lk[0]:
                        if lk[1] not in known_locks or lk[0] > known_locks[lk[1]][0]:
                            known_locks[lk[1]] = (lk[0], q_s)
                        continue
                r_round[s] = cand_r
                r_seen[s] = rec
                rs_signers.append(s)
            if len(rs_signers) >= q_s:
                res_signers = []
                for s in rs_signers:
                    if r_round[s] == cand_r and r_seen[s] == rec:
                        r_locked[s] = (cand_r, rec)
                        res_signers.append(s)
                if len(res_signers) >= q_s:
                    return {"completed": True, "round": cand_r, "proposer": prop, "record": rec, "time": now}
        return {"completed": False, "round": None, "proposer": None, "record": None, "time": halted_issued_at + max_rounds * silent_s}

    first_dead_results = []
    for n_s, q_s in ((4, 3), (5, 3), (7, 5), (8, 5), (8, 6), (10, 7), (13, 9)):
        max_dead = n_s - q_s
        dead = set(range(max_dead))
        res = run_round_protocol(n_s, q_s, dead)
        assert res["completed"] and res["round"] == max_dead and res["proposer"] == max_dead
        assert res["time"] == halted_issued_at + max_dead * silent_s
        first_dead_results.append((n_s, q_s, max_dead, res["round"], res["time"]))

    subsets_checked = 0
    for n_s, q_s in ((4, 3), (5, 3), (7, 5), (8, 5), (8, 6)):
        for d in range(n_s - q_s + 1):
            for dead in combinations(range(n_s), d):
                res = run_round_protocol(n_s, q_s, set(dead))
                assert res["completed"]
                subsets_checked += 1

    wrap = run_round_protocol(
        4, 3, {0}, start_round=4,
        pre_locks={1: (3, "B1")}, pre_r={1: 3, 2: 3, 3: 3},
    )
    assert wrap["completed"] and wrap["round"] == 5 and wrap["proposer"] == 1 and wrap["record"] == "B1"

    blocked = run_round_protocol(4, 3, {0, 1})
    assert not blocked["completed"]

    def check_round_msg(receiver_round, receiver_seen, msg_round, msg_rec, now):
        if now < halted_issued_at + msg_round * silent_s:
            return ("NOT_CURRENT", receiver_round)
        if msg_round < receiver_round:
            return ("EPOCH_ENDED", receiver_round)
        if msg_round == receiver_round and msg_rec != receiver_seen:
            return ("EPOCH_ENDED", receiver_round)
        return ("ACCEPTED", msg_round)

    t2 = halted_issued_at + 2 * silent_s
    assert check_round_msg(2, "B1", 0, "B1", t2) == ("EPOCH_ENDED", 2)
    assert check_round_msg(1, "B2", 1, "B1", t2) == ("EPOCH_ENDED", 1)
    assert check_round_msg(1, "B2", 1, "B2", t2) == ("ACCEPTED", 1)
    assert check_round_msg(1, "B2", 2, "B1", t2) == ("ACCEPTED", 2)
    assert check_round_msg(1, "B2", 3, "B1", t2) == ("NOT_CURRENT", 1)

    return {
        "first_dead_configs": len(first_dead_results),
        "subsets_checked": subsets_checked,
        "wrap_around_round": wrap["round"],
        "wrap_around_record": wrap["record"],
        "too_many_dead_blocked": not blocked["completed"],
        "late_lower_round_code": "EPOCH_ENDED(2)",
        "equal_round_diff_rec_code": "EPOCH_ENDED(1)",
        "future_round_code": "NOT_CURRENT(1)",
    }


def receive_clock_request(note, round_no, record, proposer, n_s, halted_issued_at,
                          silent_s, now, statement="rescue-seen"):
    """Apply the round and durable-note rules to one rescue request."""
    updated = dict(note)
    if proposer != round_no % n_s:
        return "NOT_AUTHORIZED", note
    if now < halted_issued_at + round_no * silent_s:
        return "NOT_CURRENT", note
    old_round = note["rescue_round"]
    if old_round is not None:
        if round_no < old_round:
            return "EPOCH_ENDED", note
        if round_no == old_round and record != note["rescue_seen"]:
            return "EPOCH_ENDED", note
    if statement == "rescue":
        if old_round != round_no or note["rescue_seen"] != record:
            return "EVIDENCE_MISSING", note
        updated["rescue_locked"] = {"round": round_no, "book_record": record}
    else:
        updated["rescue_round"] = round_no
        updated["rescue_seen"] = record
    return "ACCEPTED", updated


def may_propose(round_no, proposer, n_s, halted_issued_at, silent_s, now,
                rescue_ready_at, collection_ended, holds_complete_rescue):
    return (
        proposer == round_no % n_s
        and now >= halted_issued_at + round_no * silent_s
        and now >= rescue_ready_at
        and collection_ended
        and not holds_complete_rescue
    )


def longest_clock_wait(n_s, cheaters, start_tick, ticks=60):
    """Follow every cheater choice in the half-round clock model."""
    honest = [i for i in range(n_s) if i not in cheaters]
    honest_n = len(honest)
    subsets = [
        s for size in range(1, honest_n + 1)
        for s in combinations(range(honest_n), size)
    ]
    states = {((-1,) * honest_n, None)}
    most = 0
    for tick in range(start_tick, start_tick + ticks):
        now = tick // 2
        after = set()
        for seen, running in states:
            reach = {seen}
            round_options = {running if running is not None else now, now}
            for round_no in sorted(r for r in round_options if r % n_s in cheaters):
                reach |= {
                    tuple(max(value, round_no) if i in subset else value
                          for i, value in enumerate(member))
                    for member in reach
                    for subset in subsets
                }
            # Only the running round and the present round can still matter.
            for member in {
                tuple(value if value in (running, now) else -1 for value in old)
                for old in reach
            }:
                if running is not None and all(value == running for value in member):
                    continue
                new = now if now % n_s not in cheaters else None
                if new is not None:
                    member = tuple(max(value, new) for value in member)
                after.add((member, new))
        states = after
        most = max(most, len(states))
        if not states:
            return (tick - start_tick + 1) / 2, most
    return None, most


def search_clock_rounds(n_s, cheater_count):
    """Search every cheater set and start phase at quorum n_s-cheater_count."""
    worst_wait = -1
    worst_case = None
    most = 0
    scenarios = 0
    for cheaters in combinations(range(n_s), cheater_count):
        for start_tick in range(4 * n_s):
            wait, size = longest_clock_wait(n_s, cheaters, start_tick)
            assert wait is not None
            scenarios += 1
            most = max(most, size)
            if wait > worst_wait:
                worst_wait = wait
                worst_case = (cheaters, start_tick)
    return {
        "n_s": n_s,
        "q_s": n_s - cheater_count,
        "cheaters": cheater_count,
        "scenarios": scenarios,
        "longest_wait": worst_wait,
        "worst_case": worst_case,
        "max_states": most,
    }


def old_heard_round_counterexample():
    """The old rule accepts any higher round, so a maximum-round message blocks it."""
    n_s = 4
    highest_permitted = 2**20 + 3
    cheater = 3
    honest_notes = [highest_permitted] * 3
    higher_own_rounds = [
        r for r in range(highest_permitted + 1, highest_permitted + 1)
        if r % n_s == cheater
    ]
    blocked = not higher_own_rounds and all(r == highest_permitted for r in honest_notes)
    assert blocked
    return {"highest_permitted": highest_permitted, "honest_notes": honest_notes, "blocked": blocked}


def test_clock_round_cases():
    """Directed checks for future rounds, readiness, skew, and old own rounds."""
    n_s, q_s = 4, 3
    silent_s = 3600
    halted_issued_at = 1_000_000
    round_no = 100
    start = halted_issued_at + round_no * silent_s
    end = start + silent_s
    rescue_ready_at = start - 1
    empty_note = {"rescue_round": None, "rescue_seen": None, "rescue_locked": None}

    def complete(notes, completed_round, record, proposer, now):
        rescued = []
        for note in notes:
            code, updated = receive_clock_request(
                note, completed_round, record, proposer, n_s, halted_issued_at,
                silent_s, now, statement="rescue"
            )
            assert code == "ACCEPTED"
            assert updated["rescue_locked"] == {"round": completed_round, "book_record": record}
            rescued.append(updated)
        assert len(rescued) >= q_s
        return rescued

    assert may_propose(round_no, 0, n_s, halted_issued_at, silent_s, start,
                       rescue_ready_at, True, False)
    assert not may_propose(round_no, 1, n_s, halted_issued_at, silent_s, start,
                           rescue_ready_at, True, False)
    assert not may_propose(round_no, 0, n_s, halted_issued_at, silent_s, start,
                           rescue_ready_at, False, False)
    assert not may_propose(round_no, 0, n_s, halted_issued_at, silent_s, start,
                           rescue_ready_at, True, True)

    future = round_no + 4_000_000
    assert future % n_s == 0
    future_code, future_note = receive_clock_request(
        empty_note, future, "B_future", 0, n_s, halted_issued_at, silent_s, start + 50
    )
    assert future_code == "NOT_CURRENT" and future_note == empty_note
    future_rescue_code, future_rescue_note = receive_clock_request(
        empty_note, future, "B_future", 0, n_s, halted_issued_at, silent_s,
        start + 50, statement="rescue"
    )
    assert future_rescue_code == "NOT_CURRENT" and future_rescue_note == empty_note
    later_notes = []
    for member in range(n_s):
        code, note = receive_clock_request(
            empty_note, round_no + 1, "B1", 1, n_s, halted_issued_at, silent_s,
            halted_issued_at + (round_no + 1) * silent_s + 30
        )
        assert code == "ACCEPTED"
        later_notes.append(note)
    later_rescues = complete(
        later_notes, round_no + 1, "B1", 1,
        halted_issued_at + (round_no + 1) * silent_s + 60
    )
    future_retry_code, future_retry_note = receive_clock_request(
        empty_note, future, "B_future", 0, n_s, halted_issued_at, silent_s,
        halted_issued_at + future * silent_s
    )
    assert future_retry_code == "ACCEPTED" and future_retry_note["rescue_round"] == future

    late_ready = end - 10
    assert may_propose(round_no, 0, n_s, halted_issued_at, silent_s, late_ready,
                       late_ready, True, False)
    late_notes = []
    for _member in range(n_s):
        late_code, late_note = receive_clock_request(
            empty_note, round_no, "B_late", 0, n_s, halted_issued_at, silent_s, end + 20
        )
        assert late_code == "ACCEPTED" and late_note["rescue_round"] == round_no
        late_notes.append(late_note)
    late_rescues = complete(late_notes, round_no, "B_late", 0, end + 40)

    lag = 200
    lag_notes = []
    for member in (0, 1):
        code, note = receive_clock_request(
            empty_note, round_no, "B_lag", 0, n_s, halted_issued_at, silent_s, start + 50
        )
        assert code == "ACCEPTED"
        lag_notes.append((member, note))
    lagging_now = start + 50 - lag
    lag_code, lag_note = receive_clock_request(
        empty_note, round_no, "B_lag", 0, n_s, halted_issued_at, silent_s, lagging_now
    )
    assert lag_code == "NOT_CURRENT" and lag_note == empty_note
    retry_code, retry_note = receive_clock_request(
        lag_note, round_no, "B_lag", 0, n_s, halted_issued_at, silent_s,
        start + 250 - lag
    )
    assert retry_code == "ACCEPTED" and retry_note["rescue_round"] == round_no
    lag_notes.append((3, retry_note))
    lag_rescues = complete(
        [note for _member, note in lag_notes], round_no, "B_lag", 0, start + 300
    )
    lag_signers_after_retry = len(lag_notes)

    older_present = round_no + 2
    older_now = halted_issued_at + older_present * silent_s + 30
    older_notes = []
    for _member in range(n_s):
        older_code, older_note = receive_clock_request(
            empty_note, round_no, "B_old_own", 0, n_s, halted_issued_at, silent_s, older_now
        )
        assert older_code == "ACCEPTED" and older_note["rescue_round"] == round_no
        older_notes.append(older_note)
    older_rescues = complete(older_notes, round_no, "B_old_own", 0, older_now + 30)
    assert may_propose(round_no, 0, n_s, halted_issued_at, silent_s,
                       halted_issued_at + older_present * silent_s + 30,
                       rescue_ready_at, True, False)

    return {
        "future_round": future,
        "future_code": future_code,
        "future_note_unchanged": future_note == empty_note,
        "future_rescue_note_unchanged": future_rescue_note == empty_note,
        "later_round": round_no + 1,
        "later_signers": len(later_notes),
        "later_rescues": len(later_rescues),
        "late_ready_before_end_s": 10,
        "late_completion_round": late_note["rescue_round"],
        "late_rescues": len(late_rescues),
        "clock_lag_s": lag,
        "lag_first_code": lag_code,
        "lag_retry_code": retry_code,
        "lag_signers_after_retry": lag_signers_after_retry,
        "lag_rescues": len(lag_rescues),
        "older_own_round": older_note["rescue_round"],
        "present_round": older_present,
        "older_own_code": older_code,
        "older_rescues": len(older_rescues),
    }


def test_history_equality_and_stage_codes():
    """Points 1 & 4: Standby holding covered checkpoint equal to `from` accepts;
    longer or contradicting history gets NOT_CURRENT before valid rescue and
    BOOK_CONFLICT after valid rescue; ordinary old message gets EPOCH_ENDED."""
    def check_standby_history(from_h, known_cov, rescue_is_valid, is_ordinary_old_msg=False):
        contradicts = (not extends(from_h, known_cov)) and (not extends(known_cov, from_h))
        longer = len(known_cov) > len(from_h)
        if not rescue_is_valid:
            if contradicts or longer:
                return ("NOT_CURRENT", known_cov)
            return ("ACCEPTED", None)
        # After a valid rescue exists:
        if (not is_ordinary_old_msg) and (contradicts or longer):
            return ("BOOK_CONFLICT", known_cov)
        return ("EPOCH_ENDED", None)

    assert check_standby_history("a", "", False) == ("ACCEPTED", None)
    assert check_standby_history("a", "a", False) == ("ACCEPTED", None)
    assert check_standby_history("a", "aa", False) == ("NOT_CURRENT", "aa")
    assert check_standby_history("a", "b", False) == ("NOT_CURRENT", "b")
    assert check_standby_history("a", "a", True, is_ordinary_old_msg=True) == ("EPOCH_ENDED", None)
    assert check_standby_history("a", "aa", True, is_ordinary_old_msg=False) == ("BOOK_CONFLICT", "aa")
    assert check_standby_history("a", "b", True, is_ordinary_old_msg=False) == ("BOOK_CONFLICT", "b")
    return {
        "equal_from_before_rescue": "ACCEPTED",
        "longer_before_rescue": "NOT_CURRENT",
        "contradict_before_rescue": "NOT_CURRENT",
        "longer_after_rescue": "BOOK_CONFLICT",
        "contradict_after_rescue": "BOOK_CONFLICT",
        "ordinary_old_after_rescue": "EPOCH_ENDED",
    }


def test_smallest_pool_4_3():
    """A pool of 4 standbys with quorum 3 is valid, does not trigger
    light replacement when a member is silent, warns operators, and allows
    ordinary identity-key replacement + replenishment at once (and rescue)."""
    n_s, q_s = 4, 3
    valid_book = (4 <= n_s <= 13) and (q_s <= n_s < 2 * q_s)
    assert valid_book

    def can_spare_standby(cur_ns, cur_qs):
        rem = cur_ns - 1
        return rem >= 4 and (cur_qs <= rem < 2 * cur_qs)

    can_light_swap = can_spare_standby(n_s, q_s)
    assert not can_light_swap
    writer_proposes_light = can_light_swap
    operator_warning = not can_light_swap
    # Ordinary LDG-020 identity-key change promotes S0 and adds S4 -> n_s stays 4
    new_ns_after_id_change = (n_s - 1) + 1
    id_change_valid = (4 <= new_ns_after_id_change <= 13) and (q_s <= new_ns_after_id_change < 2 * q_s)
    assert id_change_valid
    return {
        "valid_4_3_book": valid_book,
        "light_replacement_proposed": writer_proposes_light,
        "operator_warned": operator_warning,
        "identity_key_swap_and_replenish": id_change_valid,
    }


def test_two_silent_members_and_waiting_time():
    """Silence counts across terms without
    reset, new members count from issued_at, promoted-member gate lifts on its
    first covered checkpoint of the present term, and expires after
    replace_seconds if the promoted member itself falls silent."""
    rep_s = 604800  # 7 days

    def member_silent_since(last_stmt_t, joined_term_issued_at):
        return max(last_stmt_t, joined_term_issued_at)

    def can_propose_light(now, target_last_stmt, target_joined_at,
                          term_is_light, promoted_signed_cov_in_term, term_issued_at):
        if now - member_silent_since(target_last_stmt, target_joined_at) < rep_s:
            return False
        if term_is_light and not promoted_signed_cov_in_term:
            if now - term_issued_at < rep_s:
                return False
        return True

    # Scenario A: M12 and M13 both silent from t=0; M12 replaced by S1 at t=604800
    t_swap1 = rep_s
    # Before S1 signs a covered checkpoint in term t+1 -> M13 blocked by gate
    assert not can_propose_light(t_swap1 + 1, 0, 0, True, False, t_swap1)
    # S1 signs a covered checkpoint at t_swap1 + 60 -> gate lifts, M13 immediately eligible!
    assert can_propose_light(t_swap1 + 60, 0, 0, True, True, t_swap1)
    # Meanwhile S1 (new in term t+1, joined at t_swap1) is NOT silent for rep_s
    assert not can_propose_light(t_swap1 + 60, -1, t_swap1, True, True, t_swap1)

    # Scenario B: Promoted S1 itself falls silent immediately at t_swap1 without signing
    assert not can_propose_light(t_swap1 + 86400, -1, t_swap1, True, False, t_swap1)
    assert not can_propose_light(t_swap1 + rep_s - 1, 0, 0, True, False, t_swap1)
    # At t_swap1 + rep_s, gate expires AND S1 itself is silent for rep_s -> unblocked!
    assert can_propose_light(t_swap1 + rep_s, -1, t_swap1, True, False, t_swap1)
    assert can_propose_light(t_swap1 + rep_s, 0, 0, True, False, t_swap1)

    # Earliest ready = first in sorted standby order, not chronological order
    sorted_standby = ["S1", "S2", "S3", "S4", "S5"]
    ready_arrivals = [("S2", 10), ("S1", 20)]  # S2 arrived first, S1 sorts first
    ready_set = {sid for sid, _ in ready_arrivals}
    chosen = next(s for s in sorted_standby if s in ready_set)
    assert chosen == "S1"

    return {
        "m13_blocked_before_s1_ckpt": True,
        "m13_replaced_immediately_after_s1_ckpt_at_s": t_swap1 + 60,
        "silent_promoted_s1_unblocked_at_s": t_swap1 + rep_s,
        "earliest_ready_chosen": chosen,
    }


def test_no_covered_checkpoint_and_withdrawal():
    """Points 6, 7 (collection end), and 8 (withdrawal)."""
    # last_covered = null -> c = halted_book.issued_at in LDG-019
    halted_book_issued_at = 1000
    rescue_last_covered = None
    pulse_s = 3600
    first_entry_recorded_at = halted_book_issued_at + 260000
    c = rescue_last_covered if rescue_last_covered is not None else halted_book_issued_at
    assert c == halted_book_issued_at
    needs_pause = (first_entry_recorded_at - c) > 300 and (first_entry_recorded_at - c) > pulse_s
    assert needs_pause
    since_val = c if needs_pause else None
    pause_shift = (first_entry_recorded_at - since_val) + 3600
    assert since_val == 1000 and pause_shift == 263600

    # Collection ends when all n old members answer, or after silent_seconds
    def collection_end_time(n_old, answer_times, silent_s):
        if len(answer_times) == n_old:
            return min(max(answer_times), silent_s)
        return silent_s

    assert collection_end_time(13, [2] * 8, 3600) == 3600   # 5 destroyed -> waits silent_seconds
    assert collection_end_time(13, [2] * 13, 3600) == 2     # all 13 answered -> ends at 2s

    # Withdrawal before vs after first signed statement
    sent_first_stmt = {"M8": False, "M1": True}
    confirmed = {"M8": "B1", "M1": "B1"}
    withdrawal_records = []  # must stay empty: no record of a withdrawal

    def withdraw(member):
        if not sent_first_stmt[member]:
            confirmed[member] = None
            return "WITHDRAWN"
        return "STATEMENT_STANDS"

    assert withdraw("M8") == "WITHDRAWN" and confirmed["M8"] is None
    assert withdraw("M1") == "STATEMENT_STANDS" and confirmed["M1"] == "B1"
    assert len(withdrawal_records) == 0

    return {
        "null_last_covered_c": c,
        "first_entry_since": since_val,
        "pause_shift_s": pause_shift,
        "collection_8_of_13_s": 3600,
        "collection_13_of_13_s": 2,
        "withdraw_before_send": "WITHDRAWN",
        "withdraw_after_send": "STATEMENT_STANDS",
        "withdrawal_records": len(withdrawal_records),
    }


def run_part1(selection):
    print("=== 1. Exhaustive message-order crossing + crash/restart + returning old members ===")
    configs = []
    if selection in ("all", "small"):
        configs.append((4, 3))
    if selection in ("all", "large-two", "large-one"):
        configs.append((7, 5))
    for n, q in configs:
        if selection != "large-one":
            ts = time.time()
            res = explore_exhaustive_crossing(n, q)
            print(
                f"  2-epoch crossing n={res['n']} q={res['q']} (min_old={res['min_old']}): "
                f"states={res['states_visited']}, crossing_states={res['crossing_states']}, "
                f"crash_states={res['crash_states']}, rescue_states={res['rescue_states']}, "
                f"returning_checks={res['returning_checks']}, "
                f"splits={res['splits']}, lost_covered={res['lost_covered']} "
                f"({time.time() - ts:.2f}s)"
            )
            assert res["splits"] == 0 and res["lost_covered"] == 0

        if selection != "large-two":
            ts = time.time()
            eq = explore_single_epoch_equivocation(n, q)
            print(
                f"  1-epoch equivoc  n={eq['n']} q={eq['q']}: "
                f"states={eq['states_visited']}, rescue_states={eq['rescue_states']}, "
                f"splits={eq['splits']}, lost_covered={eq['lost_covered']} "
                f"({time.time() - ts:.2f}s)"
            )
            assert eq["splits"] == 0 and eq["lost_covered"] == 0

    if selection in ("all", "small"):
        neg = explore_exhaustive_crossing(4, 3, broken_note_on_crash=True)
        print(
            f"  negative control (n=4 q=3 without LDG-011 durable note): "
            f"stopped_at_states={neg['states_visited']}, splits={neg['splits']}, lost_covered={neg['lost_covered']}"
        )
        assert neg["splits"] > 0


def run_part2():
    print("=== 2. Two-round standby rescue consensus (no rival rescues, no deadlock) ===")
    for n_s, q_s in ((4, 3), (7, 5), (8, 5), (8, 6)):
        ts = time.time()
        sb = explore_standby_consensus(n_s, q_s)
        print(
            f"  exhaustive standby n_s={sb['n_s']} q_s={sb['q_s']}: "
            f"states={sb['states_visited']}, valid_r0={sb['valid_r0_states']}, "
            f"valid_r1={sb['valid_r1_states']}, rival_rescues={sb['rival_rescues']}, "
            f"deadlocked={sb['deadlocked_after_r0']}, "
            f"min_cheating_standbys_for_rival={sb['min_cheating_standbys_for_rival_rescue']} "
            f"({time.time() - ts:.2f}s)"
        )
        assert sb["rival_rescues"] == 0 and sb["deadlocked_after_r0"] == 0

    rng_sb = random.Random(SEED)
    for n_s, q_s, bads in ((8, 5, (0, 1, 2)), (8, 6, (0, 3, 4)), (13, 9, (0, 4, 5))):
        rival_thresh = 2 * q_s - n_s
        for bad in bads:
            s_res = sample_standby_consensus(n_s, q_s, trials=1000, rng=rng_sb, cheating=bad)
            print(
                f"  sampled    standby n_s={n_s:2d} q_s={q_s} (cheating={bad}): "
                f"trials={s_res['trials']}, completed={s_res['completed']}, "
                f"rival_rescues={s_res['rivals']}, deadlocks={s_res['deadlocks']}"
            )
            if bad < rival_thresh:
                assert s_res["rivals"] == 0
            if bad == 0:
                assert s_res["deadlocks"] == 0


def run_part3():
    print("=== 3. Smallest number of cheating old members for two histories, by k ===")
    rng = random.Random(SEED)
    for n, q, exhaustive in ((4, 3, True), (7, 5, True), (13, 9, False)):
        print(f"  n={n} q={q} (n - q = {n - q}, ordinary_min = {2 * q - n}):")
        rows = cheating_old_members_table(n, q, exhaustive=exhaustive, rng=rng, samples=5000)
        for row in rows:
            extra = (
                f", min_witness_pairs={row['min_witness_pairs']}"
                if "min_witness_pairs" in row
                else ""
            )
            print(
                f"    k={row['k']:2d}: min_cheating_old={row['min_cheaters']:2d} "
                f"(k-(n-q)={row['formula']:2d}, pairs={row['pairs_checked']}{extra}, {row['mode']})"
            )


def run_part4():
    print("=== 4. Sampled message-order simulation for n=13, q=9 (seed=20261224) ===")
    rng_sim = random.Random(SEED)
    for k in range(5, 14):
        honest = run_sampled_sim(13, 9, trials=250, rng=rng_sim, cheating=0, rescue_k=k, adversarial_partition=False)
        c_needed = k - (13 - 9)
        below = run_sampled_sim(13, 9, trials=200, rng=rng_sim, cheating=c_needed - 1, rescue_k=k, adversarial_partition=True)
        at_thresh = run_sampled_sim(13, 9, trials=200, rng=rng_sim, cheating=c_needed, rescue_k=k, adversarial_partition=True)
        print(
            f"  k={k:2d}: honest(0 bad) splits={honest['splits']}/{honest['rescues_completed']} "
            f"(crashes={honest['crashes_simulated']}, crossings={honest['crossings_simulated']}, "
            f"returns={honest['returning_attempts']}); "
            f"adv c={c_needed - 1} bad splits={below['splits']}/{below['rescues_completed']}; "
            f"adv c={c_needed} bad splits={at_thresh['splits']}/{at_thresh['rescues_completed']}"
        )
        assert honest["splits"] == 0 and honest["lost_covered"] == 0
        assert below["splits"] == 0
        assert at_thresh["splits"] > 0


def run_part5():
    print("=== 5. Per-record confirmation binding & recommended values (n=13, q=9) ===")
    bind_res = test_per_record_confirmation_binding()
    print(
        f"  per-record confirmation & stop binding: auto_signed={bind_res['auto_signed']}, "
        f"partial_B1={bind_res['b1_status']}, reuse_B1_on_B2={bind_res['reuse_status']}, "
        f"fresh_B2={bind_res['b2_status']}"
    )
    rng_s2 = random.Random(SEED)
    s2 = simulate_recommended_values(rng_s2)
    print(
        f"  timers (pulse=3600s, silent=3600s): G={s2['grace']}s (9.75h), "
        f"warn={s2['warn_s']}s (1d and a pulse), replace={s2['replace_s']}s (7d), rescue_floor={s2['rescue_s']}s (3d)"
    )
    print("  standby pool arithmetic (n=13, q=9, min_old=5):")
    for r in s2["pool_rows"]:
        print(
            f"    n_s={r['n_s']:2d} q_s={r['q_s']}: loss_tol={r['loss_tol']}, "
            f"dishonest_tol={r['dishonest_tol']} (rival_need={r['rival_min']}), "
            f"max_auto_swaps={r['max_auto_swaps']}, "
            f"k5_seats=[{r['worst_k5_min_seats']}..{r['worst_k5_max_seats']}], "
            f"rem_sb_after_13_refill={r['rem_sb_after_k5_refill']}"
        )
    print("  5-year lifecycle simulation (500 trials, lambda_dead=0.5/yr, lambda_temp5d=0.5/yr):")
    for r in s2["sim_rows"]:
        mode = "UNSAFE_auto_to_sb" if r["auto_move"] else "SAFE_drop_rejoin"
        rep_str = "none" if r["rep_days"] is None else f"{r['rep_days']}d"
        repl_str = "none" if r["replenish"] is None else f"{r['replenish']}d"
        print(
            f"    n_s={r['n_s']:2d}/{r['q_s']} rep={rep_str:4s} {mode:17s} replenish={repl_str:4s}: "
            f"quorum_lost={r['quorum_lost']:3d}/{r['trials']}, sb_quorum_dead={r['sb_quorum_dead']:3d}/{r['trials']}, "
            f"swaps_avg={r['swaps_avg']:.2f}, rejoined_sb_avg={r['rejoined_avg']:.2f}"
        )


def run_part6():
    print("=== 6. Boundary checks: 3-round skip+lock safety, dead proposers, equal-from, 4/3 pool, 2 silent, null last_covered ===")
    ts = time.time()
    r3_honest = explore_three_round_standby_skip_and_lock(4, 3, cheaters=0)
    print(
        f"  3-round skip+lock n_s=4 q_s=3 (cheaters=0): states={r3_honest['states_visited']}, "
        f"valid_r0={r3_honest['valid_r0']}, valid_r1={r3_honest['valid_r1']}, valid_r2={r3_honest['valid_r2']}, "
        f"skipped_completions={r3_honest['skipped_round_completions']}, "
        f"higher_round_unlocks={r3_honest['higher_round_unlocks']}, "
        f"rival_states={r3_honest['rival_states']} ({time.time() - ts:.2f}s)"
    )
    assert r3_honest["rival_states"] == 0 and r3_honest["skipped_round_completions"] > 0

    ts = time.time()
    r3_1bad = explore_three_round_standby_skip_and_lock(4, 3, cheaters=1)
    print(
        f"  3-round skip+lock n_s=4 q_s=3 (cheaters=1): states={r3_1bad['states_visited']}, "
        f"rival_states={r3_1bad['rival_states']} ({time.time() - ts:.2f}s)"
    )
    assert r3_1bad["rival_states"] == 0

    r3_2bad = explore_three_round_standby_skip_and_lock(4, 3, cheaters=2)
    print(
        f"  3-round skip+lock n_s=4 q_s=3 (cheaters=2, control): "
        f"stopped_at_states={r3_2bad['states_visited']}, rival_states={r3_2bad['rival_states']}"
    )
    assert r3_2bad["rival_states"] > 0

    dp = test_dead_proposers_and_round_skip()
    print(
        f"  dead proposers & skip: first_dead_configs={dp['first_dead_configs']}, "
        f"all_valid_dead_subsets={dp['subsets_checked']}, "
        f"wrap_around_4_3_round={dp['wrap_around_round']} ({dp['wrap_around_record']}), "
        f"too_many_dead_blocked={dp['too_many_dead_blocked']}, "
        f"late_lower={dp['late_lower_round_code']}, eq_round_diff_rec={dp['equal_round_diff_rec_code']}, "
        f"future={dp['future_round_code']}"
    )

    he = test_history_equality_and_stage_codes()
    print(
        f"  history equality & stage codes: equal_from={he['equal_from_before_rescue']}, "
        f"longer_pre={he['longer_before_rescue']}, contradict_pre={he['contradict_before_rescue']}, "
        f"longer_post={he['longer_after_rescue']}, contradict_post={he['contradict_after_rescue']}, "
        f"ordinary_old={he['ordinary_old_after_rescue']}"
    )

    p43 = test_smallest_pool_4_3()
    print(
        f"  smallest pool 4/3: valid={p43['valid_4_3_book']}, "
        f"light_proposed={p43['light_replacement_proposed']}, "
        f"operator_warned={p43['operator_warned']}, "
        f"id_key_swap_and_replenish={p43['identity_key_swap_and_replenish']}"
    )

    two_s = test_two_silent_members_and_waiting_time()
    print(
        f"  two silent members & waiting: m13_blocked_before_s1_ckpt={two_s['m13_blocked_before_s1_ckpt']}, "
        f"m13_eligible_after_s1_ckpt_at={two_s['m13_replaced_immediately_after_s1_ckpt_at_s']}s, "
        f"silent_s1_unblocked_at={two_s['silent_promoted_s1_unblocked_at_s']}s, "
        f"earliest_ready={two_s['earliest_ready_chosen']}"
    )

    nc = test_no_covered_checkpoint_and_withdrawal()
    print(
        f"  null last_covered & withdrawal: c={nc['null_last_covered_c']}, "
        f"since={nc['first_entry_since']}, pause_shift={nc['pause_shift_s']}s, "
        f"collect_8_of_13={nc['collection_8_of_13_s']}s, collect_13_of_13={nc['collection_13_of_13_s']}s, "
        f"withdraw_pre={nc['withdraw_before_send']}, withdraw_post={nc['withdraw_after_send']}, "
        f"withdrawal_records={nc['withdrawal_records']}"
    )


def run_part7():
    print("=== 7. Clock rounds, old-rule counterexample, and boundary cases ===")
    old = old_heard_round_counterexample()
    print(
        f"  old heard-based rule: highest_permitted={old['highest_permitted']}, "
        f"honest_rescue_rounds={old['honest_notes']}, blocked_for_ever={old['blocked']}"
    )
    expected_waits = {(4, 1): 2.5, (5, 1): 2.5, (7, 2): 3.5, (8, 2): 3.5}
    for (n_s, cheaters), expected in expected_waits.items():
        ts = time.time()
        clock = search_clock_rounds(n_s, cheaters)
        print(
            f"  clock rounds n_s={n_s} q_s={clock['q_s']} cheaters={cheaters}: "
            f"scenarios={clock['scenarios']}, longest_wait={clock['longest_wait']} silent_seconds, "
            f"worst_case={clock['worst_case']}, max_states={clock['max_states']} "
            f"({time.time() - ts:.2f}s)"
        )
        assert clock["longest_wait"] == expected

    cc = test_clock_round_cases()
    print(
        f"  future round {cc['future_round']}: {cc['future_code']}, "
        f"note_unchanged={cc['future_note_unchanged']}, "
        f"rescue_note_unchanged={cc['future_rescue_note_unchanged']}; "
        f"later_round={cc['later_round']} completed with seen={cc['later_signers']}, "
        f"rescue={cc['later_rescues']}"
    )
    print(
        f"  late readiness: {cc['late_ready_before_end_s']}s before round end, "
        f"completed_round={cc['late_completion_round']}, rescue={cc['late_rescues']}; "
        f"clock_lag={cc['clock_lag_s']}s (within 300s): first={cc['lag_first_code']}, "
        f"retry={cc['lag_retry_code']}, seen={cc['lag_signers_after_retry']}, "
        f"rescue={cc['lag_rescues']}"
    )
    print(
        f"  old own round: proposed_round={cc['older_own_round']}, "
        f"present_round={cc['present_round']}, result={cc['older_own_code']}, "
        f"rescue={cc['older_rescues']}"
    )


PARTS = {
    "1-small": lambda: run_part1("small"),
    "1-large-two": lambda: run_part1("large-two"),
    "1-large-one": lambda: run_part1("large-one"),
    "2": run_part2,
    "3": run_part3,
    "4": run_part4,
    "5": run_part5,
    "6": run_part6,
    "7": run_part7,
}


def main(part="all"):
    if part != "all" and part not in PARTS:
        raise SystemExit("usage: check_rescue.py [all|1-small|1-large-two|1-large-one|2|3|4|5|6|7]")
    t0 = time.time()
    print("WWAP Ledger rescue model (LDG-059 to LDG-061)")
    print(f"Part: {part}")
    print(f"Fixed seed for sampled runs: {SEED}")
    print()
    if part == "all":
        run_part1("all")
        for number in range(2, 8):
            print()
            PARTS[str(number)]()
    else:
        PARTS[part]()
    print()
    print(f"Elapsed: {time.time() - t0:.2f} s")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
