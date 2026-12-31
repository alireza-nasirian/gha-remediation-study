# CASE-009 · simonwhitaker/guardian-quiz-ios

[C0](https://github.com/simonwhitaker/guardian-quiz-ios/commit/189340a0b00a0f59edf0f6edf2152b17d478e4f0) · [C1](https://github.com/simonwhitaker/guardian-quiz-ios/commit/9248f9f5ffee3e0bcd1644cce3d94fb715aa260c) · [C2](https://github.com/simonwhitaker/guardian-quiz-ios/commit/d41bd92f72f500ae19beba6bbce06fb93b2c85fa)

[Interval Run](https://github.com/simonwhitaker/guardian-quiz-ios/actions/runs/33465010293) · [Later Success](https://github.com/simonwhitaker/guardian-quiz-ios/actions/runs/36811462828)

`.github/workflows/update-release-sentinel.yml` · `update-sentinel` · Commit and push

## What broke

Monthly or manual sentinel refresh with a changed timestamp. Expected operation — Push a timestamp commit to trigger a release. Reported failure — Developer reports a broken push.

## Attribution and repair

Keep checkout credentials unavailable to later Git operations by default. C1 disabled persistence before a plain push. C2 removes that checkout option while retaining the action pin.

0 intervening commits. The workflow was byte-identical to C1 immediately before correction. See [the three diffs](changes.diff) and [commit history](commits.json).

Targeted property after C2 — **Fully reverted**. This judgment is local to the selected operation.

## Corrective commit excerpt

> Remove persist-credentials from checkout step
> 
> Removed persist-credentials option from checkout action.
> 
> Denying persist credentials is best practice but for this workflow it's overkill, and it broke the push.

## Run context and uncertainty

`{"before": {"success": 1}, "interval": {"failure": 1}, "after": {"success": 3}}`

Counts use time windows, including other branches or events. A run conclusion alone cannot identify the cause or establish a successful side effect. Pinning changed at C1. The failed run alone does not identify the step. The narrow rollback and commit message link it to authentication.

High confidence in documented attribution. No controlled reproduction.
