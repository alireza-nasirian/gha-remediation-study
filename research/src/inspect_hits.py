import json
import re
import sys
from pathlib import Path

for n, i in enumerate(json.loads(Path("data/hits.json").read_bytes())):
    if n < int(sys.argv[1]) or n >= int(sys.argv[2]):
        continue
    m = i["message"]
    if len(sys.argv) > 3 and not re.search(sys.argv[3], m, re.IGNORECASE | re.DOTALL):
        continue
    print(n, i["repo"], m.splitlines()[0][:90])
