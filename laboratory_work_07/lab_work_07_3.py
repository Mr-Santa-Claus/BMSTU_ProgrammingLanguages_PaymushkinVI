from decimal import Decimal
from pathlib import Path
import sys

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "laboratory_work_03")
)
from lab_work_03_3 import cosine_series

from lab_work_07_1 import line, prepare


def plot_function(pen, start, end, step):
    pen.color("navy")
    points = []
    current = start
    while current <= end:
        x = float(current)
        y, _ = cosine_series(x, 0.001)
        points.append((x, y))
        current += step
    if current - step < end:
        x = float(end)
        y, _ = cosine_series(x, 0.001)
        points.append((x, y))
    line(pen, points)


if __name__ == "__main__":
    start = Decimal(input("Xнач [-6] = ") or "-6")
    end = Decimal(input("Xкон [6] = ") or "6")
    step = Decimal(input("dx [0.02] = ") or "0.02")
    if (
        not all(value.is_finite() for value in (start, end, step))
        or start >= end
        or step <= 0
    ):
        raise SystemExit("Нужны конечные Xнач < Xкон и dx > 0.")
    x_min, x_max = min(float(start), 0), max(float(end), 0)
    width = x_max - x_min
    ticks = [x_min + width * index / 6 for index in range(7)]
    screen, pen = prepare(
        "cos(x). Ряд Тейлора с точностью 0,001",
        x_min - width / 12,
        x_max + width / 12,
        -1.35,
        1.35,
        ticks,
        [-1, -0.5, 0.5, 1],
    )
    plot_function(pen, start, end, step)
    screen.update()
    screen.mainloop()
