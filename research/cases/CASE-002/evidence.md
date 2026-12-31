# CASE-002 · a2ui-project/a2ui

[C0](https://github.com/a2ui-project/a2ui/commit/501e86c350e3abf11b8e2f55f7420c0603c7df37) · [C1](https://github.com/a2ui-project/a2ui/commit/80f6cbbc42b1a46306bdc5f65d4f01cba3dff989) · [C2](https://github.com/a2ui-project/a2ui/commit/7076a4154f83a1e2b091a16602db2943741564c0)

[C1 PR](https://github.com/a2ui-project/a2ui/pull/1752) · [C2 PR](https://github.com/a2ui-project/a2ui/pull/1906) · [Interval Run](https://github.com/a2ui-project/a2ui/actions/runs/28557277617) · [Later Success](https://github.com/a2ui-project/a2ui/actions/runs/28812204464)

`.github/workflows/docs.yml` · `build_and_deploy` · Deploy development version from main branch

## What broke

Push to main, outside the PR link-check path. Expected operation — Publish documentation to gh-pages. Reported failure — MkDocs deployment could no longer authenticate its push.

## Attribution and repair

Keep checkout credentials unavailable to later Git operations by default. The deployment relies on Git after checkout. C2 changes false to true and leaves the new uv command in place.

35 intervening commits. The workflow was modified after C1 immediately before correction. See [the three diffs](changes.diff) and [commit history](commits.json).

Targeted property after C2 — **Fully reverted**. This judgment is local to the selected operation.

## Corrective commit excerpt

> fix(ci): restore git credential persistence in Docs workflow (#1906)
> 
> The Docs workflow deploys the built documentation to the `gh-pages` branch using `mkdocs gh-deploy`. This requires write permissions and active git credentials to push back to the repository.
> 
> A previous security hardening PR #1752 (commit 80f6cbbc42b1a46306bdc5f65d4f01cba3dff989) set `persist-credentials: false` in the checkout step, which broke the deployment because Git could no longer authenticate to push the changes. Setting `persist-credentials: true` restores this functionality.
> 
> TAG=agy
> 
> CONV=f3098806-0c35-46e4-931b-

## Run context and uncertainty

`{"before": {"success": 122, "failure": 29}, "interval": {"failure": 29, "success": 98}, "after": {"success": 159, "failure": 12}}`

Counts use time windows, including other branches or events. A run conclusion alone cannot identify the cause or establish a successful side effect. An intervening uv migration changed the invocation. The failed deployment runs the migrated file and the isolated C2 retains that migration.

High confidence in documented attribution. No controlled reproduction.
