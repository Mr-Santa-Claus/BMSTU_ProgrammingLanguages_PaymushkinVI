from pathlib import Path
import sys

from lexer import LexError, tokenize


def main():
    if len(sys.argv) != 2:
        print("Запуск: python main.py tests/positive_01.src", file=sys.stderr)
        return 2
    try:
        tokens = tokenize(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
    except (OSError, LexError) as error:
        print(error, file=sys.stderr)
        return 1
    print(f"{'№':>3} {'Лексема':<24} {'Тип':<6} {'Строка':>6} {'Столбец':>7}")
    for number, token in enumerate(tokens, start=1):
        print(
            f"{number:3} {token.value!r:<24} {token.type:<6} "
            f"{token.line:6} {token.col:7}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
