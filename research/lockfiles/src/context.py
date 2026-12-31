import base64
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from history import api, cfg, directory, info, lock, pages, prinfo


def enrich(root):
    f = root / "metadata.json"
    m = json.loads(f.read_text())
    u = "repos/" + m["repository"]
    if root.name == "LOCK-013":
        p = api(u + "/pulls/4943")
        assert p["merge_commit_sha"] == m["C1"]["sha"]
        m["pr"] = prinfo(p)
    if m["pr"]:
        n = m["pr"]["url"].split("/")[-1]
        m["comments"] = [
            [x["html_url"], x["body"]]
            for ep in ["issues", "pulls"]
            for x in pages(u + "/" + ep + "/" + n + "/comments")
            if x["created_at"] <= cfg["cutoff"]
        ]
        m["pr_commits"] = [info(c) for c in pages(u + "/pulls/" + n + "/commits")]
    for x in m["comments"]:
        x[1] = re.sub(r'\?[^\s"<>)]*', "?[parameters omitted]", x[1])
    ci = api(u + "/commits/" + m["C1"]["sha"])
    m["other_paths"] = [
        x["filename"]
        for x in ci["files"]
        if not x["filename"].startswith(directory + "/")
    ]
    if root.name == "LOCK-003":
        for path in m["other_paths"] + [
            ".github/actions/" + x + "/action.yaml"
            for x in ("setup-additional-tools", "add-windowsdefender-exclusions")
        ]:
            for label, k in [("before", "C0"), ("after", "C1")]:
                file = api(u + "/contents/" + path, ref=m[k]["sha"])
                dest = root / label / path
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(base64.b64decode(file["content"]))
    if root.name == "LOCK-008":
        p = api(u + "/pulls/73")
        c = api(u + "/commits/" + p["merge_commit_sha"])
        m["completion_pr"] = prinfo(p)
        m["completion"] = info(c)
        for label, ref in [("prior", c["parents"][0]["sha"]), ("completion", c["sha"])]:
            for path in [lock, directory + "/release.yml"]:
                dest = root / label / path
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(
                    base64.b64decode(api(u + "/contents/" + path, ref=ref)["content"])
                )
    f.write_text(json.dumps(m, indent=2))


if __name__ == "__main__":
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(enrich, sorted(Path("cases").glob("LOCK-*"))))
