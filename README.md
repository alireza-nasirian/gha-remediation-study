# When security hardening breaks GitHub Actions

In [resgraph](https://github.com/fespino/resgraph/issues/12), all 15 pull request runs passed after checkout stopped persisting credentials. The first push to `main` failed. The coverage action used the GitHub API to comment on pull requests, but needed Git credentials to push coverage data after a merge.

This pilot traces **10 regressions in 10 public repositories**. Each case links the original workflow, the hardening change, and the subsequent fix. Seven involved checkout credentials and three involved `GITHUB_TOKEN` permissions.

Developers reversed the targeted restriction in eight cases. In two, they restored functionality while keeping the restriction.

The evidence comes from repository history and developer reports. Nine cases also have failure and recovery runs. The sample cannot estimate how often hardening causes regressions.

[Cases](research/reports/case_index.md) · [Methods](research/reports/methodology.md) · [Dataset](research/data/validated/validated_cases.csv) · [Reproduction](research/README.md)
