from pathlib import Path
from random import uniform
import sys

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "laboratory_work_02")
)
from lab_work_02_2 import contains, valid_radii


if __name__ == "__main__":
    outer = float(input("R1 = "))
    inner = float(input("R2 = "))
    if not valid_radii(outer, inner):
        raise SystemExit("Требуется 0 < R2 < R1.")
    print(f"{'№':>2} {'X':>10} {'Y':>10} Результат")
    for number in range(1, 11):
        x = uniform(-outer, outer)
        y = uniform(-outer, outer)
        flag = contains(x, y, outer, inner)
        if flag:
            result = "Попадает"
        else:
            result = "Не попадает"
        print(f"{number:2d} {x:10.4f} {y:10.4f} {result}")
