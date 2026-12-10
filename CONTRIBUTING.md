# Contributing and code review

`main` is the version we submit. Every change reaches `main` through a pull request. Dapo (repo owner) reviews each PR against the checklist below; teammates review when available.

## Workflow

1. Work on your own branch: `alex-athena-dynamodb`, `sara-report-insights`, or a short-lived `feature/...` or `fix/...` branch.
2. Commit small, focused changes with clear messages. Push your branch.
3. Open a pull request into `main` and fill in the template.
4. The reviewer checks it against the checklist below. The author fixes any comments, then the reviewer merges.
5. Delete the branch after merging if it is no longer needed.

## Review checklist

**Correctness**
- Code runs from the README steps on a fresh checkout with the raw data in `data/raw/`.
- Results in the PR description match what the code produces. Forecast exports pass `verify_forecast_export.py`.
- No look-ahead: features use only data available at the forecast issue date, and the test window is not used for tuning.
- SQL states the question it answers, and Athena results are saved with the query.
- DynamoDB lookups are compared against the batch CSV values.

**Data governance** (see [DATA_GOVERNANCE.md](DATA_GOVERNANCE.md))
- No raw data, generated outputs, credentials, account IDs, or personal paths are committed.
- New AWS resources are listed with their cleanup step.

**Clarity**
- Names and comments explain intent. Hard-coded scope (stores, departments, dates) lives in one place.
- README or docs are updated when behavior, files, or run steps change.
