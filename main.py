import sys

from lark import Lark
from lark.exceptions import LarkError, VisitError

from src.analyser import Analyser, AnalyserException
from src.transformer import Calculator


# The code below is `Calculator().transform(parser.parse(input()))`
# but with a REPL and error handling for convenience (courtesy of AI).
def main():
    parser = Lark.open("grammar.lark", rel_to=__file__, lexer="basic", parser="lalr")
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
            analyser.type_check(tree)
            result = analyser.collapse(tree)
            print(result if result is not None else "")
        except VisitError as exc:
            if isinstance(exc.orig_exc, ZeroDivisionError):
                print("error: division by zero", file=sys.stderr)
            else:
                raise
        except (LarkError, AnalyserException, ZeroDivisionError) as exc:
            print(f"error: {exc}", file=sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())
