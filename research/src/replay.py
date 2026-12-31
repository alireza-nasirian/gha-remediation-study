from pathlib import Path

"""Rehydrate this pilot's GET cache. Check integrity locally if OFFLINE=1."""

import csv
import hashlib
import os
import re

from github_client import api, raw


def replay():
    drift = []
    missing = []
    for row in csv.DictReader(Path("data/requests.csv").read_text().splitlines()):
        url = row["url"]
        if not (
            url.startswith(("repos/", "search/commits?", "search/issues?"))
            and not re.search(r"[{}\s]|\.\./", url)
        ):
            raise ValueError("Unexpected endpoint in manifest")
        f = raw / (hashlib.sha256(url.encode()).hexdigest() + ".json")
        if not f.exists():
            try:
                api(url)
            except RuntimeError:
                missing.append(url)
                continue
        if hashlib.sha256(f.read_bytes()).hexdigest() != row["sha256"]:
            drift.append(url)
    print(
        len(missing),
        "missing;",
        len(drift),
        "different cache envelopes (including collection dates)",
    )
    if missing or (os.getenv("OFFLINE") and drift):
        raise SystemExit(1)


if __name__ == "__main__":
    replay()
