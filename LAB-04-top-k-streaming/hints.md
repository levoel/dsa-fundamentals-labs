# LAB-04 hints

## Hint 1 — direction

You will write five pieces: a stream, a counter, three top-K methods. The hardest correctness trap is *ties*: many users will have the same count, and three implementations can disagree on which subset of the tied users they return. Fix this by always sorting by `(-count, user_id)` (or `(count, -user_id)` if you are building a min-heap). Then every method produces the same answer and `identical == True` becomes a meaningful verification.

For the stream itself: a Zipf-like skew is easy with `random.expovariate(lam)`. Pick `lam` so the mean lands inside `[0, n_users)`. Map raw values to user_id with `% n_users` (or `min(..., n_users - 1)`).

## Hint 2 — API

```python
from collections import Counter
import heapq, random, time

random.seed(42)

# Skewed user_id
uid = int(random.expovariate(1 / (n_users / 4))) % n_users

# Top-K via stdlib
counter = Counter(uid for _, uid, _ in events)  # also works as count_events
top = heapq.nlargest(k, counter.items(), key=lambda kv: (kv[1], -kv[0]))

# Walk-and-push for the hand-rolled heap
heap = []  # min-heap of (count, user_id)
for uid, c in counts.items():
    if len(heap) < k:
        heapq.heappush(heap, (c, uid))
    elif (c, -uid) > (heap[0][0], -heap[0][1]):
        heapq.heappushpop(heap, (c, uid))
```

`heapq.heappushpop` is one operation, not two — it is the right primitive for the bounded-heap pattern. Use it.

## Hint 3 — code skeleton

```python
def generate_events(n_events, n_users, seed=42):
    rnd = random.Random(seed)
    mean = n_users / 4 or 1
    for event_id in range(n_events):
        raw = int(rnd.expovariate(1 / mean))
        uid = raw % n_users
        yield (event_id, uid, float(event_id))


def count_events(events):
    return dict(Counter(uid for _, uid, _ in events))


def top_k_sort(counts, k):
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:k]


def top_k_nlargest(counts, k):
    out = heapq.nlargest(k, counts.items(), key=lambda kv: (kv[1], -kv[0]))
    return sorted(out, key=lambda kv: (-kv[1], kv[0]))


def top_k_custom_heap(counts, k):
    heap = []
    for uid, c in counts.items():
        if len(heap) < k:
            heapq.heappush(heap, (c, -uid))
        elif (c, -uid) > heap[0]:
            heapq.heappushpop(heap, (c, -uid))
    return sorted([(uid_neg * -1, c) for c, uid_neg in heap],
                  key=lambda kv: (-kv[1], kv[0]))
```

Note the `-uid` trick inside the heap tuple: when comparing tuples, Python compares the first element, then the second on ties. We want larger counts to win, but among ties we want *smaller* `user_id`. Storing `(c, -uid)` makes the min-heap pop the smallest `c` and, among ties, the *largest* `-uid` (which is the smallest `uid`) — wait, that means smallest `uid` gets evicted. We want the opposite. So actually:

For "keep larger count, on tie keep smaller uid":
- min-heap stores `(count, uid_neg)` where `uid_neg = -uid`.
- The smallest `count` is at the top — to be evicted.
- On `count` tie, the smallest `uid_neg` (most negative, i.e. *largest* uid) is at the top — to be evicted.
- So a *larger* uid loses the tie. That matches "keep smaller uid".

This is exactly what the skeleton above does. Test against `top_k_sort` to be sure.

## Hint 4 — full reference

<details>
<summary>Complete reference implementation</summary>

```python
import heapq
import random
from collections import Counter
from typing import Iterable, Iterator


def generate_events(n_events, n_users, seed=42):
    rnd = random.Random(seed)
    mean = max(1.0, n_users / 4)
    for event_id in range(n_events):
        raw = int(rnd.expovariate(1 / mean))
        uid = raw % n_users
        yield (event_id, uid, float(event_id))


def count_events(events):
    c: Counter[int] = Counter()
    for _eid, uid, _ts in events:
        c[uid] += 1
    return dict(c)


def top_k_sort(counts, k):
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:k]


def top_k_nlargest(counts, k):
    out = heapq.nlargest(k, counts.items(), key=lambda kv: (kv[1], -kv[0]))
    return sorted(out, key=lambda kv: (-kv[1], kv[0]))


def top_k_custom_heap(counts, k):
    heap: list[tuple[int, int]] = []   # (count, -uid)
    for uid, c in counts.items():
        item = (c, -uid)
        if len(heap) < k:
            heapq.heappush(heap, item)
        elif item > heap[0]:
            heapq.heappushpop(heap, item)
    out = [(-uid_neg, c) for c, uid_neg in heap]
    return sorted(out, key=lambda kv: (-kv[1], kv[0]))


def top_k_sliding(events, k, window):
    from collections import deque
    tail = deque(events, maxlen=window)
    return top_k_nlargest(count_events(tail), k)
```

For the sliding bonus: notice you cannot maintain the heap incrementally. As events fall off the window, the user counts decrease, but a min-heap has no efficient `decrease_key` for arbitrary entries. Two practical patterns:

- *Rebuild every B events*: amortise the cost. If B = window/10 the cost is dominated by the rebuild but you keep O(window) memory.
- *Approximate*: count-min sketch with periodic decay. Constant memory regardless of window. Trades accuracy for budget — common in real telemetry pipelines.

</details>
