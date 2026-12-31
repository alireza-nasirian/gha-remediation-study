# LOCK-016 · jluszcz/AdventOfCode-rs

[C0](https://github.com/jluszcz/AdventOfCode-rs/commit/4879e227318ab53d0493ee89d9ae11a3dd6e0319) · [C1](https://github.com/jluszcz/AdventOfCode-rs/commit/1aa147d4e45b60a7bef4960890c2c0e0c2cd5920) · [PR](https://github.com/jluszcz/AdventOfCode-rs/pull/53) · [Metadata and discussion](metadata.json) · [Workflow diff](changes.diff) · [Lock](actions.lock)

An Advent of Code exercise repository. All five jobs calling reusable workflows use mutable v2 references, including a new verification caller. Empty workflow lists yield zero direct action pins. Subsequent replacement of shared workflows changes the lock structure.

## Resolution and scope

Immutable files establish 0 retained and 0 changed direct SHA selections. Among 0 prior SHA steps, 0 disappear. Of 0 SHA-to-tag replacements across 0 distinct prior SHAs, 0 retain their commit. Historical resolution is unknown for 0 prior mutable action steps. There are 0 conflicting numeric comments.

The GA lock lists 5 of 5 workflows and 0 dependency entries. Files establish declared coverage. Enforcement is inferred from structure. Functional behavior remains inconclusive. See [occurrences](../../data/dependency_occurrences.csv) and [configuration paths](../../data/migrations.csv).

## Subsequent workflow history

7 days complete, 30 days complete, 90 days right-censored. [Commit messages and patches](followup.json)

- [2026-11-24](https://github.com/jluszcz/AdventOfCode-rs/commit/48c2ed9ecaecd5b473cfc2334747fa43421d9203) other workflow change — chore(actions): use the stock Claude workflows (#54)
- [2026-12-01](https://github.com/jluszcz/AdventOfCode-rs/commit/b29f1de86c84b7e66a972d209d08e7434aebcfe1) routine dependency maintenance — chore(deps): bump anthropics/claude-code-action (#56)
- [2026-12-24](https://github.com/jluszcz/AdventOfCode-rs/commit/f75783e96dd0b9c38c8406dbe8a956fb9fc70ba4) other workflow change — ci(review): call the shared Claude review workflow (#64)
- [2026-12-24](https://github.com/jluszcz/AdventOfCode-rs/commit/786800cf8a43252e6129fa0d93740f931409c5ac) other workflow change — ci(review): let the review workflow comment on PRs (#65)
