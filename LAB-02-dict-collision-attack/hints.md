# LAB-02 hints

Reveal one hint at a time.

## Hint 1 — direction

CPython's dict uses *open addressing* with probing. When the slot for `h(key) mod table_size` is busy, it probes a deterministic sequence of other slots. The probe sequence uses both `h(key)` itself and a perturbation derived from the higher bits of the hash. If all hashes are identical, the perturbation is also identical — so every key follows the *same* probe sequence and lands at the next empty slot found by walking past every previously inserted key. That is N steps for the N-th insert.

You need a key class whose `__hash__` is constant. But take care with `__eq__`: by default, Python's `object.__eq__` falls back to identity, which is what you want — but if you override `__hash__` without re-thinking equality, you can accidentally make all instances equal. Verify the dict size grows as expected.

## Hint 2 — API

Required dunder methods:

```python
class BadHash:
    def __init__(self) -> None:
        self.id = id(self)  # or a class-level counter

    def __hash__(self) -> int:
        return 0  # the whole point

    def __eq__(self, other: object) -> bool:
        return self is other  # identity is the cleanest answer
```

For timing, `time.perf_counter()` is the right tool when you cannot wrap the work in a clean callable:

```python
start = time.perf_counter()
# work
elapsed = time.perf_counter() - start
```

For the `int` baseline you need a *fresh* counter per call to `bench_insert` (so each run gets distinct keys 1..N). The `_int_factory_factory()` helper in the template gives you that.

## Hint 3 — code skeleton

```python
class BadHash:
    __slots__ = ("id",)

    def __init__(self) -> None:
        self.id = id(self)

    def __hash__(self) -> int:
        return 0

    def __eq__(self, other: object) -> bool:
        return self is other


class HalfBadHash:
    __slots__ = ("id", "bucket")

    def __init__(self) -> None:
        self.id = id(self)
        self.bucket = self.id & 1

    def __hash__(self) -> int:
        return self.bucket

    def __eq__(self, other: object) -> bool:
        return self is other


def bench_insert(factory, n):
    keys = [factory() for _ in range(n)]
    d = {}
    start = time.perf_counter()
    for i, k in enumerate(keys):
        d[k] = i
    return time.perf_counter() - start, keys, d


def bench_lookup(d, keys):
    start = time.perf_counter()
    for k in keys:
        _ = d[k]
    return time.perf_counter() - start
```

`__slots__` is optional but keeps memory predictable; it makes the benchmark cleaner because each key is one PyObject of a known size.

## Hint 4 — full reference

<details>
<summary>Complete reference implementation</summary>

```python
import time


class BadHash:
    __slots__ = ("id",)

    def __init__(self) -> None:
        self.id = id(self)

    def __hash__(self) -> int:
        return 0

    def __eq__(self, other: object) -> bool:
        return self is other

    def __repr__(self) -> str:
        return f"BadHash({self.id:#x})"


class HalfBadHash:
    __slots__ = ("id", "bucket")

    def __init__(self) -> None:
        self.id = id(self)
        self.bucket = self.id & 1

    def __hash__(self) -> int:
        return self.bucket

    def __eq__(self, other: object) -> bool:
        return self is other


def bench_insert(key_factory, n):
    keys = [key_factory() for _ in range(n)]
    d: dict = {}
    start = time.perf_counter()
    for i, k in enumerate(keys):
        d[k] = i
    elapsed = time.perf_counter() - start
    assert len(d) == n, f"dict has {len(d)} entries, expected {n} — equality is wrong"
    return elapsed, keys, d


def bench_lookup(d, keys):
    start = time.perf_counter()
    for k in keys:
        _ = d[k]
    return time.perf_counter() - start
```

Note the `assert len(d) == n`. If your `__eq__` is wrong (returns True for distinct instances), every key after the first collapses into the same slot and the dict holds only one entry — the assert catches this before you waste time on a misleading benchmark.

</details>
