
from dataclasses import dataclass

@dataclass(frozen=True)
class Grade:
    value: int | float

    def __str__(self) -> str:
        return str(self.value)


Value = int | float | str | Grade


@dataclass(frozen=True)
class Number:
    value: int | float


@dataclass(frozen=True)
class StringLiteral:
    value: str


@dataclass(frozen=True)
class GradeLiteral:
    expression: "Node"
    position: int


@dataclass(frozen=True)
class Variable:
    name: str
    position: int


@dataclass(frozen=True)
class UnaryOperation:
    operator: str
    operand: "Node"
    position: int


@dataclass(frozen=True)
class BinaryOperation:
    left: "Node"
    operator: str
    right: "Node"
    position: int


Node = Number | StringLiteral | GradeLiteral | Variable | UnaryOperation | BinaryOperation


@dataclass(frozen=True)
class ExpressionStatement:
    expression: Node


@dataclass(frozen=True)
class CreateStatement:
    name: str
    expression: Node
    position: int


@dataclass(frozen=True)
class AssignmentStatement:
    name: str
    expression: Node
    position: int


@dataclass(frozen=True)
class ShowStatement:
    expression: Node


@dataclass(frozen=True)
class ExplainStatement:
    expression: Node


@dataclass(frozen=True)
class BlockStatement:
    statements: tuple["Statement", ...]


@dataclass(frozen=True)
class IfStatement:
    condition: Node
    consequent: "Statement"
    position: int
    alternative: "Statement | None" = None


@dataclass(frozen=True)
class WhileStatement:
    condition: Node
    body: BlockStatement
    position: int


Statement = (
    ExpressionStatement
    | CreateStatement
    | AssignmentStatement
    | ShowStatement
    | ExplainStatement
    | BlockStatement
    | IfStatement
    | WhileStatement
)
