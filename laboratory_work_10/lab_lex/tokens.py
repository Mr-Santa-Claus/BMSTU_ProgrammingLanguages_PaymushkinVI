from dataclasses import dataclass

KEYWORDS = set(
    "если иначе пока возврат функция истина ложь программа".split()
)
DOUBLE_OPERATORS = set("== != <= >= += -= && || ++".split())
OPERATORS = set("+-*/%=<>!")
SEPARATORS = set("(){}[],;.:")
ALLOW_CYRILLIC = False
ALLOW_HASH_COMMENT = False


@dataclass
class Token:
    type: str
    value: str
    line: int
    col: int

    def __repr__(self):
        return f"{self.type}({self.value!r}) [{self.line}:{self.col}]"
