def package_dependency_resolver(packages: dict[str, list[str]]) -> list[str]:
    deps = {p: {d for d in ds if d in packages} for p, ds in packages.items()}
    result = []
    while deps:
        ready = sorted(p for p, ds in deps.items() if not ds)
        if not ready:
            return []
        result += ready
        deps = {p: ds - set(ready) for p, ds in deps.items() if p not in ready}
    return result


def main() -> None:
    print(package_dependency_resolver({"app": ["database"], "database": ["driver"], "driver": []}))
    print(package_dependency_resolver({"A": [], "B": ["A"], "C": ["A", "B"]}))
    print(package_dependency_resolver({}))
    print(package_dependency_resolver({"X": ["Y"], "Y": ["X"]}))
    print(package_dependency_resolver({"web": [], "api": [], "frontend": ["web"], "backend": ["api"]}))


if __name__ == "__main__":
    main()
