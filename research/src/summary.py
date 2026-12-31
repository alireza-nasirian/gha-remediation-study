from ruamel.yaml import YAML

from collect import triples
from github_client import api
from history import parent, snap

for repo, p, a, b, c in triples():
    r = repo["full_name"]
    comp = (
        api(f"repos/{r}/compare/{b['sha']}...{parent(c)}")
        if parent(c) != b["sha"]
        else {}
    )
    print(
        "between",
        comp.get("total_commits", 0),
        [
            f["filename"]
            for f in comp.get("files", [])
            if f["filename"].startswith(".github/")
        ][:5],
        "PRs",
        [
            [x["number"] for x in api(f"repos/{r}/commits/{i['sha']}/pulls")]
            for i in (b, c)
        ],
    )
    y = YAML(typ="safe", pure=True).load(snap(r, c["sha"], p))
    print(
        y.get("name"),
        list(y["on"]) if type(y["on"]) == dict else y["on"],
        list(y["jobs"]),
    )
    if r.startswith(
        ("nuxeo", "LQH", "ar-io", "Harper", "bauer", "ivuor", "fespino", "Khronos")
    ):
        for j, v in y["jobs"].items():
            print(
                j,
                v.get("uses"),
                v.get("permissions"),
                [s.get("name", s.get("uses", ""))[:50] for s in v.get("steps", [])][
                    :12
                ],
            )
        if r.startswith(("LQH", "ar-io", "Harper")):
            print(c["commit"]["message"][400:1150])
