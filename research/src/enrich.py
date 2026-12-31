import json
from pathlib import Path

from github_client import api
from history import snap

for r, s, b, p in json.loads(Path("config/selection.json").read_bytes()):
    if b:
        continue
    api("repos/" + r)
    api(f"repos/{r}/commits/{s}/pulls")
    snap(r, s, p)
