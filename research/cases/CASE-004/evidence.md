# CASE-004 · nuxeo/Nuxeo-Satori-UI

[C0](https://github.com/nuxeo/Nuxeo-Satori-UI/commit/420afc3d61be87d0d9508df534173984d7016c73) · [C1](https://github.com/nuxeo/Nuxeo-Satori-UI/commit/a8ffe49cd62051e20fdf84b4009b2201dfacf473) · [C2](https://github.com/nuxeo/Nuxeo-Satori-UI/commit/00e99a616b75244b4634885aa476b4b217a57d2b)

[C1 PR](https://github.com/nuxeo/Nuxeo-Satori-UI/pull/145) · [C2 PR](https://github.com/nuxeo/Nuxeo-Satori-UI/pull/145) · [Interval Run](https://github.com/nuxeo/Nuxeo-Satori-UI/actions/runs/32802682085) · [Later Success](https://github.com/nuxeo/Nuxeo-Satori-UI/actions/runs/32802785879)

`.github/workflows/ci.yml` · `lint-build-test` · nrwl/nx-set-shas@v4

## What broke

Feature branch push within PR 145. Expected operation — Query the last successful run to compute affected projects. Reported failure — Workflow-runs API returned Resource not accessible by integration.

## Attribution and repair

Restrict the CI token to read access. C1 allowed only contents read. C2 grants actions read for the run lookup while retaining read-only contents and no explicit writes.

1 intervening commits. The workflow was byte-identical to C1 immediately before correction. See [the three diffs](changes.diff) and [commit history](commits.json).

Targeted property after C2 — **Preserved**. This judgment is local to the selected operation.

## Corrective commit excerpt

> fix(ci): restore `actions: read` — the permissions block I added broke the build
> 
> `nrwl/nx-set-shas@v4` queries the workflow-runs API to find the last successful run
> to diff affected projects against. Adding `permissions: contents: read` removed the
> broader default and it began failing with `Resource not accessible by integration`.
> 
> Two runs went red before I looked, on a commit whose own message was about closing a
> security gap. The lesson is the repo's own: I added a least-privilege change because
> CodeQL flagged the missing block, verified it locally where the permission is
> irrelevant, and p

## Run context and uncertainty

`{"before": {"success": 71, "failure": 37, "cancelled": 28}, "interval": {"failure": 2}, "after": {"success": 6, "cancelled": 4}}`

Counts use time windows, including other branches or events. A run conclusion alone cannot identify the cause or establish a successful side effect. Historical defaults unknown. Other CI failures occurred before C1. Both changes are within one PR, so this is a branch regression.

High confidence in documented attribution. No controlled reproduction.
