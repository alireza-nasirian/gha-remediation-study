import json
import re
from pathlib import Path

from github_client import api, config, log


def search():
    hits = {}
    for s in "ABC":
        kind, date = (
            ("issues", "created") if s == "C" else ("commits", "committer-date")
        )
        for phrase in config[s]:
            q = f"{phrase} {date}:{config['start']}..{config['end']}"
            for page in range(1, min(config["pages"], 10) + 1):
                try:
                    d = api("search/" + kind, q=q, per_page=100, page=page)
                except RuntimeError:
                    log("queries", strategy=s, q=q, page=page, error=True)
                    break
                total = d["total_count"]
                log(
                    "queries",
                    strategy=s,
                    q=q,
                    page=page,
                    total=total,
                    returned=len(d["items"]),
                    incomplete=d["incomplete_results"],
                    truncated=total > 100 * page,
                )
                print(s, total, phrase, flush=True)
                for i in d["items"]:
                    r = (
                        i["repository"]["full_name"]
                        if kind == "commits"
                        else i["repository_url"].split("/repos/")[1]
                    )
                    key = (r.lower(), i.get("sha", i.get("number")))
                    row = hits.setdefault(
                        key,
                        {
                            "repo": r,
                            "url": i["html_url"],
                            "sha": i.get("sha"),
                            "message": i["commit"]["message"]
                            if kind == "commits"
                            else i["title"] + "\n" + (i["body"] or ""),
                            "sources": [],
                        },
                    )
                    row["message"] = re.sub(
                        r"sk-[a-zA-Z0-9_-]{32,}",
                        "[redacted key-like string]",
                        row["message"],
                    )
                    row["sources"].append([s, phrase])
                if page * 100 >= total:
                    break
    Path("data/hits.json").write_text(json.dumps(list(hits.values()), indent=1))


if __name__ == "__main__":
    search()
