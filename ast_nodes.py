"""
ast_nodes.py - AST node classes for the Peb programming language.
Simple data-holder classes; the interpreter dispatches on type(node).__name__.
"""


class Node:
    pass


# ---- Expressions ----

class NumberLit(Node):
    def __init__(self, value):
        self.value = value


class StringLit(Node):
    def __init__(self, value):
        self.value = value


class BoolLit(Node):
    def __init__(self, value):
        self.value = value


class NilLit(Node):
    pass


class Var(Node):
    def __init__(self, name):
        self.name = name


class Unary(Node):
    def __init__(self, op, right):
        self.op = op
        self.right = right


class Binary(Node):
    def __init__(self, left, op, right):
        self.left = left
        self.op = op
        self.right = right


class Logical(Node):
    def __init__(self, left, op, right):
        self.left = left
        self.op = op
        self.right = right


class Call(Node):
    def __init__(self, callee, args):
        self.callee = callee
        self.args = args


# ---- Statements ----

class LetStmt(Node):
    def __init__(self, name, value):
        self.name = name
        self.value = value


class AssignStmt(Node):
    def __init__(self, name, value):
        self.name = name
        self.value = value


class PrintStmt(Node):
    def __init__(self, value):
        self.value = value


class ExprStmt(Node):
    def __init__(self, expr):
        self.expr = expr


class Block(Node):
    def __init__(self, statements):
        self.statements = statements


class IfStmt(Node):
    def __init__(self, branches, else_block):
        # branches: list of (condition, Block) pairs, first one is `if`,
        # rest are `else if`
        self.branches = branches
        self.else_block = else_block


class WhileStmt(Node):
    def __init__(self, condition, body):
        self.condition = condition
        self.body = body


class ForStmt(Node):
    def __init__(self, var_name, start, end, body):
        self.var_name = var_name
        self.start = start
        self.end = end
        self.body = body


class FnDecl(Node):
    def __init__(self, name, params, body):
        self.name = name
        self.params = params
        self.body = body


class ReturnStmt(Node):
    def __init__(self, value):
        self.value = value


class Program(Node):
    def __init__(self, statements):
        self.statements = statements
