from pathlib import Path
import json
from tempfile import TemporaryDirectory


def save(path: Path, data: dict) -> None:
    temporary = path.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False)
    temporary.replace(path)


def load(path: Path) -> dict:
    try:
        with path.open(encoding="utf-8") as file:
            value = json.load(file)
    except FileNotFoundError:
        return {}
    if not isinstance(value, dict):
        raise ValueError("Expected a JSON object")
    return value


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        path = Path(directory) / "bookings.json"
        save(path, {"Y01": ["Анна"]})
        print(load(path))
