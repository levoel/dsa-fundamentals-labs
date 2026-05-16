"""
LAB-02. dict collision attack: how O(1) becomes O(n).

We feed a dict three kinds of keys:
  - int                — well-spread hashes (the happy path).
  - BadHash            — every key hashes to the same value (worst case).
  - HalfBadHash        — keys split between two hash values (bonus).

CPython 3.13. No external dependencies.
"""

from __future__ import annotations

import argparse
import time
from typing import Callable


# --------------------------------------------------------------------------- #
# Key classes                                                                 #
# --------------------------------------------------------------------------- #

class BadHash:
    """
    Distinct objects whose __hash__ is identical (returns 0).

    Equality must compare by identity, otherwise every BadHash() == every other
    BadHash() and the dict collapses to a single entry.

    TODO:
      1. Implement __init__ that stores a unique id (e.g. self.id = id(self)).
      2. Implement __hash__ returning 0 (constant).
      3. Implement __eq__ returning True only for the same instance
         (compare by self.id, or by `is`).
      4. Optional: __repr__ for debugging.
    """

    def __init__(self) -> None:
        raise NotImplementedError("BadHash.__init__ not implemented")

    # TODO: __hash__ and __eq__


class HalfBadHash:
    """
    Bonus: two-valued hash. Half of the instances hash to 0, the other half to 1.
    Asymptotically still O(n^2) but with a 4x smaller constant.

    TODO:
      1. Store a unique id and a "bucket" (0 or 1, e.g. id(self) & 1).
      2. __hash__ returns self.bucket.
      3. __eq__ by identity.
    """

    def __init__(self) -> None:
        raise NotImplementedError("HalfBadHash.__init__ not implemented")


# --------------------------------------------------------------------------- #
# Benchmarks                                                                  #
# --------------------------------------------------------------------------- #

def bench_insert(key_factory: Callable[[], object], n: int) -> tuple[float, list, dict]:
    """
    Create N keys via key_factory(), insert each into a fresh dict.
    Return (elapsed_seconds, keys_list, dict_built).

    Use time.perf_counter(). We do *not* use timeit here because we need to
    keep the dict and the keys around for the lookup benchmark.

    TODO:
      1. keys = [key_factory() for _ in range(n)]
      2. Start timer.
      3. d = {}; loop: d[key] = i
      4. Stop timer.
      5. Return (elapsed, keys, d).
    """
    raise NotImplementedError("bench_insert not implemented")


def bench_lookup(d: dict, keys: list) -> float:
    """
    Look up every key in `keys` exactly once. Return elapsed seconds.

    TODO: time.perf_counter() around `for k in keys: d[k]` (or `d.get`).
    """
    raise NotImplementedError("bench_lookup not implemented")


# --------------------------------------------------------------------------- #
# Reporting                                                                   #
# --------------------------------------------------------------------------- #

def print_table(rows: list[tuple[int, str, float, float]]) -> None:
    print("| N      | type        | insert ms  | lookup ms |")
    print("|--------|-------------|------------|-----------|")
    for n, kind, t_ins, t_look in rows:
        print(f"| {n:>6} | {kind:<11} | {t_ins * 1000:>10.2f} | {t_look * 1000:>9.2f} |")


# --------------------------------------------------------------------------- #
# Main                                                                        #
# --------------------------------------------------------------------------- #

def _int_factory_factory():
    """Closure that returns a fresh int generator each time it is called."""
    counter = 0

    def make() -> int:
        nonlocal counter
        counter += 1
        return counter
    return make


def main() -> None:
    parser = argparse.ArgumentParser(description="LAB-02 hash collision benchmark")
    parser.add_argument(
        "--sizes",
        default="1000,10000,100000",
        help="comma-separated N values (default: 1000,10000,100000)",
    )
    args = parser.parse_args()

    sizes = [int(s) for s in args.sizes.split(",") if s.strip()]

    rows: list[tuple[int, str, float, float]] = []
    for n in sizes:
        for kind, factory in [
            ("int", _int_factory_factory()),
            ("BadHash", BadHash),
            ("HalfBadHash", HalfBadHash),
        ]:
            print(f"# benchmarking N = {n}, type = {kind} ...")
            t_ins, keys, d = bench_insert(factory, n)
            t_look = bench_lookup(d, keys)
            rows.append((n, kind, t_ins, t_look))

    print()
    print_table(rows)

    # Ratios per kind: t(max) / t(min)
    if len(sizes) >= 2:
        n0, n1 = sizes[0], sizes[-1]
        n_ratio = n1 / n0
        print()
        print(f"# N ratio (largest / smallest) = {n_ratio:.1f}x")
        for kind in ("int", "BadHash", "HalfBadHash"):
            t_small = next((t for n, k, t, _ in rows if n == n0 and k == kind), None)
            t_big = next((t for n, k, t, _ in rows if n == n1 and k == kind), None)
            if t_small and t_big and t_small > 0:
                print(f"# {kind:<11} insert ratio = {t_big / t_small:.1f}x")


if __name__ == "__main__":
    main()
