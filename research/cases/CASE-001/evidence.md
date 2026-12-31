# CASE-001 · KhronosGroup/SPIRV-Tools

[C0](https://github.com/KhronosGroup/SPIRV-Tools/commit/91e89a94297f63c81939023e03500031958df532) · [C1](https://github.com/KhronosGroup/SPIRV-Tools/commit/cbcd15add9bac4c652203f05f159a13cb7cd652d) · [C2](https://github.com/KhronosGroup/SPIRV-Tools/commit/2ccac9471c670b6ad555814de0dd750261ddc8ae)

[C1 PR](https://github.com/KhronosGroup/SPIRV-Tools/pull/6770) · [C2 PR](https://github.com/KhronosGroup/SPIRV-Tools/pull/6790) · [Interval Run](https://github.com/KhronosGroup/SPIRV-Tools/actions/runs/29302489608) · [Later Success](https://github.com/KhronosGroup/SPIRV-Tools/actions/runs/29342478445)

`.github/workflows/autoroll.yml` · `update-dependencies` · Push changes and create PR

## What broke

Upstream scheduled or manual roll with changed dependencies. Expected operation — Push roll_deps before opening the update PR. Reported failure — Unauthenticated Git push in autoroll.

## Attribution and repair

Keep checkout credentials unavailable to later Git operations by default. Disabling persistence left the origin push without authentication. C2 supplies the existing token to the push and keeps persistence off.

16 intervening commits. The workflow was byte-identical to C1 immediately before correction. See [the three diffs](changes.diff) and [commit history](commits.json).

Targeted property after C2 — **Preserved**. This judgment is local to the selected operation.

## Corrective commit excerpt

> Authenticate git push in autoroll (#6790)
> 
> Setting persist-credentials to false broke git push in autoroll
> workflow.
> This is fixed by authenticate git push using GITHUB_TOKEN. Other changes
> were made to clean up some warnings.
> 
> TAG=agy

## Run context and uncertainty

`{"before": {"success": 14}, "interval": {"failure": 14}, "after": {"success": 8}}`

Counts use time windows, including other branches or events. A run conclusion alone cannot identify the cause or establish a successful side effect. C2 also relocates depot_tools and changes PR handling. A successful no-change run need not push. Token exposure via the new command remains unevaluated.

High confidence in documented attribution. No controlled reproduction.
