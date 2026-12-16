from pathlib import Path
import sys
import turtle

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "laboratory_work_02")
)
from lab_work_02_1 import function


def prepare(title, x_min, x_max, y_min, y_max, x_ticks, y_ticks):
    screen = turtle.Screen()
    screen.setup(0.9, 0.85)
    if x_min == y_min and x_max == y_max:
        ratio = screen.window_width() / screen.window_height()
        if ratio > 1:
            x_min, x_max = x_min * ratio, x_max * ratio
        else:
            y_min, y_max = y_min / ratio, y_max / ratio
    screen.title(title)
    screen.setworldcoordinates(x_min, y_min, x_max, y_max)
    screen.tracer(0)
    pen = turtle.Turtle(visible=False)
    pen.speed(0)
    plot_axis(pen, x_min, x_max, y_min, y_max)
    plot_mark(pen, x_ticks, y_ticks, x_max - x_min, y_max - y_min)
    plot_arrow(pen, x_max, y_max, x_max - x_min, y_max - y_min)
    return screen, pen


def plot_axis(pen, x_min, x_max, y_min, y_max):
    line(pen, [(x_min, 0), (x_max, 0)])
    line(pen, [(0, y_min), (0, y_max)])


def plot_mark(pen, x_ticks, y_ticks, width, height):
    for x in x_ticks:
        if x:
            line(pen, [(x, -height / 100), (x, 0)])
            pen.goto(x, -height / 30)
            pen.write(f"{x:g}", align="center")
    for y in y_ticks:
        if y:
            line(pen, [(-width / 100, y), (0, y)])
            pen.write(f"{y:g}", align="right")


def plot_arrow(pen, x_max, y_max, width, height):
    x_tip = x_max - width / 100
    y_tip = y_max - height / 100
    line(pen, [
        (x_tip - width / 55, -height / 110),
        (x_tip, 0),
        (x_tip - width / 55, height / 110),
    ])
    line(pen, [
        (-width / 110, y_tip - height / 55),
        (0, y_tip),
        (width / 110, y_tip - height / 55),
    ])
    pen.goto(x_max - width / 22, 0)
    pen.write("X")
    pen.goto(0, y_max - height / 22)
    pen.write("Y")


def line(pen, points):
    pen.penup()
    for x, y in points:
        pen.goto(x, y)
        pen.pendown()
    pen.penup()


def plot_function(pen):
    pen.color("navy")
    for left, right in [(-6, -4), (-4, 0), (0, 2), (2, 12)]:
        points = [
            (left + (right - left) * index / 200) for index in range(201)
        ]
        if right == -4:
            points.pop()
        line(pen, [(x, function(x)) for x in points])


if __name__ == "__main__":
    screen, pen = prepare("Вариант 14. Кусочная функция", -7, 13, -3, 5,
                          range(-6, 13, 2), range(-2, 5))
    plot_function(pen)
    screen.update()
    screen.mainloop()
