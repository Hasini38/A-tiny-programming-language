"""
interpreter.py - Tree-walking interpreter for the Peb programming language.
Evaluates an AST (produced by parser.py) against an Environment.
"""

from ast_nodes import (
    NumberLit, StringLit, BoolLit, NilLit, Var, Unary, Binary, Logical,
    Call, LetStmt, AssignStmt, PrintStmt, ExprStmt, Block, IfStmt,
    WhileStmt, ForStmt, FnDecl, ReturnStmt, Program,
)
from environment import Environment, PebNameError


class PebRuntimeError(Exception):
    pass


class ReturnSignal(Exception):
    """Used internally to unwind the stack on `return`."""
    def __init__(self, value):
        self.value = value


class PebFunction:
    """A user-defined function (closure over its defining environment)."""
    def __init__(self, decl, closure):
        self.decl = decl
        self.closure = closure

    def call(self, interpreter, args):
        env = Environment(self.closure)
        for param, arg in zip(self.decl.params, args):
            env.define(param, arg)
        try:
            interpreter.exec_block(self.decl.body, env)
        except ReturnSignal as r:
            return r.value
        return None

    def __repr__(self):
        return f"<fn {self.decl.name}>"


class Interpreter:
    def __init__(self):
        self.globals = Environment()

    def run(self, program: Program):
        for stmt in program.statements:
            self.execute(stmt, self.globals)

    # ---- statement execution ----

    def execute(self, node, env):
        method = getattr(self, f"exec_{type(node).__name__}", None)
        if method is None:
            raise PebRuntimeError(f"No executor for statement {type(node).__name__}")
        return method(node, env)

    def exec_LetStmt(self, node, env):
        value = self.evaluate(node.value, env)
        env.define(node.name, value)

    def exec_AssignStmt(self, node, env):
        value = self.evaluate(node.value, env)
        env.assign(node.name, value)

    def exec_PrintStmt(self, node, env):
        value = self.evaluate(node.value, env)
        print(self.stringify(value))

    def exec_ExprStmt(self, node, env):
        self.evaluate(node.expr, env)

    def exec_Block(self, node, env):
        self.exec_block(node, Environment(env))

    def exec_block(self, block, env):
        for stmt in block.statements:
            self.execute(stmt, env)

    def exec_IfStmt(self, node, env):
        for condition, block in node.branches:
            if self.truthy(self.evaluate(condition, env)):
                self.exec_block(block, Environment(env))
                return
        if node.else_block is not None:
            self.exec_block(node.else_block, Environment(env))

    def exec_WhileStmt(self, node, env):
        while self.truthy(self.evaluate(node.condition, env)):
            self.exec_block(node.body, Environment(env))

    def exec_ForStmt(self, node, env):
        start = self.evaluate(node.start, env)
        end = self.evaluate(node.end, env)
        i = start
        while i < end:
            loop_env = Environment(env)
            loop_env.define(node.var_name, i)
            self.exec_block(node.body, loop_env)
            i += 1

    def exec_FnDecl(self, node, env):
        fn = PebFunction(node, env)
        env.define(node.name, fn)

    def exec_ReturnStmt(self, node, env):
        value = self.evaluate(node.value, env) if node.value is not None else None
        raise ReturnSignal(value)

    # ---- expression evaluation ----

    def evaluate(self, node, env):
        method = getattr(self, f"eval_{type(node).__name__}", None)
        if method is None:
            raise PebRuntimeError(f"No evaluator for expression {type(node).__name__}")
        return method(node, env)

    def eval_NumberLit(self, node, env):
        return node.value

    def eval_StringLit(self, node, env):
        return node.value

    def eval_BoolLit(self, node, env):
        return node.value

    def eval_NilLit(self, node, env):
        return None

    def eval_Var(self, node, env):
        try:
            return env.get(node.name)
        except PebNameError as e:
            raise PebRuntimeError(str(e))

    def eval_Unary(self, node, env):
        right = self.evaluate(node.right, env)
        if node.op == "MINUS":
            self.check_number(right, "-")
            return -right
        if node.op == "NOT":
            return not self.truthy(right)
        raise PebRuntimeError(f"Unknown unary operator {node.op}")

    def eval_Logical(self, node, env):
        left = self.evaluate(node.left, env)
        if node.op == "or":
            if self.truthy(left):
                return left
            return self.evaluate(node.right, env)
        else:  # and
            if not self.truthy(left):
                return left
            return self.evaluate(node.right, env)

    def eval_Binary(self, node, env):
        left = self.evaluate(node.left, env)
        right = self.evaluate(node.right, env)
        op = node.op

        if op == "PLUS":
            if isinstance(left, str) or isinstance(right, str):
                return self.stringify(left) + self.stringify(right)
            self.check_numbers(left, right, "+")
            return left + right
        if op == "MINUS":
            self.check_numbers(left, right, "-")
            return left - right
        if op == "STAR":
            self.check_numbers(left, right, "*")
            return left * right
        if op == "SLASH":
            self.check_numbers(left, right, "/")
            if right == 0:
                raise PebRuntimeError("Division by zero")
            result = left / right
            if isinstance(left, int) and isinstance(right, int) and left % right == 0:
                return left // right
            return result
        if op == "PERCENT":
            self.check_numbers(left, right, "%")
            return left % right
        if op == "EQEQ":
            return left == right
        if op == "BANGEQ":
            return left != right
        if op == "LT":
            return left < right
        if op == "GT":
            return left > right
        if op == "LTEQ":
            return left <= right
        if op == "GTEQ":
            return left >= right

        raise PebRuntimeError(f"Unknown binary operator {op}")

    def eval_Call(self, node, env):
        callee = self.evaluate(node.callee, env)
        args = [self.evaluate(a, env) for a in node.args]
        if isinstance(callee, PebFunction):
            return callee.call(self, args)
        raise PebRuntimeError(f"'{node.callee.name}' is not callable")

    # ---- helpers ----

    def truthy(self, value):
        if value is None or value is False:
            return False
        return True

    def check_number(self, value, op):
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise PebRuntimeError(f"Operand of '{op}' must be a number")

    def check_numbers(self, a, b, op):
        self.check_number(a, op)
        self.check_number(b, op)

    def stringify(self, value):
        if value is None:
            return "nil"
        if value is True:
            return "true"
        if value is False:
            return "false"
        if isinstance(value, float) and value.is_integer():
            return str(int(value))
        return str(value)
