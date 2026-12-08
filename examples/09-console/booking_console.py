from pathlib import Path
import json
import sys

DEFAULT = {"Y01": {"capacity": 1, "names": []}, "S01": {"capacity": 2, "names": []}}


def apply(state, line):
    parts = line.split()
    if parts == ["LIST"]:
        return "\n".join(f"{key} {slot['capacity'] - len(slot['names'])}" for key, slot in sorted(state.items()))
    if len(parts) != 3 or parts[0] not in {"BOOK", "CANCEL"}:
        return "INVALID"
    action, code, name = parts
    if code not in state:
        return "NOT_FOUND"
    slot = state[code]
    names = slot["names"]
    if action == "CANCEL":
        if name not in names:
            return "NOT_FOUND"
        names.remove(name)
        return "CANCELLED"
    if name in names:
        return "DUPLICATE"
    if len(names) >= slot["capacity"]:
        return "FULL"
    names.append(name)
    return "BOOKED"


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    state = json.loads(path.read_text(encoding="utf-8")) if path and path.is_file() else DEFAULT
    for line in sys.stdin:
        if line.strip() == "STOP":
            break
        print(apply(state, line))
    if path:
        draft = path.with_suffix(path.suffix + ".tmp")
        draft.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
        draft.replace(path)
