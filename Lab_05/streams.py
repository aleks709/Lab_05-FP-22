"""Ліниві потоки ЛР5, варіант 1: потік чисел Фібоначчі.

Усі функції повертають ітератори; значення обчислюються лише на запит.
Нескінченні потоки завжди обмежуються take/islice/takewhile.
"""

from __future__ import annotations

import operator
from collections import deque
from collections.abc import Callable, Iterable, Iterator
from itertools import accumulate, count, dropwhile, islice, starmap, takewhile
from typing import TypeVar

T = TypeVar("T")


# ---------- джерела ----------


def fib_stream() -> Iterator[int]:
    """Нескінченний потік Фібоначчі: 0, 1, 1, 2, 3, 5, ..."""
    a, b = 0, 1
    while True:
        yield a
        a, b = b, a + b


def naturals(start: int = 1) -> Iterator[int]:
    """Нескінченний лічильник start, start+1, ... (делегування через yield from)."""
    yield from count(start)


# ---------- універсальні утиліти ----------


def _check_non_negative(n: int, name: str = "n") -> None:
    if n < 0:
        raise ValueError(f"{name} must be >= 0, got {n}")


def take(n: int, it: Iterable[T]) -> list[T]:
    """Перші n елементів (матеріалізація лише n значень)."""
    _check_non_negative(n)
    return list(islice(it, n))


def drop(n: int, it: Iterable[T]) -> Iterator[T]:
    """Пропускає перші n елементів. Пропуск відбувається лише при першому запиті значення."""
    _check_non_negative(n)  # перевірка — одразу, а обчислення — ліниво
    return _drop(iter(it), n)


def _drop(iterator: Iterator[T], n: int) -> Iterator[T]:
    next(islice(iterator, n, n), None)  # «промотати» n елементів
    yield from iterator


def sliding_window(it: Iterable[T], k: int) -> Iterator[tuple[T, ...]]:
    """Ковзні вікна розміру k без матеріалізації потоку (deque(maxlen=k))."""
    if k <= 0:
        raise ValueError(f"window size must be > 0, got {k}")
    return _windows(iter(it), k)


def _windows(iterator: Iterator[T], k: int) -> Iterator[tuple[T, ...]]:
    window: deque[T] = deque(islice(iterator, k), maxlen=k)
    if len(window) < k:
        return  # елементів менше за k — жодного вікна
    yield tuple(window)
    for x in iterator:
        window.append(x)  # найстаріший елемент виштовхується автоматично
        yield tuple(window)


def moving_average(it: Iterable[float], k: int) -> Iterator[float]:
    """Рухоме середнє по вікнах розміру k."""
    return (sum(w) / k for w in sliding_window(it, k))


def window_sums(it: Iterable[int], k: int) -> Iterator[int]:
    """Суми по вікнах через starmap."""
    return starmap(lambda *w: sum(w), sliding_window(it, k))


def prefix_sums(it: Iterable[int]) -> Iterator[int]:
    return accumulate(it)


def prefix_products(it: Iterable[int]) -> Iterator[int]:
    return accumulate(it, operator.mul)


def running_max(it: Iterable[int]) -> Iterator[int]:
    return accumulate(it, max)


def take_while(pred: Callable[[T], bool], it: Iterable[T]) -> Iterator[T]:
    return takewhile(pred, it)


def drop_while(pred: Callable[[T], bool], it: Iterable[T]) -> Iterator[T]:
    return dropwhile(pred, it)


def chunked(it: Iterable[T], size: int) -> Iterator[tuple[T, ...]]:
    """Ліниві пакети фіксованого розміру (останній може бути коротшим)."""
    if size <= 0:
        raise ValueError(f"chunk size must be > 0, got {size}")
    iterator = iter(it)
    return iter(lambda: tuple(islice(iterator, size)), ())


# ---------- варіант 1 ----------


def fib_slice(m: int, n: int) -> list[int]:
    """Пропустити перші m чисел Фібоначчі та взяти наступні n."""
    return take(n, drop(m, fib_stream()))


def fib_windows(m: int, n: int, k: int) -> Iterator[tuple[int, ...]]:
    """Вікна розміру k над n числами Фібоначчі після перших m (усе ліниво)."""
    _check_non_negative(m, "m")
    _check_non_negative(n)
    return sliding_window(islice(drop(m, fib_stream()), n), k)


def fib_moving_average(m: int, n: int, k: int) -> Iterator[float]:
    """Рухоме середнє з вікном k над n числами Фібоначчі після перших m."""
    return (sum(w) / k for w in fib_windows(m, n, k))


def fib_prefix_sums(m: int, n: int) -> Iterator[int]:
    """Накопичені суми (accumulate) над тим самим фрагментом потоку."""
    _check_non_negative(m, "m")
    _check_non_negative(n)
    return accumulate(islice(drop(m, fib_stream()), n))


def fib_below(limit: int) -> Iterator[int]:
    """Числа Фібоначчі менші за limit (takewhile зупиняє нескінченний потік)."""
    return takewhile(lambda x: x < limit, fib_stream())
