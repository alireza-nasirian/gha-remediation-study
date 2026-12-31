import json
import sys
import unittest

sys.path.insert(0, "src")
from dependency_comparison import compare
from lockfile_parser import Lock

A = "a" * 40
B = "b" * 40


def lock(c=A, v="v0.0.3"):
    k = "o/r@v1" + (":sha1-" + c if v == "v0.0.1" else "")
    return Lock(
        json.dumps(
            {
                "version": v,
                "workflows": {"p": [k]},
                "dependencies": {k: {"commit": "sha1-" + c}},
            }
        )
    )


def run(a, b, c=A, p="p"):
    def doc(xs):
        return {"jobs": {"j": {"steps": [{"uses": x} for x in xs]}}}

    return list(compare(p, doc(a), doc(b), lock(c)))


class Tests(unittest.TestCase):
    def test_repeat_subpath(self):
        r = run(["o/r/a@" + A] * 2, ["o/r/a@v1"] * 2)
        self.assertEqual(
            [x["classification"] for x in r], ["preserved_immutable_commit"] * 2
        )

    def test_change(self):
        self.assertEqual(
            run(["o/r@" + A], ["o/r@v1"], B)[0]["classification"],
            "changed_immutable_commit",
        )

    def test_unknown(self):
        self.assertEqual(run(["o/r@main"], ["o/r@v1"])[0]["original"], "")

    def test_partial(self):
        self.assertFalse(run(["o/r@v1"], ["o/r@v1"], p="q")[0]["covered"])

    def test_boundary(self):
        d = {"jobs": {"j": {"uses": "o/r/.github/workflows/f.yml@v1"}}}
        self.assertFalse(next(compare("p", d, d, lock()))["covered"])

    def test_local(self):
        self.assertEqual(
            run(["./a"], ["$/a"])[0]["classification"], "local_reference_rewrite"
        )

    def test_removed(self):
        self.assertEqual(run(["o/r@v1"], [])[0]["classification"], "removed_dependency")

    def test_ambiguous(self):
        self.assertTrue(
            all(
                r["classification"] == "ambiguous_match"
                for r in run(["o/r@a", "o/r@b"], ["o/r@v1"])
            )
        )

    def test_formats(self):
        for n in "123":
            self.assertEqual(lock(v="v0.0." + n).lookup("p", "o/r@v1"), A)

    def test_wrong_tag_onboarded(self):
        self.assertEqual(
            run(["o/r@v1"], ["o/r@v1.0"])[0]["classification"], "unresolved"
        )

    def test_unlocked_unchanged(self):
        self.assertEqual(
            run(["o/r@v4"], ["o/r@v4"])[0]["classification"],
            "unchanged_mutable_reference_without_coverage",
        )

    def test_empty_dependencies(self):
        obj = Lock("version: v0.0.3\nworkflows: {p: []}")
        self.assertIn("p", obj.paths)
        self.assertFalse(obj.lookup("p", "o/r@v1"))

    def test_unknown_format(self):
        with self.assertRaises(ValueError):
            lock(v="v9.9.9")

    def test_step_ids_reordered(self):
        a = {
            "jobs": {
                "j": {
                    "steps": [
                        {"id": "one", "uses": "o/r@" + A},
                        {"id": "two", "uses": "o/r@" + B},
                    ]
                }
            }
        }
        b = {
            "jobs": {
                "j": {
                    "steps": [
                        {"id": "two", "uses": "o/r@v1"},
                        {"id": "one", "uses": "o/r@v1"},
                    ]
                }
            }
        }
        self.assertEqual(
            [
                (r["after_step"], r["classification"])
                for r in compare("p", a, b, lock())
            ],
            [("1", "preserved_immutable_commit"), ("0", "changed_immutable_commit")],
        )

    def test_nested(self):
        obj = Lock(
            json.dumps(
                {
                    "version": "v0.0.3",
                    "workflows": {"p": ["a/b@main"]},
                    "dependencies": {
                        "a/b@main": {"commit": "sha1-" + A, "uses": ["c/d@v1"]},
                        "c/d@v1": {"commit": "sha1-" + B},
                    },
                }
            )
        )
        self.assertEqual(list(obj.nested()), [("p", "a/b@main", "c/d@v1", 2, B)])
        self.assertFalse(obj.lookup("p", "c/d@v1"))
