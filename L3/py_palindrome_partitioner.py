def palindrome_partitioner(s: str) -> int:
    n = len(s)

    if n <= 1:
        return 0

    dp = [0] * (n + 1)

    for i in range(1, n + 1):
        dp[i] = i

        for j in range(i):
            sub = s[j:i]

            if sub == sub[::-1]:
                dp[i] = min(dp[i], dp[j] + 1)

    return dp[n] - 1


def main() -> None:
    print(palindrome_partitioner("aab"))
    print(palindrome_partitioner("aba"))
    print(palindrome_partitioner("abc"))
    print(palindrome_partitioner(""))
    print(palindrome_partitioner("a"))


if __name__ == "__main__":
    main()
