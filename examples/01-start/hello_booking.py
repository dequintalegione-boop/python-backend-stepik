"""One input and one output, matching the first Python module."""

name = input("Как тебя зовут? ").strip()
print("Привет,", name or "участник")
