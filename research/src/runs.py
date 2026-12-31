import datetime as dt

from collect import triples
from github_client import api, config


def date(i):
    return i["commit"]["committer"]["date"]


def runs(r, p, b, c):
    start = dt.datetime.fromisoformat(date(b)) - dt.timedelta(days=14)
    end = min(
        dt.datetime.fromisoformat(date(c)) + dt.timedelta(days=7),
        dt.datetime.fromisoformat(config["end"] + "T23:59:59Z"),
    )
    return api(
        f"repos/{r}/actions/workflows/{p.split('/')[-1]}/runs",
        created=start.strftime("%FT%TZ") + ".." + end.strftime("%FT%TZ"),
        per_page=100,
    )


if __name__ == "__main__":
    for repo, p, a, b, c in triples():
        r = repo["full_name"]
        try:
            d = runs(r, p, b, c)
            print(r, date(b), date(c), d["total_count"])
            for i in d["workflow_runs"]:
                if i["conclusion"] == "failure" and date(b) <= i["created_at"] <= date(
                    c
                ):
                    jobs = api(f"repos/{r}/actions/runs/{i['id']}/jobs", per_page=100)[
                        "jobs"
                    ]
                    print(
                        i["html_url"],
                        i["event"],
                        i["head_sha"][:9],
                        [
                            (j["name"], s["name"])
                            for j in jobs
                            for s in j.get("steps", [])
                            if s["conclusion"] == "failure"
                        ][:5],
                    )
                    break
        except RuntimeError:
            continue
