# LAB-04. Top-K over a stream: full sort vs heapq.nlargest vs custom min-heap

## Goal

Given 1,000,000 events `(event_id, user_id, ts)`, find the 100 most-active users by event count. Implement the same answer three ways, measure their cost, and understand why a bounded heap is asymptotically and practically the winner.

This is the closest thing to a real Data Engineering task in this course: the count-the-counts pattern shows up in dashboards, fraud detection, telemetry, and recommendation pipelines.

## Background

After you have counted how many events each user generated, you hold a dict `counts: dict[user_id, count]` with up to 1M unique keys (in practice fewer; we simulate ~200k distinct users). To get the top-100 by count:

1. **Full sort**: `sorted(counts.items(), key=lambda kv: -kv[1])[:k]`. Time O(U log U), memory O(U). Simple and idiomatic, but you sort everything you will throw away.
2. **`heapq.nlargest(k, ...)`**: stdlib uses a bounded min-heap internally. Time O(U log K), memory O(K). For K = 100 and U = 200,000 this is much cheaper than a full sort.
3. **Custom min-heap of size K**: walk `counts.items()`; if the heap has fewer than K elements push, else compare against the smallest and replace if better. Same complexity as `nlargest` but written by hand — instructive for understanding why `nlargest` wins.

## What we measure

For each of the three approaches:

- Wall-clock time.
- Result correctness (all three must agree on the top-100 set; tie-break by `user_id` for determinism).

Stream: 1,000,000 events. User population: 200,000 unique users, with a Zipf-like skew (a small head dominates). We use a fixed `random.seed(...)` so runs are reproducible.

## Steps

1. Implement `generate_events(n_events, n_users, seed)` — yields `(event_id, user_id, ts)` tuples. Use a skewed distribution (e.g. exponential or Zipf) so the top-100 is unambiguous.
2. Implement `count_events(events)` returning `dict[int, int]`.
3. Implement `top_k_sort(counts, k)` — full sort, slice.
4. Implement `top_k_nlargest(counts, k)` — `heapq.nlargest`.
5. Implement `top_k_custom_heap(counts, k)` — walk-and-push using `heapq.heappush` / `heapq.heappushpop`.
6. Verify all three return the same 100-set.
7. Print timings table and a `top_k: ...` line with the head of the answer for the verifier.

(Bonus) Implement `top_k_sliding(events, k, window)` — recompute top-K over the last `window` events. Discuss why a heap alone cannot solve this efficiently (heap entries grow stale and you cannot remove arbitrary items in O(log N)). Sketch: count-min sketch with decay, or a `Counter` over the window combined with `nlargest`.

## Run

```bash
./setup.sh
.venv/bin/python templates/solution.py
./verify.sh
```

## Expected output (approximate, machine-dependent)

```
# generating 1000000 events for 200000 users ...
# counting ...
# top_k_sort       :   38.50 ms
# top_k_nlargest   :   18.20 ms
# top_k_custom_heap:   28.10 ms

top_k: [(123, 740), (4912, 712), (88, 705), ...]  (showing first 5)

# results identical across all three methods: True
```

`nlargest` is the fastest (C implementation under the hood, single pass with bounded heap). The custom Python heap matches it asymptotically but pays Python-level overhead per item. Full sort is the slowest because it sorts U items to keep K.

## Discussion

1. Compute the ratio `t_sort / t_nlargest`. With U = 200k and K = 100, theory predicts roughly `log(U) / log(K)` ≈ `17 / 7` ≈ 2.4x. Real ratio includes constants.
2. Memory: `nlargest` keeps only the K-heap plus the iterator. `sort` materialises a list of U items. For 1M-unique-user workloads on a small machine, this matters.
3. Sliding window: why does a heap fail? (Old entries cannot be removed without rebuilding.) Two practical answers: rebuild the heap every B events (amortise the cost), or accept approximation via a count-min sketch.
4. When would you still pick a full sort? (Answer: K close to U — at K = U/2 the asymptotic gap disappears and `sorted` constants are excellent.)
