import operator

from lark import Transformer

from src.expr import *
from src.stmt import *

class Calculator(Transformer):
    # x: Token
    INT   = lambda _, x: int(x)
    BOOL  = lambda _, x: x == "true"
    IDENT = lambda _, x: str(x)
    PASS  = lambda _, __: PassStmt()

    pos   = int_op("+", operator.pos, int)
    neg   = int_op("-", operator.neg, int)

    add   = int_op("+", operator.add, int)
    sub   = int_op("-", operator.sub, int)
    mul   = int_op("*", operator.mul, int)
    div   = int_op("/", operator.floordiv, int)
    mod   = int_op("%", operator.mod, int)
    pow   = int_op("^", operator.pow, int)

    lt    = int_op("<", operator.lt, bool)
    gt    = int_op(">", operator.gt, bool)
    le    = int_op("<=", operator.le, bool)
    ge    = int_op(">=", operator.ge, bool)

    aa    = bool_op("&&", operator.and_, bool)
    oo    = bool_op("||", operator.or_, bool)
    nn    = bool_op("!", operator.not_, bool)

    eq    = iorb_op("==", operator.eq, bool)
    ne    = iorb_op("!=", operator.ne, bool)

    assign = stmt_factory("assign")
    then   = stmt_factory("then")
    cond   = stmt_factory("cond")
    loop   = stmt_factory("loop")
