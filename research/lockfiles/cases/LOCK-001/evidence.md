# LOCK-001 · boostsecurityio/poutine

[C0](https://github.com/boostsecurityio/poutine/commit/e7a41b7da42f90917d3d11a2146697e18970d81a) · [C1](https://github.com/boostsecurityio/poutine/commit/fa6dbac32a83a13b26cfcc3e2651ba27f43fc45c) · [PR](https://github.com/boostsecurityio/poutine/pull/462) · [Metadata and discussion](metadata.json) · [Workflow diff](changes.diff) · [Lock](actions.lock)

Calibration for direct preservation. Checkout comments naming v4, setup-go comments naming v5 and CodeQL comments naming v3.29.5 disagree with the locked tags. The old SHA agrees in each instance. CodeQL init, autobuild, analyze and upload-sarif share one repository pin. The poutine-action main branch now has a pin but its prior execution is unknown. The upload-pages-artifact entry also records an upload-artifact SHA.

## Resolution and scope

Immutable files establish 31 retained and 0 changed direct SHA selections. Among 31 prior SHA steps, 0 disappear. Of 31 SHA-to-tag replacements across 13 distinct prior SHAs, 31 retain their commit. Historical resolution is unknown for 1 prior mutable action steps. There are 9 conflicting numeric comments.

The preview lock lists 8 of 8 workflows and 15 dependency entries. Files establish declared coverage. Enforcement is inferred from structure. Functional behavior remains inconclusive. See [occurrences](../../data/dependency_occurrences.csv) and [configuration paths](../../data/migrations.csv).

## Subsequent workflow history

7 days complete, 30 days complete, 90 days right-censored. [Commit messages and patches](followup.json)

- [2026-12-14](https://github.com/boostsecurityio/poutine/commit/5816b278bdf32f83d6d0983c7758808d02c48ad0) routine dependency maintenance — chore(deps): bundle pending Dependabot updates (#477)
