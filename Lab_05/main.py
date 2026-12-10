"""Точка входу лабораторної роботи №5, варіант 1: лінивий потік Фібоначчі."""

from __future__ import annotations

import argparse
from itertools import islice

import streams as s


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="ЛР5: ліниві обчислення над fib_stream()")
    parser.add_argument("-m", type=int, default=5, help="скільки чисел пропустити")
    parser.add_argument("-n", type=int, default=8, help="скільки чисел взяти після пропуску")
    parser.add_argument("-k", type=int, default=3, help="розмір ковзного вікна")
    args = parser.parse_args(argv)
    m, n, k = args.m, args.n, args.k

    print("Перші 10 чисел:", s.take(10, s.fib_stream()))
    print(f"Пропустити {m}, взяти {n}:", s.fib_slice(m, n))
    print(f"Вікна k={k}:", list(s.fib_windows(m, n, k)))
    print(f"Рухоме середнє k={k}:", [round(x, 2) for x in s.fib_moving_average(m, n, k)])
    print("Префіксні суми (accumulate):", list(s.fib_prefix_sums(m, n)))
    print("Числа < 100 (takewhile):", list(s.fib_below(100)))
    print("Суми вікон по 3 з натуральних:", list(islice(s.window_sums(s.naturals(1), 3), 10)))
    print("Пакети по 4 з перших 10 чисел:", list(s.chunked(s.take(10, s.fib_stream()), 4)))


if __name__ == "__main__":
    main()
