import pytest
from booking_rules import free_places


@pytest.mark.parametrize(
    ("capacity", "names", "expected"),
    [(1, [], 1), (1, ["Анна"], 0), (0, [], 0)],
)
def test_free_places(capacity, names, expected):
    assert free_places(capacity, names) == expected


def test_rejects_negative_capacity():
    with pytest.raises(ValueError):
        free_places(-1, [])
