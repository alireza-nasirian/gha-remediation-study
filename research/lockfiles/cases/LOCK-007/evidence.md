# LOCK-007 · tsuru/tsuru

[C0](https://github.com/tsuru/tsuru/commit/c0dcb144147b98953cf3c3f0af51aca651c9eb35) · [C1](https://github.com/tsuru/tsuru/commit/779ca9a210571ed219c3295e02944b494d774dbf) · [PR](https://github.com/tsuru/tsuru/pull/2934) · [Metadata and discussion](metadata.json) · [Workflow diff](changes.diff) · [Lock](actions.lock)

The Docker image job now depends on lock verification. The release job explicitly requests contents write and supplies GoReleaser v2.18.2. These edits complicate attribution. The discussion records the switch from inline pins to a lockfile.

## Resolution and scope

Immutable files establish 0 retained and 0 changed direct SHA selections. Among 0 prior SHA steps, 0 disappear. Of 0 SHA-to-tag replacements across 0 distinct prior SHAs, 0 retain their commit. Historical resolution is unknown for 41 prior mutable action steps. There are 0 conflicting numeric comments.

The GA lock lists 2 of 2 workflows and 15 dependency entries. Files establish declared coverage. Enforcement is inferred from structure. Functional behavior remains inconclusive. See [occurrences](../../data/dependency_occurrences.csv) and [configuration paths](../../data/migrations.csv).

## Subsequent workflow history

7 days complete, 30 days complete, 90 days right-censored. [Commit messages and patches](followup.json)

- [2026-11-11](https://github.com/tsuru/tsuru/commit/99336401f03c8c53ec187bd4b96b08d9077ba46c) routine dependency maintenance — fix(deps): bump Go to 1.26.11 (GO-2026-6859) (#2938)
- [2026-11-27](https://github.com/tsuru/tsuru/commit/48b5137a220b4c8e69fb88a3113f4f174e7529c8) other workflow change — ci: add integration on k8s 1.36
- [2026-12-11](https://github.com/tsuru/tsuru/commit/9a62b28b80e3ace5f9ae9bcdf794b4f61deef814) other workflow change — feat(plan): support GPU workloads via extended resources (#2955)
- [2026-12-30](https://github.com/tsuru/tsuru/commit/9e870d7f7ea10a864a0d24be2a598857e69b9a0b) other workflow change — ci: shard the integration tests (#2971)
