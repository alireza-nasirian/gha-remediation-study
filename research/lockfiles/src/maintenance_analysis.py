import json
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path

from history import api, cfg, directory, info, lock, pages


def collect(root):
    m = json.loads((root / "metadata.json").read_text())
    repo = m["repository"]
    c = m["C1"]
    start = datetime.fromisoformat(c["date"])
    end = min(start + timedelta(days=90), datetime.fromisoformat(cfg["cutoff"]))
    url = "repos/" + repo
    hist = list(
        pages(
            url + "/commits",
            path=directory,
            since=c["date"],
            until=end.isoformat().replace("+00:00", "Z"),
        )
    )

    def detail(x):
        commit = api(url + "/commits/" + x["sha"])
        files = [
            f for f in commit["files"] if f["filename"].startswith(directory + "/")
        ]
        lf = next((f for f in files if f["filename"] == lock), {})
        patch = lf.get("patch", "")
        changes = re.findall(
            r"(?m)^([+-])\s*['\"]?(\.github/workflows/[^:'\"\n]+)['\"]?:", patch
        )
        return dict(
            **info(commit),
            login=(commit["author"] or {}).get("login"),
            files=[f["filename"] for f in files],
            lock=lf.get("status", ""),
            coverage=changes,
            patches={f["filename"]: f.get("patch") for f in files},
        )

    with ThreadPoolExecutor(4) as pool:
        events = list(
            pool.map(
                detail,
                [
                    x
                    for x in reversed(hist)
                    if x["commit"]["committer"]["date"] > c["date"]
                ],
            )
        )
    print(root, len(events), flush=True)
    (root / "followup.json").write_text(json.dumps(events, indent=2))


if __name__ == "__main__":
    for root in sorted(Path("cases").glob("LOCK-*")):
        collect(root)
