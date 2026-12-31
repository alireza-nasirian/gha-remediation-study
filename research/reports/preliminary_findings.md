# When workflow hardening breaks automation

**Ten public repositories document a regression and a subsequent repair.** Nine have supporting run records on both sides of the repair. This establishes existence in the sampled histories. It does not measure ecosystem prevalence, prove that every failure had the same cause or verify the resulting security posture.

[All ten triples and run links](case_index.md) · [Validated data](../data/validated/validated_cases.csv) · [Event counts](../analysis/run_counts.csv) · [Methods](methodology.md)

## Sample accounting

The 15 searches returned 1,395 rows (996 commits and 399 issues or PRs) across 1,231 distinct repository names. Within-repository deduplication left 1,293 records. Collapsing repeated SHAs left 1,101 discovery leads. Of 21 purposively reviewed corrective leads, 10 were accepted with high confidence, 5 rejected and 6 inconclusive. The remaining 1,080 are unscreened search results, including likely false positives and possible related PRs. Six forward seeds were explored separately within the search pool. No additional case was validated from that arm.

All accepted cases have explicit corrective accounts. No inference-only cases entered the validated set. Nine have an interval failure and a later success with matching pre-repair and corrected workflow files at the respective run heads. Mozilla's [repair PR](https://github.com/mozilla/fxa/pull/20169) and historical files support the tenth. The query returned no tag-release runs. No case was experimentally reproduced.

## Five especially informative examples

Chosen for direct attribution, narrow diffs, event or step evidence, and diversity of mechanisms. These are qualitative exemplars.

| Repository and permanent evidence | Observation | Repair |
|---|---|---|
| SPIRV-Tools [C1](https://github.com/KhronosGroup/SPIRV-Tools/commit/cbcd15add9bac4c652203f05f159a13cb7cd652d) · [C2](https://github.com/KhronosGroup/SPIRV-Tools/commit/2ccac9471c670b6ad555814de0dd750261ddc8ae) | The only C1 workflow change disabled persistence. Autoroll then lost push authentication. The windows contain 14 scheduled successes, 14 scheduled failures, then 7 scheduled successes and one manual success. | Supplied authentication to the push while keeping persistence off. C2 also adjusted tool paths and PR handling. |
| A2UI [C1](https://github.com/a2ui-project/a2ui/commit/80f6cbbc42b1a46306bdc5f65d4f01cba3dff989) · [C2](https://github.com/a2ui-project/a2ui/commit/7076a4154f83a1e2b091a16602db2943741564c0) | Docs push runs went from 12 successes to 5 failures to 10 successes. The [failed deployment](https://github.com/a2ui-project/a2ui/actions/runs/28557277617) used the intermediate uv migration. | Changed only credential persistence in the workflow. The migrated deploy command remained. |
| resgraph [C1](https://github.com/fespino/resgraph/commit/435e4e062837ad5d9d7dfe14ba3a25b829d0b363) · [C2](https://github.com/fespino/resgraph/commit/95027396ede3007bfeed4092af4b8dfe304bb7fe) | All 15 interval PR runs passed. The sole push failed. [Issue 12](https://github.com/fespino/resgraph/issues/12) distinguishes API comments from Git writes on main. | Restored persistence for the test job and documented an exception. |
| Nuxeo Satori UI [C1](https://github.com/nuxeo/Nuxeo-Satori-UI/commit/a8ffe49cd62051e20fdf84b4009b2201dfacf473) · [C2](https://github.com/nuxeo/Nuxeo-Satori-UI/commit/00e99a616b75244b4634885aa476b4b217a57d2b) | A CodeQL-motivated contents-only grant blocked the lookup of a successful run. Two branch pushes failed within the same PR. | Added actions read and kept contents read-only. |
| start.lqh2011.com [C1](https://github.com/LQH-2011/start.lqh2011.com/commit/a453d60afc5f3f799be08dc1ba58c333366b6306) · [C2](https://github.com/LQH-2011/start.lqh2011.com/commit/429fa2fe79d3c984eeaa8716a6f15715cd58d8e6) | The developer reports that creating a first comment failed even though updating an existing one worked. The diagnostic comparison is the developer's. | Restored pull-requests write in both permission blocks. |

## Descriptive results

Each table counts the same 10 validated cases, one per repository.

### Hardening categories

| Category | Count |
|---|---:|
| Checkout credential persistence | 7 |
| `GITHUB_TOKEN` permissions | 3 |

### Functional regression taxonomy

| Affected operation | Count |
|---|---:|
| Git repository write | 4 |
| Release and tag creation | 2 |
| Documentation deployment | 1 |
| CI metadata lookup | 1 |
| Pull request interaction | 1 |
| Reusable workflow integration | 1 |

### Corrective strategies

| Strategy | Count |
|---|---:|
| Credential configuration adjustment | 6 |
| Complete revert of the permission change | 2 |
| Alternative implementation | 1 |
| More precise permission configuration | 1 |

### Security outcome

| Targeted restriction after correction | Count |
|---|---:|
| Fully reverted | 8 |
| Preserved | 2 |
| Partially preserved | 0 |
| Unknown | 0 |

A rollback here concerns one targeted restriction. For example, Mozilla re-enabled credentials for a push checkout while retaining other checkout protections. The narrower property in SPIRV-Tools survived, although the security implications of supplying the token to Git separately remain untested.

### Time to correction

The median C1-to-C2 committer interval was 5.76 days, ranging from about 34 minutes to 21.56 days. Five corrections were committed within one day. These are commit intervals, not downtime, discovery time or merge latency. All selected triples are from 2026.

## Implications for differential testing

1. Model both event and repository state. Compare a PR with a main push, an absent comment with an existing one, and a no-change roll with a roll that must push.
2. Observe external effects independently of job status. Check whether a branch, tag, deployment or comment would be written and whether a reusable workflow even starts. The Teams case recorded 16 startup failures, followed by 41 successful runs.
3. Separate permission availability from authentication transport. A token with write scope can still be unavailable to a later Git operation. A read-only job can depend on multiple read scopes.
4. Evaluate the targeted property independently from functional restoration. Capture the credential lifetime or the permitted operations under each job, including caller and callee. This pilot did not test weakness removal.

[Threats to validity and follow-up design](limitations.md)
