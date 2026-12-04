def constellation_mapper(stars: list[tuple[int, int]], dim: int) -> list[str]:
    s = set(stars)
    return ['' .join('*' if (r, c) in s else '.' for c in range(dim)) for r in range(dim)]


def main() -> None:
    print(constellation_mapper([(0, 0), (1, 1), (2, 2)], 3))
    print(constellation_mapper([(1, 1), (0, 1), (2, 1), (1, 0), (1, 2)], 3))
    print(constellation_mapper([], 2))
    print(constellation_mapper([(0, 0), (0, 0), (1, 1)], 2))
    print(constellation_mapper([(0, 0), (5, 5)], 3))
    print(constellation_mapper([(1, 0), (1, 1), (1, 2)], 3))


if __name__ == "__main__":
    main()
