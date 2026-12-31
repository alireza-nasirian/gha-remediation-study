import re

from github_client import api, pages
from history import snap

for r, n in [
    ("fespino/resgraph", 13),
    ("a2ui-project/a2ui", 1906),
    ("KhronosGroup/SPIRV-Tools", 6790),
    ("mozilla/fxa", 20169),
    ("Arthurdw/ronky", 337),
    ("LQH-2011/start.lqh2011.com", 45),
]:
    for kind in ["pulls/{}/reviews", "pulls/{}/comments", "issues/{}/comments"]:
        try:
            items = list(pages("repos/" + r + "/" + kind.format(n)))
            print(r, kind, len(items))
            for x in items:
                body = x.get("body") or ""
                if re.search(
                    "persist-credentials|permission|failed to push", body, re.IGNORECASE
                ):
                    print(x["html_url"], body[:100])
        except RuntimeError:
            continue
r = "simonwhitaker/guardian-quiz-ios"
for x in api(
    "repos/" + r + "/actions/workflows/update-release-sentinel.yml/runs",
    created="2026-09-02..2026-12-30",
    per_page=100,
)["workflow_runs"]:
    print(x["html_url"], x["conclusion"], x["head_sha"])
    snap(r, x["head_sha"], ".github/workflows/update-release-sentinel.yml")
