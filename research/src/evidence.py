from collect import triples
from github_client import api
from history import parent, snap
from runs import date


def detail(r, p, b, c):
    event = {
        "a2ui-project/a2ui": "push",
        "fespino/resgraph": "push",
        "vuminhhoa/vuminhhoa": "repository_dispatch",
        "nuxeo/Nuxeo-Satori-UI": "push",
    }.get(r)
    args = {"created": date(b) + ".." + date(c), "per_page": 100}
    if event:
        args["event"] = event
    d = api(f"repos/{r}/actions/workflows/{p.split('/')[-1]}/runs", **args)
    print(r, d["total_count"])
    for i in d["workflow_runs"]:
        if i["conclusion"] in ("failure", "startup_failure"):
            jobs = api(f"repos/{r}/actions/runs/{i['id']}/jobs", per_page=100)["jobs"]
            print(
                i["html_url"],
                i["event"],
                i["head_branch"],
                i["head_sha"][:9],
                [
                    (j["name"], s["name"])
                    for j in jobs
                    for s in j.get("steps", [])
                    if s["conclusion"] == "failure"
                ][:5],
            )
            if snap(r, i["head_sha"], p) == snap(r, b["sha"], p):
                print("C1 exact file")
            elif snap(r, i["head_sha"], p) == snap(r, parent(c), p):
                print("pre-C2 exact file")
            break


if __name__ == "__main__":
    for repo, p, a, b, c in triples():
        try:
            detail(repo["full_name"], p, b, c)
        except RuntimeError:
            continue
    api("repos/fespino/resgraph/issues/12")
