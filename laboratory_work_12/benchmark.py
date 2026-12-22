from statistics import mean
from time import perf_counter

from compiler import Compiler
from frontend import declared_types, parse
from interpreter import execute
from vm import run

ITERATIONS = 10000
REPEATS = 5
SOURCE = f"""i = 0
total = 0
while i < {ITERATIONS}:
    total = total + i * 2
    i = i + 1
print(total)
"""


def benchmark():
    statements = parse(SOURCE)
    types = declared_types(statements)
    bytecode = Compiler().compile(statements)
    native = compile(SOURCE, "<benchmark>", "exec")

    def cpython(output):
        exec(native, {"__builtins__": {"print": output}})

    executors = [
        ("CPython", cpython),
        (
            "Интерпретация AST",
            lambda output: execute(statements, output, types, {}),
        ),
        ("Стековая ВМ", lambda output: run(bytecode, output=output)),
    ]
    expected = [ITERATIONS * (ITERATIONS - 1)]
    samples = [[] for _ in executors]
    for _ in range(REPEATS):
        for index, (_, execute_once) in enumerate(executors):
            values = []
            start = perf_counter()
            execute_once(values.append)
            samples[index].append((perf_counter() - start) * 1000)
            if values != expected:
                raise RuntimeError(
                    f"Результат замера не совпал: {values!r}"
                )

    print(
        f"Итераций: {ITERATIONS}, строк: {len(SOURCE.splitlines())}, "
        f"инструкций: {len(bytecode.code)}, повторов: {REPEATS}"
    )
    print(
        f"{'Исполнитель':<19}"
        + "".join(f"{i:>8}" for i in range(1, REPEATS + 1))
        + f"{'Среднее':>9}"
    )
    for (name, _), measured in zip(executors, samples):
        times = "".join(f"{value:8.3f}" for value in measured)
        print(f"{name:<19}{times}{mean(measured):9.3f}")
    print(f"Время в мс. Результат каждого исполнения: {expected[0]}.")
    ratio = mean(samples[1]) / mean(samples[2])
    print(f"Среднее время AST / среднее время ВМ: {ratio:.2f}.")


if __name__ == "__main__":
    benchmark()
