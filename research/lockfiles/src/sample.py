import json
import random
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from history import api, cfg, lock, pages, raw, read, snapshot, write
from migration_analysis import analyze


def frame():
    names = {}
    for r in read("seed"):
        if int(r["query"]) > 7:
            continue
        if r["exact_path"] == "True" or re.search(
            r"(?i)actions\.lock|gh.actions.lock|workflow (dependency )?lock|github actions lock|lock action dependencies",
            r["subject"],
        ):
            names[r["repository"].lower()] = r["repository"]
    names.pop(cfg["calibration"], None)
    order = sorted(names)
    random.Random(cfg["seed"]).shuffle(order)
    return [names[x] for x in order]


def screen(repo):
    url = "repos/" + repo
    rr = api(url)
    if rr["private"] or rr["fork"] or rr["mirror_url"]:
        raise ValueError("private/fork/mirror")
    hist = list(pages(url + "/commits", path=lock, until=cfg["cutoff"]))
    if not hist:
        raise ValueError("no path history by cutoff")
    first = hist[-1]
    if not first["parents"]:
        raise ValueError("initial commit")
    prs = api(url + "/commits/" + first["sha"] + "/pulls")
    merged = [
        p
        for p in prs
        if p["merged_at"]
        and p["merged_at"] <= cfg["cutoff"]
        and p["base"]["ref"] == rr["default_branch"]
    ]
    if len(merged) > 1:
        raise ValueError("multiple associated integrations")
    pr = merged[0] if merged else None
    c = api(url + "/commits/" + (pr["merge_commit_sha"] if pr else first["sha"]))
    if c["commit"]["committer"]["date"] > cfg["cutoff"]:
        raise ValueError("integration after cutoff")
    if not any(f["filename"] == lock and f["status"] == "added" for f in c["files"]):
        raise ValueError("addition not verified")
    return c, pr, rr, first["sha"]


def attempt(repo):
    try:
        return screen(repo)
    except (RuntimeError, ValueError) as e:
        return e


def sample():
    order = frame()
    order = order[:16]
    order.append(order.pop(order.index(cfg["deferred"])))
    Path("config/order.json").write_text(json.dumps(order, indent=1))
    accepted = []
    excluded = []
    seen = set()
    for i in range(0, len(order), 5):
        with ThreadPoolExecutor(5) as pool:
            results = list(pool.map(attempt, order[i : i + 5]))
        for repo, result in zip(order[i : i + 5], results):
            case = f"LOCK-{2 + len(accepted):03d}"
            print(case, repo, flush=True)
            try:
                if isinstance(result, Exception):
                    raise result
                c, p, rr, first = result
                if first in seen:
                    raise ValueError("duplicate history")
                tmp = raw / repo.replace("/", "_") / case
                tmp.parent.mkdir(exist_ok=True)
                root = Path("cases") / case
                if not root.exists():
                    snapshot(repo, c, p, tmp.resolve())
                    l, _ = analyze(tmp)
                    if not (
                        set(l.paths)
                        & set(
                            json.loads((tmp / "metadata.json").read_text())["blobs"][0]
                        )
                    ):
                        raise ValueError("no existing workflow onboarded")
                    tmp.rename(root)
                assert (
                    json.loads((root / "metadata.json").read_text())["repository"]
                    == repo
                )
                accepted.append(
                    {
                        "case": case,
                        "repository": repo,
                        "branch": rr["default_branch"],
                        "description": rr["description"],
                        "first": first,
                    }
                )
                seen.add(first)
                write("selection", accepted)
            except (RuntimeError, ValueError, KeyError) as e:
                print("exclude", e, flush=True)
                excluded.append({"repository": repo, "reason": str(e)})
            write("excluded_cases", excluded, ["repository", "reason"])
            if len(accepted) == cfg["sample"]:
                return


if __name__ == "__main__":
    sample()
