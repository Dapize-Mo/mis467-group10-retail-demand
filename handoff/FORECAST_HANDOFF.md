# Forecast handoff, report and presentation notes

## Handoff to Alex

`forecast_test.csv` contains 168 verified held-out forecasts: six store and department combinations, four issue dates and seven horizons. Columns are store_id, dept_id, forecast_date, target_date, horizon_day, actual_units, baseline_units and model_units. The latest issue date is 2016-05-15. Filter by forecast_date, store_id and dept_id to select seven rows for a DynamoDB demonstration. These are historical evaluation forecasts, not forecasts for current dates. Compare retrieved values with the CSV and document the load and lookup.

Recheck the file with `python verify_forecast_export.py handoff/forecast_test.csv --split test`. Model code is `forecast_model.py`, commit 515d719.

## Report draft: forecasting

We forecast daily unit sales for three FOODS departments in each of two M5 stores, CA_1 and TX_1. Spark reshaped and aggregated the sales history, joined calendar information and built lag, rolling demand and calendar features. A Spark MLlib linear regression predicted one through seven days ahead. We compared its predictions with a prior-week baseline, using the same weekday's units from seven days earlier. Model development used chronological validation, and the selected features were frozen before evaluating the later test period.

The validation export contained 168 paired forecasts. Baseline MAE and RMSE were 90.92 and 134.01 units; MLlib achieved 84.30 and 121.14. On the later held-out test, also 168 paired forecasts, baseline MAE and RMSE were 103.68 and 156.36, while MLlib achieved 98.16 and 148.48. These results describe the selected stores, departments and dates rather than all retail demand. Validation improvement was uneven: MAE was worse than the baseline at horizons five and seven. M5 sales do not establish inventory levels or actual stockouts.

## Presentation notes for Dapo

1. Scope: six store-department series, with a seven-day forecast horizon.
2. Method: Spark prepares historical demand and calendar features; MLlib predicts units. Prior-week sales provide a simple comparison.
3. Evaluation: use earlier validation dates for development and later held-out dates for the final comparison. Each export has 168 forecasts.
4. Results: test MAE fell from 103.68 to 98.16 units and RMSE from 156.36 to 148.48. Explain that lower error is better.
5. Limitations: validation performance varied by horizon; historical sales alone do not reveal inventory or stockouts. Explain how Alex's lookup uses the historical forecast example.

Evidence: run the verifier on the handoff CSV and capture the output for the final package. The final report and presentation need the team’s completed component evidence and review.

## Additional verified handoff files for Alex (December 9)

`daily_sales.parquet` contains the curated daily total for each store and department: store_id STRING, dept_id STRING, sales_date DATE, units_sold BIGINT. It covers six series and 1,941 dates each (11,646 unique rows) from 2011-01-29 through 2016-05-22, totaling 9,312,215 units. Spark performed the filter, reshape, calendar join, and aggregation. DuckDB wrote the standalone Parquet because native Spark Parquet writing is unavailable in this Windows setup; Spark read the file back and matched the row count, total, date bounds, and unique keys. The source M5 checksums matched the checkpoint record.

`forecast_latest.jsonl` contains six DynamoDB-ready items, one per store-department series, with seven predictions each. It is derived from the verified `forecast_test.csv`, using the final test issue date, 2016-05-15. This is a historical test replay for the demo, not a current forecast. Compare all returned dates, horizons, and model_units with the corresponding seven CSV rows.

`manifest.csv` records SHA-256, byte size, row count, schema version, run reference, and status for these two files and `forecast_test.csv`. It intentionally omits its own hash. The raw M5 source files, credentials, and AWS account identifiers are not included.
