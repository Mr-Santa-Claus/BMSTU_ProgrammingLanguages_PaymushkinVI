import csv
from pathlib import Path
import tkinter as tk

BAR_COUNT = 6


def draw_chart(canvas, rows, title, column, width, height):
    canvas.delete("all")
    left, top, right, bottom = 65, 45, width - 18, height - 90
    if left >= right or top >= bottom:
        return
    maximum = max(int(row[column]) for row in rows)
    scale = ((maximum + 4999) // 5000) * 5000 or 5000
    canvas.create_text(width / 2, 18, text=title, font=("Arial", 13, "bold"))
    canvas.create_text(left, top - 12, text="тыс. шт.", anchor="e")
    canvas.create_line(left, top, left, bottom, right, bottom)
    for tick in range(6):
        y = bottom - (bottom - top) * tick / 5
        canvas.create_line(left - 4, y, right, y, fill="#b9c9d8")
        canvas.create_text(
            left - 7, y, text=str(scale * tick // 5), anchor="e"
        )
    slot = (right - left) / BAR_COUNT
    for index, row in enumerate(rows):
        value = int(row[column])
        x = left + slot * (index + 0.5)
        y = bottom - (bottom - top) * value / scale
        canvas.create_rectangle(
            x - slot * 0.29,
            y,
            x + slot * 0.29,
            bottom,
            fill="#31689b",
            outline="",
        )
        canvas.create_text(x, y - 10, text=str(value))
        canvas.create_text(x, bottom + 7, text=row[0], anchor="ne", angle=30)
    canvas.create_text((left + right) / 2, height - 16, text="Поставщик")


def main():
    source = Path(__file__).with_name("input.txt")
    with source.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file, delimiter=";")
        next(reader)
        rows = list(reader)
    if len(rows) != BAR_COUNT:
        raise SystemExit(f"Ожидается {BAR_COUNT} строк данных.")
    window = tk.Tk()
    window.title("Лидеры мирового рынка ПК")
    window.geometry(
        f"{int(window.winfo_screenwidth() * 0.92)}x"
        f"{int(window.winfo_screenheight() * 0.8)}"
    )
    window.minsize(720, 340)
    for column, year in enumerate((1995, 1996), start=1):
        chart = tk.Canvas(window, bg="white", highlightthickness=0)
        chart.pack(side="left", fill="both", expand=True)
        chart.bind(
            "<Configure>",
            lambda event, chart=chart, year=year, column=column: draw_chart(
                chart,
                rows,
                f"Продажи ПК, {year}",
                column,
                event.width,
                event.height,
            ),
        )
    window.mainloop()


if __name__ == "__main__":
    main()
