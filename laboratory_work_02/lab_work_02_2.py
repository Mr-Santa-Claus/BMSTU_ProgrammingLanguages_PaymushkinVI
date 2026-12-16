from math import hypot, isfinite


def valid_radii(outer, inner):
    return isfinite(outer) and isfinite(inner) and 0 < inner < outer


def contains(x, y, outer, inner):
    distance = hypot(x, y)
    if inner <= distance <= outer and (
        (x >= 0 and y >= 0) or (x <= 0 and y <= 0)
    ):
        flag = True
    else:
        flag = False
    return flag


if __name__ == "__main__":
    outer = float(input("R1 (внешний радиус) = "))
    inner = float(input("R2 (внутренний радиус) = "))
    if not valid_radii(outer, inner):
        raise SystemExit("Требуется 0 < R2 < R1.")
    print("Введите координаты X и Y для точки:")
    x = float(input("X = "))
    y = float(input("Y = "))

    flag = contains(x, y, outer, inner)
    print(f"Точка X={x:6.2f} Y={y:6.2f}", end=" ")
    if flag:
        print("попадает в область.")
    else:
        print("не попадает в область.")
