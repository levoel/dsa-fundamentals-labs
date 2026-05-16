# LAB-03 hints

## Hint 1 — direction

The whole point is to show that O(N) is not a single performance class. Three sums of the same N ints differ by 10-30x because of memory layout, not algorithmic complexity. Build each container with all values, then sum, then measure. Keep the containers around so memory measurement sees the *final* shape.

The `LinkedList.sum_values` body is a `while node is not None: total += node.val; node = node.next` walk. Nothing fancy. The slowness is structural, not algorithmic.

## Hint 2 — API

Useful pieces:

```python
import array
import sys
import timeit
from pympler import asizeof

# typed array of 64-bit signed ints
arr = array.array("q", range(n))

# best of 3 timings
t = min(timeit.repeat(lambda: sum(lst), number=1, repeat=3))

# memory of a graph including all reachable __slots__ children
mem = asizeof.asizeof(linked_list)
```

`timeit` requires a zero-arg callable. For the linked list, the callable is `ll.sum_values` — pass it directly.

## Hint 3 — code skeleton

```python
class Node:
    __slots__ = ("val", "next")

    def __init__(self, val, nxt=None):
        self.val = val
        self.next = nxt


class LinkedList:
    def __init__(self):
        self.head: Node | None = None
        self.tail: Node | None = None
        self._len = 0

    def append(self, val):
        node = Node(val)
        if self.tail is None:
            self.head = self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self._len += 1

    def sum_values(self) -> int:
        total = 0
        node = self.head
        while node is not None:
            total += node.val
            node = node.next
        return total

    def __len__(self) -> int:
        return self._len


def bench_sum_linked(ll: LinkedList) -> float:
    return min(timeit.repeat(ll.sum_values, number=1, repeat=3))


def bench_sum_list(lst):
    return min(timeit.repeat(lambda: sum(lst), number=1, repeat=3))


def bench_sum_array(arr):
    return min(timeit.repeat(lambda: sum(arr), number=1, repeat=3))
```

## Hint 4 — full reference

<details>
<summary>Complete reference implementation</summary>

```python
import array
import sys
import timeit
from typing import Optional
from pympler import asizeof


class Node:
    __slots__ = ("val", "next")

    def __init__(self, val: int, nxt: Optional["Node"] = None) -> None:
        self.val = val
        self.next = nxt


class LinkedList:
    __slots__ = ("head", "tail", "_len")

    def __init__(self) -> None:
        self.head: Optional[Node] = None
        self.tail: Optional[Node] = None
        self._len: int = 0

    def append(self, val: int) -> None:
        node = Node(val)
        if self.tail is None:
            self.head = node
        else:
            self.tail.next = node
        self.tail = node
        self._len += 1

    def sum_values(self) -> int:
        total = 0
        node = self.head
        while node is not None:
            total += node.val
            node = node.next
        return total

    def __len__(self) -> int:
        return self._len


def bench_sum_linked(ll):
    return min(timeit.repeat(ll.sum_values, number=1, repeat=3))


def bench_sum_list(lst):
    return min(timeit.repeat(lambda: sum(lst), number=1, repeat=3))


def bench_sum_array(arr):
    return min(timeit.repeat(lambda: sum(arr), number=1, repeat=3))


def measure_linked(ll):
    return asizeof.asizeof(ll)


def measure_list(lst):
    total = sys.getsizeof(lst)
    if lst:
        total += sys.getsizeof(lst[-1]) * len(lst)
    return total


def measure_array(arr):
    return sys.getsizeof(arr)
```

Note `LinkedList.__slots__` — the container itself can also save memory. The dominant cost is still the per-node overhead.

If you want to push further: try replacing `sum_values` with a tight C loop via `array.array('q', ...)` after copying — you will see another 2-3x because the C implementation of `sum` over an `array.array` does not box each element.

</details>
