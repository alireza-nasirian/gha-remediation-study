# CASE-005 · LQH-2011/start.lqh2011.com

[C0](https://github.com/LQH-2011/start.lqh2011.com/commit/ea3b52b0c5d7be041bf469904de14c8590a9bc1d) · [C1](https://github.com/LQH-2011/start.lqh2011.com/commit/a453d60afc5f3f799be08dc1ba58c333366b6306) · [C2](https://github.com/LQH-2011/start.lqh2011.com/commit/429fa2fe79d3c984eeaa8716a6f15715cd58d8e6)

[C1 PR](https://github.com/LQH-2011/start.lqh2011.com/pull/44) · [C2 PR](https://github.com/LQH-2011/start.lqh2011.com/pull/45) · [Interval Run](https://github.com/LQH-2011/start.lqh2011.com/actions/runs/31937927319) · [Later Success](https://github.com/LQH-2011/start.lqh2011.com/actions/runs/31937965855)

`.github/workflows/vercel-preview-alias.yml` · `assign-preview-alias, backfill-comment-on-pr-open` · Post alias status comment on the PR / Post status comment if a preview already exists

## What broke

Deployment status or PR opening with no prior comment. Expected operation — Create the first preview-status comment. Reported failure — Developer reports HTTP 403 on creation while updates still worked.

## Attribution and repair

Remove pull-request write access. C1 reduced pull-requests from write to read in both blocks. C2 restored write in both. The author reports comparing creation under both configurations.

4 intervening commits. The workflow was byte-identical to C1 immediately before correction. See [the three diffs](changes.diff) and [commit history](commits.json).

Targeted property after C2 — **Fully reverted**. This judgment is local to the selected operation.

## Corrective commit excerpt

> fix: restore pull-requests: write for the PR status comment
> 
> CodeRabbit round-2 (a453d60) hardened pull-requests write->read in both
> permission blocks, which silently broke comment CREATION on PRs: the
> GITHUB_TOKEN 403s with 'Resource not accessible by integration' when
> POSTing a new issue comment to a pull request with read-only
> pull-requests, while PATCHing an existing comment still works. So every
> PR that already had a status comment kept updating fine and the
> regression went unnoticed until a PR with no prior comment (PR #45)
> came along.
> 
> Verified empirically on 2026-08-16: a minimal workf

## Run context and uncertainty

`{"before": {"failure": 6, "skipped": 27, "success": 10}, "interval": {"success": 1, "skipped": 5, "failure": 4}, "after": {"success": 27, "skipped": 15}}`

Counts use time windows, including other branches or events. A run conclusion alone cannot identify the cause or establish a successful side effect. C1 also changed deployment selection and concurrency. Diagnostic workflow commits intervene. The author's result is context-specific, not a general API rule.

High confidence in documented attribution. No controlled reproduction.
