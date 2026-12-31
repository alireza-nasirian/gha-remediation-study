# LOCK-003 · dotnet/BenchmarkDotNet

[C0](https://github.com/dotnet/BenchmarkDotNet/commit/57e1bc2cba866a8d8f5672f6dc12fcde14f224a7) · [C1](https://github.com/dotnet/BenchmarkDotNet/commit/95f89955d3c91478d4c0f233b79ce7f34f34c213) · [PR](https://github.com/dotnet/BenchmarkDotNet/pull/3325) · [Metadata and discussion](metadata.json) · [Workflow diff](changes.diff) · [Lock](actions.lock)

Fourteen workspace action references move from ./ to $/. This changes the source of local code. Four calls reach the report-failed-tests composite. Its test-reporter step retains d1b5dff0 through a lock entry. The other two local manifests contain no nested uses.

## Resolution and scope

Immutable files establish 12 retained and 0 changed direct SHA selections. Among 12 prior SHA steps, 0 disappear. Of 12 SHA-to-tag replacements across 5 distinct prior SHAs, 12 retain their commit. Historical resolution is unknown for 38 prior mutable action steps. There are 0 conflicting numeric comments.

The GA lock lists 9 of 9 workflows and 11 dependency entries. Files establish declared coverage. Enforcement is inferred from structure. Functional behavior remains inconclusive. See [occurrences](../../data/dependency_occurrences.csv) and [configuration paths](../../data/migrations.csv).

## Subsequent workflow history

7 days complete, 30 days complete, 90 days right-censored. [Commit messages and patches](followup.json)

- [2026-11-19](https://github.com/dotnet/BenchmarkDotNet/commit/ffee367585170596503b88e06bf6872c8731fdaa) other workflow change — chore: Migrate tests to use .NET 11 (#3333)
- [2026-11-26](https://github.com/dotnet/BenchmarkDotNet/commit/d29bd0b4fdb0c06932b6f6173b83df2a7e42b16f) other workflow change — Weave from the Weaver source instead of a re-packed package (#3355)
- [2026-12-16](https://github.com/dotnet/BenchmarkDotNet/commit/e5bc9d3dba2be07e6f2629d78534c7c87a667228) other workflow change — chore: remove temporary workaround .NET SDK installation (#3380)
