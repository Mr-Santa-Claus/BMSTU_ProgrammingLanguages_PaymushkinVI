def analyze(values):
    minimum_index = 0
    zero_count = 0
    for index, value in enumerate(values):
        if value == 0:
            zero_count += 1
        if value < values[minimum_index]:
            minimum_index = index

    total = 0
    for value in values[minimum_index + 1:]:
        total += value

    ordered = values.copy()
    for index in range(1, len(ordered)):
        value = ordered[index]
        position = index
        while position > 0 and abs(ordered[position - 1]) > abs(value):
            ordered[position] = ordered[position - 1]
            position -= 1
        ordered[position] = value
    return zero_count, total, ordered


if __name__ == "__main__":
    size = int(input("Количество элементов: "))
    if size < 1:
        raise SystemExit("Размер массива должен быть положительным.")
    values = [float(input(f"a[{index + 1}] = ")) for index in range(size)]
    count, total, ordered = analyze(values)
    print("Исходный массив:", *values)
    print("Количество нулей:", count)
    print("Сумма после минимума:", total)
    print("По возрастанию модулей:", *ordered)
