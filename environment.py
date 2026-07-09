"""
environment.py - Scoped variable storage for the Peb interpreter.
Each Environment has its own dict plus an optional parent for lexical scoping.
"""


class PebNameError(Exception):
    pass


class Environment:
    def __init__(self, parent=None):
        self.vars = {}
        self.parent = parent

    def define(self, name, value):
        self.vars[name] = value

    def get(self, name):
        if name in self.vars:
            return self.vars[name]
        if self.parent is not None:
            return self.parent.get(name)
        raise PebNameError(f"Undefined variable '{name}'")

    def assign(self, name, value):
        if name in self.vars:
            self.vars[name] = value
            return
        if self.parent is not None:
            self.parent.assign(name, value)
            return
        raise PebNameError(f"Cannot assign to undefined variable '{name}'")
