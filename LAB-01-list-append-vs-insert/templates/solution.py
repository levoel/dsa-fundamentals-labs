"""
LAB-01. list.append vs list.insert(0, x): amortised analysis.

Goal: build the same N-element sequence two ways and watch O(1) amortised vs O(n^2).

Run:
    python solution.py
    python solution.py --sizes 100000,500000,1000000

CPython 3.13. No external dependencies.
"""

from __future__ import annotations

import argparse
import timeit
from collections import deque


# --------------------------------------------------------------------------- #
# Benchmarks                                                                  #
# --------------------------------------------------------------------------- #

def bench_append(n: int) -> float:
    """
    Build a list of N elements via lst.append(i). Return seconds (best of 3).

    TODO:
      1. Define a callable that creates an empty list and runs lst.append(i)
         for i in range(n). Avoid global lookups inside the hot loop.
      2. Use timeit.repeat(callable, number=1, repeat=3) and return min(...).
    """
    raise NotImplementedError("bench_append not implemented")


def bench_insert(n: int) -> float:
    """
    Build a list of N elements via lst.insert(0, i). Return seconds (best of 3).

    Warning: this is O(n^2). Keep n modest on the first try (e.g. 50000).

    TODO: mirror bench_append but with insert(0, i).
    """
    raise NotImplementedError("bench_insert not implemented")


def bench_deque_append(n: int) -> float:
    """
    Build a deque of N elements via dq.append(i). Return seconds (best of 3).
    TODO.
    """
    raise NotImplementedError("bench_deque_append not implemented")


def bench_deque_appendleft(n: int) -> float:
    """
    Build a deque of N elements via dq.appendleft(i). Return seconds (best of 3).
    TODO.
    """
    raise NotImplementedError("bench_deque_appendleft not implemented")


# --------------------------------------------------------------------------- #
# Reporting                                                                   #
# --------------------------------------------------------------------------- #

def format_ms(seconds: float) -> str:
    return f"{seconds * 1000:>10.2f} ms"


def print_table(rows: list[tuple[int, float, float, float, float]]) -> None:
    header = (
        "| N        | list.append | list.insert(0) | deque.append | deque.appendleft |"
    )
    sep = (
        "|----------|-------------|----------------|--------------|------------------|"
    )
    print(header)
    print(sep)
    for n, t_app, t_ins, t_dapp, t_dappl in rows:
        print(
            f"| {n:>8} | {t_app * 1000:>9.2f} ms | {t_ins * 1000:>12.2f} ms | "
            f"{t_dapp * 1000:>10.2f} ms | {t_dappl * 1000:>14.2f} ms |"
        )


# --------------------------------------------------------------------------- #
# Main                                                                        #
# --------------------------------------------------------------------------- #

def main() -> None:
    parser = argparse.ArgumentParser(description="LAB-01 amortised benchmark")
    parser.add_argument(
        "--sizes",
        default="100000,500000,1000000",
        help="comma-separated N values (default: 100000,500000,1000000)",
    )
    args = parser.parse_args()

    sizes = [int(s) for s in args.sizes.split(",") if s.strip()]

    rows: list[tuple[int, float, float, float, float]] = []
    for n in sizes:
        print(f"# benchmarking N = {n} ...")
        t_app = bench_append(n)
        t_ins = bench_insert(n)
        t_dapp = bench_deque_append(n)
        t_dappl = bench_deque_appendleft(n)
        rows.append((n, t_app, t_ins, t_dapp, t_dappl))

    print()
    print_table(rows)

    # Print quadratic-vs-linear ratio between largest and smallest N.
    if len(rows) >= 2:
        n0, t_app0, t_ins0, _, _ = rows[0]
        n1, t_app1, t_ins1, _, _ = rows[-1]
        n_ratio = n1 / n0
        print()
        print(f"# N ratio (largest / smallest) = {n_ratio:.1f}x")
        if t_app0 > 0:
            print(f"# list.append   time ratio  = {t_app1 / t_app0:.1f}x  (expect ~{n_ratio:.0f}x)")
        if t_ins0 > 0:
            print(
                f"# list.insert   time ratio  = {t_ins1 / t_ins0:.1f}x  "
                f"(expect ~{n_ratio ** 2:.0f}x for O(n^2))"
            )


if __name__ == "__main__":
    main()
