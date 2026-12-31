"""Recompute pilot counts from flat files, independent of API access."""

import csv
import json
import statistics
from collections import Counter
from pathlib import Path


def read(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


all_rows = read("data/candidates/candidates.csv")
cases = read("data/validated/validated_cases.csv")
counts = json.loads(Path("analysis/counts.json").read_text())
assert len({v["lead_id"] for v in all_rows}) == counts["leads"] == len(all_rows)
assert Counter(v["inclusion_status"] for v in all_rows) == counts["status"]
assert {r["c2_sha"] for r in all_rows if r["inclusion_status"] == "Accepted"} == {
    r["c2_sha"] for r in cases
}
assert len(read("data/excluded/excluded_cases.csv")) == counts["status"]["Rejected"]
assert (
    statistics.median(float(x["days_until_correction"]) for x in cases)
    == counts["median_days"]
)
for key in [
    "hardening_category",
    "regression_category",
    "correction_type",
    "security_property_after_correction",
]:
    assert Counter(v[key] for v in cases) == counts[key]
lines = [
    "# Case index",
    "",
    "All dates and intervals use committer time in UTC. The last two columns link to run records selected by event, conclusion and workflow file match.",
    "",
    "Case | Repository | C0 | C1 | C2 | Days | Interval failure | Later success",
    "---|---|---|---|---|---:|---|---",
]
events = []
for v in cases:
    case = v["case_id"]
    links = [f"[{v[k + '_sha'][:8]}]({v[k + '_url']})" for k in ["c0", "c1", "c2"]]
    links.append(f"{float(v['days_until_correction']):.3f}")
    links.extend(
        f"[run]({v[k]})" if v[k] else "—" for k in ["interval_run", "later_success"]
    )
    lines.append(
        f"[{case}](../cases/{case}/evidence.md) | {v['repository']} | "
        + " | ".join(links)
    )
    file = Path("cases") / case / "runs.csv"
    if file.exists():
        totals = Counter((r["period"], r["event"], r["conclusion"]) for r in read(file))
        events.extend([[case, *k, n] for k, n in sorted(totals.items())])
Path("reports/case_index.md").write_text("\n".join(lines) + "\n")
with open("analysis/run_counts.csv", "w", newline="") as f:
    csv.writer(f).writerows(
        [["case_id", "period", "event", "conclusion", "count"], *events]
    )
print(json.dumps(counts, indent=2))
