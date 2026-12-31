# GitHub Actions workflow lockfile migrations

[Findings](reports/preliminary_findings.md) · [Case index](reports/case_index.md) · [Protocol and specification](reports/methodology.md) · [Limitations](reports/limitations.md)

This read-only pilot has one calibration and 15 sampled cases. Supplemental leads are kept in data. No repository code, workflows or external actions were run. The parent study is unchanged.

## Rebuild from the included evidence

Run from the repository root with Python 3.11 or later. Collection used Python 3.15.3 and ruamel.yaml 0.19.1. The existing research virtual environment can be reused.

```sh
cd research/lockfiles
python3 -m venv .venv
.venv/bin/python -m pip install -r ../requirements.txt
export PATH="$PWD/.venv/bin:$PATH"
python -m unittest discover -s tests -v
python analysis/preliminary_analysis.py
```

All 15 comparison tests and the optional clean-cache integration test passed. Run the latter with `CHECK_LOCK_CACHE=1 python -m unittest discover -s tests -v` when the frozen cache is present. It rebuilds all cases in a temporary directory and compares every published case file, dataset and index byte for byte. Analysis verifies workflow blob IDs, parent links, sample membership and query counts. It rebuilds the migration, occurrence, nested, repository and follow-up tables, evidence notes and index, then prints sample and combined counts. The findings, methods, limitations, observations and event adjudications are reviewed text. Reassess them before reusing the pipeline on different evidence.

## Replay collection

Run from research/lockfiles with the environment above. The sibling GitHub client stores time-stamped GET envelopes in ignored data/raw. The empty config/search.json satisfies its initialization without importing the previous study's search plan. No credentials are stored. All operations below are local writes or GETs. Use a separate copy for a fresh collection because live search order, timestamps, PR text and branch associations can change.

```sh
export OFFLINE=1
python src/replay.py
python src/history.py
python src/migration_analysis.py
python src/discovery.py
python src/sample.py
python src/context.py
python src/maintenance_analysis.py
python src/leads.py
python src/manifest.py
python analysis/preliminary_analysis.py
```

The original local cache is required in offline mode. For authenticated refetch, run `unset OFFLINE` and `gh api rate_limit --jq '.resources | {core,search,code_search}'` before replay, skipping the export. Replay requests missing endpoints and reports changed envelope checksums. Reruns reuse cached successes. The frozen seed, deferred ID, case notes and scoped search terms are specific to this pilot. For a fresh live search, inspect new candidates separately before changing the sample. For a fresh download of the original sample, retain data/seed.csv and omit discovery. Existing case folders are reused by sample.py. To recreate them from scratch, start in a copy with an empty cases directory. A complete cache replay and offline analysis passed locally.

## Files

[Complete inventory and SHA-256 digests](FILES.sha256) covers the published study except the inventory itself.

* [Queries](data/queries.csv), [candidates](data/candidates.csv), [selection](data/selection.csv), [exclusions](data/excluded_cases.csv), [requests](data/requests.csv) and [retry log](data/retries.csv) describe sampling and retrieval.
* [Repositories](data/repositories.csv), [migrations](data/migrations.csv), [direct occurrences](data/dependency_occurrences.csv), [nested keys](data/transitive.csv) and [later changes](data/followup_changes.csv) separate units. Empty fields indicate absence or unavailable evidence. Treat external CSV text as data when importing.
* Each case stores original files beneath before/.github and after/.github, a duplicate actions.lock for convenience, metadata, a derived diff, follow-up evidence and a reading guide. The [supplemental histories](data/historical_leads.csv) and [Onion runs](data/onion_runs.csv) are outside the sample.
