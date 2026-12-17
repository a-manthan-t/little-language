"""Lark transformer turning parse trees into little-language AST nodes."""

import operator

from lark import Token, Transformer

from src.nodes import (
    PassStmt,
    StmtKind,
    bool_op,
    iorb_op,
    int_op,
    stmt_factory,
)


class Calculator(Transformer):
    """Convert a parsed little-language program into AST nodes."""

    def INT(self, token: Token) -> int:
        """Convert an integer literal token to an `int`."""
        return int(token)

    def BOOL(self, token: Token) -> bool:
        """Convert a boolean literal token to a `bool`."""
        return token == "true"

    def IDENT(self, token: Token) -> str:
        """Convert an identifier token to a plain `str`."""
        return str(token)

    def PASS(self, _: Token) -> PassStmt:
        """Build the no-op statement for the `pass` keyword."""
        return PassStmt()

    pos = int_op("+", operator.pos, int)
    neg = int_op("-", operator.neg, int)

    add = int_op("+", operator.add, int)
    sub = int_op("-", operator.sub, int)
    mul = int_op("*", operator.mul, int)
    div = int_op("//", operator.floordiv, int)
    mod = int_op("%", operator.mod, int)
    pow = int_op("^", operator.pow, int)

    lt = int_op("<", operator.lt, bool)
    gt = int_op(">", operator.gt, bool)
    le = int_op("<=", operator.le, bool)
    ge = int_op(">=", operator.ge, bool)

    aa = bool_op("&&", operator.and_, bool)
    oo = bool_op("||", operator.or_, bool)
    nn = bool_op("!", operator.not_, bool)

    eq = iorb_op("==", operator.eq, bool)
    ne = iorb_op("!=", operator.ne, bool)

    assign = stmt_factory(StmtKind.ASSIGN)
    then = stmt_factory(StmtKind.THEN)
    cond = stmt_factory(StmtKind.COND)
    loop = stmt_factory(StmtKind.LOOP)
