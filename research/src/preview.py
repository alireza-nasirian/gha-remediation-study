import json
import sys
from pathlib import Path

from github_client import raw

for f in sorted(raw.glob("*.json"), key=lambda f: f.stat().st_mtime):
    d = json.loads(Path(f).read_bytes())
    if "search/commits" not in d["url"]:
        continue
    for i in d["data"]["items"][: int(sys.argv[1])]:
        m = i["commit"]["message"]
        print(i["repository"]["full_name"], i["sha"][:9], m.splitlines()[0][:80])
