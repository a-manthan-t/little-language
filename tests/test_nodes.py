"""Smoke tests for AST node annotations and definitions."""

import typing
import unittest

from src.nodes import (
    AssignStmt,
    Block,
    CondStmt,
    Expr,
    LoopStmt,
    OpFunc,
    OperatorFactory,
    PassStmt,
    RuleCallback,
    Stmt,
    StmtCallback,
    ThenStmt,
)


class NodeAnnotationTests(unittest.TestCase):
    """Verify that node type annotations resolve at runtime."""

    def test_dataclass_type_hints_resolve(self) -> None:
        """Every node dataclass exposes resolvable type hints."""
        node_classes = (
            Expr,
            Stmt,
            PassStmt,
            AssignStmt,
            ThenStmt,
            CondStmt,
            LoopStmt,
        )
        for cls in node_classes:
            with self.subTest(cls=cls):
                hints = typing.get_type_hints(cls)
                self.assertEqual(set(hints), set(cls.__dataclass_fields__))

    def test_type_aliases_resolve(self) -> None:
        """Type aliases evaluate without unresolved forward references."""
        aliases = (
            Block,
            OpFunc,
            RuleCallback,
            OperatorFactory,
            StmtCallback,
        )
        for alias in aliases:
            with self.subTest(alias=alias):
                self.assertIsNotNone(alias.__value__)


if __name__ == "__main__":
    unittest.main()
