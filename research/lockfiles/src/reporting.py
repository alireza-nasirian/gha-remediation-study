import hashlib
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path

from ruamel.yaml import YAML

from history import cfg, lock, write
from lockfile_parser import key
from migration_analysis import analyze, compare, parse


def delta(a, b, path=""):
    if type(a) == type(b) and isinstance(a, dict):
        for k in sorted(a.keys() | b.keys(), key=str):
            if k not in a or k not in b:
                yield path + "/" + str(k)
            else:
                yield from delta(a[k], b[k], path + "/" + str(k))
    elif isinstance(a, list) and isinstance(b, list):
        for i in range(max(len(a), len(b))):
            yield from delta(
                a[i] if i < len(a) else None,
                b[i] if i < len(b) else None,
                path + "/" + str(i),
            )
    elif a != b or type(a) != type(b):
        yield path


def details(root, m, rows):
    changes = {}
    for p in sorted(set(m["changed"]) - {lock}):
        docs = []
        for side in ("before", "after"):
            f = root / side / p
            docs.append(parse(f.read_bytes()) if f.exists() else {})
        changes[p] = [k for k in delta(*docs) if not k.endswith("/uses")]
    comments = {}
    for x in rows:
        x.update(
            comment="",
            discrepancy="",
            resolution_evidence="immutable files"
            if x["original"]
            else "unknown"
            if x["pre"] == "mutable"
            else "not applicable",
        )
        if x["pre"] != "sha" or x["before_step"] == "job" or x["post"] != "mutable":
            continue
        p = x["path"]
        if p not in comments:
            data = (root / "before" / p).read_bytes().decode()
            comments[p] = (YAML(typ="rt").load(data), data.splitlines())
        doc, lines = comments[p]
        step = doc["jobs"][x["job"]]["steps"][int(x["before_step"])]
        line = lines[step.lc.value("uses")[0]]
        match = re.search(r"#\s*v?(\d+(?:\.\d+){0,2})\b", line)
        tag = x["new"].partition("@")[2].lstrip("v")
        if match and re.fullmatch(r"\d+(?:\.\d+){0,2}", tag):
            x.update(
                comment=match[1], discrepancy=not (tag + ".").startswith(match[1] + ".")
            )
    return {k: v for k, v in changes.items() if v}


def follow(root, start):
    decisions = json.loads(Path("config/maintenance.json").read_text())
    for e in json.loads((root / "followup.json").read_text()):
        decision = decisions.get(e["sha"], "other workflow change")
        if e["lock"] == "removed":
            decision = "removal"
        days = (datetime.fromisoformat(e["date"]) - start).total_seconds() / 86400
        yield dict(
            case=root.name,
            **{k: v for k, v in e.items() if k not in ("patches", "message")},
            subject=e["message"].splitlines()[0],
            days=round(days, 6),
            classification=decision,
            **{f"within{n}": days <= n for n in [7, 30, 90]},
        )


def process():
    migrations = []
    refs = []
    nested = []
    events = []
    repos = []
    for root in sorted(Path("cases").glob("LOCK-*")):
        m = json.loads((root / "metadata.json").read_text())
        a, b = m["blobs"]
        for label, state in zip(("before", "after"), [a, b]):
            for p, s in state.items():
                d = (root / label / p).read_bytes()
                assert (
                    hashlib.sha1(
                        b"blob " + str(len(d)).encode() + b"\0" + d
                    ).hexdigest()
                    == s
                )
        assert (root / "actions.lock").read_bytes() == (
            root / "after" / lock
        ).read_bytes()
        assert m["C0"]["sha"] == m["C1"]["parents"][0] and lock not in a
        l, r = analyze(root)
        changes = details(root, m, r)
        for x in r:
            if x["pin"] and x["post"] == "sha":
                assert x["pin"] == x["new"].partition("@")[2].lower()
        refs.extend(r)
        n = list(l.nested())
        for p, parent, k, d, pin in n:
            nested.append(
                {
                    "case": root.name,
                    "path": p,
                    "parent": parent,
                    "key": k,
                    "depth": d,
                    "pin": pin,
                }
            )
        for x in r:
            if x["post"] != "local" or not x["new"].startswith("$/"):
                continue
            manifest = x["new"][2:] + "/action.yaml"
            before, after = [
                parse((root / t / manifest).read_bytes())["runs"]
                for t in ("before", "after")
            ]
            for edge in compare(
                x["path"], {"jobs": {"local": before}}, {"jobs": {"local": after}}, l
            ):
                assert edge["original"] == edge["pin"] and edge["pin"]
                nested.append(
                    {
                        "case": root.name,
                        "path": x["path"],
                        "parent": x["new"],
                        "key": key(edge["new"]),
                        "depth": 2,
                        "pin": edge["pin"],
                    }
                )
        pr = m["pr"] or {}
        repo = m["repository"]
        start = datetime.fromisoformat(m["C1"]["date"])
        age = (datetime.fromisoformat(cfg["cutoff"]) - start).total_seconds() / 86400
        ev = list(follow(root, start))
        events.extend(ev)
        c = Counter(x["classification"] for x in r)
        prior = [x for x in r if x["before_step"] != "job" and x["original"]]
        rep = [x for x in prior if x["post"] == "mutable"]
        correction = next(
            (e for e in ev if e["classification"] == "coverage correction"), {}
        )
        repos.append(
            {
                "case": root.name,
                "repository": repo,
                "role": "calibration" if root.name == "LOCK-001" else "sample",
                "account": pr.get("type", m["C1"]["author_type"]),
                "pr": pr.get("url"),
                "pr_commits": len(m.get("pr_commits", [])),
                "other_paths": m["other_paths"],
            }
        )
        migrations.append(
            dict(
                case=root.name,
                repository=repo,
                C0=m["C0"]["sha"],
                C1=m["C1"]["sha"],
                C2=correction.get("sha"),
                date=m["C1"]["date"],
                phase="preview" if m["C1"]["date"][:10] < cfg["ga"] else "GA",
                format=l.version,
                workflows=len(b) - 1,
                onboarded=len(set(l.paths) & set(b)),
                entries=len(l.deps),
                prior=len(prior),
                removed_sha=sum(not x["new"] for x in prior),
                replacements=len(rep),
                distinct_replaced=len({x["original"] for x in rep}),
                preserved=c["preserved_immutable_commit"],
                changed=c["changed_immutable_commit"],
                locked_mutable=c["newly_locked_mutable_reference"],
                unknown_old=sum(
                    x["pre"] == "mutable" and x["before_step"] != "job" for x in r
                ),
                local=c["local_reference_rewrite"],
                reusable=c["reusable_workflow_reference"],
                discrepancies=sum(x["discrepancy"] == True for x in r),
                transitive_keys=len(
                    {
                        edge["key"]
                        for edge in nested
                        if edge["case"] == root.name and edge["pin"]
                    }
                ),
                config_paths=json.dumps(changes),
                events=len(ev),
                days_to_correction=correction.get("days"),
                **{f"complete{n}": age >= n for n in [7, 30, 90]},
            )
        )
    for name, data in zip(
        (
            "migrations",
            "repositories",
            "dependency_occurrences",
            "transitive",
            "followup_changes",
        ),
        [migrations, repos, refs, nested, events],
    ):
        write(name, data)
    return migrations, refs, events


if __name__ == "__main__":
    process()
