from dataclasses import dataclass
import operator

from frontend import declared_types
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

OPERATIONS = {
    "+": ("ADD", operator.add),
    "-": ("SUB", operator.sub),
    "*": ("MUL", operator.mul),
    "/": ("DIV", operator.truediv),
    "==": ("EQ", operator.eq),
    "!=": ("NE", operator.ne),
    "<": ("LT", operator.lt),
    "<=": ("LE", operator.le),
    ">": ("GT", operator.gt),
    ">=": ("GE", operator.ge),
}


@dataclass
class Instruction:
    op: str
    arg: int | None = None


def fold_expression(node):
    if isinstance(node, TypeCheck):
        return TypeCheck(
            fold_expression(node.expression), node.expected
        )
    if isinstance(node, UnaryMinus):
        value = fold_expression(node.operand)
        return (
            Number(-value.value)
            if isinstance(value, Number)
            else UnaryMinus(value)
        )
    if isinstance(node, BinOp):
        left = fold_expression(node.left)
        right = fold_expression(node.right)
        if isinstance(left, Number) and isinstance(right, Number):
            if node.op in OPERATIONS and (
                node.op != "/" or right.value
            ):
                value = OPERATIONS[node.op][1](left.value, right.value)
                return (
                    Literal(value)
                    if type(value) is bool
                    else Number(value)
                )
        return BinOp(node.op, left, right)
    return node


class Compiler:
    def __init__(self, fold_constants=False):
        self.fold_constants = fold_constants
        self.code = []
        self.consts = []
        self.names = {}
        self.types = {}
        self._const_indices = {}

    def emit(self, op, arg=None):
        self.code.append(Instruction(op, arg))
        return len(self.code) - 1

    def const_index(self, value):
        key = (type(value), value)
        if key not in self._const_indices:
            self._const_indices[key] = len(self.consts)
            self.consts.append(value)
        return self._const_indices[key]

    def var_index(self, name):
        if name not in self.names:
            self.names[name] = len(self.names)
        return self.names[name]

    def compile(self, statements, known_types=None):
        self.code.clear()
        self.consts.clear()
        self.names.clear()
        self._const_indices.clear()
        self.types = dict(known_types or {})
        for name, expected in declared_types(statements).items():
            if name in self.types and self.types[name] != expected:
                raise SyntaxError(f"Противоречащие объявления {name!r}")
            self.types[name] = expected
        for statement in statements:
            self.compile_stmt(statement)
        self.emit("HALT")
        return self

    def compile_expr(self, node):
        if self.fold_constants:
            node = fold_expression(node)
        self._compile_expr(node)

    def _compile_expr(self, node):
        match node:
            case Number(value) | Literal(value):
                self.emit("LOAD_CONST", self.const_index(value))
            case Variable(name):
                self.emit("LOAD_VAR", self.var_index(name))
            case BinOp(op, left, right) if op in OPERATIONS:
                self._compile_expr(left)
                self._compile_expr(right)
                self.emit(OPERATIONS[op][0])
            case UnaryMinus(operand):
                self._compile_expr(operand)
                self.emit("UMINUS")
            case TypeCheck(expression, expected) if expected in TYPES:
                self._compile_expr(expression)
                self.emit("TYPE_CHECK", self.const_index(expected))
            case _:
                raise SyntaxError(
                    f"Неподдерживаемое выражение: {node!r}"
                )

    def compile_stmt(self, node):
        match node:
            case Assign(name, expression, _):
                index = self.var_index(name)
                if expression is not None:
                    if name in self.types:
                        expression = TypeCheck(
                            expression, self.types[name]
                        )
                    self.compile_expr(expression)
                    self.emit("STORE_VAR", index)
            case Print(expression):
                self.compile_expr(expression)
                self.emit("PRINT")
            case If(condition, then_body, else_body):
                self.compile_expr(condition)
                patch_then = self.emit("JUMP_IF_FALSE")
                for statement in then_body:
                    self.compile_stmt(statement)
                patch_end = self.emit("JUMP_FWD")
                self.code[patch_then].arg = len(self.code)
                for statement in else_body:
                    self.compile_stmt(statement)
                self.code[patch_end].arg = len(self.code)
            case While(condition, body):
                loop_start = len(self.code)
                self.compile_expr(condition)
                patch_exit = self.emit("JUMP_IF_FALSE")
                for statement in body:
                    self.compile_stmt(statement)
                self.emit("LOOP", loop_start)
                self.code[patch_exit].arg = len(self.code)
            case _:
                raise TypeError(f"Неизвестный оператор: {node!r}")
