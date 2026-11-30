from collections.abc import MutableMapping
import math

from .ast_nodes import (
    AssignmentStatement,
    BinaryOperation,
    BlockStatement,
    CreateStatement,
    ExplainStatement,
    Grade,
    GradeLiteral,
    ExpressionStatement,
    IfStatement,
    Node,
    Number,
    ShowStatement,
    StringLiteral,
    Statement,
    UnaryOperation,
    Value,
    Variable,
    WhileStatement,
)
from .errors import EvaluationError


def _require_number(value: Value, position: int, context: str) -> int | float:
    if isinstance(value, (str, Grade)):
        raise EvaluationError(
            f"{context}: esperado um numero. Recebido um texto. "
            "Verifique o valor ou a expressao utilizada.",
            position,
        )
    return value


def evaluate(node: Node, variables: MutableMapping[str, Value] | None = None) -> Value:
    if isinstance(node, Number):
        return node.value
    if isinstance(node, StringLiteral):
        return node.value
    if isinstance(node, GradeLiteral):
        value = evaluate(node.expression, variables)
        if isinstance(value, str) or not 0 <= value <= 10:
            raise EvaluationError("Uma nota deve ser numerica e estar entre 0 e 10", node.position)
        return Grade(value)
    if isinstance(node, Variable):
        if variables is None or node.name not in variables:
            raise EvaluationError(
                f"Variavel '{node.name}' nao foi criada. "
                f"Declare-a antes com: cria {node.name} = valor",
                node.position,
            )
        return variables[node.name]
    if isinstance(node, UnaryOperation):
        value = _require_number(
            evaluate(node.operand, variables), node.position,
            "O operador unario requer um valor numerico",
        )
        if node.operator == "+":
            return value
        if node.operator == "-":
            return -value
        raise EvaluationError("Operador unario desconhecido", node.position)
    if isinstance(node, BinaryOperation):
        left = evaluate(node.left, variables)
        right = evaluate(node.right, variables)
        try:
            if node.operator == "+":
                if isinstance(left, Grade) or isinstance(right, Grade):
                    raise EvaluationError("Notas nao podem ser somadas diretamente; use os valores numericos para calcular uma media.", node.position)
                if isinstance(left, str) or isinstance(right, str):
                    return str(left) + str(right)
                result = left + right
            elif node.operator in ("-", "*", "/"):
                if isinstance(left, (str, Grade)) or isinstance(right, (str, Grade)):
                    raise EvaluationError(
                        f"O operador '{node.operator}' so aceita numeros. "
                        "Use '+' para concatenar textos.",
                        node.position,
                    )
                if node.operator == "-":
                    result = left - right
                elif node.operator == "*":
                    result = left * right
                else:
                    if right == 0:
                        raise EvaluationError(
                            "Divisao por zero: nao e possivel dividir um numero por zero.",
                            node.position,
                        )
                    result = left / right
            elif node.operator in ("==", "!=", "<", "<=", ">", ">="):
                if isinstance(left, Grade) or isinstance(right, Grade):
                    if not (isinstance(left, Grade) and isinstance(right, Grade)):
                        raise EvaluationError("Comparacao entre nota e outro tipo nao permitida", node.position)
                    left = left.value
                    right = right.value
                if type(left) is not type(right) and not (
                    isinstance(left, (int, float))
                    and not isinstance(left, bool)
                    and isinstance(right, (int, float))
                    and not isinstance(right, bool)
                ):
                    raise EvaluationError(
                        "Comparacao entre tipos diferentes nao permitida. "
                        "Compare dois numeros ou dois textos.",
                        node.position,
                    )
                if node.operator == "==":
                    result = 1 if left == right else 0
                elif node.operator == "!=":
                    result = 1 if left != right else 0
                elif node.operator == "<":
                    result = 1 if left < right else 0
                elif node.operator == "<=":
                    result = 1 if left <= right else 0
                elif node.operator == ">":
                    result = 1 if left > right else 0
                else:
                    result = 1 if left >= right else 0
            else:
                raise EvaluationError("Operador binario desconhecido", node.position)
        except OverflowError as error:
            raise EvaluationError("Resultado excede o limite suportado", node.position) from error
        except TypeError as error:
            raise EvaluationError(
                "Operacao invalida entre os valores informados. "
                "Verifique se os tipos dos operandos sao compativeis.",
                node.position,
            ) from error
        if isinstance(result, float) and not math.isfinite(result):
            raise EvaluationError("Resultado excede o limite suportado", node.position)
        return result
    raise TypeError("No de AST desconhecido")


def _display(value: Value) -> str:
    if isinstance(value, Grade):
        return f"nota({value.value})"
    return repr(value) if isinstance(value, str) else str(value)


def explain_expression(
    node: Node, variables: MutableMapping[str, Value] | None = None
) -> tuple[list[str], Value]:
    """Retorna as reducoes da expressao, da operacao mais interna ate o resultado."""
    steps: list[str] = []

    def visit(current: Node) -> tuple[str, Value]:
        if isinstance(current, Number):
            return str(current.value), current.value
        if isinstance(current, StringLiteral):
            return _display(current.value), current.value
        if isinstance(current, GradeLiteral):
            value = evaluate(current, variables)
            return _display(value), value
        if isinstance(current, Variable):
            value = evaluate(current, variables)
            return _display(value), value
        if isinstance(current, UnaryOperation):
            operand_text, _ = visit(current.operand)
            value = evaluate(current, variables)
            result_text = _display(value)
            steps.append(f"{current.operator}{operand_text} = {result_text}")
            return result_text, value
        if isinstance(current, BinaryOperation):
            left_text, _ = visit(current.left)
            right_text, _ = visit(current.right)
            value = evaluate(current, variables)
            result_text = _display(value)
            steps.append(
                f"{left_text} {current.operator} {right_text} = {result_text}"
            )
            return result_text, value
        raise TypeError("No de AST desconhecido")

    _, result = visit(node)
    return steps, result


def _condition_value(value: Value, position: int, command: str) -> bool:
    if isinstance(value, (str, Grade)):
        raise EvaluationError(
            f"A condicao de '{command}' precisa ser numerica. "
            "Use uma comparacao, por exemplo: se idade >= 18",
            position,
        )
    return value != 0


def execute(
    statement: Statement,
    variables: MutableMapping[str, Value],
    on_output=None,
) -> Value | None:
    if isinstance(statement, CreateStatement):
        if statement.name in variables:
            raise EvaluationError(
                f"Variavel '{statement.name}' ja foi criada. "
                "Use '=' para atualizar o valor de uma variavel existente.",
                statement.position,
            )
        variables[statement.name] = evaluate(statement.expression, variables)
        return None
    if isinstance(statement, AssignmentStatement):
        if statement.name not in variables:
            raise EvaluationError(
                f"Variavel '{statement.name}' nao foi criada. "
                f"Use 'cria {statement.name} = valor' antes de atribuir um novo valor.",
                statement.position,
            )
        variables[statement.name] = evaluate(statement.expression, variables)
        return None
    if isinstance(statement, ExplainStatement):
        steps, result = explain_expression(statement.expression, variables)
        if on_output is not None:
            on_output("Resolucao passo a passo:")
            if steps:
                for index, step in enumerate(steps, start=1):
                    on_output(f"{index}. {step}")
            else:
                on_output("A expressao nao possui operacoes a desenvolver.")
            on_output(f"Resultado final: {_display(result)}")
        return None
    if isinstance(statement, (ExpressionStatement, ShowStatement)):
        result = evaluate(statement.expression, variables)
        if on_output is not None:
            on_output(result)
        return result
    if isinstance(statement, IfStatement):
        condition = evaluate(statement.condition, variables)
        if _condition_value(condition, statement.position, "se"):
            return execute(statement.consequent, variables, on_output)
        if statement.alternative is not None:
            return execute(statement.alternative, variables, on_output)
        return None
    if isinstance(statement, BlockStatement):
        last_result = None
        for child in statement.statements:
            result = execute(child, variables, on_output)
            if result is not None:
                last_result = result
        return last_result
    if isinstance(statement, WhileStatement):
        condition = evaluate(statement.condition, variables)
        repetitions = 0
        while _condition_value(condition, statement.position, "enquanto"):
            repetitions += 1
            if repetitions > 10000:
                raise EvaluationError(
                    "Limite de repeticoes do enquanto excedido. "
                    "Verifique se a condicao pode se tornar falsa.",
                    statement.position,
                )
            execute(statement.body, variables, on_output)
            condition = evaluate(statement.condition, variables)
        return None
    raise TypeError("Comando desconhecido")
