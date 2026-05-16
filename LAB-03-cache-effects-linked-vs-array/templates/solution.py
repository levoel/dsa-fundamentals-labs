"""
LAB-03. Cache effects: linked list vs list vs array.array.

Same N integers, summed three ways. Big-O lies about wall-clock — locality
decides who wins.

CPython 3.13. External: pympler (for asizeof on linked list).
"""

from __future__ import annotations

import argparse
import array
import sys
import timeit
from typing import Optional

from pympler import asizeof


# --------------------------------------------------------------------------- #
# LinkedList (hand-rolled, slotted Node)                                      #
# --------------------------------------------------------------------------- #

class Node:
    """
    TODO:
      - Use __slots__ = ("val", "next") to keep the per-node memory minimal.
      - Store val (int) and next (Optional[Node]).
    """
    __slots__ = ("val", "next")

    def __init__(self, val: int, nxt: Optional["Node"] = None) -> None:
        raise NotImplementedError("Node.__init__ not implemented")


class LinkedList:
    """
    Singly linked list with O(1) append (keep a tail pointer) and a sum_values
    method that walks node by node.

    TODO:
      - __init__: head = None, tail = None, _len = 0.
      - append(val): create a new Node, link to tail, advance tail.
      - sum_values(): walk node.next chain, accumulate val. Return int.
      - __len__: return self._len.
    """

    def __init__(self) -> None:
        raise NotImplementedError("LinkedList.__init__ not implemented")

    def append(self, val: int) -> None:
        raise NotImplementedError("LinkedList.append not implemented")

    def sum_values(self) -> int:
        raise NotImplementedError("LinkedList.sum_values not implemented")

    def __len__(self) -> int:
        raise NotImplementedError("LinkedList.__len__ not implemented")


# --------------------------------------------------------------------------- #
# Benchmarks                                                                  #
# --------------------------------------------------------------------------- #

def build_linked(n: int) -> LinkedList:
    ll = LinkedList()
    for i in range(n):
        ll.append(i)
    return ll


def build_list(n: int) -> list[int]:
    return list(range(n))


def build_array(n: int) -> array.array:
    # 'q' = signed 64-bit machine integer (long long).
    return array.array("q", range(n))


def bench_sum_linked(ll: LinkedList) -> float:
    """TODO: time ll.sum_values(), best of 3, number=1, return seconds."""
    raise NotImplementedError("bench_sum_linked not implemented")


def bench_sum_list(lst: list[int]) -> float:
    """TODO: time `sum(lst)`, best of 3, number=1."""
    raise NotImplementedError("bench_sum_list not implemented")


def bench_sum_array(arr: array.array) -> float:
    """TODO: time `sum(arr)`, best of 3, number=1."""
    raise NotImplementedError("bench_sum_array not implemented")


# --------------------------------------------------------------------------- #
# Memory                                                                      #
# --------------------------------------------------------------------------- #

def measure_linked(ll: LinkedList) -> int:
    """
    asizeof walks the object graph through __slots__ and counts every node.
    Plain sys.getsizeof would only count the LinkedList header.
    """
    return asizeof.asizeof(ll)


def measure_list(lst: list[int]) -> int:
    """list overhead + sum(getsizeof(elem)) — each int is a separate PyLong."""
    total = sys.getsizeof(lst)
    # All ints in range(n) are distinct PyLong objects — count one representative
    # then multiply: getsizeof of a small int is the same as a big one up to ~2^30.
    if lst:
        per_int = sys.getsizeof(lst[-1])  # use a large element to be honest
        total += per_int * len(lst)
    return total


def measure_array(arr: array.array) -> int:
    """array.array stores raw machine ints; getsizeof already counts buffer."""
    return sys.getsizeof(arr)


# --------------------------------------------------------------------------- #
# Reporting                                                                   #
# --------------------------------------------------------------------------- #

def print_table(rows: list[tuple[str, float, int, int]]) -> None:
    print("| container    | sum ms     | total MB | bytes/elem |")
    print("|--------------|------------|----------|------------|")
    for name, t, total_bytes, n in rows:
        mb = total_bytes / (1024 * 1024)
        bpe = total_bytes / n if n else 0
        print(f"| {name:<12} | {t * 1000:>10.2f} | {mb:>8.2f} | {bpe:>10.1f} |")


# --------------------------------------------------------------------------- #
# Main                                                                        #
# --------------------------------------------------------------------------- #

def main() -> None:
    parser = argparse.ArgumentParser(description="LAB-03 cache locality benchmark")
    parser.add_argument("--n", type=int, default=1_000_000, help="number of elements")
    args = parser.parse_args()
    n = args.n

    print(f"# building containers with N = {n} ...")
    ll = build_linked(n)
    lst = build_list(n)
    arr = build_array(n)

    # Sanity: same sum
    s_ll = ll.sum_values()
    s_lst = sum(lst)
    s_arr = sum(arr)
    assert s_ll == s_lst == s_arr, f"sums differ: {s_ll}, {s_lst}, {s_arr}"

    print("# benchmarking sums ...")
    t_ll = bench_sum_linked(ll)
    t_lst = bench_sum_list(lst)
    t_arr = bench_sum_array(arr)

    rows = [
        ("LinkedList", t_ll, measure_linked(ll), n),
        ("list[int]", t_lst, measure_list(lst), n),
        ("array.array", t_arr, measure_array(arr), n),
    ]
    print()
    print_table(rows)

    print()
    if t_lst > 0:
        print(f"# LinkedList / list   slowdown = {t_ll / t_lst:.2f}x")
    if t_arr > 0:
        print(f"# list / array.array  slowdown = {t_lst / t_arr:.2f}x")


if __name__ == "__main__":
    main()
