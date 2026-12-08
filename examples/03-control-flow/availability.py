"""Print which demo classes still have places."""

for free in range(3, -1, -1):
    if free > 0:
        print(f"Мест осталось: {free}")
    else:
        print("Запись закрыта")
