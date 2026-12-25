"""Recursive-descent parser for MiniC (SPEC.md section 2).

A tree node is either a string (a leaf) or a list whose items are nodes.
["+", "1", "x"] prints as (+ 1 x).
"""
from typing import List, Union

from lexer import MiniCError, Token

Node = Union[str, list]

TYPES = ("INT", "BOOL", "VOID")

# Left-associative binary operators, lowest precedence first.
LEVELS = (
    ("OR",),
    ("AND",),
    ("EQ", "NE"),
    ("LT", "LE", "GT", "GE"),
    ("PLUS", "MINUS"),
    ("STAR", "SLASH", "PERCENT"),
)


class Parser:
    def __init__(self, tokens: List[Token]) -> None:
        self.tokens = tokens
        self.pos = 0

    # ----- token helpers -----

    def peek(self, ahead: int = 0) -> Token:
        return self.tokens[min(self.pos + ahead, len(self.tokens) - 1)]

    def advance(self) -> Token:
        token = self.peek()
        self.pos += 1
        return token

    def match(self, kind: str) -> bool:
        if self.peek().kind == kind:
            self.pos += 1
            return True
        return False

    def error(self, expected: str) -> MiniCError:
        token = self.peek()
        found = repr(token.lexeme) if token.lexeme else "end of input"
        return MiniCError(token.line,
                          "expected {}, found {}".format(expected, found))

    def expect(self, kind: str, expected: str) -> Token:
        if self.peek().kind != kind:
            raise self.error(expected)
        return self.advance()

    # ----- declarations -----

    def program(self) -> Node:
        node = ["program"]
        while self.peek().kind != "EOF":
            node.append(self.function())
        return node

    def type_name(self) -> str:
        if self.peek().kind not in TYPES:
            raise self.error("a type")
        return self.advance().lexeme

    def function(self) -> Node:
        return_type = self.type_name()
        name = self.expect("ID", "a function name").lexeme
        self.expect("LPAREN", "'('")
        params = ["params"]
        if self.peek().kind != "RPAREN":
            params.append(self.param())
            while self.match("COMMA"):
                params.append(self.param())
        self.expect("RPAREN", "')'")
        return ["func", return_type, name, params, self.block()]

    def param(self) -> Node:
        param_type = self.type_name()
        name = self.expect("ID", "a parameter name").lexeme
        return ["param", param_type, name]

    # ----- statements -----

    def block(self) -> Node:
        self.expect("LBRACE", "'{'")
        node = ["block"]
        while self.peek().kind not in ("RBRACE", "EOF"):
            node.append(self.statement())
        self.expect("RBRACE", "'}'")
        return node

    def statement(self) -> Node:
        kind = self.peek().kind
        if kind in TYPES:
            return self.var_decl()
        if kind == "LBRACE":
            return self.block()
        if self.match("IF"):
            node = ["if", self.condition(), self.statement()]
            # Taking 'else' here binds it to the nearest open 'if'.
            if self.match("ELSE"):
                node.append(self.statement())
            return node
        if self.match("WHILE"):
            return ["while", self.condition(), self.statement()]
        if self.match("RETURN"):
            node = ["return"]
            if self.peek().kind != "SEMI":
                node.append(self.expression())
        elif self.match("PRINT"):
            node = ["print", self.condition()]
        else:
            node = ["expr", self.expression()]
        self.expect("SEMI", "';'")
        return node

    def condition(self) -> Node:
        """A parenthesised expression, as used by if, while and print."""
        self.expect("LPAREN", "'('")
        node = self.expression()
        self.expect("RPAREN", "')'")
        return node

    def var_decl(self) -> Node:
        var_type = self.type_name()
        node = ["var", var_type, self.expect("ID", "a variable name").lexeme]
        if self.match("ASSIGN"):
            node.append(self.expression())
        self.expect("SEMI", "';'")
        return node

    # ----- expressions -----

    def expression(self) -> Node:
        # Two tokens of lookahead identify an assignment.
        if self.peek().kind == "ID" and self.peek(1).kind == "ASSIGN":
            name = self.advance().lexeme
            self.advance()
            return ["=", name, self.expression()]  # right-associative
        return self.binary(0)

    def binary(self, level: int) -> Node:
        if level == len(LEVELS):
            return self.unary()
        node = self.binary(level + 1)
        while self.peek().kind in LEVELS[level]:
            operator = self.advance().lexeme
            node = [operator, node, self.binary(level + 1)]
        return node

    def unary(self) -> Node:
        if self.match("MINUS"):
            return ["neg", self.unary()]
        if self.match("NOT"):
            return ["!", self.unary()]
        return self.primary()

    def primary(self) -> Node:
        kind = self.peek().kind
        if kind in ("NUM", "TRUE", "FALSE"):
            return self.advance().lexeme
        if kind == "ID":
            name = self.advance().lexeme
            if not self.match("LPAREN"):
                return name
            node = ["call", name]
            if self.peek().kind != "RPAREN":
                node.append(self.expression())
                while self.match("COMMA"):
                    node.append(self.expression())
            self.expect("RPAREN", "')'")
            return node
        if kind == "LPAREN":
            return self.condition()
        raise self.error("an expression")


def parse(tokens: List[Token]) -> Node:
    return Parser(tokens).program()


def to_sexpr(tree: Node) -> str:
    """Format a tree as an S-expression.

    Uses an explicit stack, so a long chain such as 1+1+...+1 (a very deep
    tree) cannot overflow Python's call stack.
    """
    CLOSE = object()
    parts: List[str] = []
    stack: list = [tree]
    while stack:
        item = stack.pop()
        if item is CLOSE:
            parts.append(")")
            continue
        if parts:
            parts.append(" ")
        if isinstance(item, str):
            parts.append(item)
        else:
            parts.append("(" + item[0])
            stack.append(CLOSE)
            stack.extend(reversed(item[1:]))
    return "".join(parts)
