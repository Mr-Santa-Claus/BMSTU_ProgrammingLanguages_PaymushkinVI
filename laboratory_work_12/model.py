from dataclasses import dataclass

TYPES = {"int": int, "float": float, "str": str, "bool": bool}


@dataclass
class Number:
    value: int | float


@dataclass
class Literal:
    value: bool | str


@dataclass
class Variable:
    name: str


@dataclass
class BinOp:
    op: str
    left: object
    right: object


@dataclass
class UnaryMinus:
    operand: object


@dataclass
class TypeCheck:
    expression: object
    expected: str


@dataclass
class Assign:
    name: str
    expression: object | None
    annotation: str | None = None


@dataclass
class Print:
    expression: object


@dataclass
class If:
    condition: object
    then_body: list
    else_body: list


@dataclass
class While:
    condition: object
    body: list
