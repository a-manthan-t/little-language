from src.expr import Expr
from src.stmt import AssignStmt, CondStmt, LoopStmt, PassStmt, ThenStmt


class AnalyserException(Exception):
    pass


class Analyser:
    def __init__(self):
        self.types = {} # Variables cannot be shadowed in a child or parent scope
        self.vars  = {}

    def type_check(self, node):
        match node:
            case bool():
                return bool
            case int():
                return int
            case str():
                if node not in self.types:
                    raise AnalyserException(f"Variable '{node}' is not declared")

                return self.types[node]
            case Expr(_, _, in_types, out_type, children):
                found = list(set(self.type_check(child) for child in children))
                if len(found) != 1:
                    raise AnalyserException(f"All variables in `{node}` should be of the same type")
                if found[0] not in in_types:
                    raise AnalyserException(f"Invalid type for operator in `{node}`")

                return out_type
            case AssignStmt(x, v):
                t = self.type_check(v)

                if x in self.types and self.types[x] is not t:
                        expected = getattr(self.types[x], "__name__", "statement")
                        raise AnalyserException(f"Expected `{x}` to be a {expected}")

                self.types[x] = t
                return t # `var x = var y = 3` is valid
            case ThenStmt(ss):
                return [self.type_check(s) for s in ss][-1]
            case CondStmt(c, t, e):
                if self.type_check(c) is not bool:
                    raise AnalyserException(f"Condition `{c}` must be a boolean")

                b1, b2 = self.type_check(t), self.type_check(e)
                if b1 is not b2:
                    raise AnalyserException(f"Branches in `{node}` must return the same type")

                return b1
            case LoopStmt(c, b):
                if self.type_check(c) is not bool:
                    raise AnalyserException(f"Condition `{c}` must be a boolean")

                self.type_check(b)

        return None


    def collapse(self, node):
        try:
            match node:
                case bool() | int():
                    return node
                case str():
                    return self.vars[node]
                case Expr(_, f, _, _, children):
                    return f(*[self.collapse(child) for child in children])
                case AssignStmt(x, v):
                    v = self.collapse(v)
                    self.vars[x] = v
                    return v
                case ThenStmt(ss):
                    return [self.collapse(s) for s in ss][-1]
                case CondStmt(c, t, e):
                    return self.collapse(t) if self.collapse(c) else self.collapse(e)
                case LoopStmt(c, b):
                    while self.collapse(c):
                        self.collapse(b)
        except ZeroDivisionError:
            raise AnalyserException(f"Division by zero in `{node}`")
        except KeyError:
            raise AnalyserException(f"Variable '{node}' has not been initialised")

        return None
