from tokens import (
    ALLOW_CYRILLIC, ALLOW_HASH_COMMENT, DOUBLE_OPERATORS, KEYWORDS,
    OPERATORS, SEPARATORS, Token,
)


class LexError(Exception):
    def __init__(self, msg, line, col):
        super().__init__(msg)
        self.msg, self.line, self.col = msg, line, col

    def where(self):
        return f"[{self.line}:{self.col}]"

    def __str__(self):
        return f"LexError {self.where()}: {self.msg}"


def is_digit(char):
    return "0" <= char <= "9"


def name_start(char):
    return char.isalpha() or char == "_"


class Lexer:
    def __init__(self, source):
        self.source = source
        self.position = 0
        self.line = self.col = 1

    def advance(self):
        char = self.source[self.position]
        self.position += 1
        if char == "\n":
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return char

    def peek(self, offset=0):
        index = self.position + offset
        return self.source[index:index + 1]

    def tokenize(self):
        tokens = []
        while self.peek():
            char = self.peek()
            pair = char + self.peek(1)
            if char.isspace():
                self.advance()
            elif pair == "//" or (ALLOW_HASH_COMMENT and char == "#"):
                self.skip_line_comment()
            elif pair == "/*":
                self.skip_block_comment()
            elif is_digit(char):
                tokens.append(self.read_number())
            elif char in ("$", "@"):
                tokens.append(self.read_identifier(prefixed=True))
            elif name_start(char):
                tokens.append(self.read_identifier())
            elif char == '"':
                tokens.append(self.read_string())
            elif pair in DOUBLE_OPERATORS or char in OPERATORS or char in SEPARATORS:
                tokens.append(self.read_operator())
            else:
                raise LexError(
                    f"недопустимый символ {char!r}", self.line, self.col
                )
        tokens.append(Token("EOF", "", self.line, self.col))
        return tokens

    def skip_line_comment(self):
        while self.peek() not in ("", "\n"):
            self.advance()

    def skip_block_comment(self):
        line, col = self.line, self.col
        self.advance()
        self.advance()
        while self.peek() and self.peek() + self.peek(1) != "*/":
            self.advance()
        if not self.peek():
            raise LexError("незакрытый блочный комментарий", line, col)
        self.advance()
        self.advance()

    def read_operator(self):
        line, col = self.line, self.col
        one = self.advance()
        two = one + self.peek()
        if two in DOUBLE_OPERATORS:
            self.advance()
            return Token("OP", two, line, col)
        kind = "SEP" if one in SEPARATORS else "OP"
        return Token(kind, one, line, col)

    def read_number(self):
        start, line, col = self.position, self.line, self.col
        prefix = (self.peek() + self.peek(1)).lower()
        kind = "INT"
        if prefix in ("0x", "0b"):
            self.advance()
            self.advance()
            digits = "0123456789abcdefABCDEF" if prefix == "0x" else "01"
            if not self.peek() or self.peek() not in digits:
                raise LexError("после префикса ожидаются цифры", line, col)
            while self.peek() and self.peek() in digits:
                self.advance()
            if is_digit(self.peek()):
                raise LexError(
                    "цифра вне основания системы счисления",
                    self.line, self.col,
                )
            kind = "HEX" if prefix == "0x" else "BIN"
        else:
            while is_digit(self.peek()):
                self.advance()
            if self.peek() == "." and is_digit(self.peek(1)):
                kind = "FLOAT"
                self.advance()
                while is_digit(self.peek()):
                    self.advance()
            if self.peek() in ("e", "E"):
                kind = "FLOAT"
                self.advance()
                if self.peek() in ("+", "-"):
                    self.advance()
                if not is_digit(self.peek()):
                    raise LexError(
                        "в экспоненте ожидаются цифры", self.line, self.col
                    )
                while is_digit(self.peek()):
                    self.advance()
        return Token(kind, self.source[start:self.position], line, col)

    def read_identifier(self, prefixed=False):
        start, line, col = self.position, self.line, self.col
        if prefixed:
            self.advance()
            if not name_start(self.peek()):
                msg = "после префикса ожидается буква или «_»"
                raise LexError(msg, self.line, self.col)
        while name_start(self.peek()) or is_digit(self.peek()):
            self.advance()
        word = self.source[start:self.position]
        if not prefixed and word in KEYWORDS:
            return Token("KW", word, line, col)
        if word == "конец":
            return Token("ID", word, line, col)
        if not ALLOW_CYRILLIC and not word.isascii():
            raise LexError("в имени допустимы только латинские буквы",
                           line, col)
        return Token("ID", word, line, col)

    def read_string(self):
        line, col = self.line, self.col
        self.advance()
        chars = []
        escapes = {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}
        while self.peek() not in ("", "\n", '"'):
            escape_line, escape_col = self.line, self.col
            char = self.advance()
            if char == "\\":
                escaped = self.peek()
                if escaped not in escapes:
                    msg = "недопустимая escape-последовательность"
                    raise LexError(msg, escape_line, escape_col)
                char = escapes[self.advance()]
            chars.append(char)
        if self.peek() != '"':
            raise LexError("незакрытая строка", line, col)
        self.advance()
        return Token("STR", "".join(chars), line, col)


def tokenize(source):
    return Lexer(source).tokenize()
