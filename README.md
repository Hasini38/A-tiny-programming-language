# Peb — A Tiny Programming Language

Peb is a small interpreted language built for the Hackweek 2026 "A Tiny
Programming Language" challenge. It supports variables, arithmetic,
conditionals, `while`/`for` loops, and functions, and ships with a
tree-walking interpreter written in Python.

## Features

- Variables: `let x = 5`
- Types: numbers (int/float), strings, booleans, `nil`
- Arithmetic: `+  -  *  /  %`
- Comparisons: `==  !=  <  >  <=  >=`
- Logic: `and  or  not`
- Conditionals: `if / else if / else`
- Loops: `while` and `for ... in range(start, end)`
- Functions: `fn name(params) { ... return value }` (with recursion & closures)
- Comments: `# like this`

## Project structure

```
peb/
├── lexer.py         # source code -> tokens
├── ast_nodes.py      # AST node class definitions
├── parser.py         # tokens -> AST (recursive descent)
├── environment.py     # scoped variable storage
├── interpreter.py     # tree-walking evaluator
├── main.py            # CLI entry point
└── examples/
    ├── fizzbuzz.peb
    ├── factorial.peb
    └── fibonacci.peb
```

## Running a program

```bash
python main.py examples/fizzbuzz.peb
```

## Example: FizzBuzz

```
for i in range(1, 31) {
    if i % 15 == 0 {
        print("FizzBuzz")
    } else if i % 3 == 0 {
        print("Fizz")
    } else if i % 5 == 0 {
        print("Buzz")
    } else {
        print(i)
    }
}
```

## How it works

1. **Lexer** (`lexer.py`) scans raw source text character by character and
   produces a flat list of `Token` objects (numbers, strings, identifiers,
   keywords, operators).
2. **Parser** (`parser.py`) consumes the token stream with a recursive-descent
   / precedence-climbing algorithm and builds an AST out of the node classes
   in `ast_nodes.py`.
3. **Interpreter** (`interpreter.py`) walks the AST directly, evaluating
   expressions and executing statements against an `Environment` that
   implements lexical scoping via a parent-chain of dictionaries.

## Example programs included

- `examples/fizzbuzz.peb` — loops + conditionals
- `examples/factorial.peb` — `while` loop and recursive functions
- `examples/fibonacci.peb` — `for`/`range` loop with variable updates
