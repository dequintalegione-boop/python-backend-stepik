"""Use integer kopecks for fixed-precision examples."""

cost_kopecks = 35050
visits = 3
total = cost_kopecks * visits
rubles, kopecks = divmod(total, 100)
print(f"За {visits} занятия: {rubles}.{kopecks:02} ₽")
