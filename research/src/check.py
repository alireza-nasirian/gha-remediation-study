import re

from github_client import api
from history import commit, parent, selected, workflows

for r, s in list(selected())[12:]:
    c = commit(r, s)
    print(r, c["commit"]["message"][:430])
    p = workflows(c)[0]["filename"]
    for i in api(f"repos/{r}/commits", sha=parent(c), path=p, per_page=12)[
        : (1 if not "Harper" in r else 9)
    ]:
        f = next((x for x in workflows(commit(r, i["sha"])) if x["filename"] == p), {})
        print(
            i["sha"][:9],
            f.get("status"),
            " ".join(
                l
                for l in f.get("patch", "").splitlines()
                if l.startswith(("+", "-"))
                and re.search("permission|write|read|deny", l)
            )[:190],
        )
