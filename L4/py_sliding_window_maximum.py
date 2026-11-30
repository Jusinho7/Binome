def sliding_window_maximum(nums: list[int], k: int) -> list[int]:
    if not nums or k <= 0 or k > len(nums):
        return []

    result = []

    for i in range(len(nums) - k + 1):
        maximum = nums[i]

        for j in range(i + 1, i + k):
            if nums[j] > maximum:
                maximum = nums[j]

        result.append(maximum)

    return result

def main() -> None:
    print(sliding_window_maximum([1, 3, -1, -3, 5, 3, 6, 7], 3))
    print(sliding_window_maximum([1, 2, 3, 4, 5], 2))
    print(sliding_window_maximum([5, 4, 3, 2, 1], 1))
    print(sliding_window_maximum([1, 2, 3], 3))
    print(sliding_window_maximum([1, 2, 3], 4))
    print(sliding_window_maximum([], 2))
    print(sliding_window_maximum([1, 2, 3], 0))


if __name__ == "__main__":
    main()
