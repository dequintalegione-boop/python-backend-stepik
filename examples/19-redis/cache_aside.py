def get_free(code, database, cache):
    value = cache.get(code)
    if value is not None:
        return value
    value = database[code]
    cache[code] = value
    return value


if __name__ == "__main__":
    database = {"Y01": 2}
    cache = {}
    print(get_free("Y01", database, cache))
    database["Y01"] = 0  # Simulate the committed change.
    cache.pop("Y01", None)  # Simulate invalidation after commit.
    print(get_free("Y01", database, cache))
