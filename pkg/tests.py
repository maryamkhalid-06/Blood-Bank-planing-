"""Console tests: test cases, edge cases, brute-force check, parameter comparison."""
from dp_core import *


# --------------------------------------------------------------------------
# Test cases (console)
# --------------------------------------------------------------------------
def run_tests():
    tests = {
        "Test 1: steady demand": [3, 3, 3, 3, 3],
        "Test 2: weekend spike": [2, 2, 3, 8, 9, 2],
        "Test 3: random-like":   [4, 1, 6, 2, 5, 0, 3],
        "Edge : zero demand":    [0, 0, 0, 0],
        "Edge : single day":     [5],
    }
    for name, dem in tests.items():
        print("=" * 60, "\n" + name, dem)
        total = print_report(dem, DEFAULT_COSTS, 10, 10, 0)
        # brute force only on short, small instances
        if len(dem) <= 5 and max(dem) <= 5:
            bf = brute_force(dem, DEFAULT_COSTS, 6, 6, 0)
            dp = solve(dem, DEFAULT_COSTS, 6, 6, 0)[3]
            print(f"Brute-force check: DP={dp:.1f} BF={bf:.1f} ->",
                  "OK" if abs(dp - bf) < 1e-9 else "MISMATCH")
            assert abs(dp - bf) < 1e-9

    # Parameter comparison: raising shortage penalty -> larger orders
    print("=" * 60, "\nParameter comparison (demand [2,2,3,8,9,2])")
    for sc in (5, 20, 100):
        p = dict(DEFAULT_COSTS, shortage=sc)
        _, _, plan, total = solve([2, 2, 3, 8, 9, 2], p, 10, 10, 0)
        print(f" shortage cost {sc:>3}: orders={[r['order'] for r in plan]}"
              f" total={total:.1f}")

    # Error handling
    print("=" * 60, "\nError handling")
    for bad in ([], [3, -1], [2.5]):
        try:
            solve(bad, DEFAULT_COSTS)
        except ValueError as e:
            print(f" input {bad!r} -> ValueError: {e}")


if __name__ == "__main__":
    run_tests()
