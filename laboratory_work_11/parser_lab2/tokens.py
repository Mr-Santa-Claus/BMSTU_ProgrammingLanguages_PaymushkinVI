from dataclasses import dataclass

KEYWORDS = set(
    "если иначе пока возврат функция истина ложь программа".split()
)
KEYWORDS.update("печать целое цел вещ вещественное строка".split())
DOUBLE_OPERATORS = set("== != <= >= += -= && || ++".split())
OPERATORS = set("+-*/%=<>!")
SEPARATORS = set("(){}[],;.:")
ALLOW_CYRILLIC = True
ALLOW_HASH_COMMENT = True


@dataclass
class Token:
    kind: str
    value: str
    line: int
    col: int

    def __repr__(self):
        return f"{self.kind}({self.value!r}) [{self.line}:{self.col}]"
