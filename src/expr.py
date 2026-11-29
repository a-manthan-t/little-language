from dataclasses import dataclass
from typing import Callable


@dataclass
class Expr:
    op: str
    f: Callable
    in_types: list[type] # list for operator overloading
    out_type: type
    children: list[Expr | int | bool | str]

    def __str__(self):
        if len(self.children) == 1:
            return f"({self.op}{self.children[0]})"

        return f"({f' {self.op} '.join(map(str, self.children))})"


def expr_factory(in_types):
    def factory(symbol, f, out_type):
        def fun(_, children):
            # Literals get folded trivially
            if any(all(type(child) is t for child in children) for t in in_types):
                return f(*children)
            else:
                return Expr(symbol, f, in_types, out_type, children)

        return fun

    return factory


int_op  = expr_factory([int])
bool_op = expr_factory([bool])
iorb_op = expr_factory([int, bool])
