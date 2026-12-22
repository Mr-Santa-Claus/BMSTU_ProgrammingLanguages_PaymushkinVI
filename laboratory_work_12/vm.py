from compiler import OPERATIONS
from model import TYPES

BINARY = {opcode: function for opcode, function in OPERATIONS.values()}


def checked(value, expected):
    if type(value) is not TYPES[expected]:
        raise TypeError(
            f"Ожидался тип {expected}, получен {type(value).__name__}."
        )
    return value


def run(compiler, variables=None, output=print):
    stack = []
    initial = variables if variables is not None else {}
    slots = [initial.get(name) for name in compiler.names]
    consts = compiler.consts
    code = compiler.code
    names = list(compiler.names)
    ip = 0

    while 0 <= ip < len(code):
        instruction = code[ip]
        ip += 1
        op, arg = instruction.op, instruction.arg
        try:
            match op:
                case "LOAD_CONST":
                    stack.append(consts[arg])
                case "LOAD_VAR":
                    value = slots[arg]
                    if value is None:
                        raise NameError(
                            f"Переменная {names[arg]!r} не задана."
                        )
                    stack.append(value)
                case "STORE_VAR":
                    slots[arg] = stack.pop()
                case (
                    "ADD"
                    | "SUB"
                    | "MUL"
                    | "DIV"
                    | "EQ"
                    | "NE"
                    | "LT"
                    | "LE"
                    | "GT"
                    | "GE"
                ):
                    right = stack.pop()
                    left = stack.pop()
                    stack.append(BINARY[op](left, right))
                case "UMINUS":
                    stack.append(-stack.pop())
                case "TYPE_CHECK":
                    checked(stack[-1], consts[arg])
                case "JUMP_IF_FALSE":
                    if not stack.pop():
                        ip = arg
                case "JUMP_FWD" | "LOOP":
                    ip = arg
                case "PRINT":
                    output(stack.pop())
                case "HALT":
                    if stack:
                        raise RuntimeError(
                            "После HALT стек должен быть пуст."
                        )
                    result = {
                        name: slots[index]
                        for name, index in compiler.names.items()
                        if slots[index] is not None
                    }
                    if variables is not None:
                        variables.update(result)
                    return result
                case _:
                    raise RuntimeError(f"Неизвестная инструкция: {op}")
        except IndexError as error:
            raise RuntimeError(
                f"Некорректный стек или индекс у инструкции {op}."
            ) from error
    raise RuntimeError("Исполнение завершилось без HALT.")
