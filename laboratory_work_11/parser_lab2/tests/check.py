from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lexer import LexError, tokenize
from parser import ParseError, Parser


def parse(body):
    return Parser(
        tokenize(f"программа Демо {{\n{body}\n}} конец")
    ).parse_program()


def expression(source):
    return parse(f"возврат {source};").body[0].expr


def check_error(source, error_type, line, col):
    try:
        parse(source)
    except error_type as error:
        return (error.line, error.col) == (line, col)
    return False


program = parse("x : цел; y : вещ = 3.14;")
precedence = expression("2 + 3 * 4")
associative = expression("2 - 3 - 4")
grouped = expression("(2 + 3) * 4")
logical = expression("x < 2 && y != 3 || z")
flow = parse("если x < y { x += 1; } иначе { возврат; }").body[0]
loop = parse("пока x <= 10 { x -= 1; }").body[0]
printing = parse('печать; печать(x, "ok");').body
returned = parse("возврат; { $temp = @_next; }").body

checks = [
    ("корень программы", program.kind == "Программа" and program.name == "Демо"),
    ("объявления", program.body[0].init is None and program.body[1].typ == "вещ"),
    ("числа", [expression(s).value for s in ("3.14", "0x1F", "0b1010", "1e-5")]
     == [3.14, 31, 10, 1e-5]),
    ("приоритет умножения", precedence.op == "+" and precedence.r.op == "*"),
    ("левая ассоциативность", associative.op == "-" and associative.l.op == "-"),
    ("скобки", grouped.op == "*" and grouped.l.op == "+"),
    ("унарные операции", expression("!-x").operand.op == "-"),
    ("логические уровни", logical.op == "||" and logical.l.op == "&&"
     and logical.l.l.op == "<"),
    ("если/иначе", flow.then[0].op == "+=" and flow.els[0].expr is None),
    ("пока", loop.cond.op == "<=" and loop.body[0].op == "-="),
    ("печать", printing[0].args == [] and printing[1].args[1].value == "ok"),
    ("возврат и блок", returned[0].expr is None
     and returned[1].body[0].expr.name == "@_next"),
    ("одиночный префикс", check_error("$ ", LexError, 2, 2)),
    ("незакрытая строка", check_error('печать("abc', LexError, 2, 8)),
    ("позиция escape", check_error(r'печать("\q");', LexError, 2, 9)),
    ("неполное число", check_error("x = 0x;", LexError, 2, 5)),
    ("пропущенная точка с запятой", check_error("x = 1", ParseError, 3, 1)),
    ("недопустимый аргумент", check_error("печать(1,);", ParseError, 2, 10)),
]
for index, (name, passed) in enumerate(checks, start=1):
    print(f"[{index:02d}] {'PASS' if passed else 'FAIL'} {name}")
if not all(passed for _, passed in checks):
    sys.exit(1)
print("18 проверок пройдено")
