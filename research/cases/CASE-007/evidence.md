# CASE-007 · Arthurdw/ronky

[C0](https://github.com/Arthurdw/ronky/commit/348e61d0a425cc8d7a89f666f4b6ac7383620848) · [C1](https://github.com/Arthurdw/ronky/commit/fa9889b03291c0a2bf56c99e1ecb9d28b6b16e1c) · [C2](https://github.com/Arthurdw/ronky/commit/026c8d6445758df3df017ae4ab7815853eac67a2)

[C1 PR](https://github.com/Arthurdw/ronky/pull/331) · [C2 PR](https://github.com/Arthurdw/ronky/pull/337) · [Interval Run](https://github.com/Arthurdw/ronky/actions/runs/38758299758) · [Later Success](https://github.com/Arthurdw/ronky/actions/runs/38759635084)

`.github/workflows/release.yml` · `release` · Release

## What broke

Manual or scheduled default-branch release with a version bump. Expected operation — Push release version commit and tag. Reported failure — Release pilot lacked Git credentials.

## Attribution and repair

Keep checkout credentials unavailable to later Git operations by default. Checkout receives an App token. C1 stops persistence and later release-pilot cannot push. C2 restores persistence without dropping the branch guard.

5 intervening commits. The workflow was modified after C1 immediately before correction. See [the three diffs](changes.diff) and [commit history](commits.json).

Targeted property after C2 — **Fully reverted**. This judgment is local to the selected operation.

## Corrective commit excerpt

> fix(ci): persist checkout credentials so release can push (#337)
> 
> Release pilot pushes the version bump and tag with git, which failed with no credentials after persist-credentials was disabled. Also skip rust-cache saving in the release job, where trybuild artifacts broke it.

## Run context and uncertainty

`{"before": {"success": 2}, "interval": {"failure": 1}, "after": {"success": 2}}`

Counts use time windows, including other branches or events. A run conclusion alone cannot identify the cause or establish a successful side effect. An intervening action pin changed the workflow. C2 also skips a cache save. The Release step itself failed, independently reported from the cache problem.

High confidence in documented attribution. No controlled reproduction.
