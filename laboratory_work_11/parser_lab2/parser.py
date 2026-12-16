from ast_nodes import (
    БинОп, Блок, Возврат, Если, Имя, Объявл, Печать, Пока, Присв,
    Программа, Строка, УнОп, Число,
)

TYPES = {"целое", "цел", "вещ", "вещественное", "строка"}
ASSIGNMENTS = {"=", "+=", "-="}


class ParseError(Exception):
    def __init__(self, msg, token):
        super().__init__(msg)
        self.msg = msg
        self.line, self.col = token.line, token.col

    def where(self):
        return f"[{self.line}:{self.col}]"

    def __str__(self):
        return f"ParseError {self.where()}: {self.msg}"


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0

    def peek(self, offset=0):
        index = min(self.position + offset, len(self.tokens) - 1)
        return self.tokens[index]

    def next(self):
        token = self.peek()
        if token.kind != "EOF":
            self.position += 1
        return token

    def match(self, kind, value=None):
        token = self.peek()
        if token.kind == kind and (value is None or token.value == value):
            return self.next()
        return None

    def expect(self, kind, value=None):
        token = self.match(kind, value)
        if token is None:
            wanted = value if value is not None else kind
            actual = self.peek()
            raise ParseError(
                f"ожидалось {wanted!r}, получено {actual.value!r}", actual
            )
        return token

    def parse_program(self):
        self.expect("KW", "программа")
        name = self.expect("ID").value
        block = self.parse_block()
        token = self.peek()
        if token.kind not in ("KW", "ID") or token.value != "конец":
            raise ParseError("ожидалось 'конец'", token)
        self.next()
        self.expect("EOF")
        return Программа(name=name, body=block.body)

    def parse_statements(self):
        statements = []
        token = self.peek()
        while token.kind != "EOF" and (token.kind, token.value) != ("SEP", "}"):
            statements.append(self.parse_statement())
            token = self.peek()
        return statements

    def parse_statement(self):
        token = self.peek()
        if token.kind == "KW":
            if token.value == "если":
                return self.parse_if()
            if token.value == "пока":
                return self.parse_while()
            if token.value == "печать":
                return self.parse_print()
            if token.value == "возврат":
                return self.parse_return()
        if token.kind == "SEP" and token.value == "{":
            return self.parse_block()
        if token.kind == "ID":
            if self.peek(1).kind == "SEP" and self.peek(1).value == ":":
                return self.parse_decl()
            return self.parse_assign()
        raise ParseError(f"неожиданный токен {token.value!r}", token)

    def parse_block(self):
        self.expect("SEP", "{")
        body = self.parse_statements()
        self.expect("SEP", "}")
        return Блок(body=body)

    def parse_decl(self):
        name = self.expect("ID").value
        self.expect("SEP", ":")
        token = self.peek()
        if token.kind != "KW" or token.value not in TYPES:
            raise ParseError("ожидался тип", token)
        typ = self.next().value
        init = self.parse_expression() if self.match("OP", "=") else None
        self.expect("SEP", ";")
        return Объявл(name=name, typ=typ, init=init)

    def parse_assign(self):
        name = self.expect("ID").value
        token = self.peek()
        if token.kind != "OP" or token.value not in ASSIGNMENTS:
            raise ParseError("ожидался оператор присваивания", token)
        op = self.next().value
        expr = self.parse_expression()
        self.expect("SEP", ";")
        return Присв(name=name, op=op, expr=expr)

    def parse_if(self):
        self.expect("KW", "если")
        cond = self.parse_expression()
        then = self.parse_block().body
        els = self.parse_block().body if self.match("KW", "иначе") else None
        return Если(cond=cond, then=then, els=els)

    def parse_while(self):
        self.expect("KW", "пока")
        cond = self.parse_expression()
        return Пока(cond=cond, body=self.parse_block().body)

    def parse_print(self):
        self.expect("KW", "печать")
        args = []
        if self.match("SEP", "("):
            args = self.parse_expressions()
            self.expect("SEP", ")")
        self.expect("SEP", ";")
        return Печать(args=args)

    def parse_expressions(self):
        args = [self.parse_expression()]
        while self.match("SEP", ","):
            args.append(self.parse_expression())
        return args

    def parse_return(self):
        self.expect("KW", "возврат")
        if self.match("SEP", ";"):
            return Возврат(expr=None)
        expr = self.parse_expression()
        self.expect("SEP", ";")
        return Возврат(expr=expr)

    def parse_expression(self):
        return self.parse_or()

    def parse_or(self):
        node = self.parse_and()
        operators = ("||",)
        while self.peek().kind == "OP" and self.peek().value in operators:
            op = self.next().value
            node = БинОп(op=op, l=node, r=self.parse_and())
        return node

    def parse_and(self):
        node = self.parse_cmp()
        operators = ("&&",)
        while self.peek().kind == "OP" and self.peek().value in operators:
            op = self.next().value
            node = БинОп(op=op, l=node, r=self.parse_cmp())
        return node

    def parse_cmp(self):
        node = self.parse_sum()
        operators = ("==", "!=", "<", ">", "<=", ">=")
        while self.peek().kind == "OP" and self.peek().value in operators:
            op = self.next().value
            node = БинОп(op=op, l=node, r=self.parse_sum())
        return node

    def parse_sum(self):
        node = self.parse_term()
        operators = ("+", "-")
        while self.peek().kind == "OP" and self.peek().value in operators:
            op = self.next().value
            node = БинОп(op=op, l=node, r=self.parse_term())
        return node

    def parse_term(self):
        node = self.parse_unary()
        operators = ("*", "/", "%")
        while self.peek().kind == "OP" and self.peek().value in operators:
            op = self.next().value
            node = БинОп(op=op, l=node, r=self.parse_unary())
        return node

    def parse_unary(self):
        token = self.peek()
        if token.kind == "OP" and token.value in ("!", "-", "+"):
            op = self.next().value
            return УнОп(op=op, operand=self.parse_unary())
        return self.parse_primary()

    def parse_primary(self):
        token = self.peek()
        if token.kind in ("INT", "HEX", "BIN"):
            self.next()
            base = {"INT": 10, "HEX": 16, "BIN": 2}[token.kind]
            return Число(value=int(token.value, base))
        if token.kind == "FLOAT":
            return Число(value=float(self.next().value))
        if token.kind == "STR":
            return Строка(value=self.next().value)
        if token.kind == "ID":
            return Имя(name=self.next().value)
        if self.match("SEP", "("):
            value = self.parse_expression()
            self.expect("SEP", ")")
            return value
        raise ParseError("ожидалось выражение", token)
