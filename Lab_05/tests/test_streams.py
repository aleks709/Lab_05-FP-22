"""Тести ЛР5: Фібоначчі, take/drop, вікна, accumulate, лінивість, крайні випадки."""

from __future__ import annotations

from collections.abc import Iterator
from itertools import count, islice

import pytest

import streams as s

FIRST_10 = [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]


class Counter:
    """Джерело-лічильник: рахує, скільки елементів реально запитали."""

    def __init__(self) -> None:
        self.pulled = 0

    def stream(self) -> Iterator[int]:
        for x in count():
            self.pulled += 1
            yield x


# ---------- fib_stream ----------


def test_first_10() -> None:
    assert list(islice(s.fib_stream(), 10)) == FIRST_10
    assert s.take(10, s.fib_stream()) == FIRST_10


def test_fib_slice_variant() -> None:
    assert s.fib_slice(5, 8) == [5, 8, 13, 21, 34, 55, 89, 144]
    assert s.fib_slice(0, 3) == [0, 1, 1]
    assert s.fib_slice(5, 0) == []


def test_fib_windows_and_moving_average() -> None:
    assert list(s.fib_windows(5, 5, 3)) == [(5, 8, 13), (8, 13, 21), (13, 21, 34)]
    avg = list(s.fib_moving_average(5, 5, 3))
    assert avg == pytest.approx([26 / 3, 42 / 3, 68 / 3])


def test_fib_prefix_sums() -> None:
    assert list(s.fib_prefix_sums(5, 8)) == [5, 13, 26, 47, 81, 136, 225, 369]


def test_fib_below() -> None:
    assert list(s.fib_below(30)) == [0, 1, 1, 2, 3, 5, 8, 13, 21]
    assert list(s.fib_below(0)) == []


# ---------- take / drop ----------


def test_take_drop_on_count() -> None:
    xs = count(1)
    assert s.take(5, xs) == [1, 2, 3, 4, 5]
    assert s.take(3, xs) == [6, 7, 8]  # ітератор уже просунувся


def test_drop_then_take() -> None:
    assert list(islice(s.drop(10, count(0)), 3)) == [10, 11, 12]
    assert s.take(8, s.drop(5, s.fib_stream())) == [5, 8, 13, 21, 34, 55, 89, 144]


def test_negative_n_raises() -> None:
    with pytest.raises(ValueError):
        s.take(-1, [1, 2])
    with pytest.raises(ValueError):
        s.drop(-1, [1, 2])
    with pytest.raises(ValueError):
        s.fib_slice(-1, 2)


def test_empty_source_and_zero() -> None:
    assert s.take(5, []) == []
    assert s.take(0, s.fib_stream()) == []
    assert list(s.drop(3, [1, 2])) == []


# ---------- sliding_window ----------


def test_windows_basic() -> None:
    assert list(s.sliding_window([1, 2, 3, 4], 3)) == [(1, 2, 3), (2, 3, 4)]
    assert list(s.sliding_window([1, 2, 3], 1)) == [(1,), (2,), (3,)]


def test_window_bigger_than_source_or_empty() -> None:
    assert list(s.sliding_window([1, 2], 3)) == []
    assert list(s.sliding_window([], 2)) == []


def test_invalid_window_size() -> None:
    for k in (0, -2):
        with pytest.raises(ValueError):
            s.sliding_window([1, 2, 3], k)


def test_window_sums_and_moving_average() -> None:
    assert list(s.window_sums(range(5), 2)) == [1, 3, 5, 7]
    assert list(islice(s.window_sums(s.naturals(1), 3), 4)) == [6, 9, 12, 15]
    assert list(s.moving_average([2, 4, 6, 8], 2)) == [3.0, 5.0, 7.0]


# ---------- accumulate / takewhile / dropwhile / chunked ----------


def test_accumulate_sum_prod_max() -> None:
    assert list(s.prefix_sums([1, 2, 3, 4])) == [1, 3, 6, 10]
    assert list(s.prefix_products([1, 2, 3, 4])) == [1, 2, 6, 24]
    assert list(s.running_max([3, 1, 4, 1, 5])) == [3, 3, 4, 4, 5]
    assert list(s.prefix_sums([])) == []


def test_take_while_drop_while() -> None:
    assert list(s.take_while(lambda x: x < 10, s.fib_stream())) == [0, 1, 1, 2, 3, 5, 8]
    assert list(s.drop_while(lambda x: x <= 0, [-1, 0, 2, -3])) == [2, -3]


def test_chunked() -> None:
    assert list(s.chunked(range(7), 3)) == [(0, 1, 2), (3, 4, 5), (6,)]
    assert list(s.chunked([], 3)) == []
    assert s.take(2, s.chunked(s.fib_stream(), 2)) == [(0, 1), (1, 2)]
    with pytest.raises(ValueError):
        s.chunked([1], 0)


# ---------- лінивість ----------


def test_take_drop_pull_only_requested() -> None:
    c = Counter()
    dropped = s.drop(2, c.stream())
    assert c.pulled == 0  # drop сам по собі нічого не обчислює
    assert s.take(3, dropped) == [2, 3, 4]
    assert c.pulled == 5


def test_sliding_window_is_lazy() -> None:
    c = Counter()
    windows = s.sliding_window(c.stream(), 3)  # нескінченне джерело
    assert c.pulled == 0  # ще нічого не обчислено
    assert next(windows) == (0, 1, 2)
    assert c.pulled == 3
    assert next(windows) == (1, 2, 3)
    assert c.pulled == 4


def test_fib_pipeline_creation_computes_nothing() -> None:
    pipeline = s.fib_moving_average(10**6, 10**9, 5)  # величезні межі
    assert isinstance(pipeline, Iterator)
    assert s.take(0, pipeline) == []


def test_naturals() -> None:
    assert s.take(3, s.naturals()) == [1, 2, 3]
    assert s.take(2, s.naturals(10)) == [10, 11]
