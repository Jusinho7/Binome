import sys
from srcs import ConfigParser, Display
from mazegenerator import MazeGenerator


def main() -> None:
    if len(sys.argv) != 2:
        print("usage: python3 pac-man.py confing.json")
        sys.exit(1)
    try:
        config = ConfigParser().parse(sys.argv[1])
        for key, value in config:
            print(key, value)
    except ValueError as e:
        print(e)

    try:
        gen = MazeGenerator(size=(21, 15), perfect=True, seed=42)
        Display(gen, cell_size=64).run()
    except (ValueError, KeyboardInterrupt) as e:
        print(e)


if __name__ == "__main__":
    main()
