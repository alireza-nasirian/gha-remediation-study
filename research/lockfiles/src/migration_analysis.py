import json
from pathlib import Path

from dependency_comparison import compare
from history import lock
from lockfile_parser import Lock, parse


def analyze(root):
    meta = json.loads((root / "metadata.json").read_text())
    lk = Lock((root / "actions.lock").read_bytes())
    rows = []

    def doc(label, p):
        f = root / label / p
        return parse(f.read_bytes()) if f.exists() else {}

    a, b = meta["blobs"]
    for p in sorted((a.keys() | b.keys()) - {lock}):
        old = doc("before", p)
        new = doc("after", p)
        for r in compare(p, old, new, lk):
            rows.append(dict(case=root.name, repository=meta["repository"], **r))
    return lk, rows


if __name__ == "__main__":
    from collections import Counter

    l, r = analyze(Path("cases/LOCK-001"))
    print(
        len(l.paths),
        len(l.deps),
        Counter((x["pre"], x["post"], x["classification"], x["covered"]) for x in r),
        len({x["original"] for x in r if x["original"]}),
        list(l.nested()),
    )
