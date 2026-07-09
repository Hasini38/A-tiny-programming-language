"""
lexer.py - Tokenizer for the Peb programming language
Converts raw source text into a stream of Tokens.
"""

KEYWORDS = {
    "let", "if", "else", "while", "for", "in", "range",
    "print", "true", "false", "nil", "and", "or", "not",
    "fn", "return",
}


class Token:
    def __init__(self, type_, value, line):
        self.type = type_
        self.value = value
        self.line = line

    def __repr__(self):
        return f"Token({self.type!r}, {self.value!r}, line={self.line})"


class LexError(Exception):
    pass


class Lexer:
    def __init__(self, source: str):
        self.source = source
        self.pos = 0
        self.line = 1
        self.tokens = []

    def error(self, msg):
        raise LexError(f"[line {self.line}] Lexer error: {msg}")

    def peek(self, offset=0):
        idx = self.pos + offset
        if idx >= len(self.source):
            return "\0"
        return self.source[idx]

    def advance(self):
        ch = self.source[self.pos]
        self.pos += 1
        if ch == "\n":
            self.line += 1
        return ch

    def match(self, expected):
        if self.peek() == expected:
            self.advance()
            return True
        return False

    def add(self, type_, value):
        self.tokens.append(Token(type_, value, self.line))

    def tokenize(self):
        while self.pos < len(self.source):
            self.scan_token()
        self.add("EOF", None)
        return self.tokens

    def scan_token(self):
        ch = self.advance()

        if ch in " \t\r\n":
            return

        if ch == "#":
            while self.peek() != "\n" and self.peek() != "\0":
                self.advance()
            return

        if ch == '"':
            self.string()
            return

        if ch.isdigit():
            self.number(ch)
            return

        if ch.isalpha() or ch == "_":
            self.identifier(ch)
            return

        simple = {
            "(": "LPAREN", ")": "RPAREN",
            "{": "LBRACE", "}": "RBRACE",
            ",": "COMMA",
            "+": "PLUS", "-": "MINUS", "*": "STAR",
            "/": "SLASH", "%": "PERCENT",
        }

        if ch == "=":
            if self.match("="):
                self.add("EQEQ", "==")
            else:
                self.add("EQUALS", "=")
            return
        if ch == "!":
            if self.match("="):
                self.add("BANGEQ", "!=")
                return
            self.error(f"Unexpected character '!'")
        if ch == "<":
            self.add("LTEQ" if self.match("=") else "LT", None)
            return
        if ch == ">":
            self.add("GTEQ" if self.match("=") else "GT", None)
            return

        if ch in simple:
            self.add(simple[ch], ch)
            return

        self.error(f"Unexpected character {ch!r}")

    def string(self):
        start_line = self.line
        chars = []
        while self.peek() != '"':
            if self.peek() == "\0":
                self.error("Unterminated string")
            c = self.advance()
            if c == "\\":
                nxt = self.advance()
                escapes = {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}
                chars.append(escapes.get(nxt, nxt))
            else:
                chars.append(c)
        self.advance()  # closing quote
        self.tokens.append(Token("STRING", "".join(chars), start_line))

    def number(self, first):
        chars = [first]
        while self.peek().isdigit():
            chars.append(self.advance())
        is_float = False
        if self.peek() == "." and self.peek(1).isdigit():
            is_float = True
            chars.append(self.advance())
            while self.peek().isdigit():
                chars.append(self.advance())
        text = "".join(chars)
        value = float(text) if is_float else int(text)
        self.add("NUMBER", value)

    def identifier(self, first):
        chars = [first]
        while self.peek().isalnum() or self.peek() == "_":
            chars.append(self.advance())
        text = "".join(chars)
        if text in KEYWORDS:
            self.add(text.upper(), text)
        else:
            self.add("IDENT", text)


if __name__ == "__main__":
    src = 'let x = 5\nif x < 10 { print("hi") }'
    for t in Lexer(src).tokenize():
        print(t)
