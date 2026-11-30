def merge_sorted_lists(lists: list[list[int]]) -> list[int]:
    pile = []
    pia = []

    for sous_liste in lists:
        for valeur in sous_liste:
            pile.append(valeur)

    while pile:
        r = min(pile)
        pia.append(r)
        pile.remove(r)

    return pia


def main() -> None:
    print(merge_sorted_lists([[1, 3, 5], [2, 4, 6]]))
    print(merge_sorted_lists([[1, 5, 9], [2, 3, 8], [4, 6, 7]]))
    print(merge_sorted_lists([[5], [1, 3], [2, 4]]))
    print(merge_sorted_lists([[1, 1, 2], [2, 3, 3]]))
    print(merge_sorted_lists([[], [1, 2, 3]]))
    print(merge_sorted_lists([[]]))
    print(merge_sorted_lists([[-5, -1, 0], [-3, 2, 4]]))
    print(merge_sorted_lists([[10], [10], [10]]))


if __name__ == "__main__":
    main()
