"""Command line: python ai/main.py (tokens|parse) FILE.mc"""
import importlib.util
import os
import sys

from lexer import MiniCError, tokenize


def load_parser():
    """Load the parser.py beside this file.

    Python 3.9 has its own deprecated 'parser' module, built in on some
    systems, so a plain 'import parser' may pick up the wrong one.
    """
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "parser.py")
    spec = importlib.util.spec_from_file_location("minic_parser", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main(argv) -> int:
    if len(argv) != 2 or argv[0] not in ("tokens", "parse"):
        print("usage: python ai/main.py (tokens|parse) FILE.mc",
              file=sys.stderr)
        return 2
    command, path = argv

    try:
        # latin-1 never fails to decode, so a non-ASCII byte reaches the lexer
        # and is reported with its line. Binary mode keeps newlines unchanged.
        with open(path, "rb") as file:
            source = file.read().decode("latin-1")
    except OSError as problem:
        print(problem, file=sys.stderr)
        return 2

    minic_parser = load_parser()
    sys.setrecursionlimit(20000)  # for deeply nested source
    try:
        tokens = tokenize(source)
        if command == "tokens":
            for token in tokens:
                text = "{} {}".format(token.line, token.kind)
                if token.lexeme:
                    text += " " + token.lexeme
                print(text)
        else:
            print(minic_parser.to_sexpr(minic_parser.parse(tokens)))
    except MiniCError as error:
        print("error: line {}: {}".format(error.line, error.message))
        return 1
    except RecursionError:
        print("error: line 1: program is nested too deeply")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
