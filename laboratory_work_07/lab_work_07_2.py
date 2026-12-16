from math import pi
from random import uniform
from pathlib import Path
import sys

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "laboratory_work_02")
)
from lab_work_02_2 import contains, valid_radii

from lab_work_07_1 import prepare


def experiment(outer, inner, trials):
    for _ in range(trials):
        x, y = uniform(-outer, outer), uniform(-outer, outer)
        if contains(x, y, outer, inner):
            yield x, y


def plot_function(pen, points):
    for point in points:
        pen.goto(point)
        pen.dot(2, "navy")


if __name__ == "__main__":
    outer = float(input("R1 = "))
    inner = float(input("R2 = "))
    trials = int(input("Число испытаний (1–10000) = "))
    if not valid_radii(outer, inner) or not 1 <= trials <= 10000:
        raise SystemExit("Требуются 0 < R2 < R1 и от 1 до 10000 испытаний.")
    limit = 1.2 * outer
    ticks = [outer * index / 4 for index in range(-4, 5)]
    points = list(experiment(outer, inner, trials))
    estimate = 4 * outer ** 2 * len(points) / trials
    exact = pi * (outer ** 2 - inner ** 2) / 2
    error = abs(estimate - exact) / exact * 100
    print(f"Оценка площади: {estimate:.6f}")
    print(f"Точная площадь: {exact:.6f}")
    print(f"Относительная ошибка: {error:.2f}%")
    screen, pen = prepare(
        "Два сектора кольца. Метод Монте-Карло",
        -limit,
        limit,
        -limit,
        limit,
        ticks,
        ticks,
    )
    plot_function(pen, points)
    screen.update()
    screen.mainloop()
