"""
LAB-04. Top-K over a stream of 1M events.

Three implementations of the same answer:
  - top_k_sort         : full sort of dict.items by value (O(U log U)).
  - top_k_nlargest     : heapq.nlargest (O(U log K), bounded heap).
  - top_k_custom_heap  : hand-rolled min-heap of size K.

CPython 3.13. Stdlib only.
"""

from __future__ import annotations

import argparse
import heapq
import random
import time
from collections import Counter
from typing import Iterable, Iterator


# --------------------------------------------------------------------------- #
# Event generator                                                             #
# --------------------------------------------------------------------------- #

def generate_events(
    n_events: int,
    n_users: int,
    seed: int = 42,
) -> Iterator[tuple[int, int, float]]:
    """
    Yield n_events tuples (event_id, user_id, ts).

    user_id is drawn with a skewed distribution so the top-K is unambiguous:
    use random.expovariate or a Zipf-like approach. Clip to range [0, n_users).

    TODO:
      1. Seed random.
      2. Loop event_id in range(n_events).
      3. Sample raw = int(random.expovariate(1 / (n_users / 4))).
         Map to user_id = raw % n_users (or min(raw, n_users - 1)).
      4. ts = monotonic increment (event_id is fine as a float).
      5. yield (event_id, user_id, float(event_id)).
    """
    raise NotImplementedError("generate_events not implemented")


# --------------------------------------------------------------------------- #
# Counting                                                                    #
# --------------------------------------------------------------------------- #

def count_events(events: Iterable[tuple[int, int, float]]) -> dict[int, int]:
    """
    TODO: use collections.Counter or a plain dict to count events per user_id.
    Return dict[user_id, count].
    """
    raise NotImplementedError("count_events not implemented")


# --------------------------------------------------------------------------- #
# Top-K methods                                                               #
# --------------------------------------------------------------------------- #

def top_k_sort(counts: dict[int, int], k: int) -> list[tuple[int, int]]:
    """
    Full sort of dict.items by (-count, user_id) for stable tie-break.
    Return the first k entries as a list of (user_id, count).

    TODO: sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:k]
    """
    raise NotImplementedError("top_k_sort not implemented")


def top_k_nlargest(counts: dict[int, int], k: int) -> list[tuple[int, int]]:
    """
    heapq.nlargest with a stable key.

    TODO:
      Return heapq.nlargest(k, counts.items(), key=lambda kv: (kv[1], -kv[0]))
      Re-sort the result by (-count, user_id) so it matches top_k_sort.
    """
    raise NotImplementedError("top_k_nlargest not implemented")


def top_k_custom_heap(counts: dict[int, int], k: int) -> list[tuple[int, int]]:
    """
    Hand-rolled bounded min-heap of size K.

    Algorithm:
      heap holds (count, user_id). Python heapq is a min-heap.
      For each (uid, c) in counts.items():
          if len(heap) < k:
              heappush(heap, (c, uid))
          elif (c, -uid) > (heap[0][0], -heap[0][1]):
              heappushpop(heap, (c, uid))
      At the end, return sorted by (-count, user_id).

    TODO: implement the walk-and-push and final sort.
    Tie-breaking with -uid keeps results identical to the other two methods.
    """
    raise NotImplementedError("top_k_custom_heap not implemented")


# --------------------------------------------------------------------------- #
# Bonus: sliding window                                                       #
# --------------------------------------------------------------------------- #

def top_k_sliding(
    events: Iterable[tuple[int, int, float]],
    k: int,
    window: int,
) -> list[tuple[int, int]]:
    """
    Bonus: top-K over the last `window` events of the stream.
    Materialise the tail (e.g. collections.deque(events, maxlen=window)),
    count it, then call top_k_nlargest.

    Discussion in README: a streaming heap cannot do this in O(log) per event
    because old entries cannot be removed without a full rebuild.
    """
    raise NotImplementedError("top_k_sliding not implemented (bonus)")


# --------------------------------------------------------------------------- #
# Main                                                                        #
# --------------------------------------------------------------------------- #

def _time_call(fn, *args, **kwargs):
    start = time.perf_counter()
    result = fn(*args, **kwargs)
    return result, time.perf_counter() - start


def main() -> None:
    parser = argparse.ArgumentParser(description="LAB-04 top-K streaming")
    parser.add_argument("--events", type=int, default=1_000_000)
    parser.add_argument("--users", type=int, default=200_000)
    parser.add_argument("--k", type=int, default=100)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    print(f"# generating {args.events} events for {args.users} users ...")
    events = list(generate_events(args.events, args.users, args.seed))

    print("# counting ...")
    counts, t_count = _time_call(count_events, events)
    print(f"# count_events    : {t_count * 1000:>7.2f} ms  ({len(counts)} distinct users)")

    res_sort, t_sort = _time_call(top_k_sort, counts, args.k)
    res_nlarge, t_nlarge = _time_call(top_k_nlargest, counts, args.k)
    res_custom, t_custom = _time_call(top_k_custom_heap, counts, args.k)

    print(f"# top_k_sort       : {t_sort * 1000:>7.2f} ms")
    print(f"# top_k_nlargest   : {t_nlarge * 1000:>7.2f} ms")
    print(f"# top_k_custom_heap: {t_custom * 1000:>7.2f} ms")

    print()
    head_5 = res_nlarge[:5]
    print(f"top_k: {head_5}  (showing first 5)")

    identical = res_sort == res_nlarge == res_custom
    print()
    print(f"# results identical across all three methods: {identical}")
    if not identical:
        print(f"# sort   head: {res_sort[:3]}")
        print(f"# nlarge head: {res_nlarge[:3]}")
        print(f"# custom head: {res_custom[:3]}")


if __name__ == "__main__":
    main()
