# LOCK-004 · square/leakcanary

[C0](https://github.com/square/leakcanary/commit/eb60b0be53732aa016c79b7774b497770ad1e4f3) · [C1](https://github.com/square/leakcanary/commit/145f83b2a7fb5d59d945b6f6c24b54834380d29b) · [PR](https://github.com/square/leakcanary/pull/3030) · [Metadata and discussion](metadata.json) · [Workflow diff](changes.diff) · [Lock](actions.lock)

Gradle wrapper-validation and setup-gradle share a commit. Partial tags such as setup-java v5 narrow to full tags. A later workflow adds verification on pull requests.

## Resolution and scope

Immutable files establish 7 retained and 0 changed direct SHA selections. Among 7 prior SHA steps, 0 disappear. Of 7 SHA-to-tag replacements across 2 distinct prior SHAs, 7 retain their commit. Historical resolution is unknown for 22 prior mutable action steps. There are 0 conflicting numeric comments.

The GA lock lists 5 of 5 workflows and 9 dependency entries. Files establish declared coverage. Enforcement is inferred from structure. Functional behavior remains inconclusive. See [occurrences](../../data/dependency_occurrences.csv) and [configuration paths](../../data/migrations.csv).

## Subsequent workflow history

7 days complete, 30 days right-censored, 90 days right-censored. [Commit messages and patches](followup.json)

- [2026-12-10](https://github.com/square/leakcanary/commit/b7ee79104d05db82f0ce1a85a7cfb97cf74f31c3) follow-on locking or verification — chore(ci): run actions.lock verify on every pull request
- [2026-12-14](https://github.com/square/leakcanary/commit/d7cdc52ec3de85d1da922c4e4454334d852f470d) other workflow change — Add leakcanary-android-koom, a heap dumper that dumps from a fork
- [2026-12-14](https://github.com/square/leakcanary/commit/333ada8ed101b1a403d40f2ce351fa91822a5246) other workflow change — Check KOOM's Maven Central artifacts against its source
