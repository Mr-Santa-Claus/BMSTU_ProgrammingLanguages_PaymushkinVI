from math import cos, isfinite, sin, tan


def function_1(alpha):
    if not isfinite(alpha):
        raise ValueError("Угол должен быть конечным.")
    denominator = cos(alpha) - sin(alpha)
    if abs(denominator) < 1e-14:
        raise ValueError("Для этого угла формулы не определены.")
    return (cos(alpha) + sin(alpha)) / denominator


def function_2(alpha):
    if not isfinite(alpha):
        raise ValueError("Угол должен быть конечным.")
    double_cosine = cos(2 * alpha)
    if abs(double_cosine) < 1e-14:
        raise ValueError("Для этого угла формулы не определены.")
    return tan(2 * alpha) + 1 / double_cosine


if __name__ == "__main__":
    try:
        alpha = float(input("α (радианы) = "))
        z1 = function_1(alpha)
        z2 = function_2(alpha)
        print(f"z1 = {z1:.8g}\nz2 = {z2:.8g}")
    except ValueError as error:
        raise SystemExit(str(error))
