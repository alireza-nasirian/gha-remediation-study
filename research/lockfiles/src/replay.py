"""Refill the local cache for precisely the frozen GET list."""

import hashlib

from history import api, raw, read

for row in read("requests"):
    endpoint = row["endpoint"]
    api(endpoint)
    payload = (
        raw / (hashlib.sha256(endpoint.encode()).hexdigest() + ".json")
    ).read_bytes()
    if hashlib.sha256(payload).hexdigest() != row["sha256"]:
        print("Cache envelope changed (includes time)", endpoint)
