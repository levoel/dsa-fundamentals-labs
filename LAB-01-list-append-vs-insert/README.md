# LAB-01. list.append vs list.insert(0, x): amortised analysis on real iron

## Goal

Measure the practical cost of two superficially symmetric operations on a Python `list`:

- `lst.append(x)` — push to the tail.
- `lst.insert(0, x)` — push to the head.

The complexity classes differ by a factor of N, and the wall-clock difference on 1M elements is dramatic. The aim is to feel the gap with your own numbers, not just memorise `O(1)` vs `O(n)`.

## Background

A CPython `list` is a contiguous array of `PyObject*`. `append` writes at index `len`, and the array is doubled-on-grow, which gives O(1) amortised. `insert(0, x)` calls `memmove` to shift every pointer one slot to the right before writing — that is N pointer copies per insert, so building a list of N elements from the front is O(N^2).

`collections.deque` is implemented as a doubly-linked list of fixed-size blocks. Both ends are O(1). It is the right structure when you push/pop from both ends.

## What we measure

Three sizes: 100,000 / 500,000 / 1,000,000.

For each size we measure:

1. `bench_append(n)` — wall-clock for building a list with N appends.
2. `bench_insert(n)` — wall-clock for building a list with N `insert(0, ...)` calls.
3. (bonus) `bench_deque_append(n)` and `bench_deque_appendleft(n)`.

We use `timeit.timeit(..., number=1)` and take the best of `repeat=3`. We do not loop `number=1_000_000` because each benchmark already does N operations internally — looping again multiplies the cost.

## Steps

1. Implement `bench_append(n)` — return seconds for N appends to a fresh list.
2. Implement `bench_insert(n)` — same but with `insert(0, ...)`.
3. Implement `bench_deque_append(n)` and `bench_deque_appendleft(n)`.
4. Run all four on N = 100k / 500k / 1M.
5. Print an ASCII table with columns: `N`, `list.append`, `list.insert(0)`, `deque.append`, `deque.appendleft`. Times in milliseconds.

For N = 1M `list.insert(0, ...)` will take tens of seconds — be patient, or downsize to 200k while debugging.

## Run

```bash
./setup.sh
.venv/bin/python templates/solution.py
./verify.sh
```

## Expected output (approximate, machine-dependent)

```
| N        | list.append | list.insert(0) | deque.append | deque.appendleft |
|----------|-------------|----------------|--------------|------------------|
|   100000 |        4 ms |        700 ms  |       3 ms   |          3 ms    |
|   500000 |       20 ms |      18000 ms  |      15 ms   |         15 ms    |
|  1000000 |       45 ms |      75000 ms  |      30 ms   |         30 ms    |
```

Concrete numbers will differ. What you should see qualitatively:

- `list.append` scales roughly linearly with N (it does N operations, each O(1) amortised).
- `list.insert(0)` scales quadratically — going from 100k to 1M (10x N) blows up by ~100x.
- `deque` is symmetric: both ends are equally fast.

## Discussion

After running:

1. Compute `t_insert(1M) / t_insert(100k)`. Is it close to 100? That is the O(n^2) signature.
2. Compute `t_append(1M) / t_append(100k)`. Should be close to 10.
3. Why does `deque.appendleft` stay O(1) while `list.insert(0)` is O(N)? (Hint: think about what a doubly-linked list of blocks looks like in memory.)
4. When would you still pick a `list` over a `deque`? (Hint: random access by index.)
