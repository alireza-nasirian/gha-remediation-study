from lockfile_parser import sha


def kind(x):
    if not x:
        return ""
    if x.startswith(("./", "$/")):
        return "local"
    if x.startswith("docker://") or "@" not in x:
        return "unsupported"
    return "sha" if sha(x.partition("@")[2]) else "mutable"


def refs(doc):
    for job, v in doc.get("jobs", {}).items():
        if "uses" in v:
            yield (job, "job", v["uses"], "", "")
        for i, s in enumerate(v.get("steps", []) or []):
            if "uses" in s:
                yield (
                    job,
                    str(i),
                    s["uses"],
                    str(s.get("id", "")),
                    str(s.get("name", "")),
                )


def group(r):
    j, i, x, _, _ = r
    name = x.partition("@")[0]
    return j, i == "job", name[2:] if kind(x) == "local" else name.lower()


def pairs(a, b):
    left = list(refs(a))
    right = list(refs(b))
    for g in sorted(set(map(group, left + right))):
        aa = [r for r in left if group(r) == g]
        bb = [r for r in right if group(r) == g]
        for pos, label in [(3, "id"), (4, "name")]:
            for r in aa[:]:
                hits = [s for s in bb if s[pos] == r[pos]]
                if r[pos] and len(hits) == 1 and sum(s[pos] == r[pos] for s in aa) == 1:
                    yield r, hits[0], label
                    aa.remove(r)
                    bb.remove(hits[0])
        if len(aa) == len(bb) == 1:
            yield aa[0], bb[0], "unique"
        elif (
            aa
            and bb
            and [r[1] for r in aa] == [r[1] for r in bb]
            and len({r[2] for r in aa}) == len({r[2] for r in bb}) == 1
        ):
            for r, s in zip(aa, bb):
                yield r, s, "identical repeated target at stable index"
        else:
            for r in aa:
                yield r, None, "ambiguous" if bb else "removed"
            for s in bb:
                yield None, s, "ambiguous" if aa else "added"


def compare(path, a, b, lock):
    for r, s, match in pairs(a, b):
        job, idx, x, _, _ = r or s
        old = r[2] if r else ""
        new = s[2] if s else ""
        pre, post = kind(old), kind(new)
        original = old.partition("@")[2].lower() if pre == "sha" else ""
        pin = (
            lock.lookup(path, new)
            if idx != "job" and post in ("mutable", "sha")
            else ""
        )
        final = new.partition("@")[2].lower() if post == "sha" else pin
        if match == "ambiguous":
            label = "ambiguous_match"
        elif idx == "job":
            label = "reusable_workflow_reference"
        elif not r:
            label = "newly_added_dependency"
        elif not s:
            label = "removed_dependency"
        elif pre == "local":
            label = "local_reference_rewrite" if old != new else "unsupported_reference"
        elif pre == "unsupported":
            label = "unsupported_reference"
        elif original and final:
            label = (
                "preserved_immutable_commit"
                if original == final
                else "changed_immutable_commit"
            )
        elif pre == "mutable" and pin:
            label = "newly_locked_mutable_reference"
        elif old == new and pre == "mutable":
            label = "unchanged_mutable_reference_without_coverage"
        else:
            label = "unresolved"
        parts = (
            x.partition("@")[0].split("/", 2) + ["", ""]
            if kind(x) in ("mutable", "sha")
            else [""] * 3
        )
        yield {
            "path": path,
            "job": job,
            "before_step": r[1] if r else "",
            "after_step": s[1] if s else "",
            "owner": parts[0],
            "action": parts[1],
            "subpath": parts[2],
            "old": old,
            "new": new,
            "pre": pre,
            "post": post,
            "original": original,
            "pin": pin,
            "onboarded": path in lock.paths,
            "covered": bool(pin),
            "depth": 1,
            "classification": label,
            "match": match,
        }
