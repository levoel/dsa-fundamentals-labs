# LAB-01 hints

Open them one at a time. Try to solve each step before peeking at the next.

## Hint 1 — direction

Every `bench_*` function does the same thing: build a *callable* that performs N operations on a fresh container, time it once, repeat a few times, return the best run. That callable must own its container (do not share between repeats — the second repeat would already start with N elements).

Why "best of repeat" and not "mean"? Background noise (GC, OS scheduling) only slows you down. The fastest run is the cleanest measurement of the operation itself.

## Hint 2 — API

`timeit.repeat(stmt, number=N, repeat=R)` returns a list of R floats — each is the time to run `stmt` `number` times. We want `number=1` because `stmt` already does N internal operations; multiplying again would be brutal for `insert`. Then `min(times)`.

`stmt` can be a string evaluated against `globals=...`, but the cleaner form is a zero-arg callable:

```python
def run() -> None:
    lst = []
    for i in range(n):
        lst.append(i)

times = timeit.repeat(run, number=1, repeat=3)
return min(times)
```

For `deque`:

```python
from collections import deque
dq = deque()
dq.append(i)
dq.appendleft(i)
```

## Hint 3 — code skeleton

```python
def bench_append(n: int) -> float:
    def run() -> None:
        lst: list[int] = []
        for i in range(n):
            lst.append(i)
    return min(timeit.repeat(run, number=1, repeat=3))


def bench_insert(n: int) -> float:
    def run() -> None:
        lst: list[int] = []
        for i in range(n):
            lst.insert(0, i)
    return min(timeit.repeat(run, number=1, repeat=3))
```

`bench_deque_*` are a one-line variation — swap the container and the method.

## Hint 4 — full solution

<details>
<summary>Full reference implementation</summary>

```python
from collections import deque
import timeit


def bench_append(n: int) -> float:
    def run() -> None:
        lst: list[int] = []
        append = lst.append   # local binding to skip attribute lookup
        for i in range(n):
            append(i)
    return min(timeit.repeat(run, number=1, repeat=3))


def bench_insert(n: int) -> float:
    def run() -> None:
        lst: list[int] = []
        insert = lst.insert
        for i in range(n):
            insert(0, i)
    return min(timeit.repeat(run, number=1, repeat=3))


def bench_deque_append(n: int) -> float:
    def run() -> None:
        dq: deque[int] = deque()
        append = dq.append
        for i in range(n):
            append(i)
    return min(timeit.repeat(run, number=1, repeat=3))


def bench_deque_appendleft(n: int) -> float:
    def run() -> None:
        dq: deque[int] = deque()
        appendleft = dq.appendleft
        for i in range(n):
            appendleft(i)
    return min(timeit.repeat(run, number=1, repeat=3))
```

The `append = lst.append` trick saves an attribute lookup per iteration. It does not change the asymptotic class, but on micro-benchmarks like this it is a 10-20% saving and worth knowing.

</details>
