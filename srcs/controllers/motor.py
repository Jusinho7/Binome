import sys
from mazegenerator import MazeGenerator

from ..models import ConfigParser
from .app_controller import AppController


class Motor:

    def engine(self) -> None:
        if len(sys.argv) != 2:
            print("usage: python3 pac-man.py config.json")
            sys.exit(1)
        try:
            config = ConfigParser().parse(sys.argv[1])
            for key, value in config:
                print(key, value)
        except ValueError as e:
            print(e)

        try:
            gen = MazeGenerator(size=(21, 15), perfect=True, seed=42)
            AppController(
                gen,
                cell_size=64,
                highscore_filename=config.highscore_filename,
            ).run()
        except ValueError as e:
            print(f"Error: {e}")
            sys.exit(1)
        except KeyboardInterrupt:
            print("\n\033[33mWarning: Interrupted.\033[0m")
        except RuntimeError:
            message = (
                "\033[31mError: Required fallback font is not installed: "
                "Noto Sans CJK SC\033[0m"
            )
            print(message, file=sys.stderr)
