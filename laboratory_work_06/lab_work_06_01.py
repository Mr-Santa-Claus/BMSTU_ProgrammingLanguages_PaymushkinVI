from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))

from laboratory_work_01.lab_work_01_2 import function_1, function_2
from laboratory_work_04.lab_work_04 import analyze
from laboratory_work_05.lab_work_05 import compact, first_positive_row


def process(source):
    lines = source.splitlines()
    alpha = float(lines[0])
    z1 = function_1(alpha)
    z2 = function_2(alpha)
    values = list(map(float, lines[1].split()))
    if not values:
        raise ValueError("Для работы № 4 требуется непустой массив.")
    rows, columns = map(int, lines[2].split())
    matrix = [list(map(float, line.split())) for line in lines[3:]]
    if (
        rows < 1
        or columns < 1
        or len(matrix) != rows
        or any(len(row) != columns for row in matrix)
    ):
        raise ValueError("Размеры матрицы не совпадают с её содержимым.")
    count, total, ordered = analyze(values)
    result = [
        f"Работа № 1: z1 = {z1:.8g}; z2 = {z2:.8g}",
        f"Работа № 4: исходный массив {values}",
        f"Нулей: {count}; сумма после минимума: {total}; "
        f"сортировка: {ordered}",
        "Работа № 5: исходная матрица",
    ]
    result.extend(" ".join(map(str, row)) for row in matrix)
    result.append("Уплотнённая матрица:")
    reduced = compact(matrix)
    result.extend(" ".join(map(str, row)) for row in reduced)
    if not reduced:
        result.append("Пустая матрица")
    number = first_positive_row(matrix)
    result.append(
        f"Первая строка с положительным элементом: {number or 'отсутствует'}"
    )
    return "\n".join(result) + "\n"


if __name__ == "__main__":
    folder = Path(__file__).resolve().parent
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else folder / "input.txt"
    target = Path(sys.argv[2]) if len(sys.argv) > 2 else folder / "output.txt"
    try:
        target.write_text(
            process(source.read_text(encoding="utf-8-sig")), encoding="utf-8"
        )
    except (OSError, ValueError, IndexError) as error:
        raise SystemExit(f"Ошибка: {error}")
