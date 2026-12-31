import datetime as dt
import json
import re
from pathlib import Path

from github_client import api, config
from history import commit, workflows
from runs import date


def scan(r, s):
    c = commit(r, s)
    start = dt.datetime.fromisoformat(date(c))
    cap = dt.datetime.fromisoformat(config["end"] + "T23:59:59Z")
    stop = min(start + dt.timedelta(days=config["window"]), cap)
    repo = api("repos/" + r)
    assert not repo["private"]
    paths = [f["filename"] for f in workflows(c)]
    row = {
        "repo": r,
        "sha": s,
        "start": date(c),
        "until": stop.isoformat(),
        "censored": (stop - start).days < config["window"],
        "paths": paths,
        "changes": [],
        "branch": repo["default_branch"],
    }
    if not paths:
        return row
    # Include all workflow changes irrespective of their messages.
    h = api(
        f"repos/{r}/commits",
        sha=row["branch"],
        path=".github/workflows",
        since=date(c),
        until=stop.strftime("%FT%TZ"),
        per_page=100,
    )
    row.update(
        visible=any(i["sha"] == s for i in h),
        truncated=len(h) >= 100,
        count_page1=len(h),
    )
    for i in reversed(h):
        for f in workflows(commit(r, i["sha"])):
            changes = [
                l
                for l in f.get("patch", "").splitlines()
                if re.match(
                    r"^[+-]\s*(persist-credentials:|permissions:|[a-z-]+:\s*(read|write|none)\b)",
                    l,
                )
            ]
            if changes:
                row["changes"].append(
                    {"sha": i["sha"], "path": f["filename"], "diff": changes}
                )
    return row


if __name__ == "__main__":
    hits = json.loads(Path("data/hits.json").read_bytes())
    result = []
    for q in config["B"]:
        for i in [i for i in hits if ["B", q] in i["sources"]][:2]:
            try:
                row = scan(i["repo"], i["sha"])
            except (AssertionError, RuntimeError):
                row = {"repo": i["repo"], "sha": i["sha"], "error": True}
            print(row["repo"], len(row.get("changes", [])), flush=True)
            result.append(row)
            Path("data/forward.json").write_text(json.dumps(result, indent=2))
