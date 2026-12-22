from argparse import ArgumentParser
from pathlib import Path
import sys

from benchmark import benchmark
from compiler import Compiler
from disasm import disasm
from frontend import parse
from vm import run

DEMO = "x = 3; print(x * x + 1)"
ERRORS = (
    SyntaxError,
    NameError,
    TypeError,
    ZeroDivisionError,
    RuntimeError,
    OSError,
)


def execute_source(
    source, show_code, fold_constants, variables=None, types=None
):
    compiler = Compiler(fold_constants).compile(parse(source), types)
    if show_code:
        print(disasm(compiler))
    run(compiler, variables)
    if types is not None:
        types.update(compiler.types)


def repl(show_code, fold_constants):
    variables = {}
    types = {}
    print("Мини-Python. Введи оператор или :quit для выхода.")
    while True:
        try:
            source = input(">>> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if source == ":quit":
            return
        if not source:
            continue
        try:
            execute_source(
                source, show_code, fold_constants, variables, types
            )
        except ERRORS as error:
            print(f"{type(error).__name__}: {error}", file=sys.stderr)


def main():
    parser = ArgumentParser(
        description="Компиляция в байткод и стековая ВМ"
    )
    parser.add_argument(
        "file", type=Path, nargs="?", help="файл исходной программы"
    )
    parser.add_argument(
        "--demo", action="store_true", help="эталонный пример"
    )
    parser.add_argument(
        "--disasm", action="store_true", help="показать байткод"
    )
    parser.add_argument(
        "--fold", action="store_true", help="свернуть константы"
    )
    parser.add_argument(
        "--benchmark", action="store_true", help="сравнить время"
    )
    args = parser.parse_args()
    if args.benchmark:
        benchmark()
    elif args.demo or args.file:
        try:
            source = (
                DEMO
                if args.demo
                else args.file.read_text(encoding="utf-8-sig")
            )
            execute_source(source, args.disasm, args.fold)
        except ERRORS as error:
            print(f"{type(error).__name__}: {error}", file=sys.stderr)
            return 1
    else:
        repl(args.disasm, args.fold)
    return 0


if __name__ == "__main__":
    sys.exit(main())
