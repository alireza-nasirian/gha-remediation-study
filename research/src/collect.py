import json
from pathlib import Path

from github_client import api
from history import commit, parent, snap, workflows


def fetch(r, s, sha, p):
    c = commit(r, s)
    assert p in [f["filename"] for f in workflows(c)]
    b = commit(r, sha)
    a = commit(r, parent(b))
    print(r, p, flush=True)
    assert (
        b["sha"] == parent(c)
        or api(f"repos/{r}/compare/{b['sha']}...{parent(c)}")["merge_base_commit"][
            "sha"
        ]
        == b["sha"]
    )
    repo = api("repos/" + r)
    assert not repo["private"]
    for i in (a, b, c):
        snap(r, i["sha"], p)
    if parent(c) != b["sha"]:
        snap(r, parent(c), p)
    for i in (b, c):
        api(f"repos/{r}/commits/{i['sha']}/pulls")
    return repo, p, a, b, c


def triples():
    for r, s, b, p in json.loads(Path("config/selection.json").read_bytes()):
        if not b:
            continue
        try:
            yield fetch(r, s, b, p)
        except (RuntimeError, StopIteration, AssertionError) as e:
            print("incomplete", r, e)


if __name__ == "__main__":
    for repo, p, a, b, c in triples():
        print("ready", repo["full_name"])
