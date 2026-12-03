# Verify the forecast export

Run `python verify_forecast_export.py validation.csv --split validation` after exporting the matched MLlib and baseline predictions. The required columns are `store_id`, `dept_id`, `forecast_date`, `target_date`, `horizon_day`, `actual_units`, `baseline_units`, and `model_units`.

The verifier requires 168 paired predictions covering six store–department series, four issue dates, and seven horizons. It rejects incomplete or duplicate keys, invalid dates, and non-finite values. It independently recalculates both MAE and RMSE. The independently computed validation baseline is 90.92 MAE and 134.01 RMSE in daily units. Score the test export only after the model and features are fixed. The verifier checks the export structure and arithmetic. Validate feature availability and training splits separately.
