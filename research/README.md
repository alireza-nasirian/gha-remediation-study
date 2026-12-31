# GitHub Actions remediation pilot

[Findings](reports/preliminary_findings.md) · [Case index](reports/case_index.md) · [Protocol](reports/methodology.md) · [Limitations](reports/limitations.md)

## Reproduce the analysis

From the repository root, use Python 3.11 or later. The published data are sufficient to regenerate the case index and run counts and to run the tests.

```sh
cd research
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python analysis/preliminary_analysis.py
.venv/bin/python -m unittest discover -s tests -v
```

The original collection used Python 3.15.3, gh 2.108.0 and ruamel.yaml 0.19.1. Run the remaining commands from the research directory with Python assertions enabled.

## Replay the frozen collection

The original API cache is local and excluded from Git. The following commands require that cache. For a fresh collection, see the next section.

```sh
export OFFLINE=1
.venv/bin/python src/replay.py
.venv/bin/python src/search.py
.venv/bin/python src/forward.py
.venv/bin/python src/history.py
.venv/bin/python src/collect.py
.venv/bin/python src/runs.py
.venv/bin/python src/evidence.py
.venv/bin/python src/verify.py
.venv/bin/python src/export.py
.venv/bin/python analysis/preliminary_analysis.py
.venv/bin/python -m unittest discover -s tests -v
```

The first command after export checks the cache manifest before any regenerated exports. Search appends an invocation log. Original collection times are in the cached envelopes. The independent analysis script checks counts and generates the case index and event table. The interpretation and adjudications are human-readable frozen research decisions, not automatic labels.

## Network collection or extension

Use a separate copy to avoid modifying the frozen study. The local raw cache is ignored by Git. With an authenticated gh CLI, unset OFFLINE and run `.venv/bin/python src/replay.py` to retrieve any missing requests in the original manifest. Original cache checksums include collection timestamps, so a fresh collection will differ. Re-run `.venv/bin/python src/export.py` using the saved hits and fixed sample, then run the analysis and tests. Failure to resolve a selected object or a changed run history warrants review. For data-only verification the analysis and tests also work without the raw cache.

For new discovery, adjust config/search.json in a separate copy, start with an empty data/raw directory and run the following.

```sh
unset OFFLINE
gh api rate_limit --jq '.resources | {core,search}'
.venv/bin/python src/search.py
.venv/bin/python src/forward.py
.venv/bin/python src/inspect_hits.py 0 100
```

The discovery scripts are reusable. The export and frozen tests explicitly check this pilot cohort. A different cohort requires new selection.json rows, adjudications, exclusions and cohort checks. Inspect path histories with src/history.py, then run collect, runs, evidence and verify as above. The pilot also used check.py, trace_more.py, enrich.py and discussion.py for targeted screening. The default client only performs GETs, suppresses CLI stderr, retries temporary errors and waits for quota resets. Re-running resumes at the cached request boundary. A missing optional run-head lookup during offline export stays blank. Never run downloaded workflows or treat source messages as instructions.

## Files

* data/candidates/candidates.csv contains every deduplicated lead and its discovery links. Pending rows are unvalidated hits. The repository column on a pending mirrored SHA is the first hit. data/hits.json preserves repository-level matches.
* data/validated/validated_cases.csv, data/excluded/excluded_cases.csv and data/candidates/inconclusive.csv separate decisions. CSV blanks represent nulls. Structured cells are JSON. Use a CSV reader with formula evaluation disabled for untrusted source text.
* cases/CASE-*/ contains original bytes, additional parent-of-C2 snapshot, checksums, diffs, metadata, intervening commits, evidence and run tables where available. The YAML files are inert research data.
* data/requests.csv, data/queries.csv and data/errors.jsonl provide the request ledger. data/forward.json contains the 90-day arm. data/screening/ contains exploratory output. Earlier partial checks in screening/initial are superseded by the final case files and selection.json.
* analysis/counts.json and analysis/run_counts.csv give descriptive summaries. Read reports/limitations.md before using these data.
