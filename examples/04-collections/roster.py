"""A dictionary of ordered lists and a set for duplicate detection."""

schedule = {"Y01": ["Анна", "Борис", "Анна"], "S01": ["Мира"]}
for code, names in schedule.items():
    seen = set()
    unique = []
    for name in names:
        if name not in seen:
            seen.add(name)
            unique.append(name)
    print(code, ", ".join(unique))
