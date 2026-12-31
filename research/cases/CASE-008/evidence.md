# CASE-008 · mozilla/fxa

[C0](https://github.com/mozilla/fxa/commit/6a587b29a916e6f117333f54eea7f4fe37ad394b) · [C1](https://github.com/mozilla/fxa/commit/a7335b2673f38ab3191d11dd873d9f27bcf1c198) · [C2](https://github.com/mozilla/fxa/commit/04c56631ea97fe32b8e1f23e67c3840d5768a4ba)

[C1 PR](https://github.com/mozilla/fxa/pull/20120) · [C2 PR](https://github.com/mozilla/fxa/pull/20169)

`.github/workflows/tag-release.yml` · `tagrelease` · Commit update to branch / Make a new tag

## What broke

Manual release with nonempty versionNumber. Expected operation — Push train branch and annotated version tag. Reported failure — Developer reports broken Git push in tag-release.

## Attribution and repair

Keep checkout credentials unavailable to later Git operations by default. C1 disabled credential persistence before the branch and tag pushes. C2 removes that setting for this checkout, retaining protections on unrelated read-only checkouts elsewhere.

76 intervening commits. The workflow was byte-identical to C1 immediately before correction. See [the three diffs](changes.diff) and [commit history](commits.json).

Targeted property after C2 — **Fully reverted**. This judgment is local to the selected operation.

## Corrective commit excerpt

> fix(workflows): restore git push credentials in workflows that use persist-credentials: false
> 
> Because:
> 
> * A prior security hardening commit added persist-credentials: false to all checkouts across three workflows. While appropriate for read-only checkouts, this setting strips the credential helper from the git config, which broke git push in any checkout that a
>    subsequent push step depends on. The affected checkouts were the gh-pages branch checkouts in cleanup-storybooks and deploy-storybooks, and the sole checkout in tag-release.
> 
> This commit:
> 
> * Removes persist-credentials: false from t

## Run context and uncertainty

`{"before": {}, "interval": {}, "after": {}}`

Counts use time windows, including other branches or events. A run conclusion alone cannot identify the cause or establish a successful side effect. No run returned for this window. C1 also changed variable handling. C2 leaves it intact. The statement does not distinguish which push ran first to failure.

High confidence in documented attribution. No controlled reproduction.
