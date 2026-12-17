"""Type checker and evaluator for little-language ASTs."""

from src.errors import AnalyserException
from src.nodes import (
    AssignStmt,
    Block,
    CondStmt,
    Expr,
    LoopStmt,
    PassStmt,
    ThenStmt,
    validate_result,
)


class Analyser:
    """Type-check and evaluate AST nodes against declared variables."""

    def __init__(self) -> None:
        """Create an analyser with no declared variables."""
        self.types: dict[str, type] = {}
        self.vars: dict[str, int | bool] = {}

    def type_check(self, node: Block) -> type | None:
        """Return the type of `node`, or raise `AnalyserException` if invalid.

        Declarations made while checking a node are rolled back when the check
        fails.
        """
        original = self.types.copy()
        try:
            return self._type_check(node)
        except BaseException:
            self.types = original
            raise

    def _type_check(self, node: Block) -> type | None:
        """Check `node` without rolling back declarations on failure."""
        match node:
            case bool():
                return bool
            case int():
                return int
            case str():
                try:
                    return self.types[node]
                except KeyError:
                    raise AnalyserException(
                        f"Variable '{node}' is not declared"
                    ) from None
            case Expr(_, _, in_types, out_type, children):
                found = {self._type_check(child) for child in children}
                if len(found) != 1:
                    raise AnalyserException(
                        f"All variables in `{node}` should be of the same type"
                    )
                if found.pop() not in in_types:
                    raise AnalyserException(
                        f"Invalid type for operator in `{node}`"
                    )

                return out_type
            case AssignStmt(x, v):
                t = self._type_check(v)
                if t is None:
                    raise AnalyserException(
                        f"Cannot assign a value to `{x}` from `{v}`"
                    )

                if x in self.types and self.types[x] is not t:
                    expected = getattr(self.types[x], "__name__", "statement")
                    raise AnalyserException(
                        f"Expected `{x}` to be a {expected}"
                    )

                self.types[x] = t
                return t  # So that `x = y = 3` is valid
            case PassStmt():
                return None
            case ThenStmt(ss):
                final = None
                for s in ss:
                    final = self._type_check(s)

                return final
            case CondStmt(c, t, e):
                if self._type_check(c) is not bool:
                    raise AnalyserException(
                        f"Condition `{c}` must be a boolean"
                    )

                after_cond = self.types.copy()
                try:
                    b1 = self._type_check(t)
                    self.types = after_cond.copy()
                    b2 = self._type_check(e)
                finally:
                    self.types = after_cond

                if b1 != b2:
                    raise AnalyserException(
                        f"Branches in `{node}` must return the same type"
                    )

                return b1
            case LoopStmt(c, b):
                original = self.types.copy()
                try:
                    if self._type_check(c) is not bool:
                        raise AnalyserException(
                            f"Condition `{c}` must be a boolean"
                        )

                    self._type_check(b)
                finally:
                    self.types = original
            case _:
                raise AnalyserException(f"Unsupported node: {node!r}")

        return None

    def rollback_new_vars(self, snapshot: dict[str, int | bool]) -> None:
        """Remove variables added since `snapshot` was taken."""
        for name in self.vars.keys() - snapshot.keys():
            del self.vars[name]

    def evaluate(self, node: Block) -> int | bool | None:
        """Type-check and evaluate `node`, rolling back state if either fails.

        On failure, declared types are restored and variables newly added by
        `node` are removed; updates to variables that already existed are
        preserved.
        """
        types_before = self.types.copy()
        vars_before = self.vars.copy()
        try:
            self.type_check(node)
            return self.collapse(node)
        except BaseException:
            self.types = types_before
            self.rollback_new_vars(vars_before)
            raise

    def collapse(self, node: Block) -> int | bool | None:
        """Evaluate a type-checked `node`.

        Raises `AnalyserException` on runtime errors.
        """
        match node:
            case bool() | int():
                return node
            case str():
                try:
                    return self.vars[node]
                except KeyError:
                    raise AnalyserException(
                        f"Variable '{node}' has not been initialised"
                    ) from None
            case PassStmt():
                return None
            case Expr(op, f, _, out_type, children):
                values = [self.collapse(child) for child in children]
                try:
                    result = f(*values)
                except ZeroDivisionError:
                    raise AnalyserException(
                        f"Division by zero in `{node}`"
                    ) from None
                return validate_result(op, out_type, result)
            case AssignStmt(x, v):
                value = self.collapse(v)
                self.vars[x] = value
                return value
            case ThenStmt(ss):
                original = self.vars.copy()
                result = None
                try:
                    for s in ss:
                        result = self.collapse(s)
                except BaseException:
                    self.rollback_new_vars(original)
                    raise
                return result
            case CondStmt(c, t, e):
                pre_cond = self.vars.copy()
                try:
                    condition = self.collapse(c)
                    branch_start = self.vars.copy()
                    try:
                        return self.collapse(t if condition else e)
                    finally:
                        self.rollback_new_vars(branch_start)
                except BaseException:
                    self.rollback_new_vars(pre_cond)
                    raise
            case LoopStmt(c, b):
                copy = self.vars.copy()
                try:
                    while self.collapse(c):
                        self.collapse(b)
                finally:
                    self.rollback_new_vars(copy)
            case _:
                raise AnalyserException(f"Unsupported node: {node!r}")

        return None
