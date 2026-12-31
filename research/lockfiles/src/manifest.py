import hashlib
import json

from history import raw, write


def export():
    requests = []
    for path in raw.glob("*.json"):
        payload = path.read_bytes()
        entry = json.loads(payload)
        requests.append(
            {
                "endpoint": entry["url"],
                "at": entry["at"],
                "sha256": hashlib.sha256(payload).hexdigest(),
            }
        )
    write("requests", sorted(requests, key=lambda x: x["at"]))
    write(
        "retries",
        [json.loads(line) for line in (raw / "errors.jsonl").read_text().splitlines()]
        if (raw / "errors.jsonl").exists()
        else [],
        ["at", "url", "status", "attempt"],
    )


if __name__ == "__main__":
    export()
