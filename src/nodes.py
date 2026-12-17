"""AST node definitions and factories for the little-language interpreter."""

from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum
from typing import cast

from src.errors import AnalyserException


type OpFunc = Callable[..., int | bool]


@dataclass(frozen=True)
class Expr:
    """A unary or binary operation applied to its child nodes."""

    op: str
    f: OpFunc
    in_types: tuple[type, ...]
    out_type: type
    children: tuple[Block, ...]

    def __str__(self) -> str:
        """Render the expression in parenthesised infix or prefix form."""
        if len(self.children) == 1:
            return f"({self.op}{self.children[0]})"

        return f"({f' {self.op} '.join(map(str, self.children))})"


@dataclass(frozen=True)
class Stmt:
    """Base class for statement nodes."""


@dataclass(frozen=True)
class PassStmt(Stmt):
    """A no-op statement."""

    def __str__(self) -> str:
        """Render the statement as `pass`."""
        return "pass"


@dataclass(frozen=True)
class AssignStmt(Stmt):
    """An assignment binding `value` to `name`."""

    name: str
    value: Block

    def __str__(self) -> str:
        """Render the assignment as `name = value`."""
        return f"{self.name} = {self.value}"


@dataclass(frozen=True)
class ThenStmt(Stmt):
    """A sequence of statements evaluated left to right."""

    statements: tuple[Block, ...]

    def __str__(self) -> str:
        """Render the statements joined by arrows."""
        return " -> ".join(map(str, self.statements))


@dataclass(frozen=True)
class CondStmt(Stmt):
    """A conditional choosing between two branches."""

    condition: Block
    then_branch: Block
    else_branch: Block

    def __str__(self) -> str:
        """Render the conditional in `if ... else ...` form."""
        return (
            f"if {self.condition} [ {self.then_branch} ] "
            f"else [ {self.else_branch} ]"
        )


@dataclass(frozen=True)
class LoopStmt(Stmt):
    """A while loop repeating `body` while `condition` holds."""

    condition: Block
    body: Block

    def __str__(self) -> str:
        """Render the loop in `while ... [ ... ]` form."""
        return f"while {self.condition} [ {self.body} ]"


type Block = Stmt | Expr | int | bool | str


type RuleCallback = Callable[[object, list[Block]], int | bool | Expr]
type OperatorFactory = Callable[[str, OpFunc, type], RuleCallback]
type StmtCallback = Callable[[object, list[Block]], Stmt]


class StmtKind(Enum):
    """The statement kinds supported by `stmt_factory`."""

    ASSIGN = "assign"
    THEN = "then"
    COND = "cond"
    LOOP = "loop"


def validate_result(symbol: str, out_type: type, result: object) -> int | bool:
    """Return `result` if its exact type is `out_type`.

    Raises `AnalyserException` when the result type does not match.
    """
    if type(result) is not out_type:
        raise AnalyserException(
            f"Operator `{symbol}` produced {type(result).__name__}, "
            f"expected {out_type.__name__}"
        )
    return cast(int | bool, result)


def expr_factory(in_types: tuple[type, ...]) -> OperatorFactory:
    """Return a factory for operators whose operands use `in_types`."""
    def factory(
        symbol: str, f: OpFunc, out_type: type
    ) -> RuleCallback:
        """Return a Lark callback building or folding the `symbol` operator."""
        def fun(_: object, children: list[Block]) -> int | bool | Expr:
            """Fold literal operands, or build an `Expr` for evaluation."""
            # Literals get folded trivially
            if any(
                all(type(child) is t for child in children)
                for t in in_types
            ):
                try:
                    result = f(*children)
                except ZeroDivisionError:
                    node = Expr(symbol, f, in_types, out_type, tuple(children))
                    raise AnalyserException(
                        f"Division by zero in `{node}`"
                    ) from None
                return validate_result(symbol, out_type, result)
            return Expr(symbol, f, in_types, out_type, tuple(children))

        return fun

    return factory


def stmt_factory(kind: StmtKind) -> StmtCallback:
    """Return a Lark callback that builds the statement node for `kind`."""
    def factory(_: object, children: list[Block]) -> Stmt:
        """Build a statement node from the rule's `children`."""
        match kind:
            case StmtKind.ASSIGN:
                x, v = children
                if not isinstance(x, str):
                    raise ValueError(
                        f"Assignment target must be an identifier, got {x!r}"
                    )
                return AssignStmt(x, v)
            case StmtKind.THEN:
                return ThenStmt(tuple(children))
            case StmtKind.COND:
                c, t, e = children
                return CondStmt(c, t, e)
            case StmtKind.LOOP:
                c, b = children
                return LoopStmt(c, b)
            case _:
                raise ValueError(f"Unsupported statement kind: {kind}")

    return factory


int_op = expr_factory((int,))
bool_op = expr_factory((bool,))
iorb_op = expr_factory((int, bool))
