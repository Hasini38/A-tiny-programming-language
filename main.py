#!/usr/bin/env python3
"""
main.py - CLI entry point for the Peb programming language.

Usage:
    python main.py path/to/program.peb
"""

import sys

from lexer import Lexer, LexError
from parser import Parser, ParseError
from interpreter import Interpreter, PebRuntimeError


def run(source: str):
    tokens = Lexer(source).tokenize()
    program = Parser(tokens).parse()
    Interpreter().run(program)


def main():
    if len(sys.argv) != 2:
        print("Usage: python main.py <script.peb>")
        sys.exit(1)

    path = sys.argv[1]
    try:
        with open(path, "r") as f:
            source = f.read()
    except FileNotFoundError:
        print(f"Error: file not found: {path}")
        sys.exit(1)

    try:
        run(source)
    except LexError as e:
        print(f"Lex error: {e}")
        sys.exit(1)
    except ParseError as e:
        print(f"Parse error: {e}")
        sys.exit(1)
    except PebRuntimeError as e:
        print(f"Runtime error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
