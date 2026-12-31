"""Optional integration check against the original local cache."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class Replay(unittest.TestCase):
    @unittest.skipUnless(
        os.getenv("CHECK_LOCK_CACHE"), "requires the frozen collection cache"
    )
    def test_from_empty_cases(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "lockfiles"
            root.mkdir()
            (root.parent / "src").symlink_to(Path("../src").resolve())
            for folder in ("config", "src", "analysis"):
                shutil.copytree(folder, root / folder)
            for folder in ("cases", "reports", "data/raw"):
                (root / folder).mkdir(parents=True)
            for f in Path("data/raw").glob("*.json*"):
                shutil.copyfile(f, root / f)
            shutil.copyfile("data/requests.csv", root / "data/requests.csv")
            commands = [
                f"src/{step}.py"
                for step in [
                    "replay",
                    "history",
                    "discovery",
                    "sample",
                    "context",
                    "maintenance_analysis",
                    "leads",
                    "manifest",
                ]
            ]
            for script in [*commands, "analysis/preliminary_analysis.py"]:
                subprocess.run(
                    [sys.executable, script],
                    cwd=root,
                    env=dict(os.environ, OFFLINE="1"),
                    check=True,
                    stdout=subprocess.DEVNULL,
                )
            for folder in (
                "cases",
                "data",
                "reports/case_index.md",
                "config/order.json",
            ):
                path = Path(folder)
                for f in path.rglob("*") if path.is_dir() else [path]:
                    if f.is_file() and "raw" not in f.parts:
                        self.assertEqual(
                            f.read_bytes(), (root / f).read_bytes(), str(f)
                        )
