# LAB-02. dict collision attack: how O(1) becomes O(n)

## Goal

A Python `dict` advertises O(1) average lookup. The "average" word does heavy lifting. In this lab you break that promise by feeding the dict keys whose hashes all collide, and you watch insert/lookup degrade to O(n^2) wall-clock — visibly.

## Background

Open-addressing hash tables (CPython uses one) place a key at slot `h(key) mod table_size`. If that slot is occupied, the table probes the next slot in a deterministic sequence. With well-spread hashes, the average chain length is O(1). With a hash that always returns the same value, every key piles into the same probe sequence — the table degenerates into a linear scan and N inserts become an N x N triangular cost.

This is not academic. It is the foundation of "hash flooding" DoS attacks against unprotected web frameworks. CPython mitigates with random `hash()` seeding for strings/bytes, but a malicious class can still define `__hash__` to whatever it wants.

## What we measure

For each N in {1000, 10000, 100000}:

1. Insert N keys into a fresh `dict`. Three key classes:
   - `int` (well-spread hashes).
   - `BadHash` whose `__hash__` always returns 0.
   - (bonus) `HalfBadHash` whose hash takes one of two values (so N/2 distinct buckets).
2. Look up every inserted key exactly once.

We time insert and lookup separately. We expect `int` keys to stay milliseconds while `BadHash` blows up.

`HalfBadHash` should sit between the two — same O(n^2) asymptotic but with a 4x smaller constant (two chains of N/2 instead of one chain of N).

## Steps

1. Implement `BadHash` with constant `__hash__` and a correct `__eq__` (every instance must be unique — equality only by identity, otherwise the dict will collapse all keys into one).
2. Implement `HalfBadHash` whose hash returns `id(self) & 1` or similar (two possible values).
3. Implement `bench_insert(key_factory, n)` and `bench_lookup(d, keys)`.
4. Run for N in {1000, 10000, 100000}, three key types, print a table.
5. Compute the time ratio `t(100000) / t(1000)` for each key type. For `int` expect ~100. For `BadHash` expect ~10000.

## Run

```bash
./setup.sh
.venv/bin/python templates/solution.py
./verify.sh
```

## Expected output (approximate, machine-dependent)

```
| N      | type        | insert ms  | lookup ms |
|--------|-------------|------------|-----------|
|   1000 | int         |       0.10 |      0.08 |
|  10000 | int         |       1.20 |      0.90 |
| 100000 | int         |      14.50 |     10.00 |
|   1000 | BadHash     |       2.40 |      2.10 |
|  10000 | BadHash     |     230.00 |    210.00 |
| 100000 | BadHash     |   24800.00 |  22500.00 |
|   1000 | HalfBadHash |       1.30 |      1.10 |
|  10000 | HalfBadHash |     120.00 |    105.00 |
| 100000 | HalfBadHash |   12500.00 |  11200.00 |
```

For N = 100000 with `BadHash` expect tens of seconds. If your CPU is slower, drop to N = 30000 while debugging.

## Discussion

1. Why must `__eq__` return `False` for distinct `BadHash` instances? What happens if you forget and use the default object equality?
2. Look at the ratio `t_BadHash(100k) / t_BadHash(1k)`. Is it close to 10000? That is the O(n^2) signature.
3. CPython randomises `hash(str)` per process. Try `python -c "print(hash('a'))"` twice — different numbers. Why? (Answer: PEP 456, hash flooding mitigation.)
4. What is the fix in the dict implementation that keeps collisions from being catastrophic? (Hint: open addressing with perturbation, plus resizing — but neither helps if all hashes are literally identical.)
