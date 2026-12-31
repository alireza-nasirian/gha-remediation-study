# CASE-010 · vuminhhoa/vuminhhoa

[C0](https://github.com/vuminhhoa/vuminhhoa/commit/ab2d6e040c60ed64b6d11827f2dc63a1bd3d4e96) · [C1](https://github.com/vuminhhoa/vuminhhoa/commit/b561573c2dc6b1650bfd6fc30ceffcfc9267f744) · [C2](https://github.com/vuminhhoa/vuminhhoa/commit/9c703d303bc8b284de81226ba378d7db4e2949ba)

[Interval Run](https://github.com/vuminhhoa/vuminhhoa/actions/runs/46172809233) · [Later Success](https://github.com/vuminhhoa/vuminhhoa/actions/runs/46176681243)

`.github/workflows/blog-posts.yml` · `update` · gautamkrishnar/blog-post-workflow

## What broke

Blog update dispatch or schedule requiring a README change. Expected operation — Push refreshed blog entries to the profile README. Reported failure — Git requested a password during push.

## Attribution and repair

Keep checkout credentials unavailable to later Git operations by default. The blog action's remote did not authenticate independently according to C2. Removing false restores checkout authentication while retaining job-scoped write.

1 intervening commits. The workflow was byte-identical to C1 immediately before correction. See [the three diffs](changes.diff) and [commit history](commits.json).

Targeted property after C2 — **Fully reverted**. This judgment is local to the selected operation.

## Corrective commit excerpt

> ci: keep checkout's credentials so the README push authenticates
> 
> persist-credentials: false (b561573) broke every run since 2026-11-11:
> blog-post-workflow sets its remote to https://<token>@github.com, which
> GITHUB_TOKEN can't authenticate with, so git push asked for a password.
> 
> Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

## Run context and uncertainty

`{"before": {"success": 36}, "interval": {"success": 1, "failure": 61}, "after": {"success": 12}}`

Counts use time windows, including other branches or events. A run conclusion alone cannot identify the cause or establish a successful side effect. C1 also pinned checkout and moved permissions. One interval success means the author's every-run claim is not taken literally. Post-fix events can differ.

High confidence in documented attribution. No controlled reproduction.
