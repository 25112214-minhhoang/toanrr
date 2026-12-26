"""Generic binary Min-Heap implemented from scratch for O(|Sigma| log |Sigma|) Huffman construction."""

from __future__ import annotations

from typing import Callable, Generic, List, Optional, TypeVar

T = TypeVar("T")


class MinHeap(Generic[T]):
    """Array-backed binary min-heap with a custom key function."""

    def __init__(self, key: Optional[Callable[[T], object]] = None) -> None:
        self._items: List[T] = []
        self._keys: List[object] = []
        self._key = key if key is not None else (lambda x: x)

    def __len__(self) -> int:
        return len(self._items)

    def push(self, item: T) -> None:
        k = self._key(item)
        self._items.append(item)
        self._keys.append(k)
        i = len(self._items) - 1
        while i > 0:
            parent = (i - 1) >> 1
            if self._keys[i] >= self._keys[parent]:  # type: ignore[operator]
                break
            self._items[i], self._items[parent] = self._items[parent], self._items[i]
            self._keys[i], self._keys[parent] = self._keys[parent], self._keys[i]
            i = parent

    def pop(self) -> T:
        if not self._items:
            raise IndexError("pop from empty MinHeap")
        top = self._items[0]
        last_item = self._items.pop()
        last_key = self._keys.pop()
        n = len(self._items)
        if n > 0:
            self._items[0] = last_item
            self._keys[0] = last_key
            i = 0
            while True:
                left = 2 * i + 1
                right = 2 * i + 2
                smallest = i
                if left < n and self._keys[left] < self._keys[smallest]:  # type: ignore[operator]
                    smallest = left
                if right < n and self._keys[right] < self._keys[smallest]:  # type: ignore[operator]
                    smallest = right
                if smallest == i:
                    break
                self._items[i], self._items[smallest] = self._items[smallest], self._items[i]
                self._keys[i], self._keys[smallest] = self._keys[smallest], self._keys[i]
                i = smallest
        return top
