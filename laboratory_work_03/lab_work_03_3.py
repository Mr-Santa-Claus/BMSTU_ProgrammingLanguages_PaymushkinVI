from decimal import Decimal
from math import isfinite, remainder, tau


def cosine_series(x, epsilon):
    if not isfinite(x) or not isfinite(epsilon) or epsilon <= 0:
        raise ValueError('Нужны конечный аргумент и положительная точность.')
    x = remainder(x, tau)
    term = total = 1.0
    count = 1
    while True:
        next_term = -term * x * x / ((2 * count - 1) * (2 * count))
        if not isfinite(next_term) or not isfinite(total):
            raise ValueError("Аргумент слишком велик для вычисления ряда.")
        if abs(next_term) <= epsilon and abs(next_term) <= abs(term):
            return total, count
        term = next_term
        total += term
        count += 1


if __name__ == "__main__":
    start = Decimal(input("Xнач = "))
    end = Decimal(input("Xкон = "))
    step = Decimal(input("dx = "))
    epsilon = float(input("ε = "))
    if not all(value.is_finite() for value in (start, end, step)):
        raise SystemExit("Границы и шаг должны быть конечными.")
    if step <= 0 or start > end or not isfinite(epsilon) or epsilon <= 0:
        raise SystemExit("Нужны Xнач ≤ Xкон, dx > 0 и ε > 0.")
    print("Таблица вычисления cos(x) рядом Тейлора")
    print(f"{'x':>14} {'cos(x)':>16} {'Членов':>10}")
    current = start
    while current <= end:
        x = float(current)
        result, count = cosine_series(x, epsilon)
        print(f"{x:14.8g} {result:16.10g} {count:10d}")
        current += step
