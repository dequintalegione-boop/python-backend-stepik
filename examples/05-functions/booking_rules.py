"""A rule that does not read or write global state."""


def free_places(capacity: int, names: list[str]) -> int:
    if capacity < 0:
        raise ValueError("capacity must be non-negative")
    return max(0, capacity - len(names))


if __name__ == "__main__":
    print(free_places(3, ["Анна", "Мира"]))
