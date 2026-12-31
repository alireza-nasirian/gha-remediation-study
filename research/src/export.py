import csv
import datetime as dt
import difflib
import hashlib
import json
import os
import statistics
from collections import Counter
from pathlib import Path

from collect import triples
from extract import classify, parse, settings
from github_client import api, config, raw
from history import commit, parent, selected, snap, workflows
from runs import date
from verify import context

manual = list(
    csv.DictReader(
        Path("config/adjudication.psv").read_text().splitlines(), delimiter="|"
    )
)
other = json.loads(Path("config/other.json").read_bytes())


def dump(file, data):
    Path(file).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def table(path, rows, fields=None):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields or list(rows[0]))
        w.writeheader()
        for row in rows:
            w.writerow(
                {
                    k: json.dumps(v, ensure_ascii=False)
                    if isinstance(v, (list, dict))
                    else v
                    for k, v in row.items()
                }
            )


def meta(c):
    return {
        "sha": c["sha"],
        "url": c["html_url"],
        "date": date(c),
        "message": c["commit"]["message"],
        "parents": [p["sha"] for p in c["parents"]],
        "tree": c["commit"]["tree"]["sha"],
    }


def info(url):
    return json.loads(
        (raw / (hashlib.sha256(url.encode()).hexdigest() + ".json")).read_bytes()
    )["at"]


def link(r, i):
    prs = api(f"repos/{r}/commits/{i['sha']}/pulls")
    return next(
        (
            x["html_url"]
            for x in prs
            if x["base"]["repo"]["full_name"].lower() == r.lower()
        ),
        None,
    )


def compare(r, b, c):
    if parent(c) == b["sha"]:
        return []
    d = api(f"repos/{r}/compare/{b['sha']}...{parent(c)}")
    assert d["total_commits"] == len(d["commits"]) and d["status"] == "ahead"
    return [meta(i) for i in d["commits"]]


def run_rows(r, p, states, b, c):
    pool = context(r, p, b, c)
    if r.startswith("simonwhitaker/"):
        pool += api(
            "repos/" + r + "/actions/workflows/update-release-sentinel.yml/runs",
            created="2026-09-02..2026-12-30",
            per_page=100,
        )["workflow_runs"]
    out = []
    for x in sorted(pool, key=lambda i: i["created_at"]):
        period = ["before", "interval", "after"][
            int(x["created_at"] >= date(b)) + int(x["created_at"] >= date(c))
        ]
        try:
            blob = snap(r, x["head_sha"], p)
            match = ",".join(k for k, v in states.items() if blob == v) or "different"
        except RuntimeError:
            match = None
        jobs = []
        try:
            for j in api(f"repos/{r}/actions/runs/{x['id']}/jobs", per_page=100)[
                "jobs"
            ]:
                jobs.extend(
                    s["name"]
                    for s in j.get("steps", [])
                    if s["conclusion"] == "failure"
                )
        except RuntimeError:
            pass
        out.append(
            dict(
                period=period,
                **{
                    k: x.get(k)
                    for k in [
                        "html_url",
                        "head_sha",
                        "created_at",
                        "head_branch",
                        "event",
                        "conclusion",
                        "run_attempt",
                    ]
                },
                head_blob_matches=match,
                failed_steps=jobs or None,
            )
        )
    return out


def build(t, idx, decision):
    repo, p, a, b, c = t
    r = repo["full_name"]
    states = {
        k: snap(r, s, p)
        for k, s in zip(
            ["before", "hardened", "pre_correction", "corrected"],
            [a["sha"], b["sha"], parent(c), c["sha"]],
        )
    }
    docs = [parse(v) for v in states.values()]
    x, y, w, z = map(settings, docs)
    sequence = compare(r, b, c)
    row = {
        "repository": r,
        "repository_url": repo["html_url"],
        "primary_language": repo["language"],
        "stars": repo["stargazers_count"],
        "archived": repo["archived"],
        "fork": repo["fork"],
        "default_branch": repo["default_branch"],
        "collection_timestamp": info("repos/" + r),
        "workflow_path": p,
        "workflow_name": docs[-1].get("name"),
        "relevant_trigger": list(docs[-1]["on"])
        if isinstance(docs[-1]["on"], dict)
        else docs[-1]["on"],
        "c0_workflow_path": p,
        "original_configuration": x,
        "hardened_configuration": y,
        "corrected_configuration": z,
        "pre_correction": w,
        "intermediate_count": len(sequence),
    }
    for j, i in enumerate([a, b, c]):
        for k in ("sha", "url", "date", "message"):
            row[f"c{j}_{k}"] = meta(i)[k]
        if j:
            row[f"c{j}_pr_url"] = link(r, i)
    row["days_until_correction"] = round(
        (
            dt.datetime.fromisoformat(date(c)) - dt.datetime.fromisoformat(date(b))
        ).total_seconds()
        / 86400,
        6,
    )
    if not decision:
        return row
    row.update(decision)
    pat = classify(x, y, z, row["affected_job"])
    assert pat and pat == classify(x, w, z, row["affected_job"]), r
    assert (
        not (repo["private"] or repo["fork"])
        and parent(b) == a["sha"]
        and date(a) <= date(b) <= date(c) <= config["end"] + "T23:59:59Z"
    )
    cred = pat.startswith("persistence")
    records = run_rows(r, p, states, b, c)
    failures = [
        v
        for v in records
        if v["period"] == "interval"
        and v["conclusion"] in ["failure", "startup_failure"]
        and v["head_blob_matches"]
        and "pre_correction" in v["head_blob_matches"]
    ]
    if r.startswith(("a2ui", "nuxeo", "fespino")):
        failures = [v for v in failures if v["event"] == "push"]
    failure = failures[-1] if failures else None
    row.update(
        case_id=f"CASE-{idx:03}",
        hardening_category="Credential persistence"
        if cred
        else "GITHUB_TOKEN permissions",
        structural_pattern=pat,
        affected_operation=row["expected_functionality"],
        intended_security_property="Keep checkout credentials unavailable to later Git operations by default."
        if cred
        else {
            "00e99a616": "Restrict the CI token to read access.",
            "429fa2fe7": "Remove pull-request write access.",
            "433604ae1": "Deny all caller scopes.",
        }[decision["key"]],
        evidence_type="Corrective commit" + (" and interval run" if failure else ""),
        evidence_url=c["html_url"],
        evidence_excerpt=row["c2_message"].strip()[:600],
        interval_run=failure["html_url"] if failure else None,
        issue_url="https://github.com/fespino/resgraph/issues/12"
        if r.startswith("fespino")
        else None,
        confidence_level="High",
        reproducibility_assessment="Historical evidence only. No controlled reproduction.",
        inclusion_status="Accepted",
        exclusion_reason=None,
        manual_review_status="Single analyst, documented attribution",
    )
    folder = Path("cases") / row["case_id"]
    folder.mkdir(exist_ok=True)
    if records:
        row["later_success"] = next(
            (
                i["html_url"]
                for i in records
                if i["period"] == "after"
                and i["conclusion"] == "success"
                and "corrected" in (i["head_blob_matches"] or "")
            ),
            None,
        )
    else:
        row["later_success"] = None
    for k, v in states.items():
        (folder / (k + ".yml")).write_bytes(v)
    dump(folder / "metadata.json", row)
    dump(
        folder / "commits.json",
        {"triple": list(map(meta, [a, b, c])), "intervening": sequence},
    )
    dump(
        folder / "checksums.json",
        {k: hashlib.sha256(v).hexdigest() for k, v in states.items()},
    )
    if records:
        table(folder / "runs.csv", records)
    patch = ""
    for old, new in zip(states, list(states)[1:]):
        patch += "".join(
            difflib.unified_diff(
                states[old].decode().splitlines(True),
                states[new].decode().splitlines(True),
                old,
                new,
            )
        )
    (folder / "changes.diff").write_text(patch)
    labels = ["C0", "C1", "C2"]
    links = " · ".join(
        f"[{label}]({i['html_url']})" for label, i in zip(labels, [a, b, c])
    )
    more = " · ".join(
        f"[{k.replace('_url', '').replace('_', ' ').title().replace(' Pr', ' PR')}]({row[k]})"
        for k in [
            "c1_pr_url",
            "c2_pr_url",
            "issue_url",
            "interval_run",
            "later_success",
        ]
        if row[k]
    )
    counts = {
        k: dict(Counter(v["conclusion"] for v in records if v["period"] == k))
        for k in ["before", "interval", "after"]
    }
    excerpt = "\n".join("> " + s for s in row["evidence_excerpt"].splitlines())
    (folder / "evidence.md").write_text(f"""# {row["case_id"]} · {r}

{links}

{more}

`{p}` · `{row["affected_job"]}` · {row["affected_step"]}

## What broke

{row["triggering_context"]}. Expected operation — {row["expected_functionality"]}. Reported failure — {row["observed_failure"]}.

## Attribution and repair

{row["intended_security_property"]} {row["causal_explanation"]}

{len(sequence)} intervening commits. The workflow was {"byte-identical to C1" if states["pre_correction"] == states["hardened"] else "modified after C1"} immediately before correction. See [the three diffs](changes.diff) and [commit history](commits.json).

Targeted property after C2 — **{row["security_property_after_correction"]}**. This judgment is local to the selected operation.

## Corrective commit excerpt

{excerpt}

## Run context and uncertainty

`{json.dumps(counts)}`

Counts use time windows, including other branches or events. A run conclusion alone cannot identify the cause or establish a successful side effect. {row["alternative_explanations"]}

High confidence in documented attribution. No controlled reproduction.
""")
    return row


def export():
    os.environ["OFFLINE"] = "1"
    ts = {t[-1]["sha"][:9]: t for t in triples()}
    assert len(ts) == 17
    accepted = [build(ts[d["key"]], n, d) for n, d in enumerate(manual, 1)]
    reviewed = {row["key"]: row for row in accepted}
    for r, s in selected():
        key = s[:9]
        if key not in other:
            continue
        status, why = other[key]
        c = commit(r, s)
        row = (
            build(ts[key], 0, None)
            if key in ts
            else {
                "repository": r,
                "repository_url": "https://github.com/" + r,
                "c2_sha": s,
                "c2_url": c["html_url"],
                "c2_message": c["commit"]["message"],
                "c2_date": date(c),
                "workflow_path": workflows(c)[0]["filename"],
            }
        )
        if key not in ts:
            repo = api("repos/" + r)
            doc = parse(snap(r, s, row["workflow_path"]))
            row.update(
                primary_language=repo["language"],
                stars=repo["stargazers_count"],
                archived=repo["archived"],
                fork=repo["fork"],
                default_branch=repo["default_branch"],
                collection_timestamp=info("repos/" + r),
                workflow_name=doc.get("name"),
                corrected_configuration=settings(doc),
                c2_pr_url=link(r, c),
            )
        reviewed[key] = dict(
            row,
            key=key,
            inclusion_status=status,
            confidence_level="Rejected" if status == "Rejected" else "Low",
            exclusion_reason=why,
            manual_review_status="Screened",
        )
    hits = json.loads(Path("data/hits.json").read_bytes())
    groups = {}
    known = {}
    for f in sorted(raw.glob("*.json")):
        val = json.loads(f.read_bytes())
        if val["url"].startswith("search/commits"):
            for obj in val["data"]["items"]:
                repo = obj["repository"]
                assert not repo["private"]
                known[repo["full_name"].lower()] = {
                    "fork": repo.get("fork"),
                    "collection_timestamp": val["at"],
                }

    merged = {
        row["c2_pr_url"]: row["c2_sha"]
        for row in reviewed.values()
        if row.get("c2_pr_url") and row.get("c1_pr_url") != row["c2_pr_url"]
    }
    for hit in hits:
        k = hit["sha"] or merged.get(hit["url"], hit["url"])
        groups.setdefault(k, []).append(hit)
    rows = []
    for k, h in groups.items():
        i = h[0]
        row = reviewed.get(
            k[:9],
            {
                "case_id": None,
                "repository": i["repo"],
                "repository_url": "https://github.com/" + i["repo"],
                "inclusion_status": "Pending",
                "manual_review_status": "Unscreened",
                "confidence_level": None,
            },
        )
        if row["inclusion_status"] == "Pending":
            row.update(known.get(i["repo"].lower(), {}))
        if k[:9] in reviewed:
            assert k == row["c2_sha"]
        rows.append(
            dict(
                row,
                lead_id=k,
                source_urls=[v["url"] for v in h],
                search_sources=[s for v in h for s in v["sources"]],
                lead_title=i["message"].splitlines()[0],
            )
        )
    assert (
        len([v for v in rows if v["inclusion_status"] != "Pending"])
        == len(reviewed)
        == 21
    )
    fields = list(dict.fromkeys(k for v in rows for k in v))
    table("data/candidates/candidates.csv", rows, fields)
    table("data/validated/validated_cases.csv", accepted)
    table(
        "data/excluded/excluded_cases.csv",
        [i for i in rows if i["inclusion_status"] == "Rejected"],
        fields,
    )
    table(
        "data/candidates/inconclusive.csv",
        [i for i in rows if i["inclusion_status"] == "Inconclusive"],
        fields,
    )
    queries = {}
    manifest = []
    for f in sorted(raw.glob("*.json")):
        v = json.loads(f.read_bytes())
        url, d = v["url"], v["data"]
        manifest.append(
            {
                "url": url,
                "at": v["at"],
                "cache": f.name,
                "sha256": hashlib.sha256(f.read_bytes()).hexdigest(),
            }
        )
        if url.startswith("search/"):
            from urllib.parse import parse_qs

            q = parse_qs(url.split("?")[1])
            queries[url] = {
                "query": q["q"][0],
                "at": v["at"],
                "page": q["page"][0],
                "total": d["total_count"],
                "returned": len(d["items"]),
                "incomplete": d["incomplete_results"],
                "truncated": d["total_count"]
                > int(q["page"][0]) * int(q["per_page"][0]),
            }
    table("data/requests.csv", manifest)
    if (raw / "errors.jsonl").exists():
        Path("data/errors.jsonl").write_bytes((raw / "errors.jsonl").read_bytes())
    table("data/queries.csv", list(queries.values()))
    stats = {
        "retrieved": sum(x["returned"] for x in queries.values()),
        "repo_hits": len(hits),
        "repos": len({x["repo"].lower() for x in hits}),
        "leads": len(rows),
        "status": Counter(x["inclusion_status"] for x in rows),
        "interval_runs": sum(bool(v["interval_run"]) for v in accepted),
    }
    for k in [
        "hardening_category",
        "regression_category",
        "correction_type",
        "security_property_after_correction",
    ]:
        stats[k] = Counter(x[k] for x in accepted)
    days = [i["days_until_correction"] for i in accepted]
    stats.update(
        min_days=min(days), max_days=max(days), median_days=statistics.median(days)
    )
    dump("analysis/counts.json", stats)
    print(stats)


if __name__ == "__main__":
    export()
