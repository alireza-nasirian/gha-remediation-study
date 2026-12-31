import base64
import csv
import difflib
import hashlib
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.append(str(Path("../src").resolve()))
import github_client
from github_client import api, pages

raw = github_client.raw

cfg = json.loads(Path("config/collection_config.yaml").read_text())
directory = ".github/workflows"
lock = directory + "/actions.lock"


def write(name, rows, fields=None):
    with open("data/" + name + ".csv", "w", newline="") as f:
        w = csv.DictWriter(f, fields or rows[0].keys())
        w.writeheader()
        w.writerows(rows)


def read(name):
    with open("data/" + name + ".csv") as f:
        return list(csv.DictReader(f))


def info(c):
    return {
        "sha": c["sha"],
        "url": c["html_url"],
        "date": c["commit"]["committer"]["date"],
        "message": c["commit"]["message"],
        "author_type": (c["author"] or {}).get("type"),
        "parents": [x["sha"] for x in c["parents"]],
    }


def prinfo(p):
    return {
        "url": p["html_url"],
        "base": p["base"]["sha"],
        "head": p["head"]["sha"],
        "merged": p["merged_at"],
        "merge": p["merge_commit_sha"],
        "type": p["user"]["type"],
        "login": p["user"]["login"],
        "body": p["body"],
        "title": p["title"],
    }


def snapshot(repo, c1, pr, case):
    root = Path("cases") / case
    root.mkdir(exist_ok=True)
    url = "repos/" + repo
    c0 = api(url + "/commits/" + c1["parents"][0]["sha"])
    states = []
    for label, c in [("before", c0), ("after", c1)]:
        files = api(url + "/contents/" + directory, ref=c["sha"])
        states.append(
            {
                x["path"]: x["sha"]
                for x in files
                if x["type"] == "file"
                and (x["path"] == lock or x["path"].endswith((".yaml", ".yml")))
            }
        )
        if label == "before" and lock in states[-1]:
            raise ValueError("lock already present")
        if label == "after" and lock not in states[-1]:
            raise ValueError("lock absent")
    a, b = states
    if not a.keys() & b.keys():
        raise ValueError("no common workflow")

    def fetch(item):
        label, path, sha = item
        data = base64.b64decode(api(url + "/git/blobs/" + sha)["content"])
        assert (
            hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
            == sha
        )
        dest = root / label / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        if path == lock:
            (root / "actions.lock").write_bytes(data)

    # Fetch shared blobs only once.
    for label, state in zip(["before", "after"], states):
        with ThreadPoolExecutor(5) as pool:
            list(pool.map(fetch, [(label, p, s) for p, s in state.items()]))
    changed = [p for p in sorted(a.keys() | b.keys()) if a.get(p) != b.get(p)]

    def lines(label, p):
        f = root / label / p
        return f.read_bytes().decode().splitlines(True) if f.exists() else []

    (root / "changes.diff").write_text(
        "".join(
            l
            for p in changed
            for l in difflib.unified_diff(
                lines("before", p), lines("after", p), "a/" + p, "b/" + p
            )
        )
    )
    meta = {
        "repository": repo,
        "C0": info(c0),
        "C1": info(c1),
        "pr": prinfo(pr) if pr else None,
        "changed": changed,
        "blobs": states,
        "comments": [],
    }
    if pr:
        for ep in ["issues", "pulls"]:
            for x in pages(url + "/" + ep + "/" + str(pr["number"]) + "/comments"):
                if x["created_at"] <= cfg["cutoff"]:
                    meta["comments"].append([x["html_url"], x["body"]])
    (root / "metadata.json").write_text(json.dumps(meta, indent=2))


if __name__ == "__main__":
    repo = cfg["calibration"]
    rr = api("repos/" + repo)
    assert not rr["fork"] and not rr["private"] and not rr["mirror_url"]
    pr = api("repos/" + repo + "/pulls/462")
    assert (
        list(pages("repos/" + repo + "/commits", path=lock, until=cfg["cutoff"]))[-1][
            "sha"
        ]
        == pr["merge_commit_sha"]
    )
    snapshot(
        repo,
        api("repos/" + repo + "/commits/" + pr["merge_commit_sha"]),
        pr,
        "LOCK-001",
    )
