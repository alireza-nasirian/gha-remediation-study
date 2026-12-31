"""Context only, never add to the sample."""

import base64
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from history import api, cfg, directory, info, lock, pages, write


def lead(repo):
    u = "repos/" + repo
    changes = list(pages(u + "/commits", path=lock, until=cfg["cutoff"]))
    out = []
    for x in changes:
        c = api(u + "/commits/" + x["sha"])
        out.append(
            {
                "repository": repo,
                "sha": x["sha"],
                "url": x["html_url"],
                "date": info(x)["date"],
                "subject": info(x)["message"].splitlines()[0],
                "status": next(
                    (f["status"] for f in c["files"] if f["filename"] == lock),
                    "unknown",
                ),
            }
        )
    return out


if __name__ == "__main__":
    with ThreadPoolExecutor(2) as p:
        write(
            "historical_leads",
            [
                item
                for group in p.map(lead, ["woodbrettm/icon-sprite", "onion-lang/onion"])
                for item in group
            ],
        )
    repo = "repos/onion-lang/onion"
    runs = []
    for page in range(1, 11):
        batch = api(
            repo + "/actions/runs",
            branch="main",
            created="2026-12-06T09:00:00Z..2026-12-06T18:00:00Z",
            per_page=100,
            page=page,
        )
        for x in batch["workflow_runs"]:
            runs.append(
                {
                    k: x[k]
                    for k in [
                        "head_sha",
                        "path",
                        "event",
                        "conclusion",
                        "created_at",
                        "html_url",
                    ]
                }
            )
        if len(batch["workflow_runs"]) < 100:
            break
    if runs:
        write("onion_runs", runs)
    for ep in [
        repo + "/issues/3366",
        "repos/woodbrettm/icon-sprite/pulls/27",
        repo + "/pulls/3365",
    ]:
        x = api(ep)
        dest = Path("data") / (ep.split("/")[1] + "-" + ep.split("/")[-1] + ".json")
        dest.write_text(
            json.dumps(
                {
                    k: x.get(k)
                    for k in (
                        "html_url",
                        "title",
                        "body",
                        "created_at",
                        "merged_at",
                        "merge_commit_sha",
                        "closed_at",
                    )
                },
                indent=2,
            )
        )
    prs = api(repo + "/commits/c1c178a67765ed9709ca88815ac9cbd9988d43d3/pulls")
    print([(p["number"], p["merge_commit_sha"]) for p in prs])
    for ref in [
        "46021d92f31ba7780d85955d0259f0944ec95010",
        "c5f0afca93a52f78b0ae9e01bc3d6468eb2018d1",
        "c1c178a67765ed9709ca88815ac9cbd9988d43d3",
    ] + [p["merge_commit_sha"] for p in prs if p["merged_at"]]:
        for path in [lock, directory + "/scala.yml"]:
            f = api(repo + "/contents/" + path, ref=ref)
            dest = Path("data/onion") / ref / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(base64.b64decode(f["content"]))
    evidence = []
    for sha in [
        "46021d92f31ba7780d85955d0259f0944ec95010",
        "30bee7c6b1c1614f9c6f1147166062c5b9560d0b",
    ]:
        c = api(repo + "/commits/" + sha)
        parent = c["parents"][0]["sha"]
        evidence.append(dict(**info(c), files=[x["filename"] for x in c["files"]]))
        path = directory + "/scala.yml"
        dest = Path("data/onion") / parent / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(
            base64.b64decode(api(repo + "/contents/" + path, ref=parent)["content"])
        )
    Path("data/onion/integrations.json").write_text(json.dumps(evidence, indent=2))
