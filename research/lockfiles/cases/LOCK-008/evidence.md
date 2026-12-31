# LOCK-008 · reearth/scaffold

[C0](https://github.com/reearth/scaffold/commit/b62440edadb1cc1f153d6fad3e41657c0196a774) · [C1](https://github.com/reearth/scaffold/commit/da49893b9526a441ccdfdba67f34e0c962c11099) · [PR](https://github.com/reearth/scaffold/pull/72) · [C2](https://github.com/reearth/scaffold/commit/434776321c0eb39f5ef37653b07756f79cd971c5) · [explanation](https://github.com/reearth/scaffold/pull/73) · [Metadata and discussion](metadata.json) · [Workflow diff](changes.diff) · [Lock](actions.lock)

The PR attributes the omission of release.yml to a missing nested changelog-action commit. The release step kept its inline SHA. PR 73 changes reearth/actions and adds release.yml to the lockfile. This is a documented coverage correction. No execution failure is established.

## Resolution and scope

Immutable files establish 36 retained and 0 changed direct SHA selections. Among 36 prior SHA steps, 0 disappear. Of 20 SHA-to-tag replacements across 8 distinct prior SHAs, 20 retain their commit. Historical resolution is unknown for 0 prior mutable action steps. There are 0 conflicting numeric comments.

The GA lock lists 7 of 8 workflows and 21 dependency entries. Files establish declared coverage. Enforcement is inferred from structure. Functional behavior remains inconclusive. See [occurrences](../../data/dependency_occurrences.csv) and [configuration paths](../../data/migrations.csv).

## Subsequent workflow history

7 days complete, 30 days right-censored, 90 days right-censored. [Commit messages and patches](followup.json)

- [2026-12-08](https://github.com/reearth/scaffold/commit/434776321c0eb39f5ef37653b07756f79cd971c5) coverage correction — ci: bump reearth/actions to abd27da (#73)
- [2026-12-24](https://github.com/reearth/scaffold/commit/83f8e34e72af6a62f0b5e911932d1e85c7daa797) other workflow change — fix(deps): clear the open Dependabot security alerts (#76)
