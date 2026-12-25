"""TH1, part 1: the lexer (SPEC.md, section 1).

Write this by hand. You may ask the Stage 1 tutor to explain ideas,
but not to write the code. The AI-written version goes in a separate folder.
"""
from dataclasses import dataclass

from .errors import MiniCError

KEYWORDS = {
    "int": "INT", "bool": "BOOL", "void": "VOID",
    "if": "IF", "else": "ELSE", "while": "WHILE",
    "return": "RETURN", "print": "PRINT",
    "true": "TRUE", "false": "FALSE",
}


@dataclass
class Token:
    kind: str      # e.g. "ID", "LE", "EOF"
    text: str      # the lexeme, e.g. "count", "<=", "" for EOF
    line: int      # line on which the token starts (from 1)




def tokenize(src: str) -> list[Token]:
    """Return the tokens of src, ending with an EOF token.

    Raise MiniCError(line, message) on the first lexical error.
    Remember the two rules: maximal munch, then keyword priority.
    """
    tokens = []
    i, line = 0, 1
    # TODO: your lexer here

    while i < len(src):
        c = src[i]

        # Skip whitespace
        if c in " \t\r":
            i += 1

        # Track line numbers
        elif c == "\n":
            line += 1
            i += 1

        # Identify keywords and identifiers
        elif c.isascii() and (c.isalpha() or c == "_"):
            start = i
            while i < len(src) and src[i].isascii() and (src[i].isalnum() or src[i] == "_"):
                i += 1

            text = src[start:i]
            kind = KEYWORDS.get(text, "ID")
            tokens.append(Token(kind, text, line))

        # Identify integer numbers
        elif c.isdigit():
            start = i
            while i < len(src) and src[i].isdigit():
                i += 1

            text = src[start:i]
            tokens.append(Token("NUM", text, line))

        # Division and comments
        elif c == "/":
            if i + 1 < len(src) and src[i + 1] == "/":
                # Single-line comment
                while i < len(src) and src[i] != "\n":
                    i += 1

            elif i + 1 < len(src) and src[i + 1] == "*":
                # Multi-line block comment
                start_line = line
                i += 2

                while i < len(src) and src[i:i + 2] != "*/":
                    if src[i] == "\n":
                        line += 1
                    i += 1

                if i >= len(src):
                    raise MiniCError(start_line, "Unterminated block comment")

                # Skip closing */
                i += 2

            else:
                tokens.append(Token("SLASH", "/", line))
                i += 1

        # Logical AND operator
        elif c == "&":
            if i + 1 < len(src) and src[i + 1] == "&":
                tokens.append(Token("AND", "&&", line))
                i += 2
            else:
                raise MiniCError(line, f"Unexpected character: {c}")

        # Logical OR operator
        elif c == "|":
            if i + 1 < len(src) and src[i + 1] == "|":
                tokens.append(Token("OR", "||", line))
                i += 2
            else:
                raise MiniCError(line, f"Unexpected character: {c}")

        # Operators and punctuation
        elif c in "+-*=;(){}<>!%,":

            if c == "=":
                if i + 1 < len(src) and src[i + 1] == "=":
                    tokens.append(Token("EQ", "==", line))
                    i += 2
                else:
                    tokens.append(Token("ASSIGN", "=", line))
                    i += 1

            elif c == "<":
                if i + 1 < len(src) and src[i + 1] == "=":
                    tokens.append(Token("LE", "<=", line))
                    i += 2
                else:
                    tokens.append(Token("LT", "<", line))
                    i += 1

            elif c == ">":
                if i + 1 < len(src) and src[i + 1] == "=":
                    tokens.append(Token("GE", ">=", line))
                    i += 2
                else:
                    tokens.append(Token("GT", ">", line))
                    i += 1

            elif c == "!":
                if i + 1 < len(src) and src[i + 1] == "=":
                    tokens.append(Token("NE", "!=", line))
                    i += 2
                else:
                    tokens.append(Token("NOT", "!", line))
                    i += 1

            else:
                kind_map = {
                    "+": "PLUS",
                    "-": "MINUS",
                    "*": "STAR",
                    "%": "PERCENT",
                    ";": "SEMI",
                    "(": "LPAREN",
                    ")": "RPAREN",
                    "{": "LBRACE",
                    "}": "RBRACE",
                    ",": "COMMA"
                }

                tokens.append(Token(kind_map[c], c, line))
                i += 1

        # Invalid character
        else:
            raise MiniCError(line, f"Unexpected character: {c}")

    # Add EOF token
    tokens.append(Token("EOF", "", line))

    return tokens

