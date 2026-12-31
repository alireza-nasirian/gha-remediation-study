import re

from ruamel.yaml import YAML


def parse(data):
    return YAML(typ="safe", pure=True).load(data)


def sha(x):
    return bool(re.fullmatch("[a-fA-F0-9]{40}", x))


def key(x):
    name, _, ref = x.partition("@")
    return "/".join(name.lower().split("/")[:2]) + "@" + ref


class Lock:
    def __init__(self, data):
        obj = parse(data)
        self.version = obj["version"]
        if self.version not in ("v0.0.1", "v0.0.2", "v0.0.3"):
            raise ValueError(self.version)

        def norm(x):
            if self.version == "v0.0.1":
                x = x.split(":")[0]
            return key(x)

        self.paths = {
            p: {norm(x) for x in refs or []} for p, refs in obj["workflows"].items()
        }
        self.deps = {}
        self.edges = {}
        for name, v in obj.get("dependencies", {}).items():
            k = norm(name)
            c = v["commit"].removeprefix("sha1-").lower()
            if (
                k in self.deps
                or not sha(c)
                or v.get("hostname", "github.com") != "github.com"
            ):
                raise ValueError(name)
            self.deps[k] = c
            self.edges[k] = [norm(x) for x in v.get("uses", [])]

    def lookup(self, path, x):
        k = key(x)
        if k in self.paths.get(path, set()):
            return self.deps.get(k, "")
        return ""

    def nested(self):
        for p, roots in self.paths.items():
            queue = [(r, 1) for r in sorted(roots)]
            seen = set()
            for parent, d in queue:
                if parent in seen:
                    continue
                seen.add(parent)
                for k in self.edges.get(parent, []):
                    yield p, parent, k, d + 1, self.deps.get(k, "")
                    queue.append((k, d + 1))
