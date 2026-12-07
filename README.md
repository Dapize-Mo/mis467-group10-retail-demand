# MIS 46700 Group 10 - Retail Demand Forecasting

Forecast daily retail units for FOODS_1, FOODS_2, and FOODS_3 at CA_1 and TX_1 using M5 sales and calendar data.

## Status - December 7, 2026

- The Spark MLlib pipeline is on branch `forecast-model-implementation`; commits `3f78e10`, `582e162`, and `515d719` add the pipeline, fix horizon typing, and add known prior-week units as a model feature.
- M5 inputs are in local `data/raw/`; Java 17 and Spark scratch are in `.runtime/`. Source data, runtime, and generated outputs are ignored by Git. Do not commit them.
- The first MLlib candidate underperformed the prior-week baseline. After adding known prior-week units as a feature, the tuned validation run exported 168 paired rows and passed `verify_forecast_export.py`: baseline MAE/RMSE = **90.92/134.01** units; tuned MLlib = **84.30/121.14** units (7.3% lower MAE and 9.6% lower RMSE).
- These are validation metrics only. Improvement is uneven: model MAE is worse at horizon 5 (85.63 vs 76.50) and horizon 7 (127.69 vs 99.29). The held-out test export passed verification with 168 rows: baseline MAE/RMSE 103.68/156.36; MLlib 98.16/148.48 units.
- Spark logged a Windows child-process cleanup warning after one export; the CSV passed its independent verifier.

## Team split

- **Dapo:** PySpark/Spark MLlib pipeline, validation tuning, final test run after model/features are frozen, export and quality evidence.
- **Alex:** Athena tables/queries and charts using verified daily sales (can proceed in parallel); DynamoDB lookup and batch-vs-lookup check after selected forecasts are available.
- **Sarah:** Current project plan names Dapo and Alex as the team. Confirm Sarah’s official role before assigning deliverables or recording contributions. This plan may be shared with her for review.

## Run the forecast

Run from the checkout root in PowerShell using the MIS 467 course Python environment, PySpark 4.3.0 and Java 17. Set the scratch paths to a local short path if Spark launcher temp-file creation fails on Windows.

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

## Chronological splits

- **Validation:** issue dates 2016-03-27, 2016-04-03, 2016-04-10, 2016-04-17. Fit preprocessing/model on examples with both forecast and target dates before 2016-03-27.
- **Test:** issue dates 2016-04-24, 2016-05-01, 2016-05-08, 2016-05-15. After tuning and freezing features/model, refit on eligible examples before 2016-04-24 and score once with `--include-test`; verify `outputs/forecast/test.csv --split test`.
- Each split has six store-department series × four issue dates × seven horizons = 168 rows. Do not use test results for tuning or report metrics before the export passes the verifier.

## Remaining work

1. Hand the verified held-out forecast export to Alex.
2. Alex completes Athena queries/charts and the DynamoDB lookup after forecast handoff.
3. Finish report, diagram, reproducible SQL/code, verified component evidence, AWS cleanup notes, contributions, and the 10-12 minute team recording.

Keep credentials outside Git. Before AWS work, confirm permitted services/region, permissions, budget controls, expected cost, and cleanup.
