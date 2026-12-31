import re

from github_client import api
from history import commit, parent, selected, workflows

for n in (5, 19, 20):
    r, s = list(selected())[n]
    c = commit(r, s)
    p = workflows(c)[0]["filename"]
    for i in api(f"repos/{r}/commits", sha=parent(c), path=p, per_page=12):
        f = next((x for x in workflows(commit(r, i["sha"])) if x["filename"] == p), {})
        print(
            r,
            i["sha"][:9],
            f.get("status"),
            i["commit"]["message"].splitlines()[0][:45],
            " ".join(
                l
                for l in f.get("patch", "").splitlines()
                if l.startswith(("+", "-"))
                and re.search("persist|permission|write|read|deny", l)
            )[:280],
        )
        if f.get(
            "status"
        ) == "added" or "+          persist-credentials: false" in f.get("patch", ""):
            break
