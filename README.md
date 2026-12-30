[our-scheme-interpreter_README.md](https://github.com/user-attachments/files/37013524/our-scheme-interpreter_README.md)
# OurScheme Interpreter

A Python implementation of **OurScheme**, a Scheme-inspired programming language. This project implements a command-line interpreter from scratch, covering lexical analysis, recursive-descent parsing, S-expression representation, expression evaluation, and runtime error reporting.

## Features

- Interactive read-evaluate-print loop (REPL)
- Tokenization of integers, floating-point numbers, strings, symbols, Boolean values, parentheses, and comments
- Recursive parsing of nested S-expressions, proper lists, dotted pairs, and quoted expressions
- Built-in arithmetic, comparison, logical, list-processing, and string operations
- Variable definitions, named procedures, anonymous functions, local bindings, and assignment
- Conditional expressions and short-circuit logical evaluation
- Formatted output and detailed syntax and evaluation error reporting

## Interpreter Architecture

```text
Source input
    |
    v
Lexical analysis (tokenization)
    |
    v
Recursive-descent parser
    |
    v
S-expression tree (atoms and cons cells)
    |
    v
Evaluator (built-in procedures, special forms, environments)
    |
    v
Printer (result or error message)
```

The implementation is organized around three main classes:

| Class | Responsibility |
| --- | --- |
| `Interpreter` | Reads input, tokenizes source code, parses S-expressions, manages the REPL, and connects the evaluator to the input stream. |
| `Evaluator` | Evaluates expressions, resolves symbols, dispatches built-in and user-defined procedures, handles special forms, and manages variable bindings. |
| `Printer` | Formats evaluated values, recursively prints lists and pairs, and displays syntax and runtime errors. |

S-expressions are represented using tagged tuples. For example, an integer atom is represented as `('int', '42')`, and a pair is represented as `('cons', car, cdr)`. User-defined procedures store their parameters and body expressions for later evaluation.

## Supported Language Constructs

| Category | Examples |
| --- | --- |
| Arithmetic | `+`, `-`, `*`, `/` |
| Numeric comparison | `>`, `>=`, `=`, `<`, `<=` |
| List and pair operations | `cons`, `car`, `cdr`, `list` |
| Type predicates | `atom?`, `pair?`, `list?`, `null?`, `integer?`, `real?`, `number?`, `string?`, `boolean?`, `symbol?` |
| Equality | `eqv?`, `equal?` |
| String operations | `string-append`, `string>?`, `string<?`, `string=?` |
| Logic and control flow | `not`, `and`, `or`, `if`, `cond`, `begin` |
| Variables and functions | `define`, `lambda`, `let`, `set!` |
| Quotation and evaluation | `quote`, `'`, `eval` |
| Input and output | `read`, `write`, `display-string`, `newline` |
| Conversion and error objects | `symbol->string`, `number->string`, `create-error-object`, `error-object?` |
| Interpreter controls | `verbose`, `verbose?`, `clean-environment`, `exit` |

## Getting Started

### Requirements

- Python 3
- No third-party Python packages required

### Installation and Execution

```bash
git clone https://github.com/WayneKu78945/our-scheme-interpreter.git
cd our-scheme-interpreter
python "our scheme.py"
```

The current implementation consumes and ignores the first input line as part of its test-input format. Enter a blank line or a placeholder such as `0` before entering Scheme expressions.

### Example Expressions

```scheme
; Arithmetic and comparisons
(+ 10 20)
(* 6 7)
(> 5 3)

; List processing
(car (list 1 2 3))
(cdr '(1 2 3))

; Variables and assignment
(define x 10)
(set! x 25)
x

; User-defined procedures and recursion
(define (factorial n)
  (if (= n 0) 1
      (* n (factorial (- n 1)))))
(factorial 5)

; Anonymous functions and local bindings
((lambda (x) (* x x)) 7)
(let ((x 3) (y 4)) (+ x y))

; Leave the interpreter
(exit)
```

The arithmetic expressions above illustrate integer results, while the factorial example illustrates recursive function evaluation. OurScheme uses `#t` for true and `nil` for false.

## Error Handling

The interpreter detects and reports several categories of invalid input and evaluation errors:

- Unexpected tokens, malformed lists, and unterminated strings
- Unbound symbols and invalid function applications
- Incorrect argument counts and argument types
- Division by zero
- Invalid special-form syntax or use at an unsupported evaluation level
- Expressions without a return value

Syntax errors include line and column information where applicable.

## Project Structure

```text
our-scheme-interpreter/
└── our scheme.py    # Interpreter, evaluator, and printer implementation
```

## Technical Focus

This project explores core concepts in programming language implementation, including recursive-descent parsing, tree-based evaluation, symbol resolution, environment management, function invocation, dynamic type checking, and exception handling.

OurScheme is a course-oriented Scheme dialect. It is not intended to be a fully standards-compliant Scheme implementation; its syntax, Boolean representation, built-in procedures, and evaluation behavior follow the conventions of this project.

