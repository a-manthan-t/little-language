from dataclasses import dataclass
import operator
import sys
from typing import Callable

from lark import Lark, Transformer
from lark.exceptions import LarkError, VisitError

# Technically type checking should happen after parsing
# but in this grammar we make type errors syntax errors.
GRAMMAR = open("grammar.lark").read()


@dataclass
class Expr:
    op: str
    pretty: str
    children: list[Expr | int | bool]

    def __str__(self):
        if self.op in ("ivar", "bvar"):
            return str(self.children[0])

        if len(self.children) == 1:
            return f"({self.pretty}{self.children[0]})"

        return f"({self.pretty.join(map(str, self.children))})"


def op(t: type):
    def factory(op: str, pretty: str, f: Callable):
        def fun(_, children):
            # Literals get folded trivially
            if all(type(child) is t for child in children):
                return f(*children)
            else:
                return Expr(op, pretty, children)

        return fun

    return factory

int_op  = op(int)
bool_op = op(bool)


class Calculator(Transformer):
    # x: Token
    INT   = lambda _, x: int(x)
    BOOL  = lambda _, x: x == "t"

    # c: list
    ivar = lambda _, c: Expr("ivar", "", c)
    bvar = lambda _, c: Expr("bvar", "", c)

    pos   = int_op("u+", "+", operator.pos)
    neg   = int_op("u-", "-", operator.neg)

    add   = int_op("+", "+", operator.add)
    sub   = int_op("-", "-", operator.sub)
    mul   = int_op("*", "*", operator.mul)
    div   = int_op("/", "/", operator.floordiv)
    mod   = int_op("%", "%", operator.mod)

    eqi   = int_op("=i", "==", operator.eq)
    ne    = int_op("!i", "!=", operator.ne)
    lt    = int_op("<", "<", operator.lt)
    gt    = int_op(">", ">", operator.gt)
    le    = int_op("<=", "<=", operator.le)
    ge    = int_op(">=", ">=", operator.ge)

    aa    = bool_op("&&", "&&", operator.and_)
    oo    = bool_op("||", "||", operator.or_)
    nn    = bool_op("!", "!", operator.not_)
    eqb   = bool_op("=b", "==", operator.eq)
    neb   = bool_op("!b", "!=", operator.ne)


# The code below is `Calculator().transform(parser.parse(input()))`
# but with a REPL and error handling for convenience (courtesy of AI).
def main() -> int | None:
    parser = Lark(GRAMMAR, lexer="basic", parser="lalr")
    calculator = Calculator()

    prompt = "> " if sys.stdin.isatty() else ""

    while True:
        try:
            source = input(prompt)
        except (EOFError, KeyboardInterrupt):
            if sys.stdin.isatty():
                print()
            return 0

        if not source.strip():
            continue

        try:
            print(calculator.transform(parser.parse(source)))
        except VisitError as exc:
            if isinstance(exc.orig_exc, ZeroDivisionError):
                print("error: division by zero", file=sys.stderr)
            else:
                raise
        except LarkError as exc:
            print(f"error: {exc}", file=sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())
