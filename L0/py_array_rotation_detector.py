def array_rotation_detector(arr1: list, arr2: list) -> bool:
<<<<<<< HEAD
    if len(arr1) != len(arr2):
        return False
    if not arr1:
        return True
    return any(arr1[i:] + arr1[:i] == arr2 for i in range(len(arr1)))
=======
    return len(arr1) == len(arr2) and any(
        arr1[i:] + arr1[:i] == arr2 for i in range(len(arr1) or 1)
    )

>>>>>>> 0948fe5 (add new modif)

def main() -> None:
    print(array_rotation_detector([1, 2, 3, 4, 5], [4, 5, 1, 2, 3]))
    print(array_rotation_detector([1, 2, 3, 4, 5], [5, 1, 2, 3, 4]))
    print(array_rotation_detector([1, 2, 3], [3, 2, 1]))
    print(array_rotation_detector([1, 2], [1, 2, 3]))
    print(array_rotation_detector([], []))


if __name__ == "__main__":
    main()
