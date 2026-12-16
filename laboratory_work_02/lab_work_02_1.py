def function(x):
    if -6 <= x < -4:
        y = -2
    elif -4 <= x < 0:
        y = x / 4
    elif 0 <= x < 2:
        y = x ** 2
    elif 2 <= x <= 12:
        y = 5 - x / 2
    else:
        y = None
    return y


if __name__ == "__main__":
    x = float(input("X = "))
    y = function(x)
    if y is None:
        print("Функция не определена.")
    else:
        print(f"Y = {y:.4f}")
