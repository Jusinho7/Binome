def package_dependency_resolver(packages: dict[str, list[str]]) -> list[str]:
    deps = {p: set(d for d in ds if d in packages) for p, ds in packages.items()}

    dependents = {p: [] for p in packages}
    for p, ds in deps.items():
        for d in ds:
            dependents[d].append(p)

    indegree = {p: len(ds) for p, ds in deps.items()}

    result = []
    current = sorted(p for p in packages if indegree[p] == 0)

    while current:
        result.extend(current)
        next_level = []
        for p in current:
            for q in dependents[p]:
                indegree[q] -= 1
                if indegree[q] == 0:
                    next_level.append(q)
        current = sorted(next_level)

    return result if len(result) == len(packages) else []


def main() -> None:
    print(package_dependency_resolver({"app": ["database"], "database": ["driver"], "driver": []}))
    print(package_dependency_resolver({"A": [], "B": ["A"], "C": ["A", "B"]}))
    print(package_dependency_resolver({}))
    print(package_dependency_resolver({"X": ["Y"], "Y": ["X"]}))
    print(package_dependency_resolver({"web": [], "api": [], "frontend": ["web"], "backend": ["api"]}))


if __name__ == "__main__":
    main()
