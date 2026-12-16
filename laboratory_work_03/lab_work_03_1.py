from decimal import Decimal
from pathlib import Path
import sys

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "laboratory_work_02")
)
from lab_work_02_1 import function


if __name__ == "__main__":
    start = Decimal(input("Xнач = ") or "-6")
    end = Decimal(input("Xкон = ") or "12")
    step = Decimal(input("dx = ") or "1")
    if (
        not all(value.is_finite() for value in (start, end, step))
        or step <= 0
        or start > end
    ):
        raise SystemExit("Нужны конечные Xнач ≤ Xкон и dx > 0.")
    print("Таблица значений кусочной функции")
    print(f"{'X':>10} {'Y':>14}")
    x = start
    while x <= end:
        y = function(float(x))
        value = "не определено" if y is None else f"{y:.4f}"
        print(f"{x:>10} {value:>14}")
        x += step
