# MIS 467 Group 10 — Retail Demand Forecasting

This README is the team's main status and next-steps page. The project uses M5 data to forecast daily FOODS sales for three departments at CA_1 and TX_1.

## Team status and branches

| Person | Work | Status | Branch |
| --- | --- | --- | --- |
| Dapo | Spark preparation, forecasting, validation, test, and forecast handoff | Complete; review the combined final report and join the recording | `main` (completed work) |
| Alex | Curated sales to S3, Glue/Athena tables and queries, DynamoDB forecast lookup and comparison | Remaining; check existing evidence and continue | `alex-athena-dynamodb` |
| Sara | 5 Vs, design considerations, charts, business insights, and final report assembly | Started; Dapo also requested a dataset-section draft | `sara-report-insights` |

Sara joined on December 4, after Dapo and Alex chose the M5 dataset and submitted Checkpoint 1. Alex and Sara can work in parallel on their branches. Commit and push progress there; open a pull request when each portion is ready for team review. Their unfinished branches are not merged into `main`.

```bash
git fetch origin
git switch alex-athena-dynamodb   # Alex
# Or: git switch sara-report-insights   # Sara
```

## Project components

- **M5 data and Spark:** pilot and forecasting pipeline completed; see [checkpoint materials](checkpoint/README.md). Raw inputs are local and excluded from Git.
- **S3 and Athena:** a temporary S3 upload/download was checked at checkpoint. Curated export, catalog and Athena queries remain to be completed and evidenced.
- **Forecasting:** Spark MLlib and a prior-week baseline were evaluated on 168 validation and 168 held-out test forecasts.
- **DynamoDB:** load a selected seven-day forecast and compare the lookup with the batch output; work remains.
- **Report and presentation:** Sara assembles the report using team sections and results. All three review and record over Zoom, tentatively December 9, with December 11 as a fallback; time is undecided.

## Forecast results and handoff

| Split | Prior-week MAE / RMSE | MLlib MAE / RMSE |
| --- | --- | --- |
| Validation | 90.92 / 134.01 | 84.30 / 121.14 |
| Held-out test | 103.68 / 156.36 | 98.16 / 148.48 |

Units are daily sales. Validation improvement varied: model MAE was worse at horizons 5 and 7. The test export passed the independent verifier. These are historical evaluation forecasts, not current predictions. M5 sales do not establish inventory or actual stockouts.

- [Verified test CSV](handoff/forecast_test.csv) and [handoff, report draft and speaking notes](handoff/FORECAST_HANDOFF.md).
- [Forecast validation instructions](FORECAST_VALIDATION.md), [implementation details](IMPLEMENTATION_PLAN.md), and [checkpoint materials](checkpoint/README.md). This README takes precedence for current status.
- Original checkpoint submitted December 4 and revised with the updated roster. Checkpoint files, including the architecture diagram, are in [checkpoint/](checkpoint/README.md).

## Next steps

1. **Alex:** use `alex-athena-dynamodb` to complete the curated data/Athena workflow, load the handoff forecast into DynamoDB, verify lookup values against the CSV, and record evidence and cleanup.
2. **Sara:** use `sara-report-insights` for agreed report sections, charts, insights and assembly. Confirm the requested dataset section and integrate team evidence.
3. **All:** review the architecture diagram, reproducible code and SQL, component evidence, contributions and AWS cleanup; finalize the report and presentation, then review the submission.

The final package calls for a 7–10 page report, architecture diagram, reproducible code/SQL and evidence, and a 10–12 minute recording. Confirm the current course instructions and deadline before submission.

## Repository layout

| Path | Contents |
| --- | --- |
| `forecast_model.py` | Spark preparation, features, MLlib training and forecast export |
| `verify_forecast_export.py` | Independent check of a forecast export and its MAE/RMSE |
| `handoff/` | Verified test forecasts and notes for the DynamoDB lookup and report |
| `checkpoint/` | Submitted Checkpoint 1 materials and architecture diagram |
| `IMPLEMENTATION_PLAN.md`, `FORECAST_VALIDATION.md` | Model design, cutoffs and run steps |
| `DATA_GOVERNANCE.md` | Data source, storage, security, cost and cleanup rules |
| `CONTRIBUTING.md` | Branch, pull request and code review process |

All changes reach `main` through a reviewed pull request; see [CONTRIBUTING.md](CONTRIBUTING.md) and [DATA_GOVERNANCE.md](DATA_GOVERNANCE.md).

## Reproduce the forecast

Use the course Python environment, PySpark and Java 17. Place M5 `sales_train_evaluation.csv` and `calendar.csv` under `data/raw/` and set `JAVA_HOME` and Spark scratch paths for your machine. See [implementation details](IMPLEMENTATION_PLAN.md) for a Windows example. Verify the shared test export with:

```bash
python verify_forecast_export.py handoff/forecast_test.csv --split test
```

Keep credentials, raw data, runtimes and generated output out of Git. Before AWS work, confirm course-approved services and region, permissions, cost controls and cleanup.
