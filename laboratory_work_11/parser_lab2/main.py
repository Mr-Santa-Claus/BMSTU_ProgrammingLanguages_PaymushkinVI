from pathlib import Path
import sys

from lexer import LexError, tokenize
from parser import ParseError, Parser


def dump(node, indent=0):
    pad = "  " * indent
    kind = node.kind
    if kind in ("Число", "Строка"):
        print(f"{pad}{kind}[{node.value}]")
    elif kind == "Имя":
        print(f"{pad}Имя[{node.name}]")
    elif kind == "БинОп":
        print(f"{pad}БинОп[{node.op}]")
        dump(node.l, indent + 1)
        dump(node.r, indent + 1)
    elif kind == "УнОп":
        print(f"{pad}УнОп[{node.op}]")
        dump(node.operand, indent + 1)
    elif kind == "Программа":
        print(f"{pad}Программа[{node.name}]")
        for statement in node.body:
            dump(statement, indent + 1)
    elif kind == "Объявл":
        print(f"{pad}Объявл[{node.name} : {node.typ}]")
        if node.init is not None:
            dump(node.init, indent + 1)
    elif kind == "Присв":
        print(f"{pad}Присв[{node.name} {node.op}]")
        dump(node.expr, indent + 1)
    elif kind == "Если":
        print(f"{pad}Если")
        dump(node.cond, indent + 1)
        for statement in node.then:
            dump(statement, indent + 1)
        if node.els is not None:
            print(f"{pad}иначе")
            for statement in node.els:
                dump(statement, indent + 1)
    elif kind == "Пока":
        print(f"{pad}Пока")
        dump(node.cond, indent + 1)
        for statement in node.body:
            dump(statement, indent + 1)
    elif kind == "Печать":
        print(f"{pad}Печать")
        for argument in node.args:
            dump(argument, indent + 1)
    elif kind == "Возврат":
        print(f"{pad}Возврат")
        if node.expr is not None:
            dump(node.expr, indent + 1)
    elif kind == "Блок":
        print(f"{pad}Блок")
        for statement in node.body:
            dump(statement, indent + 1)


def main():
    if len(sys.argv) != 2:
        print("Запуск: python main.py tests/example.src", file=sys.stderr)
        return 2
    try:
        source = Path(sys.argv[1]).read_text(encoding="utf-8-sig")
        tree = Parser(tokenize(source)).parse_program()
    except (OSError, LexError, ParseError) as error:
        print(error, file=sys.stderr)
        return 1
    print("разбор завершён без ошибок")
    dump(tree)
    return 0


if __name__ == "__main__":
    sys.exit(main())
