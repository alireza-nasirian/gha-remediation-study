# Workflow lockfile adoption and dependency preservation

## Executive summary

Across eight sampled projects that replaced direct SHA pins with tags, **97 of 97 matched occurrences retained the commit**. This result concerns a restricted comparison. Five other SHA-pinned steps disappeared, and the previous commit is unknown for 200 mutable action steps. Ten of 15 migrations changed workflow configuration beyond uses fields. The evidence supports checking direct preservation automatically while leaving runtime behavior open.

[Case index](case_index.md) · [Methods and specification](methodology.md) · [Limitations](limitations.md) · [Migration table](../data/migrations.csv)

## Dataset construction

The December 30, 2026 UTC cutoff applies to repository history. Twenty-one broad queries returned 1,803 rows across 1,090 distinct repository names. Four targeted checks brought the total to 1,828 rows and 1,091 names. Only 116 distinct names had exact-path code hits in the collected pages. Nine searches flagged incomplete results. These are leads of varying relevance.

A fixed-seed draw screened 16 names from a 266-name frame combining code and historical commit evidence. One lacked path history by cutoff. Fifteen met the inclusion criteria, including seven with exact code hits. We analyzed those 15 post-GA migrations and a separate preview calibration, for 16 confirmed cases. No sampled migration was selected by outcome. All used v0.0.3. The two supplemental histories below were selected from discussions and remain outside the sample.

## RQ-L1 · Which versions were preserved?

| Unit | Sample | Calibration |
|---|---:|---:|
| Workflows listed / present at C1 | 73/74 | 8/8 |
| Dependency entries summed over lockfiles | 132 | 15 |
| Prior SHA-pinned action steps | 118 | 31 |
| SHA-to-tag steps retaining the original commit | 97/97 | 31/31 |
| SHA-to-tag steps changing commit | 0/97 | 0/31 |
| Retained inline SHA steps | 16 | 0 |
| Removed prior SHA steps | 5 | 0 |
| Prior mutable steps with unknown historical commit | 200 | 1 |
| Prior mutable steps gaining coverage | 197 | 1 |
| Conflicting numeric comments | 0 | 9 |
| Newly recorded nested keys, unique per case | 16 | 1 |

Of the 113 comparable immutable steps, all 113 retain the selected commit. Fifteen retained inline steps also have matching lock entries. The remaining inline pin is in the omitted release workflow in LOCK-008. Three prior mutable steps disappear alongside the five removed pins. The 197 newly locked mutable steps cannot be counted as upgrades or preservation. No ambiguous residual matches occurred.

The sample contains 322 covered direct action occurrences, 100 distinct full written action references including subpaths, 62 action repositories and 91 distinct locked SHAs. These totals include 13 added steps. The nested count combines 15 case-specific keys reached via dependency edges and one reached through a same-repository composite. The same key can also appear directly. These are declarations, not execution frequencies.

## RQ-L2 · What else changed?

Ten sampled migrations have non-uses configuration differences. Nine introduce verification jobs or workflows, including one delegated to a reusable workflow. A new check can change required job ordering or add failures even when the action commit stays constant. The other configuration case, [AnotherRedisDesktopManager](https://github.com/qishibo/AnotherRedisDesktopManager/commit/52ab9564623f3aaaaebadebf5715bdb1ac5dd747), restricts permissions, disables checkout credential persistence in several jobs and narrows signing variable scope. [Tsuru](https://github.com/tsuru/tsuru/commit/779ca9a210571ed219c3295e02944b494d774dbf) combines verification with a job dependency, a release permission and an explicit GoReleaser version.

Five sampled migrations had no differences outside uses in the parsed workflow comparison. This group includes 14 local source rewrites in one repository. Across the sample, 11 job-level calls cross reusable workflow boundaries. One repository was partially onboarded. No measure of key equality alone captures all these effects.

## RQ-L3 · What happened afterwards?

| Horizon | Sample windows complete | Sample windows right-censored | Cumulative observed workflow commits |
|---|---:|---:|---:|
| 7 days | 12/15 | 3/15 | 14 |
| 30 days | 9/15 | 6/15 | 48 |
| 90 days | 0/15 | 15/15 | 59 |

Counts include available partial intervals. Of 59 subsequent commits, 21 were routine dependency maintenance including 20 by Bot accounts, one completed coverage after a documented obstacle, three added later locking or verification and 34 were other workflow changes. The sole coverage correction occurred after 2.42 days. No sampled partial reversion, complete removal or functional regression attributable to adoption was established. Calibration added one routine update after day 30. These observations cannot establish absence of failures.

## Five informative migrations

1. **[Poutine, LOCK-001](https://github.com/boostsecurityio/poutine/commit/fa6dbac32a83a13b26cfcc3e2651ba27f43fc45c)**. The [parent](https://github.com/boostsecurityio/poutine/commit/e7a41b7da42f90917d3d11a2146697e18970d81a) and [lock](https://github.com/boostsecurityio/poutine/blob/fa6dbac32a83a13b26cfcc3e2651ba27f43fc45c/.github/workflows/actions.lock) confirm all six proposed counts, including 13 distinct original commits. CodeQL operations share a pin. Nine conflicting comments would have suggested spurious changes. The branch main remains historically unresolved. The nested artifact action has its own entry. No other parsed configuration change appeared.
2. **[Budget, LOCK-002](https://github.com/carson-networks/budget/commit/4b18ae55cdae47d0c6e57b92c2ab1620ee2403cc)**. The Node 26 migration replaced two setup operations with pnpm/setup across four jobs. All 12 matched SHA-to-tag steps retained their commits, yet five other SHA-pinned operations disappeared. An analysis restricted to matched steps would miss this change.
3. **[BenchmarkDotNet, LOCK-003](https://github.com/dotnet/BenchmarkDotNet/commit/95f89955d3c91478d4c0f233b79ce7f34f34c213)**. Fourteen local calls move from workspace to repository source. Four reach a composite whose test reporter retains the same SHA. Which local code runs can still differ if checkout contents differ from the workflow revision.
4. **[Re:Earth, LOCK-008](https://github.com/reearth/scaffold/commit/da49893b9526a441ccdfdba67f34e0c962c11099)**. The [adoption PR](https://github.com/reearth/scaffold/pull/72) documents a missing nested commit. The [follow-up](https://github.com/reearth/scaffold/commit/434776321c0eb39f5ef37653b07756f79cd971c5) changed the parent action and onboarded release.yml. The [author's explanation](https://github.com/reearth/scaffold/pull/73) links the change to lock verification.
5. **[AdventOfCode-rs, LOCK-016](https://github.com/jluszcz/AdventOfCode-rs/commit/1aa147d4e45b60a7bef4960890c2c0e0c2cd5920)**. All five paths appear in the lock. Their dependency lists are empty. Five calls to shared workflows still use v2. Path membership therefore overstates what a caller lock can establish about executed dependencies.

## Supplemental historical checks outside the sample

**Startup failure.** [Onion issue 3366](https://github.com/onion-lang/onion/issues/3366), marked as generated with Claude Code, proposed a ref mismatch. The [integration](https://github.com/onion-lang/onion/commit/46021d92f31ba7780d85955d0259f0944ec95010) added only the lock. The Scala workflow was byte-identical to the [prior successful push](https://github.com/onion-lang/onion/actions/runs/47635894084). Zero of seven step references matched their lock keys. The [integration push](https://github.com/onion-lang/onion/actions/runs/47643709035) and [two](https://github.com/onion-lang/onion/actions/runs/47643848416) [later pushes](https://github.com/onion-lang/onion/actions/runs/47643913482) recorded startup failure. The [repair](https://github.com/onion-lang/onion/commit/30bee7c6b1c1614f9c6f1147166062c5b9560d0b) aligned seven of seven references and the [push succeeded](https://github.com/onion-lang/onion/actions/runs/47664677186). This is strong historical evidence of a migration-linked startup regression. The exact rejection cause remains inferred without server diagnostics. See [run metadata](../data/onion_runs.csv).

**Removal.** Icon Sprite [added the file](https://github.com/woodbrettm/icon-sprite/commit/a5c4a53e8449dc71b3fc6e64d9c8849d6925bf2c) and [removed it](https://github.com/woodbrettm/icon-sprite/commit/4f4b6561a82532b8b6cfa8d03af6ed969261d6a3) roughly two weeks later. [PR 27](https://github.com/woodbrettm/icon-sprite/pull/27) cites concerns over coverage and a return to inline SHAs. This establishes the rationale and removal. The author's generalization about composites should not be treated as specification evidence.

## Threats and next experiments

The sample clusters repeated steps, favors indexed adopters and has short follow-up. There is no historical mutable baseline for most comparisons. The targeted checks establish possible mechanisms without estimating frequency. [Detailed limitations](limitations.md).

For a subsequent controlled study, use synthetic fixtures with known commits. Vary exact key agreement, subpaths and nested edges independently. Compare workspace and repository-local actions under different checkout revisions. Separate verification and permission edits from version changes in a factorial design. Record startup status, selected commits, outputs and write effects separately. Extend observation through 90 days and independently adjudicate corrections before estimating rates.
