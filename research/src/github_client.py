import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import time
from pathlib import Path
from urllib.parse import urlencode

raw = Path("data/raw")
raw.mkdir(parents=True, exist_ok=True)
config = json.loads(Path("config/search.json").read_text())


def now():
    return dt.datetime.now(dt.UTC).isoformat()


def log(name, **row):
    with open(raw / (name + ".jsonl"), "a") as f:
        print(json.dumps(dict(at=now(), **row)), file=f)


def api(endpoint, **params):
    url = endpoint + ("?" + urlencode(params) if params else "")
    file = raw / (hashlib.sha256(url.encode()).hexdigest() + ".json")
    if file.exists():
        return json.loads(file.read_bytes())["data"]
    if os.getenv("OFFLINE"):
        raise RuntimeError(url)
    for n in range(5):
        try:
            p = subprocess.run(
                ["gh", "api", "--hostname", "github.com", "-i", "-X", "GET", url],
                check=False,
                capture_output=True,
                timeout=75,
            )
            headers, _, body = p.stdout.replace(b"\r\n", b"\n").partition(b"\n\n")
            h = dict(
                re.findall(
                    r"^([\w-]+): (.*)$",
                    headers.decode(errors="replace").lower(),
                    re.MULTILINE,
                )
            )
            status = (
                headers.splitlines()[0].split()[1].decode() if headers else "network"
            )
            if p.returncode == 0:
                data = json.loads(body)
                tmp = file.with_suffix(".tmp")
                tmp.write_text(json.dumps({"at": now(), "url": url, "data": data}))
                tmp.replace(file)
                if h.get("x-ratelimit-remaining") == "0":
                    time.sleep(max(1, int(h["x-ratelimit-reset"]) - time.time() + 2))
                return data
        except (ValueError, subprocess.TimeoutExpired, IndexError):
            status, h = "decode/timeout", {}
        log("errors", url=url, status=status, attempt=n)
        if status in ("404", "422", "401", "451"):
            break
        time.sleep(
            max(
                2**n,
                int(h.get("retry-after", 60 if status in ("403", "429") else 0)),
                int(h.get("x-ratelimit-reset", 0)) - time.time() + 2
                if h.get("x-ratelimit-remaining") == "0"
                else 0,
            )
        )
    raise RuntimeError(url)


def pages(endpoint, **params):
    for page in range(1, 10001):
        rows = api(endpoint, **params, page=page, per_page=100)
        yield from rows
        if len(rows) < 100:
            return
    raise RuntimeError("pagination bound")
