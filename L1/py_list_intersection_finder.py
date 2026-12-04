def list_intersection_finder(lists: list[list[int]]) -> list[int]:
    if not lists:
        return []

    pile = []
    for i in lists[0]:
        if all(i in j for j in lists):
            pile.append(i)

    return sorted(set(pile))


def main() -> None: 
    print(list_intersection_finder([[1, 2, 3], [2, 3, 4], [2, 3, 5]]))
    print(list_intersection_finder([[1, 2, 3, 4], [2, 4, 6, 8], [4, 8, 12]]))
    print(list_intersection_finder([[1, 1, 2, 3], [1, 2, 2, 3], [1, 2, 3, 3]]))
    print(list_intersection_finder([[1, 2, 3], [4, 5, 6]]))
    print(list_intersection_finder([]))
    print(list_intersection_finder([[1, 2, 3], []]))
    print(list_intersection_finder([[5]]))


if __name__ == "__main__":
    main()
