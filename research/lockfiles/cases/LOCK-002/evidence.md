# LOCK-002 · carson-networks/budget

[C0](https://github.com/carson-networks/budget/commit/4d629aa997c8b8e7b053674fb6e2420ef3d7513d) · [C1](https://github.com/carson-networks/budget/commit/4b18ae55cdae47d0c6e57b92c2ab1620ee2403cc) · [PR](https://github.com/carson-networks/budget/pull/189) · [Metadata and discussion](metadata.json) · [Workflow diff](changes.diff) · [Lock](actions.lock)

The nine-commit PR combines Node 26, Vitest and container changes with lock verification. Four setup-node steps and four pnpm/action-setup steps disappear. Five of those eight were SHA-pinned. New pnpm/setup steps make a version-only comparison inappropriate for the removed operations.

## Resolution and scope

Immutable files establish 12 retained and 0 changed direct SHA selections. Among 17 prior SHA steps, 5 disappear. Of 12 SHA-to-tag replacements across 6 distinct prior SHAs, 12 retain their commit. Historical resolution is unknown for 15 prior mutable action steps. There are 0 conflicting numeric comments.

The GA lock lists 7 of 7 workflows and 15 dependency entries. Files establish declared coverage. Enforcement is inferred from structure. Functional behavior remains inconclusive. See [occurrences](../../data/dependency_occurrences.csv) and [configuration paths](../../data/migrations.csv).

## Subsequent workflow history

7 days right-censored, 30 days right-censored, 90 days right-censored. [Commit messages and patches](followup.json)

- [2026-12-27](https://github.com/carson-networks/budget/commit/ed20c44193f2fd619e4b278babc2b928862667c2) routine dependency maintenance — Update Minor and patch dependencies
- [2026-12-27](https://github.com/carson-networks/budget/commit/c9231ce311e0f5084d2c0d879aa4c0e8b9d0a42c) other workflow change — Run iOS CI on tags, master, and iOS file changes
- [2026-12-27](https://github.com/carson-networks/budget/commit/f45572b4bdc6b190f3b359ae218d04737fc79814) follow-on locking or verification — Add ios-branch.yml to actions.lock
