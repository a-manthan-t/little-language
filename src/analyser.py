from src.expr import Expr
from src.stmt import AssignStmt, CondStmt, LoopStmt, PassStmt, ThenStmt


class AnalyserException(Exception):
    pass


class Analyser:
    def __init__(self):
        self.types = {}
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
                found = set(self.type_check(child) for child in children)
                if len(found) != 1:
                    raise AnalyserException(f"All variables in `{node}` should be of the same type")
                if found.pop() not in in_types:
                    raise AnalyserException(f"Invalid type for operator in `{node}`")

                return out_type
            case AssignStmt(x, v):
                t = self.type_check(v)

                if x in self.types and self.types[x] is not t:
                    expected = getattr(self.types[x], "__name__", "statement")
                    raise AnalyserException(f"Expected `{x}` to be a {expected}")

                self.types[x] = t
                return t # So that `x = y = 3` is valid
            case ThenStmt(ss):
                final = None

                for s in ss:
                    copy = self.types.copy()
                    try:
                        final = self.type_check(s)
                    except AnalyserException:
                        self.types = copy
                        raise

                return final
            case CondStmt(c, t, e):
                original = self.types.copy()
                if self.type_check(c) is not bool:
                    raise AnalyserException(f"Condition `{c}` must be a boolean")

                copy = self.types.copy() # In case variables are declared in the condition
                try:
                    b1 = self.type_check(t)
                    self.types = copy
                    b2 = self.type_check(e)
                finally:
                    self.types = original

                if b1 is not b2:
                    raise AnalyserException(f"Branches in `{node}` must return the same type")

                return b1
            case LoopStmt(c, b):
                original = self.types.copy()
                if self.type_check(c) is not bool:
                    raise AnalyserException(f"Condition `{c}` must be a boolean")

                try:
                    self.type_check(b)
                finally:
                    self.types = original

        return None


    # pre: analyser.type_check(node) has passed on the node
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
                    copy = self.vars.copy()
                    result = self.collapse(t) if self.collapse(c) else self.collapse(e)
                    for k in self.vars.keys() - copy.keys():
                        del self.vars[k]
                    return result
                case LoopStmt(c, b):
                    copy = self.vars.copy()
                    while self.collapse(c):
                        self.collapse(b)
                    for k in self.vars.keys() - copy.keys():
                        del self.vars[k]
        except ZeroDivisionError:
            raise AnalyserException(f"Division by zero in `{node}`")
        except KeyError:
            raise AnalyserException(f"Variable '{node}' has not been initialised")

        return None
