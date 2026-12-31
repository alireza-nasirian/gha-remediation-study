import csv
import hashlib
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, "src")
from extract import classify, parse, settings
from github_client import pages


class Extraction(unittest.TestCase):
    def test_on_and_empty(self):
        doc = parse("on: [push]\npermissions: {}\njobs: {build: {steps: []}}")
        self.assertEqual(doc["on"], ["push"])
        self.assertEqual(settings(doc)["permissions"], {"workflow": {}})

    def test_credential(self):
        def make(value):
            return settings(
                parse(
                    "on: push\njobs:\n  build:\n    steps:\n      - uses: actions/checkout@v4\n"
                    + value
                )
            )

        x = make("")
        y = make("        with: {persist-credentials: false}")
        self.assertEqual(classify(x, y, x, "build"), "persistence restored")
        self.assertEqual(classify(x, y, y, "build"), "persistence retained off")
        self.assertIsNone(classify(x, y, x, "other"))

    def test_permission(self):
        def make(v):
            return settings(parse(f"on: push\njobs:\n  test:\n    permissions: {v}"))

        a, b, c = map(make, ["{contents: write}", "{}", "{contents: read}"])
        self.assertEqual(classify(a, b, a, "test"), "permission rollback")
        self.assertEqual(classify(a, b, c, "test"), "permission adjustment")
        self.assertIsNone(classify(a, a, c, "test"))

    def test_pagination(self):
        with patch("github_client.api", side_effect=[list(range(100)), [100]]) as mock:
            self.assertEqual(len(list(pages("repos/a/b/commits"))), 101)
            self.assertEqual(mock.call_args.kwargs["page"], 2)


class FrozenPilot(unittest.TestCase):
    def test_triples(self):
        with open("data/validated/validated_cases.csv") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len({r["repository"] for r in rows}), 10)
        for r in rows:
            path = Path("cases") / r["case_id"]
            cs = json.loads((path / "commits.json").read_text())
            self.assertEqual(cs["triple"][1]["parents"][0], r["c0_sha"])
            self.assertEqual(len(cs["intervening"]), int(r["intermediate_count"]))
            for i, c in enumerate(cs["triple"]):
                self.assertRegex(c["sha"], r"^[a-f0-9]{40}$")
                self.assertEqual(c["url"], r["repository_url"] + "/commit/" + c["sha"])
                self.assertEqual(c["sha"], r[f"c{i}_sha"])
            for k, digest in json.loads((path / "checksums.json").read_text()).items():
                blob = (path / (k + ".yml")).read_bytes()
                self.assertEqual(hashlib.sha256(blob).hexdigest(), digest)
                self.assertIn("on", parse(blob))
            if r["interval_run"]:
                with open(path / "runs.csv") as f:
                    runs = {v["html_url"]: v for v in csv.DictReader(f)}
                self.assertIn(
                    "pre_correction", runs[r["interval_run"]]["head_blob_matches"]
                )
                self.assertIn(
                    runs[r["interval_run"]]["conclusion"],
                    ["failure", "startup_failure"],
                )
                self.assertIn(
                    "corrected", runs[r["later_success"]]["head_blob_matches"]
                )
                self.assertEqual(runs[r["later_success"]]["conclusion"], "success")
