# LAB-03. Cache effects: linked list vs list vs array.array

## Goal

The big-O notation tells you that summing N integers is O(N) "no matter what container you use." This lab shows that wall-clock time differs by a 10x to 30x factor between three O(N) implementations of the same operation. The villain is *cache locality* and the *pointer chasing* it forbids.

## Background

Modern CPUs do not read one byte from RAM. They read a *cache line* — typically 64 bytes — and cache it for free for ~12 sibling accesses. When data lives in a contiguous block (a list, an array), the hardware prefetcher predicts the next cache line and fetches it ahead of time. A loop over contiguous memory runs at memory-bandwidth speed.

A linked list is the opposite. Each node is a separate object on the heap. The `node.next` pointer leads to a random address. The hardware prefetcher has nothing to predict, the cache misses on every step, and the CPU stalls waiting for DRAM. Each step pays ~100 cycles.

Python adds a second layer: a `list[int]` holds pointers to PyLong objects scattered across the heap. So `sum(my_list)` already has one level of pointer chasing. `array.array('q', ...)` stores raw 64-bit machine integers contiguously — no pointers, no boxing. That is why `array.array` beats `list` for numeric sums.

## What we measure

Build three containers with the same 1M values:

1. `LinkedList` — your own `Node(val, next)` class.
2. `list[int]` — Python's standard list.
3. `array.array('q', ...)` — typed array of 64-bit signed ints.

For each, measure:

- Memory footprint via `sys.getsizeof` (and `pympler.asizeof` for the linked list, because `getsizeof` only counts the head node).
- Wall-clock time to sum all elements (best of 3 runs).

## Steps

1. Implement `Node` (slots: `val`, `next`) and `LinkedList` with `append(val)` and `sum_values()` methods.
2. Implement `bench_sum_linked`, `bench_sum_list`, `bench_sum_array` (each returns seconds).
3. Implement `measure_memory_*` for each container.
4. Run on N = 1,000,000 and print a table: container, sum_ms, total_bytes, bytes_per_element.
5. Compute speedup ratios: `t_linked / t_list`, `t_list / t_array`.

## Run

```bash
./setup.sh
.venv/bin/python templates/solution.py
./verify.sh
```

## Expected output (approximate, machine-dependent)

```
| container    | sum ms     | total MB | bytes/elem |
|--------------|------------|----------|------------|
| LinkedList   |     320.00 |    72.50 |      76.0  |
| list[int]    |      32.00 |    36.00 |      37.8  |
| array.array  |      14.00 |     7.63 |       8.0  |
```

The list is ~10x faster than the linked list (pointer chasing -> cache miss every step). The `array.array` is ~2x faster than the list (no PyObject indirection per element) and uses ~5x less memory.

## Discussion

1. The linked list spends most cycles *waiting for DRAM*. If you have access to `perf stat -e cache-misses python solution.py`, run it. Cache-miss counts on the linked list will be enormous compared with the array runs.
2. `bytes/elem` for `array.array('q', ...)` should be ~8 — one machine word. For `list[int]` it is ~37 bytes (8 for the pointer slot in the list + 28-32 for a small PyLong object on the heap, plus list overallocation). For a linked-list node it is the size of the Node object plus its boxed value.
3. Why don't real programs use `array.array` everywhere? (Answer: it stores only numbers; for mixed types you need `list`. And NumPy goes much further with vectorised ops.)
4. When *is* a linked list defensible? (Answer: O(1) splice / move-to-front when you already hold the node reference. Rare in application code; common in kernel/runtime internals.)
