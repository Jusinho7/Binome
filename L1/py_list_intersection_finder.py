def intersect_two(a: list[int], b: list[int]) -> list[int]:
    """Intersection de deux listes triées, sans doublons."""
    result = []
    i = j = 0

    while i < len(a) and j < len(b):
        if a[i] < b[j]:
            i += 1
        elif a[i] > b[j]:
            j += 1
        else:
            # Élément commun : on l'ajoute s'il n'est pas déjà le dernier ajouté
            if not result or result[-1] != a[i]:
                result.append(a[i])
            i += 1
            j += 1

    return result


def list_intersection_finder(lists: list[list[int]]) -> list[int]:
    if not lists:
        return []

    result = lists[0]
    for lst in lists[1:]:
        result = intersect_two(result, lst)
        if not result:  # inutile de continuer : l'intersection est vide
            return []

    # Cas d'une seule liste : on supprime quand même les doublons
    if len(lists) == 1:
        result = intersect_two(result, result)

    return result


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
