import sys
from srcs import ConfigParser

def main():
    if len(sys.argv) != 2:
        print("usage: python3 main.py confing.json")
        sys.exit(1)
    try:
        config = ConfigParser().parse(sys.argv[1])
        for key, value in config:
            print(key, value)
    except ValueError as e:
        print(e)


if __name__ == "__main__":

    main()
