import json
from datetime import datetime, timezone
from time import perf_counter
from uuid import uuid4


def write(event, request_id, level="INFO", **measurements):
    safe = {k: v for k, v in measurements.items() if k in {"status", "duration_ms"}}
    payload = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "level": level,
        "service": "booking",
        "event": event,
        "request_id": request_id,
        **safe,
    }
    print(json.dumps(payload, ensure_ascii=False))


if __name__ == "__main__":
    start = perf_counter()
    request_id = str(uuid4())
    write("request_started", request_id)
    write("request_finished", request_id, status=200, duration_ms=round((perf_counter() - start) * 1000))
