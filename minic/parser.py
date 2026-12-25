
"""TH1, part 2: the parser (SPEC.md, section 2).

A recursive-descent parser: one method per grammar rule, choosing what to do
by looking at the next token (and, for assignment, the one after it).
Write this by hand; the AI-written version goes in a separate folder.

Build the tree from tuples (see sexp.py) or from your own classes.
"""
from .errors import MiniCError
from .lexer import Token


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0

    def peek(self, ahead: int = 0) -> Token:
        """The token `ahead` places after the current one (EOF at the end)."""
        return self.tokens[min(self.pos + ahead, len(self.tokens) - 1)]

    def expect(self, kind: str) -> Token:
        """Consume the next token if it is `kind`; otherwise raise an error."""
        tok = self.peek()
        if tok.kind != kind:
            found = "end of input" if tok.kind == "EOF" else repr(tok.text)
            raise MiniCError(tok.line, f"expected {kind}, found {found}")
        self.pos += 1
        return tok

    def program(self):
        """program = { function } EOF ;"""
        # TODO: your parser here, one method per rule
        tree = ["program"]

        while self.peek().kind != "EOF":
            tree.append(self.function())

        return tree

    def function(self):
        """Parse a function with an empty parameter list and body."""

        # Check whether the return type is valid
        if self.peek().kind not in ("INT", "BOOL", "VOID"):
            tok = self.peek()
            raise MiniCError(tok.line, "expected function type")

        # Take the return type
        type_tok = self.expect(self.peek().kind)

        # Take the function name
        name_tok = self.expect("ID")

        self.expect("LPAREN")

        params = ["params"]

        if self.peek().kind != "RPAREN":
            while True:
                if self.peek().kind not in ("INT", "BOOL", "VOID"):
                    tok = self.peek()
                    raise MiniCError(tok.line, "expected parameter type")

                param_type = self.peek()
                self.pos += 1

                param_name = self.expect("ID")

                params.append([
                    "param",
                    param_type.text,
                    param_name.text
                ])

                if self.peek().kind != "COMMA":
                    break

                self.expect("COMMA")

        self.expect("RPAREN")
        body = self.block()

        # Build the function syntax tree
        return [
            "func",
            type_tok.text,
            name_tok.text,
            params,
            body
        ]

    def block(self):
        self.expect("LBRACE")
        tree = ["block"]

        while self.peek().kind not in ("RBRACE", "EOF"):
            tree.append(self.statement())

        self.expect("RBRACE")
        return tree

    def statement(self):
        if self.peek().kind == "LBRACE":
            return self.block()

        # Parse print statement
        if self.peek().kind == "PRINT":
            self.expect("PRINT")
            self.expect("LPAREN")
            value = self.expr()
            self.expect("RPAREN")
            self.expect("SEMI")
            return ["print", value]

        # Parse return statement
        if self.peek().kind == "RETURN":
            self.expect("RETURN")
            tree = ["return"]

            if self.peek().kind != "SEMI":
                tree.append(self.expr())

            self.expect("SEMI")
            return tree

        if self.peek().kind == "WHILE":
            self.expect("WHILE")
            self.expect("LPAREN")
            condition = self.expr()
            self.expect("RPAREN")
            body = self.statement()

            return ["while", condition, body]

        if self.peek().kind == "IF":
            self.expect("IF")
            self.expect("LPAREN")
            condition = self.expr()
            self.expect("RPAREN")
            then_part = self.statement()

            tree = ["if", condition, then_part]

            if self.peek().kind == "ELSE":
                self.expect("ELSE")
                tree.append(self.statement())

            return tree

        if self.peek().kind in ("INT", "BOOL", "VOID"):
            type_tok = self.peek()
            self.pos += 1

            name_tok = self.expect("ID")

            tree = ["var", type_tok.text, name_tok.text]

            if self.peek().kind == "ASSIGN":
                self.expect("ASSIGN")
                tree.append(self.expr())

            self.expect("SEMI")
            return tree
        
        value = self.expr()
        self.expect("SEMI")
        return ["expr", value]
    
    def primary(self):
        tok = self.peek()

        if tok.kind == "ID" and self.peek(1).kind == "LPAREN":
            name = self.expect("ID")
            self.expect("LPAREN")

            call = ["call", name.text]

            if self.peek().kind != "RPAREN":
                call.append(self.expr())

                while self.peek().kind == "COMMA":
                    self.expect("COMMA")
                    call.append(self.expr())

            self.expect("RPAREN")
            return call

        if tok.kind in ("NUM", "ID", "TRUE", "FALSE"):
            self.pos += 1
            return tok.text

        if tok.kind == "LPAREN":
            self.expect("LPAREN")
            value = self.expr()
            self.expect("RPAREN")
            return value

        raise MiniCError(tok.line, "expected expression")

    def unary(self):
        if self.peek().kind == "MINUS":
            self.expect("MINUS")
            return ["neg", self.unary()]

        if self.peek().kind == "NOT":
            self.expect("NOT")
            return ["!", self.unary()]

        return self.primary()

    def term(self):
        left = self.unary()

        while self.peek().kind in ("STAR", "SLASH", "PERCENT"):
            op = self.peek()
            self.pos += 1
            right = self.unary()
            left = [op.text, left, right]

        return left

    def additive(self):
        left = self.term()

        while self.peek().kind in ("PLUS", "MINUS"):
            op = self.peek()
            self.pos += 1
            right = self.term()
            left = [op.text, left, right]

        return left

    def relational(self):
        left = self.additive()

        while self.peek().kind in ("LT", "LE", "GT", "GE"):
            op = self.peek()
            self.pos += 1
            right = self.additive()
            left = [op.text, left, right]

        return left

    def equality(self):
        left = self.relational()

        while self.peek().kind in ("EQ", "NE"):
            op = self.peek()
            self.pos += 1
            right = self.relational()
            left = [op.text, left, right]

        return left

    def and_expr(self):
        left = self.equality()

        while self.peek().kind == "AND":
            op = self.peek()
            self.pos += 1
            right = self.equality()
            left = [op.text, left, right]

        return left

    def or_expr(self):
        left = self.and_expr()

        while self.peek().kind == "OR":
            op = self.peek()
            self.pos += 1
            right = self.and_expr()
            left = [op.text, left, right]

        return left

    def expr(self):
        if self.peek().kind == "ID" and self.peek(1).kind == "ASSIGN":
            name = self.expect("ID")
            self.expect("ASSIGN")
            return ["=", name.text, self.expr()]

        return self.or_expr()


def parse(tokens: list[Token]):
    return Parser(tokens).program()
