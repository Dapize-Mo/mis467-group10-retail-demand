# Group 10 Final Project - Implementation Plan and Progress

**Course:** MIS 46700, Big Data and Cloud Computing  
**Project:** From Retail Demand Data to Better Inventory Decisions  
**Team:** Oladapo Olaniyan (Dapo), Alex Okano, and Sara Khandelwal  
**Updated:** December 7, 2026

## Goal and scope

Forecast daily FOODS unit sales for departments FOODS_1, FOODS_2, and FOODS_3 at CA_1 and TX_1 with public M5 data. Compare Spark MLlib linear regression with a prior-week baseline using MAE/RMSE. Forecasts can help prioritize inventory checks; M5 does not include inventory, shipments, or observed stockouts.

## Verified status

- Branch: `forecast-model-implementation`; commits `3f78e10` and `582e162` add the Spark MLlib pipeline and a fix casting horizon days to INT for Spark `date_add`. Commit `515d719` adds the prior-week feature.
- Kaggle `sales_train_evaluation.csv` and `calendar.csv` are present locally under `data/raw/`. Java 17 is under `.runtime/`. Source files, runtime, and generated outputs are excluded from Git.
- The initial validation export had 168 paired predictions and passed the independent verifier. Baseline: **MAE 90.92, RMSE 134.01** units. First MLlib candidate: **MAE 134.38, RMSE 197.77** units.
- After adding known prior-week units as a feature in commit 515d719, the tuned validation export again passed with 168 paired rows. Baseline: **MAE 90.92, RMSE 134.01**; tuned MLlib: **MAE 84.30, RMSE 121.14** units. That is 7.3% lower MAE and 9.6% lower RMSE on validation.
- These are validation results, not held-out test results. By horizon, baseline/model MAE is h1 98.04/96.97, h2 94.75/66.03, h3 97.88/72.36, h4 63.79/57.47, h5 76.50/85.63, h6 106.21/83.93, and h7 99.29/127.69. The model is worse at h5 and h7; discuss those misses. The held-out test export passed verification with 168 rows: baseline MAE/RMSE 103.68/156.36; MLlib 98.16/148.48 units.
- One Spark log includes a post-export Windows child-process cleanup warning; the resulting CSV passed the independent verifier.

## Work split and handoffs

### Dapo

Own data filtering/reshape, Spark MLlib implementation, validation-only tuning, final held-out test run once model/features are frozen, forecast exports, and reproducibility/quality evidence. Hand the selected verified export and model/version details to Alex.

### Alex

Proceed in parallel with Athena catalog/table setup, weekday and store-department analysis, and charts using verified daily sales. After receiving the selected forecast export, build the DynamoDB latest-seven-day lookup, compare returned values with batch output, and document its update/rerun check.

### Sara

Sara joined the group on December 4, after the dataset was chosen and Checkpoint 1 was submitted. She agreed to the 5 Vs, design considerations, charts, business insights, and final report assembly. Dapo also requested a dataset-section draft. She has started work.

## Forecast design and cutoffs

- Target: daily store-department units, horizons 1-7. Features include historical lags and rolling demand through issue date, horizon and target-calendar fields, categorical store/department encodings, and the known prior-week units.
- Baseline: actual units for the same store, department, and target weekday seven days earlier.
- Validation issue dates: 2016-03-27, 2016-04-03, 2016-04-10, 2016-04-17. Fit preprocessing/model only on eligible rows with both issue and target dates before 2016-03-27.
- Test issue dates: 2016-04-24, 2016-05-01, 2016-05-08, 2016-05-15. After freezing the model/features, refit on eligible rows with both dates before 2016-04-24, then score test once.
- Each split has 6 series × 4 issue dates × 7 horizons = 168 paired rows. Verify keys, dates, completeness, finite values, valid actual/baseline values, and independently recalculated MAE/RMSE with `verify_forecast_export.py`. Never use test results for tuning.

## Reproduction

Use PowerShell from the repository root with the MIS 467 course Python environment, PySpark 4.3.0, and Java 17. Set `JAVA_HOME`, put its `bin` on `PATH`, and set `TEMP`, `TMP`, and `SPARK_LOCAL_DIRS` to a local scratch directory. For Windows Spark launcher temp-file failures, use a short local path.

```powershell
$repo = (Get-Location).Path
$env:JAVA_HOME = Join-Path $repo '.runtime/jdk-17.0.21.1+2-jre'
$env:PATH = "$env:JAVA_HOME/bin;$env:PATH"
$sparkScratch = Join-Path $repo '.runtime/spark-local'
New-Item -ItemType Directory -Force -Path $sparkScratch | Out-Null
$env:TEMP = $sparkScratch; $env:TMP = $sparkScratch; $env:SPARK_LOCAL_DIRS = $sparkScratch
& 'C:/Users/dolan/Code/school/Fall-2026/MIS-46700/.venv/Scripts/python.exe' .\forecast_model.py --sales .\data\raw\sales_train_evaluation.csv --calendar .\data\raw\calendar.csv --output-dir .\outputs\forecast
& 'C:/Users/dolan/Code/school/Fall-2026/MIS-46700/.venv/Scripts/python.exe' .\verify_forecast_export.py .\outputs\forecast\validation.csv --split validation
```

Once the validation model/features are frozen, run with `--include-test` and verify `outputs/forecast/test.csv` with `--split test`. Do not use test results to tune.

## Data and cost controls

Do not commit raw M5 files, forecast CSVs, downloaded runtimes, scratch, or credentials. `.gitignore` excludes `data/`, `outputs/`, `.runtime/`, `.aws/`, CSV, and Parquet files. Before AWS use, confirm course-approved services/region, permissions, spending controls, expected cost, and cleanup. Local forecast validation requires no AWS resources.

## Remaining

1. The verified forecast export and handoff notes are in handoff/ on this branch.
2. Alex completes Athena analysis/charts in parallel and DynamoDB lookup after forecast handoff.
3. Sara completes the 5 Vs, design considerations, charts and business insights, and assembles the final report from team sections. Dapo's request that she also draft the dataset section has not been confirmed.
4. All three complete the final report, architecture diagram, runnable source/SQL/instructions, five-component evidence, cleanup confirmation, contributions, and 10-12 minute recording.

Recording is tentatively planned over Zoom on December 9, with December 11 as a fallback; time is undecided.
