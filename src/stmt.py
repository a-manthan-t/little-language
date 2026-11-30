from dataclasses import dataclass

from src.expr import Expr


@dataclass
class Stmt:
    pass


type Block = Stmt | Expr | int | bool | str


@dataclass
class PassStmt(Stmt):
    def __str__(self):
        return "pass"


@dataclass
class AssignStmt(Stmt):
    name: str
    value: Block

    def __str__(self):
        return f"{self.name} = {self.value}"


@dataclass
class ThenStmt(Stmt):
    statements: list[Block]

    def __str__(self):
        return " -> ".join(map(str, self.statements))


@dataclass
class CondStmt(Stmt):
    condition: Expr
    then_branch: Block
    else_branch: Block

    def __str__(self):
        return f"if {self.condition} [ {self.then_branch} ] else [ {self.else_branch} ]"


@dataclass
class LoopStmt(Stmt):
    condition: Expr | bool
    body: Block

    def __str__(self):
        return f"while {self.condition} [ {self.body} ]"


def stmt_factory(kind):
    def factory(_, children):
        match kind:
            case "assign":
                x, v = children
                return AssignStmt(x, v)
            case "then":
                return ThenStmt(children)
            case "cond":
                return CondStmt(*children)
            case "loop":
                return LoopStmt(*children)
            case _:
                raise ValueError(f"Unsupported statement kind: {kind}")

    return factory
