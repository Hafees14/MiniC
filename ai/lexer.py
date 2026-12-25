"""Hand-written lexer for MiniC (SPEC.md section 1)."""
from typing import List, NamedTuple


class MiniCError(Exception):
    """A lexical or syntax error on a given source line."""

    def __init__(self, line: int, message: str) -> None:
        super().__init__(message)
        self.line = line
        self.message = message


class Token(NamedTuple):
    line: int
    kind: str
    lexeme: str


KEYWORDS = {
    word: word.upper()
    for word in ("int", "bool", "void", "if", "else", "while",
                 "return", "print", "true", "false")
}

# Two-character symbols are tried first (maximal munch).
TWO_CHAR = {
    "<=": "LE", ">=": "GE", "==": "EQ", "!=": "NE", "&&": "AND", "||": "OR",
}
ONE_CHAR = {
    "+": "PLUS", "-": "MINUS", "*": "STAR", "/": "SLASH", "%": "PERCENT",
    "<": "LT", ">": "GT", "!": "NOT", "=": "ASSIGN",
    "(": "LPAREN", ")": "RPAREN", "{": "LBRACE", "}": "RBRACE",
    ";": "SEMI", ",": "COMMA",
}

# Explicit ASCII sets: str.isalpha() and str.isdigit() also accept non-ASCII.
DIGITS = frozenset("0123456789")
ID_START = frozenset("abcdefghijklmnopqrstuvwxyz"
                     "ABCDEFGHIJKLMNOPQRSTUVWXYZ_")
ID_CHARS = ID_START | DIGITS
WHITESPACE = frozenset(" \t\r\n")


def tokenize(source: str) -> List[Token]:
    """Return all tokens, ending with EOF. Raise MiniCError on bad input."""
    tokens: List[Token] = []
    pos, line, end = 0, 1, len(source)

    while pos < end:
        char = source[pos]
        pair = source[pos:pos + 2]

        if char in WHITESPACE:
            if char == "\n":
                line += 1
            pos += 1
        elif pair == "//":
            newline = source.find("\n", pos)
            pos = end if newline == -1 else newline
        elif pair == "/*":
            close = source.find("*/", pos + 2)
            if close == -1:
                raise MiniCError(line, "unterminated block comment")
            line += source.count("\n", pos, close)
            pos = close + 2
        elif char in ID_START:
            start = pos
            while pos < end and source[pos] in ID_CHARS:
                pos += 1
            word = source[start:pos]
            tokens.append(Token(line, KEYWORDS.get(word, "ID"), word))
        elif char in DIGITS:
            start = pos
            while pos < end and source[pos] in DIGITS:
                pos += 1
            tokens.append(Token(line, "NUM", source[start:pos]))
        elif pair in TWO_CHAR:
            tokens.append(Token(line, TWO_CHAR[pair], pair))
            pos += 2
        elif char in ONE_CHAR:
            tokens.append(Token(line, ONE_CHAR[char], char))
            pos += 1
        else:
            raise MiniCError(line, "unexpected character " + ascii(char))

    tokens.append(Token(line, "EOF", ""))
    return tokens
