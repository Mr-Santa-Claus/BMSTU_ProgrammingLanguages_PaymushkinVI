from compiler import OPERATIONS
from frontend import declared_types
from model import (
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
from vm import checked


def evaluate(node, variables):
    match node:
        case Number(value) | Literal(value):
            return value
        case Variable(name):
            if name not in variables:
                raise NameError(f"Переменная {name!r} не задана.")
            return variables[name]
        case BinOp(op, left, right):
            return OPERATIONS[op][1](
                evaluate(left, variables), evaluate(right, variables)
            )
        case UnaryMinus(operand):
            return -evaluate(operand, variables)
        case TypeCheck(expression, expected):
            return checked(evaluate(expression, variables), expected)


def execute(statements, output=print, types=None, variables=None):
    if types is None:
        types = declared_types(statements)
        variables = {}
    for node in statements:
        match node:
            case Assign(name, expression, _):
                if expression is not None:
                    value = evaluate(expression, variables)
                    variables[name] = (
                        checked(value, types[name])
                        if name in types
                        else value
                    )
            case Print(expression):
                output(evaluate(expression, variables))
            case If(condition, then_body, else_body):
                body = (
                    then_body
                    if evaluate(condition, variables)
                    else else_body
                )
                execute(body, output, types, variables)
            case While(condition, body):
                while evaluate(condition, variables):
                    execute(body, output, types, variables)
    return variables
