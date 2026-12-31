# CASE-003 · fespino/resgraph

[C0](https://github.com/fespino/resgraph/commit/72f19ce30ded21693e7006518806a442c4266cac) · [C1](https://github.com/fespino/resgraph/commit/435e4e062837ad5d9d7dfe14ba3a25b829d0b363) · [C2](https://github.com/fespino/resgraph/commit/95027396ede3007bfeed4092af4b8dfe304bb7fe)

[C1 PR](https://github.com/fespino/resgraph/pull/3) · [C2 PR](https://github.com/fespino/resgraph/pull/13) · [Issue](https://github.com/fespino/resgraph/issues/12) · [Interval Run](https://github.com/fespino/resgraph/actions/runs/30260592675) · [Later Success](https://github.com/fespino/resgraph/actions/runs/30261977042)

`.github/workflows/ci.yml` · `test` · Coverage comment

## What broke

Push to main following merge, unlike a PR API comment. Expected operation — Push coverage history to the data branch. Reported failure — Coverage action could not read a Git username.

## Attribution and repair

Keep checkout credentials unavailable to later Git operations by default. The action uses Git on main even though it uses the API for PRs. C2 persists the token again and documents a scanner exception.

6 intervening commits. The workflow was byte-identical to C1 immediately before correction. See [the three diffs](changes.diff) and [commit history](commits.json).

Targeted property after C2 — **Fully reverted**. This judgment is local to the selected operation.

## Corrective commit excerpt

> fix(ci): restore checkout credentials for coverage data-branch push (#13)
> 
> py-cov-action pushes python-coverage-comment-action-data via git on
> main pushes; persist-credentials:false left git unauthenticated and
> broke CI on the first merge (issue #12). Exception documented in
> .github/zizmor.yml.
> 
> Closes #12.

## Run context and uncertainty

`{"before": {"success": 7}, "interval": {"success": 15, "failure": 1}, "after": {"success": 115, "cancelled": 7, "failure": 14}}`

Counts use time windows, including other branches or events. A run conclusion alone cannot identify the cause or establish a successful side effect. C1 also changes checkout major version. C2 retains that version. Issue 12 and PR 13 may share an author.

High confidence in documented attribution. No controlled reproduction.
