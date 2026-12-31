import base64
import json
from pathlib import Path
from urllib.parse import quote

from github_client import api


def selected():
    for r, s, b, p in json.loads(Path("config/selection.json").read_bytes()):
        yield r, s


def workflows(c):
    return [
        f
        for f in c["files"]
        if f["filename"].startswith(".github/workflows/")
        and f["filename"].endswith((".yml", ".yaml"))
    ]


def commit(r, s):
    return api(f"repos/{r}/commits/{s}")


def snap(r, s, p):
    d = api(f"repos/{r}/contents/" + quote(p), ref=s)
    return base64.b64decode(d["content"])


def parent(c):
    return c["parents"][0]["sha"]


def trace(r, s):
    c = commit(r, s)
    print(r, s[:9], c["commit"]["message"][:180].replace("\n", " "))
    for f in workflows(c)[:3]:
        p = f["filename"]
        print(
            p,
            " ".join(
                l for l in f.get("patch", "").splitlines() if l.startswith(("+", "-"))
            )[:160],
        )
        h = api(f"repos/{r}/commits", sha=parent(c), path=p, per_page=12)
        print(
            " | ".join(
                i["sha"][:9] + " " + i["commit"]["message"].splitlines()[0][:47]
                for i in h[:6]
            ),
            flush=True,
        )


if __name__ == "__main__":
    for r, s in selected():
        try:
            trace(r, s)
        except RuntimeError as e:
            print(e)
