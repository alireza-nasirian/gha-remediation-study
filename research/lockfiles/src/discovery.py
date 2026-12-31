import hashlib
import json
from pathlib import Path

from history import api, cfg, lock, raw, write


def discover():
    rows = []
    queries = []
    for mode, terms in json.loads(
        Path("config/search_queries.yaml").read_text()
    ).items():
        for term in terms:
            date = cfg["cutoff"][:10]
            q = {
                "code": term,
                "commits": f'"{term}" committer-date:<={date}',
                "issues": '"actions.lock" '
                + term.split(" ", 1)[-1]
                + f" created:<={date}",
            }[mode] + ("" if mode == "code" and term != terms[0] else " is:public")
            i = len(queries) + 1
            res = api("search/" + mode, q=q, page=1, per_page=100)
            from urllib.parse import urlencode

            endpoint = (
                "search/" + mode + "?" + urlencode({"q": q, "page": 1, "per_page": 100})
            )
            at = json.loads(
                (
                    raw / (hashlib.sha256(endpoint.encode()).hexdigest() + ".json")
                ).read_bytes()
            )["at"]
            queries.append(
                {
                    "id": i,
                    "mode": mode,
                    "q": q,
                    "page": 1,
                    "at": at,
                    "total": res["total_count"],
                    "returned": len(res["items"]),
                    "incomplete": res["incomplete_results"],
                }
            )
            for x in res["items"]:
                if x.get("repository", {}).get("private"):
                    continue
                repo = x["html_url"].split("github.com/")[-1].split("/")
                rows.append(
                    {
                        "query": i,
                        "repository": "/".join(repo[:2]),
                        "url": x["html_url"],
                        "exact_path": x.get("path") == lock,
                        "subject": (
                            x.get("title") or x.get("commit", {}).get("message", "")
                        ).split("\n")[0][:180],
                    }
                )
            print(i, len(rows), flush=True)
            if i == 7:
                write("seed", rows)
            write("queries", queries)
            if rows:
                write("candidates", rows)


if __name__ == "__main__":
    discover()
