import datetime as dt

from collect import triples
from github_client import api, config
from history import snap
from runs import date, runs


def context(r, p, b, c):
    page = runs(r, p, b, c)
    rows = page["workflow_runs"][:]
    for n in range(2, min(10, (page["total_count"] + 99) // 100) + 1):
        start = dt.datetime.fromisoformat(date(b)) - dt.timedelta(days=14)
        end = min(
            dt.datetime.fromisoformat(date(c)) + dt.timedelta(days=7),
            dt.datetime.fromisoformat(config["end"] + "T23:59:59Z"),
        )
        rows.extend(
            api(
                f"repos/{r}/actions/workflows/{p.split('/')[-1]}/runs",
                created=start.strftime("%FT%TZ") + ".." + end.strftime("%FT%TZ"),
                per_page=100,
                page=n,
            )["workflow_runs"]
        )
    return list({x["id"]: x for x in rows}.values())


def validate(repo, p, a, b, c):
    r = repo["full_name"]
    print(r, repo["description"])
    rows = context(r, p, b, c)
    for k, i in enumerate([a, b, c]):
        pool = [
            x
            for x in rows
            if int(x["created_at"] >= date(b)) + int(x["created_at"] >= date(c)) == k
            and x["conclusion"]
            in (["failure", "startup_failure"] if k == 1 else ["success"])
        ]
        if r in ("fespino/resgraph", "a2ui-project/a2ui", "nuxeo/Nuxeo-Satori-UI"):
            pool = [x for x in pool if x["event"] == "push"]
        if k == 2:
            pool.reverse()
        if pool:
            x = pool[0]
            print(
                k,
                x["html_url"],
                x["event"],
                x["conclusion"],
                x["head_sha"][:9],
                snap(r, x["head_sha"], p) == snap(r, i["sha"], p),
            )


if __name__ == "__main__":
    for t in triples():
        try:
            validate(*t)
        except RuntimeError:
            continue
