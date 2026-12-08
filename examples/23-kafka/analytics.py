import json
import sys
from collections import Counter


def summarize(lines):
    seen = set()
    counts = Counter({"booking.confirmed": 0, "booking.cancelled": 0})
    for line in lines:
        if not line.strip():
            continue
        _, raw = line.rstrip("\n").split(":", 1)
        event = json.loads(raw)
        kind = event["type"]
        event_id = event["event_id"]
        if kind not in counts or event_id in seen:
            continue
        seen.add(event_id)
        counts[kind] += 1
    return dict(counts)


if __name__ == "__main__":
    print(json.dumps(summarize(sys.stdin), sort_keys=True))
