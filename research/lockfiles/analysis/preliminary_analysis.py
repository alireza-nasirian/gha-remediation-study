"""Recompute case summaries from frozen files without network access."""

import sys

sys.path.insert(0, "src")
import json
from collections import Counter
from pathlib import Path

from dependency_comparison import refs
from history import directory, read
from lockfile_parser import Lock, parse
from reporting import process
from sample import frame


def check_lead():
    root = Path("data/onion")
    commits = json.loads((root / "integrations.json").read_text())
    path = directory + "/scala.yml"
    for c in commits:
        d = root / c["sha"]
        l = Lock((d / directory / "actions.lock").read_bytes())
        matches = [l.lookup(path, r[2]) for r in refs(parse((d / path).read_bytes()))]
        print(c["sha"], sum(map(bool, matches)), len(matches))
    a, b = commits
    assert (
        (root / a["parents"][0] / path).read_bytes()
        == (root / a["sha"] / path).read_bytes()
        == (root / b["parents"][0] / path).read_bytes()
    )
    print(
        [
            (r["conclusion"], r["head_sha"][:7])
            for r in read("onion_runs")
            if r["event"] == "push" and r["path"] == path
        ]
    )


def main():
    m, r, e = process()
    notes = json.loads(Path("config/observations.json").read_text())
    assert len({x["repository"].lower() for x in m}) == len(m) == len(notes)
    assert set(frame()[:16]) == {x["repository"] for x in m[1:]} | {
        x["repository"] for x in read("excluded_cases")
    }
    assert read("seed") == [x for x in read("candidates") if int(x["query"]) <= 7]
    for q in read("queries"):
        assert sum(x["query"] == q["id"] for x in read("candidates")) == int(
            q["returned"]
        )
    index = [
        "# Migration index",
        "",
        "Counts refer to direct action steps. The first row is calibration. Each case links to its files, study decisions and historical revisions.",
        "",
        "|Case|Repository and evidence|Onboarded|SHA to tag|Newly locked mutable|Observation|",
        "|---|---|---:|---:|---:|---|",
    ]
    for x in m:
        i = x["case"]
        root = Path("cases") / i
        meta = json.loads((root / "metadata.json").read_text())
        links = " · ".join(f"[{k}]({meta[k]['url']})" for k in ["C0", "C1"])
        if meta["pr"]:
            links += f" · [PR]({meta['pr']['url']})"
        if x["C2"]:
            links += f" · [C2]({meta['completion']['url']}) · [explanation]({meta['completion_pr']['url']})"
            assert meta["completion"]["parents"][0] == x["C1"]
            assert (
                directory + "/release.yml"
                in Lock(
                    (root / "completion" / directory / "actions.lock").read_bytes()
                ).paths
            )
        row = f"|[{i}](../cases/{i}/evidence.md)|{x['repository']} {links}|{x['onboarded']}/{x['workflows']}|{x['replacements']}|{x['locked_mutable']}|{notes[i]}|"
        index.append(row)
        windows = ", ".join(
            str(n)
            + " days "
            + ("complete" if x["complete" + str(n)] else "right-censored")
            for n in [7, 30, 90]
        )
        changes = (
            "\n".join(
                f"- [{y['date'][:10]}]({y['url']}) {y['classification']} — {y['subject']}"
                for y in e
                if y["case"] == i
            )
            or "No later workflow commit returned by cutoff."
        )
        (root / "evidence.md").write_text(f"""# {i} · {x["repository"]}

{links} · [Metadata and discussion](metadata.json) · [Workflow diff](changes.diff) · [Lock](actions.lock)

{notes[i]}

## Resolution and scope

Immutable files establish {x["preserved"]} retained and {x["changed"]} changed direct SHA selections. Among {x["prior"]} prior SHA steps, {x["removed_sha"]} disappear. Of {x["replacements"]} SHA-to-tag replacements across {x["distinct_replaced"]} distinct prior SHAs, {sum(y["classification"] == "preserved_immutable_commit" for y in r if y["case"] == i and y["original"] and y["post"] == "mutable" and y["pin"])} retain their commit. Historical resolution is unknown for {x["unknown_old"]} prior mutable action steps. There are {x["discrepancies"]} conflicting numeric comments.

The {x["phase"]} lock lists {x["onboarded"]} of {x["workflows"]} workflows and {x["entries"]} dependency entries. Files establish declared coverage. Enforcement is inferred from structure. Functional behavior remains inconclusive. See [occurrences](../../data/dependency_occurrences.csv) and [configuration paths](../../data/migrations.csv).

## Subsequent workflow history

{windows}. [Commit messages and patches](followup.json)

{changes}
""")
    Path("reports/case_index.md").write_text("\n".join(index) + "\n")
    for subset in [m[1:], m]:
        ids = {x["case"] for x in subset}
        a = [x for x in r if x["case"] in ids and x["pin"]]
        events = [x for x in e if x["case"] in ids]
        print(
            len(ids),
            {
                k: sum(x[k] for x in subset)
                for k in subset[0]
                if isinstance(subset[0][k], int)
            },
        )
        print(
            "config",
            sum(x["config_paths"] != "{}" for x in subset),
            "pins, references, repos, commits",
            len(a),
            len({x["new"] for x in a}),
            len({(x["owner"].lower(), x["action"].lower()) for x in a}),
            len({x["pin"] for x in a}),
        )
        print(Counter(x["classification"] for x in events))
        print(
            "events by horizon",
            [sum(x["within" + str(n)] for x in events) for n in [7, 30, 90]],
        )
    print(
        "discovered",
        len({x["repository"].lower() for x in read("candidates")}),
        "frame",
        len(frame()),
    )
    check_lead()


if __name__ == "__main__":
    main()
