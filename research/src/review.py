import difflib
import re
import sys

from collect import triples
from history import parent, snap
from runs import date

for n, (repo, p, a, b, c) in enumerate(triples(), 1):
    r = repo["full_name"]
    if sys.argv[1:] and r not in sys.argv[1:]:
        continue
    print("\n", r, "fork", repo["fork"], date(b), date(c), b["commit"]["message"][:110])
    print(c["commit"]["message"][:550])
    x, y, z, w = [
        snap(r, s, p).decode().splitlines()
        for s in (a["sha"], b["sha"], parent(c), c["sha"])
    ]
    for old, new in ((x, y), (y, z), (z, w)):
        print(
            " ".join(
                l
                for l in difflib.ndiff(old, new)
                if l.startswith(("+", "-"))
                and re.search(
                    "persist|permission|write|read|push|token|checkout|deploy",
                    l,
                    re.IGNORECASE,
                )
            )[:460]
            or ("same" if old == new else "other")
        )
    print(
        " ".join(
            l
            for l in w
            if re.search(
                "^  [^ ]|git push|gh-deploy|auto-commit|coverage-comment|blog-post|release-pilot",
                l,
            )
        )[:430]
    )
