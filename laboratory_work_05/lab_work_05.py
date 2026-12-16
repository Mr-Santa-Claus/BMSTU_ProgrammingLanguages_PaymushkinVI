def compact(matrix):
    rows = [row for row in matrix if any(row)]
    columns = [
        index for index, column in enumerate(zip(*rows)) if any(column)
    ]
    return [[row[index] for index in columns] for row in rows]


def first_positive_row(matrix):
    for number, row in enumerate(matrix, start=1):
        if any(value > 0 for value in row):
            return number
    return None


def read_matrix(rows, columns):
    matrix = []
    for number in range(1, rows + 1):
        row = list(map(float, input(f"Строка {number}: ").split()))
        if len(row) != columns:
            raise ValueError(f"В строке должно быть {columns} элементов.")
        matrix.append(row)
    return matrix


def show_matrix(matrix):
    if not matrix:
        print("Пустая матрица")
    for row in matrix:
        print(*row)


if __name__ == "__main__":
    rows = int(input("Число строк: "))
    columns = int(input("Число столбцов: "))
    if min(rows, columns) < 1:
        raise SystemExit("Размеры матрицы должны быть положительными.")
    matrix = read_matrix(rows, columns)
    print("Исходная матрица:")
    show_matrix(matrix)
    print("Уплотнённая матрица:")
    show_matrix(compact(matrix))
    number = first_positive_row(matrix)
    print(
        "Первая строка с положительным элементом:",
        number if number else "отсутствует",
    )
