"""
parser.py - Recursive-descent parser for the Peb programming language.
Converts a token stream (from lexer.py) into an AST (ast_nodes.py).
"""

from ast_nodes import (
    NumberLit, StringLit, BoolLit, NilLit, Var, Unary, Binary, Logical,
    Call, LetStmt, AssignStmt, PrintStmt, ExprStmt, Block, IfStmt,
    WhileStmt, ForStmt, FnDecl, ReturnStmt, Program,
)


class ParseError(Exception):
    pass


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    # ---- token helpers ----

    def peek(self):
        return self.tokens[self.pos]

    def previous(self):
        return self.tokens[self.pos - 1]

    def at_end(self):
        return self.peek().type == "EOF"

    def check(self, type_):
        return not self.at_end() and self.peek().type == type_

    def advance(self):
        if not self.at_end():
            self.pos += 1
        return self.previous()

    def match(self, *types):
        if self.peek().type in types:
            return self.advance()
        return None

    def expect(self, type_, msg):
        if self.check(type_):
            return self.advance()
        tok = self.peek()
        raise ParseError(f"[line {tok.line}] {msg} (got {tok.type})")

    # ---- entry point ----

    def parse(self):
        statements = []
        while not self.at_end():
            statements.append(self.statement())
        return Program(statements)

    # ---- statements ----

    def statement(self):
        if self.match("LET"):
            return self.let_stmt()
        if self.match("IF"):
            return self.if_stmt()
        if self.match("WHILE"):
            return self.while_stmt()
        if self.match("FOR"):
            return self.for_stmt()
        if self.match("PRINT"):
            return self.print_stmt()
        if self.match("FN"):
            return self.fn_decl()
        if self.match("RETURN"):
            return self.return_stmt()
        if self.check("LBRACE"):
            return self.block()
        if self.check("IDENT") and self.tokens[self.pos + 1].type == "EQUALS":
            return self.assign_stmt()
        return self.expr_stmt()

    def let_stmt(self):
        name = self.expect("IDENT", "Expected variable name after 'let'").value
        self.expect("EQUALS", "Expected '=' after variable name")
        value = self.expression()
        return LetStmt(name, value)

    def assign_stmt(self):
        name = self.expect("IDENT", "Expected identifier").value
        self.expect("EQUALS", "Expected '=' in assignment")
        value = self.expression()
        return AssignStmt(name, value)

    def print_stmt(self):
        self.expect("LPAREN", "Expected '(' after 'print'")
        value = self.expression()
        self.expect("RPAREN", "Expected ')' after print argument")
        return PrintStmt(value)

    def block(self):
        self.expect("LBRACE", "Expected '{'")
        statements = []
        while not self.check("RBRACE") and not self.at_end():
            statements.append(self.statement())
        self.expect("RBRACE", "Expected '}' to close block")
        return Block(statements)

    def if_stmt(self):
        condition = self.expression()
        then_block = self.block()
        branches = [(condition, then_block)]
        else_block = None
        while self.match("ELSE"):
            if self.match("IF"):
                cond = self.expression()
                blk = self.block()
                branches.append((cond, blk))
            else:
                else_block = self.block()
                break
        return IfStmt(branches, else_block)

    def while_stmt(self):
        condition = self.expression()
        body = self.block()
        return WhileStmt(condition, body)

    def for_stmt(self):
        var_name = self.expect("IDENT", "Expected loop variable name").value
        self.expect("IN", "Expected 'in' after loop variable")
        self.expect("RANGE", "Expected 'range' in for loop")
        self.expect("LPAREN", "Expected '(' after 'range'")
        start = self.expression()
        self.expect("COMMA", "Expected ',' between range bounds")
        end = self.expression()
        self.expect("RPAREN", "Expected ')' after range bounds")
        body = self.block()
        return ForStmt(var_name, start, end, body)

    def fn_decl(self):
        name = self.expect("IDENT", "Expected function name").value
        self.expect("LPAREN", "Expected '(' after function name")
        params = []
        if not self.check("RPAREN"):
            params.append(self.expect("IDENT", "Expected parameter name").value)
            while self.match("COMMA"):
                params.append(self.expect("IDENT", "Expected parameter name").value)
        self.expect("RPAREN", "Expected ')' after parameters")
        body = self.block()
        return FnDecl(name, params, body)

    def return_stmt(self):
        value = None
        if not self.check("RBRACE"):
            value = self.expression()
        return ReturnStmt(value)

    def expr_stmt(self):
        expr = self.expression()
        return ExprStmt(expr)

    # ---- expressions (precedence climbing) ----

    def expression(self):
        return self.logic_or()

    def logic_or(self):
        expr = self.logic_and()
        while self.match("OR"):
            op = self.previous().value
            right = self.logic_and()
            expr = Logical(expr, op, right)
        return expr

    def logic_and(self):
        expr = self.equality()
        while self.match("AND"):
            op = self.previous().value
            right = self.equality()
            expr = Logical(expr, op, right)
        return expr

    def equality(self):
        expr = self.comparison()
        while self.check("EQEQ") or self.check("BANGEQ"):
            op = self.advance().type
            right = self.comparison()
            expr = Binary(expr, op, right)
        return expr

    def comparison(self):
        expr = self.term()
        while self.check("LT") or self.check("GT") or self.check("LTEQ") or self.check("GTEQ"):
            op = self.advance().type
            right = self.term()
            expr = Binary(expr, op, right)
        return expr

    def term(self):
        expr = self.factor()
        while self.check("PLUS") or self.check("MINUS"):
            op = self.advance().type
            right = self.factor()
            expr = Binary(expr, op, right)
        return expr

    def factor(self):
        expr = self.unary()
        while self.check("STAR") or self.check("SLASH") or self.check("PERCENT"):
            op = self.advance().type
            right = self.unary()
            expr = Binary(expr, op, right)
        return expr

    def unary(self):
        if self.check("NOT") or self.check("MINUS"):
            op = self.advance().type
            right = self.unary()
            return Unary(op, right)
        return self.call_expr()

    def call_expr(self):
        expr = self.primary()
        while self.check("LPAREN") and isinstance(expr, Var):
            self.advance()
            args = []
            if not self.check("RPAREN"):
                args.append(self.expression())
                while self.match("COMMA"):
                    args.append(self.expression())
            self.expect("RPAREN", "Expected ')' after arguments")
            expr = Call(expr, args)
        return expr

    def primary(self):
        if self.match("NUMBER"):
            return NumberLit(self.previous().value)
        if self.match("STRING"):
            return StringLit(self.previous().value)
        if self.match("TRUE"):
            return BoolLit(True)
        if self.match("FALSE"):
            return BoolLit(False)
        if self.match("NIL"):
            return NilLit()
        if self.match("IDENT"):
            return Var(self.previous().value)
        if self.match("LPAREN"):
            expr = self.expression()
            self.expect("RPAREN", "Expected ')' after expression")
            return expr
        tok = self.peek()
        raise ParseError(f"[line {tok.line}] Unexpected token {tok.type}")
