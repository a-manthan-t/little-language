"""Command-line REPL for the little-language interpreter."""

import sys

from lark import Lark
from lark.exceptions import LarkError, VisitError

from src.analyser import Analyser
from src.errors import AnalyserException
from src.transformer import Calculator


def main() -> int:
    """Run the read-eval-print loop and return the process exit code."""
    parser = Lark.open(
        "grammar.lark", rel_to=__file__, lexer="basic", parser="lalr"
    )
    calculator = Calculator()
    analyser = Analyser()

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
            tree = calculator.transform(parser.parse(source))
            result = analyser.evaluate(tree)
            print(result if result is not None else "")
        except VisitError as exc:
            if isinstance(exc.orig_exc, AnalyserException):
                print(f"error: {exc.orig_exc}", file=sys.stderr)
            else:
                raise
        except (LarkError, AnalyserException) as exc:
            print(f"error: {exc}", file=sys.stderr)
        except KeyboardInterrupt:
            print()


if __name__ == "__main__":
    raise SystemExit(main())
