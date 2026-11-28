# OpsAgent | AI Data Quality & Scenario Analysis

A Python portfolio prototype for reviewing synthetic financial datasets. Deterministic tools calculate findings; an optional LLM selects tools and explains results. No employer data or code is used.

## Features
- CSV checks for missing keys, duplicate composite keys, nonnumeric and nonfinite values.
- Scenario comparison aligned by metric and period, with decimal deltas, missing matches, and invalid/duplicate row exclusions.
- Two allowlisted, read-only LLM tools with argument checks and a bounded four-request loop.
- Offline CLI and JSON report export (refuses to overwrite an existing report).
- Automated regression tests using a mocked LLM; GitHub Actions configuration for Python 3.11 and 3.12.

## Run locally
Python 3.10+; standard library only.

```sh
python report.py --compare Base Stress --output report.json
python -m unittest -v
```

Input CSV fields: `scenario,metric,period,value`. The included sample intentionally contains bad records. Comparison uses exact metric/period matches and excludes ambiguous duplicate keys rather than silently choosing one.

For optional live AI mode, set `OPENAI_API_KEY` and `OPENAI_MODEL` in your local environment, using a compatible tool-calling model. Then run:

```sh
python agent.py 'Check the dataset and compare Base with Stress.'
```

Architecture: question → LLM → read-only tool selection → deterministic Python analysis → structured JSON → explanation. Offline reports never call the model. The report writer is CLI-only, not an agent tool. The model sees tool results, not arbitrary filesystem access. Do not submit confidential data. Live API behavior is not yet verified; tests exercise offline and mock-model paths.
