# Лабораторна робота №5. Ліниві обчислення: генератори та itertools

**Варіант 1 — Потік чисел Фібоначчі**

Нескінченний `fib_stream()`: пропустити перші `m` значень, взяти наступні `n`, побудувати ковзні вікна (sliding window) і рухоме середнє. Усе обчислюється ліниво, тобто лише тоді, коли значення справді запитують.

## Структура

```
lab5/
├── main.py              # точка входу (CLI: -m, -n, -k)
├── streams.py           # генератори та утиліти
├── tests/test_streams.py
├── requirements.txt, pyproject.toml, mypy.ini, .gitignore
└── README.md
```

## Що реалізовано (`streams.py`)

| Функція | Що робить | Інструменти |
|---|---|---|
| `fib_stream()` | нескінченний потік Фібоначчі | генератор із `yield` |
| `naturals(start)` | нескінченний лічильник | `yield from count()` |
| `take(n, it)` | перші n елементів | `islice` |
| `drop(n, it)` | пропустити n елементів (ліниво) | `islice`, генератор |
| `sliding_window(it, k)` | ковзні вікна без матеріалізації | `deque(maxlen=k)` |
| `moving_average`, `window_sums` | середнє та суми вікон | генераторний вираз, `starmap` |
| `prefix_sums`, `prefix_products`, `running_max` | накопичення | `accumulate` |
| `take_while`, `drop_while`, `fib_below(limit)` | умовне обрізання | `takewhile`, `dropwhile` |
| `chunked(it, size)` | ліниві пакети | `iter(callable, sentinel)` + `islice` |
| `fib_slice`, `fib_windows`, `fib_moving_average`, `fib_prefix_sums` | **завдання варіанта** | усе вище |

## Лінивість і крайні випадки

- Нескінченні потоки завжди обмежуються через `take`, `islice` або `takewhile`.
- Тести рахують, скільки елементів реально запитали в джерела:
  - `take(3, drop(2, …))` бере рівно 5 елементів;
  - `sliding_window` до першого `next()` не бере жодного;
  - конвеєр `fib_moving_average(10**6, 10**9, 5)` створюється миттєво.
- Крайні випадки:
  - порожнє джерело дає порожній результат;
  - `n=0` дає `[]`;
  - якщо `k` більше за довжину потоку, вікон немає;
  - `k <= 0` і від'ємні `n`/`m` дають `ValueError`.

## Приклад (`python main.py`, m=5, n=8, k=3)

```
Пропустити 5, взяти 8: [5, 8, 13, 21, 34, 55, 89, 144]
Вікна k=3: [(5, 8, 13), (8, 13, 21), (13, 21, 34), (21, 34, 55), (34, 55, 89), (55, 89, 144)]
Рухоме середнє k=3: [8.67, 14.0, 22.67, 36.67, 59.33, 96.0]
Префіксні суми (accumulate): [5, 13, 26, 47, 81, 136, 225, 369]
```

## Запуск

```powershell
pip install -r requirements.txt
python main.py
python main.py -m 10 -n 6 -k 2
python -m pytest -q
python -m mypy .
python -m ruff check .
python -m black --check .
```
