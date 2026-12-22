import ast
from pathlib import Path
import re
import sys

from model import (
    TYPES,
    Assign,
    BinOp,
    If,
    Literal,
    Number,
    Print,
    TypeCheck,
    UnaryMinus,
    Variable,
    While,
)

OPS = {
    ast.Add: "+",
    ast.Sub: "-",
    ast.Mult: "*",
    ast.Div: "/",
    ast.Eq: "==",
    ast.NotEq: "!=",
    ast.Lt: "<",
    ast.LtE: "<=",
    ast.Gt: ">",
    ast.GtE: ">=",
}
BAUMAN_TYPES = {
    "целое": "int",
    "цел": "int",
    "вещ": "float",
    "вещественное": "float",
    "строка": "str",
}


def python_expression(node):
    match node:
        case ast.Constant(value=value) if type(value) in (int, float):
            return Number(value)
        case ast.Constant(value=value) if type(value) in (bool, str):
            return Literal(value)
        case ast.Name(id=name):
            return Variable(name)
        case ast.UnaryOp(op=ast.USub(), operand=operand):
            return UnaryMinus(python_expression(operand))
        case ast.UnaryOp(op=ast.UAdd(), operand=operand):
            return python_expression(operand)
        case ast.BinOp(left=left, op=op, right=right) if (
            type(op) in OPS
        ):
            return BinOp(
                OPS[type(op)],
                python_expression(left),
                python_expression(right),
            )
        case ast.Compare(left=left, ops=[op], comparators=[right]) if (
            type(op) in OPS
        ):
            return BinOp(
                OPS[type(op)],
                python_expression(left),
                python_expression(right),
            )
        case ast.Call(
            func=ast.Name(id="type_check"),
            args=[expr, ast.Name(id=name)],
            keywords=[],
        ) if (
            name in TYPES
        ):
            return TypeCheck(python_expression(expr), name)
        case _:
            raise SyntaxError(
                f"Строка {node.lineno}: неподдерживаемое выражение"
            )


def python_statements(nodes):
    return [python_statement(node) for node in nodes]


def python_statement(node):
    match node:
        case ast.Assign(targets=[ast.Name(id=name)], value=value):
            return Assign(name, python_expression(value))
        case ast.AnnAssign(
            target=ast.Name(id=name),
            annotation=ast.Name(id=typ),
            value=value,
        ) if (
            typ in TYPES
        ):
            expression = (
                python_expression(value) if value is not None else None
            )
            return Assign(name, expression, typ)
        case ast.AugAssign(
            target=ast.Name(id=name), op=op, value=value
        ) if (type(op) in OPS):
            return Assign(
                name,
                BinOp(
                    OPS[type(op)],
                    Variable(name),
                    python_expression(value),
                ),
            )
        case ast.Expr(
            value=ast.Call(
                func=ast.Name(id="print"), args=[value], keywords=[]
            )
        ):
            return Print(python_expression(value))
        case ast.If(test=test, body=body, orelse=otherwise):
            return If(
                python_expression(test),
                python_statements(body),
                python_statements(otherwise),
            )
        case ast.While(test=test, body=body, orelse=[]):
            return While(
                python_expression(test), python_statements(body)
            )
        case _:
            raise SyntaxError(
                f"Строка {node.lineno}: неподдерживаемый оператор"
            )


def bauman_expression(node):
    if node.kind == "Число":
        return Number(node.value)
    if node.kind == "Строка":
        return Literal(node.value)
    if node.kind == "Имя":
        return Variable(node.name)
    if node.kind == "БинОп":
        return BinOp(
            node.op,
            bauman_expression(node.l),
            bauman_expression(node.r),
        )
    if node.kind == "УнОп" and node.op in ("+", "-"):
        value = bauman_expression(node.operand)
        return UnaryMinus(value) if node.op == "-" else value
    raise SyntaxError(
        f"Неподдерживаемое выражение «Бауманца»: {node.kind}"
    )


def bauman_statements(nodes):
    statements = []
    for node in nodes:
        if node.kind == "Объявл":
            init = (
                bauman_expression(node.init)
                if node.init is not None
                else None
            )
            statements.append(
                Assign(node.name, init, BAUMAN_TYPES[node.typ])
            )
        elif node.kind == "Присв":
            expr = bauman_expression(node.expr)
            if node.op != "=":
                expr = BinOp(node.op[0], Variable(node.name), expr)
            statements.append(Assign(node.name, expr))
        elif node.kind == "Печать" and len(node.args) == 1:
            statements.append(Print(bauman_expression(node.args[0])))
        elif node.kind == "Если":
            statements.append(
                If(
                    bauman_expression(node.cond),
                    bauman_statements(node.then),
                    bauman_statements(node.els or []),
                )
            )
        elif node.kind == "Пока":
            statements.append(
                While(
                    bauman_expression(node.cond),
                    bauman_statements(node.body),
                )
            )
        elif node.kind == "Блок":
            statements.extend(bauman_statements(node.body))
        else:
            raise SyntaxError(
                f"Неподдерживаемый оператор «Бауманца»: {node.kind}"
            )
    return statements


def declared_types(statements):
    result = {}

    def visit(nodes):
        for node in nodes:
            if isinstance(node, Assign) and node.annotation:
                if (
                    node.name in result
                    and result[node.name] != node.annotation
                ):
                    raise SyntaxError(
                        f"Противоречащие объявления {node.name!r}"
                    )
                result[node.name] = node.annotation
            elif isinstance(node, If):
                visit(node.then_body)
                visit(node.else_body)
            elif isinstance(node, While):
                visit(node.body)

    visit(statements)
    return result


def parse(source):
    if not re.search(r"(?m)^\s*программа\b", source):
        return python_statements(ast.parse(source).body)
    parser_folder = (
        Path(__file__).resolve().parents[1]
        / "laboratory_work_11"
        / "parser_lab2"
    )
    sys.path.insert(0, str(parser_folder))
    try:
        from lexer import LexError, tokenize
        from parser import ParseError, Parser

        try:
            tree = Parser(tokenize(source)).parse_program()
        except (LexError, ParseError) as error:
            raise SyntaxError(str(error)) from error
    finally:
        sys.path.pop(0)
    return bauman_statements(tree.body)
