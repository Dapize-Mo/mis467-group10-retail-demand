# MIS 46700 Group 10 · Retail Demand Forecasting

Forecast daily retail unit sales by store and department using historical M5 data. Start with one category across two stores.

## Technical checkpoint · December 4

- [ ] Acquire the M5 sales and calendar files and record the source.
- [ ] Diagram the five connected components and the data flow.
- [ ] Run PySpark on a real sample, check row counts and calendar-join coverage, and write Parquet.
- [ ] Capture evidence of the run and summarize the remaining work.

## Proposed architecture

1. **Amazon S3** stores raw data and processed Parquet.
2. **PySpark** reshapes daily sales and joins calendar data.
3. **Athena** queries sales trends and forecast errors.
4. **Spark MLlib** trains a linear regression for a seven-day forecast. Compare MAE and RMSE against a prior-week baseline on held-out weeks.
5. **DynamoDB** serves the latest seven-day forecast for a store and department.

## Final package · December 11

- [ ] Write the 7–10 page report and document each member's contributions.
- [ ] Include the architecture diagram and reproducible code, SQL, and run instructions.
- [ ] Collect evidence of the five working components and AWS cleanup.
- [ ] Record the 10–12 minute presentation with both team members.

Store source data and generated outputs outside Git. Document the dataset acquisition process and use the assigned AWS region and services.
