def free_places(capacity: int, booked: int) -> int:
    return max(0, capacity - booked)
