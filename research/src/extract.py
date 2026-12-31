from ruamel.yaml import YAML


def parse(content):
    y = YAML(typ="safe", pure=True)
    y.version = (1, 2)
    doc = y.load(content)
    if (
        not isinstance(doc, dict)
        or "on" not in doc
        or not isinstance(doc.get("jobs"), dict)
    ):
        raise ValueError("Expected Actions workflow")
    return doc


def settings(doc):
    scopes = {"workflow": doc.get("permissions")}
    checkouts = {}
    for job, v in doc["jobs"].items():
        if "permissions" in v:
            scopes[job] = v["permissions"]
        for s in v.get("steps", []):
            if s.get("uses", "").lower().startswith("actions/checkout@"):
                checkouts.setdefault(job, []).append(
                    (s.get("with") or {}).get("persist-credentials", "default")
                )
    return {"permissions": scopes, "checkout": checkouts}


def classify(x, y, z, job):
    # Structural patterns only. Adjudication is a separate gate.
    if y["checkout"].get(job) == [False] and x["checkout"].get(job) in (
        ["default"],
        [True],
    ):
        if z["checkout"].get(job) == [False]:
            return "persistence retained off"
        if z["checkout"].get(job) in (["default"], [True]):
            return "persistence restored"
    if x["permissions"] != y["permissions"] and z["permissions"] != y["permissions"]:
        return (
            "permission rollback"
            if x["permissions"] == z["permissions"]
            else "permission adjustment"
        )
    return None
