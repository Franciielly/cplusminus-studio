import argparse
from pathlib import Path
import sys

from . import (
    compile_program,
    compile_statement,
    run_expression,
    run_program,
    run_statement,
)
from .evaluator import execute
from .lexer import tokenize
from .ast_nodes import Statement, Value
from .errors import EvaluationError, LanguageError


def format_result(value: Value) -> str:
    try:
        return str(value)
    except ValueError as error:
        raise EvaluationError("Resultado excede o limite de exibicao") from error


def format_error(source: str, error: LanguageError, filename: str | None = None) -> str:
    message = error.message
    if error.position is None:
        return f"Erro: {message}"
    position = max(0, min(error.position, len(source)))
    line_number = source.count("\n", 0, position) + 1
    line_start = source.rfind("\n", 0, position) + 1
    line_end = source.find("\n", position)
    if line_end == -1:
        line_end = len(source)
    column = position - line_start + 1
    line_text = source[line_start:line_end].rstrip("\r")
    location = f"{filename}:" if filename else ""
    return (
        f"Erro: {location}{line_number}:{column}: {message}\n"
        f"{line_text}\n{' ' * (column - 1)}^"
    )


def run_file(path: Path) -> int:
    if path.suffix.lower() != ".cpm":
        print(
            f"Extensao de arquivo nao suportada: '{path.suffix or '(sem extensao)'}'. Use '.cpm'.",
            file=sys.stderr,
        )
        return 1
    try:
        source = path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as error:
        print(f"Erro ao ler arquivo '{path}': {error}", file=sys.stderr)
        return 1

    try:
        program = compile_program(source)
    except LanguageError as error:
        print(format_error(source, error, str(path)), file=sys.stderr)
        return 1
    except RecursionError:
        print(f"Erro: {path}:1:1: programa excede o limite de profundidade", file=sys.stderr)
        return 1

    variables: dict[str, Value] = {}
    try:
        execute(program, variables, lambda result: print(format_result(result)))
    except LanguageError as error:
        print(format_error(source, error, str(path)), file=sys.stderr)
        return 1
    except RecursionError:
        print(f"Erro: {path}:1:1: programa excede o limite de profundidade", file=sys.stderr)
        return 1
    return 0


def repl() -> None:
    print("cplusminus")
    variables: dict[str, Value] = {}
    pending_lines: list[str] = []
    block_depth = 0
    while True:
        try:
            source = input("c+-> ")
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if source.strip().lower() == "sair":
            return
        if not source.strip():
            continue

        if pending_lines:
            pending_lines.append(source)
            try:
                first_kind = tokenize(source.strip())[0].kind
            except LanguageError:
                first_kind = None
            if first_kind == "EOF":
                continue
            if first_kind == "WHILE":
                block_depth += 1
            elif first_kind == "IF":
                try:
                    compile_statement(source.strip())
                except LanguageError:
                    block_depth += 1
            elif first_kind in ("END_WHILE", "END_IF"):
                block_depth -= 1
            if block_depth > 0:
                continue
            source = "\n".join(pending_lines)
            pending_lines = []
        else:
            try:
                first_kind = tokenize(source.strip())[0].kind
            except LanguageError:
                first_kind = None
            if first_kind == "EOF":
                continue
            if first_kind == "WHILE":
                pending_lines = [source]
                block_depth = 1
                continue
            if first_kind == "IF":
                try:
                    compile_statement(source.strip())
                except LanguageError:
                    pending_lines = [source]
                    block_depth = 1
                    continue

        try:
            if "\n" in source or first_kind in ("WHILE", "END_WHILE", "IF", "ELSE", "END_IF"):
                for result in run_program(source, variables):
                    print(format_result(result))
            else:
                if first_kind == "EXPLAIN":
                    run_statement(source, variables, lambda item: print(format_result(item)))
                    result = None
                else:
                    result = run_statement(source, variables)
                if result is not None:
                    print(format_result(result))
        except LanguageError as error:
            print(format_error(source, error))
        except KeyboardInterrupt:
            print()
            return


def main(argv: list[str] | None = None) -> int:
    argument_parser = argparse.ArgumentParser(
        prog="cplusminus", description="Interpretador da linguagem educacional C+-."
    )
    argument_parser.add_argument("expression", nargs="?", help="expressao matematica")
    argument_parser.add_argument("--file", type=Path, help="arquivo-fonte C+- (.cpm)")
    arguments = argument_parser.parse_args(argv)
    if arguments.expression is not None and arguments.file is not None:
        argument_parser.error("informe uma expressao ou --file, nao ambos")
    if arguments.file is not None:
        return run_file(arguments.file)
    if arguments.expression is None:
        repl()
        return 0
    try:
        print(format_result(run_expression(arguments.expression)))
    except LanguageError as error:
        print(format_error(arguments.expression, error), file=sys.stderr)
        return 1
    return 0