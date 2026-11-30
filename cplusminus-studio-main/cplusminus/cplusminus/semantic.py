"""Analise semantica estatica da linguagem C+-."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .ast_nodes import (
    AssignmentStatement, BinaryOperation, BlockStatement, CreateStatement,
    ExplainStatement, ExpressionStatement, GradeLiteral, IfStatement, Node,
    Grade, Number, ShowStatement, Statement, StringLiteral, UnaryOperation, Variable,
    WhileStatement,
)
from .errors import SemanticError

NUMBER = "numero"
TEXT = "texto"
GRADE = "nota"


@dataclass(frozen=True)
class Symbol:
    types: frozenset[str]


class SemanticAnalyzer:
    """Verifica declaracoes, usos, tipos conhecidos e regras do tipo nota.

    O ambiente e global. Em condicionais, somente declaracoes presentes nos
    dois caminhos ficam disponiveis depois do bloco. Declaracoes feitas em
    lacos nao sao consideradas garantidas, pois o laco pode executar zero vezes.
    """

    def __init__(self, initial_variables: dict[str, object] | None = None):
        self.symbols: dict[str, Symbol] = {}
        for name, value in (initial_variables or {}).items():
            if isinstance(value, bool) or isinstance(value, (int, float)):
                kind = NUMBER
            elif isinstance(value, str):
                kind = TEXT
            else:
                kind = GRADE if isinstance(value, Grade) else NUMBER
            self.symbols[name] = Symbol(frozenset({kind}))

    def analyze(self, program: Statement) -> None:
        self._statement(program)

    def _error(self, message: str, position: int) -> None:
        raise SemanticError(message, position)

    def _expr(self, node: Node) -> frozenset[str]:
        if isinstance(node, Number):
            return frozenset({NUMBER})
        if isinstance(node, StringLiteral):
            return frozenset({TEXT})
        if isinstance(node, GradeLiteral):
            inner = self._expr(node.expression)
            if inner != frozenset({NUMBER}):
                self._error("nota(...) exige uma expressao numerica", node.position)
            constant = self._constant_number(node.expression)
            if constant is not None and not 0 <= constant <= 10:
                self._error("Uma nota deve estar entre 0 e 10", node.position)
            return frozenset({GRADE})
        if isinstance(node, Variable):
            symbol = self.symbols.get(node.name)
            if symbol is None:
                self._error(f"Variavel '{node.name}' nao foi criada/declarada antes do uso", node.position)
            return symbol.types
        if isinstance(node, UnaryOperation):
            kinds = self._expr(node.operand)
            if kinds != frozenset({NUMBER}):
                self._error("Operador unario exige uma expressao numerica", node.position)
            return frozenset({NUMBER})
        if isinstance(node, BinaryOperation):
            left = self._expr(node.left)
            right = self._expr(node.right)
            if node.operator in ("+", "-", "*", "/"):
                results: set[str] = set()
                all_pairs_valid = True
                for a in left:
                    for b in right:
                        if a == GRADE or b == GRADE:
                            all_pairs_valid = False
                        elif node.operator == "+" and (a == TEXT or b == TEXT):
                            results.add(TEXT)  # concatenacao permitida pela linguagem
                        elif a == NUMBER and b == NUMBER:
                            results.add(NUMBER)
                        else:
                            all_pairs_valid = False
                if results and all_pairs_valid:
                    return frozenset(results)
                self._error(
                    f"Operador '{node.operator}' nao aceita os tipos "
                    f"{self._type_names(left)} e {self._type_names(right)}",
                    node.position,
                )
            if node.operator in ("==", "!=", "<", "<=", ">", ">="):
                compatible = all(
                    (a == b) or (a == NUMBER and b == NUMBER)
                    for a in left for b in right
                )
                if not compatible:
                    self._error(
                        "Comparacao entre tipos incompatíveis: "
                        f"{self._type_names(left)} e {self._type_names(right)}",
                        node.position,
                    )
                return frozenset({NUMBER})
        raise TypeError(f"No de expressao nao reconhecido: {type(node).__name__}")

    @staticmethod
    def _type_names(types: Iterable[str]) -> str:
        return "/".join(sorted(types))

    @staticmethod
    def _constant_number(node: Node) -> float | None:
        if isinstance(node, Number):
            return float(node.value)
        if isinstance(node, UnaryOperation):
            value = SemanticAnalyzer._constant_number(node.operand)
            if value is not None:
                return value if node.operator == "+" else -value
        if isinstance(node, BinaryOperation):
            left = SemanticAnalyzer._constant_number(node.left)
            right = SemanticAnalyzer._constant_number(node.right)
            if left is None or right is None:
                return None
            try:
                if node.operator == "+": return left + right
                if node.operator == "-": return left - right
                if node.operator == "*": return left * right
                if node.operator == "/" and right != 0: return left / right
            except (OverflowError, ZeroDivisionError):
                return None
        return None

    def _statement(self, statement: Statement) -> None:
        if isinstance(statement, BlockStatement):
            for child in statement.statements:
                self._statement(child)
            return
        if isinstance(statement, CreateStatement):
            if statement.name in self.symbols:
                self._error(f"Variavel '{statement.name}' ja foi criada/declarada", statement.position)
            self.symbols[statement.name] = Symbol(self._expr(statement.expression))
            return
        if isinstance(statement, AssignmentStatement):
            if statement.name not in self.symbols:
                self._error(f"Variavel '{statement.name}' nao foi criada/declarada antes da atribuicao", statement.position)
            new_types = self._expr(statement.expression)
            self.symbols[statement.name] = Symbol(self.symbols[statement.name].types | new_types)
            return
        if isinstance(statement, (ExpressionStatement, ShowStatement, ExplainStatement)):
            self._expr(statement.expression)
            return
        if isinstance(statement, IfStatement):
            condition_types = self._expr(statement.condition)
            if condition_types != frozenset({NUMBER}):
                self._error("A condicao de 'se' deve ser numerica", statement.position)
            before = dict(self.symbols)
            self._statement(statement.consequent)
            consequent = dict(self.symbols)
            self.symbols = dict(before)
            if statement.alternative is not None:
                self._statement(statement.alternative)
                alternative = dict(self.symbols)
                merged: dict[str, Symbol] = {}
                for name in consequent.keys() & alternative.keys():
                    merged[name] = Symbol(consequent[name].types | alternative[name].types)
                for name in before:
                    if name in consequent and name in alternative:
                        merged[name] = Symbol(consequent[name].types | alternative[name].types)
                self.symbols = merged
            else:
                # Sem senao, somente nomes declarados antes do if sao garantidos.
                self.symbols = {
                    name: Symbol(before[name].types | consequent.get(name, before[name]).types)
                    for name in before
                }
            return
        if isinstance(statement, WhileStatement):
            condition_types = self._expr(statement.condition)
            if condition_types != frozenset({NUMBER}):
                self._error("A condicao de 'enquanto' deve ser numerica", statement.position)
            before = dict(self.symbols)
            self._statement(statement.body)
            after = dict(self.symbols)
            self.symbols = {
                name: Symbol(before[name].types | after.get(name, before[name]).types)
                for name in before
            }
            return
        raise TypeError(f"Comando nao reconhecido: {type(statement).__name__}")


def analyze(program: Statement, initial_variables: dict[str, object] | None = None) -> None:
    SemanticAnalyzer(initial_variables).analyze(program)
