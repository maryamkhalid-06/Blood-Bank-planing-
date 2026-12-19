"""
Blood Bank Inventory Planning using Dynamic Programming
=======================================================

Problem
-------
A hospital blood bank plans T days. Each day it orders q fresh units.
A unit has a shelf life of 2 days: it can be used on the day it arrives
and on the next day, then it expires.

State      : (day t, s)  where s = units carried over from yesterday (age 1)
Decision   : q = units to order today (arrive fresh)
Transition : demand d_t is served oldest-first (FIFO)
               used_old = min(s, d)
               rest     = d - used_old
               used_new = min(q, rest)
               shortage = rest - used_new
               waste    = s - used_old          (old units expire tonight)
               next_s   = q - used_new          (fresh leftovers become old)
Cost       : order*q + fixed*[q>0] + waste_cost*waste
             + shortage_cost*shortage + hold*next_s

Recurrence (bottom-up, backwards in time)
    cost[T][s] = waste_cost * s                      (leftover expires)
    cost[t][s] = min over q of  step_cost(t,s,q) + cost[t+1][next_s]

Backtracking: policy[t][s] stores the best q, we start at (0, s0) and
follow next_s forward to rebuild the order plan.

Complexity: time O(T * S * Q), space O(T * S)
   S = max carried stock + 1, Q = max order + 1.

File: dp_core.py  (DP engine only - no GUI, no printing of tests)
"""

import sys
import itertools

INF = float("inf")


# --------------------------------------------------------------------------
# Core DP
# --------------------------------------------------------------------------
def step(s, q, d, p):
    """One-day transition. Returns (cost, next_stock, waste, shortage)."""
    used_old = min(s, d)
    rest = d - used_old
    used_new = min(q, rest)
    shortage = rest - used_new
    waste = s - used_old
    nxt = q - used_new
    cost = (p["order"] * q + (p["fixed"] if q > 0 else 0)
            + p["waste"] * waste + p["shortage"] * shortage
            + p["hold"] * nxt)
    return cost, nxt, waste, shortage


def validate(demand, p, max_stock, max_order, s0):
    """Error handling for bad input."""
    if not demand:
        raise ValueError("Demand list is empty.")
    if any((not isinstance(x, int)) or x < 0 for x in demand):
        raise ValueError("Demand must be non-negative integers.")
    for k in ("order", "fixed", "waste", "shortage", "hold"):
        if k not in p or p[k] < 0:
            raise ValueError(f"Cost '{k}' must be >= 0.")
    if max_stock < 0 or max_order < 0:
        raise ValueError("max_stock and max_order must be >= 0.")
    if not (0 <= s0 <= max_stock):
        raise ValueError("Initial stock must be between 0 and max_stock.")


def solve(demand, p, max_stock=10, max_order=10, s0=0):
    """Bottom-up DP. Returns (table, policy, plan, total_cost)."""
    validate(demand, p, max_stock, max_order, s0)
    T = len(demand)
    # Base case: day T, leftover old units expire
    table = [[INF] * (max_stock + 1) for _ in range(T + 1)]
    policy = [[None] * (max_stock + 1) for _ in range(T)]
    for s in range(max_stock + 1):
        table[T][s] = p["waste"] * s

    for t in range(T - 1, -1, -1):
        for s in range(max_stock + 1):
            for q in range(max_order + 1):
                c, nxt, _, _ = step(s, q, demand[t], p)
                if nxt > max_stock:      # storage limit
                    continue
                total = c + table[t + 1][nxt]
                if total < table[t][s]:
                    table[t][s] = total
                    policy[t][s] = q

    # Backtracking
    plan, s = [], s0
    for t in range(T):
        q = policy[t][s]
        c, nxt, w, sh = step(s, q, demand[t], p)
        plan.append({"day": t + 1, "demand": demand[t], "carry_in": s,
                     "order": q, "waste": w, "shortage": sh,
                     "carry_out": nxt, "day_cost": c})
        s = nxt
    return table, policy, plan, table[0][s0]


def brute_force(demand, p, max_stock, max_order, s0):
    """Exhaustive check (small inputs only) used for correctness tests."""
    best = INF
    for qs in itertools.product(range(max_order + 1), repeat=len(demand)):
        s, total, ok = s0, 0, True
        for d, q in zip(demand, qs):
            c, nxt, _, _ = step(s, q, d, p)
            if nxt > max_stock:
                ok = False
                break
            total += c
            s = nxt
        if ok:
            total += p["waste"] * s
            best = min(best, total)
    return best


def print_report(demand, p, max_stock, max_order, s0):
    table, policy, plan, total = solve(demand, p, max_stock, max_order, s0)
    print("DP table cost[day][stock] (rows = day 1..T+1, cols = stock):")
    for t, row in enumerate(table):
        print(f" day {t + 1:>2}: " + " ".join(f"{v:7.1f}" for v in row))
    print("\nBacktracked plan:")
    print(" day demand carry order waste short next  cost")
    for r in plan:
        print(f" {r['day']:>3} {r['demand']:>6} {r['carry_in']:>5} "
              f"{r['order']:>5} {r['waste']:>5} {r['shortage']:>5} "
              f"{r['carry_out']:>4} {r['day_cost']:>6.1f}")
    print(f"Minimum total cost = {total:.1f}\n")
    return total



DEFAULT_COSTS = {"order": 5, "fixed": 2, "waste": 8, "shortage": 20, "hold": 1}
