# MIS 46700 Group 10 · Retail Demand Forecasting

Forecast daily retail unit sales by store and department using historical M5 data. Start with one category across two stores.

## Technical checkpoint · December 4

The original checkpoint PDF was submitted at 5:07 p.m. Eastern. A revision with the updated roster and disclosure was resubmitted on December 4.

- [x] Acquire and document the M5 sales and calendar CSVs.
- [x] Draft the implemented and planned architecture.
- [x] Verify the Spark sample and Parquet read-back. DuckDB wrote the sample on Windows.
- [x] Verify the S3 CLI transfer and cleanup. See [run output](CHECKPOINT_RUN_OUTPUT.md).
- [x] Reproduce full-history daily totals and the pre-test baseline in [Python](verify_full_history.py).

## Remaining work · December 5–11

| Dates | Owners and deliverables |
| --- | --- |
| Dec 5–6 | Oladapo exports daily sales to S3. Alex registers and queries the Athena table. Sara drafts the 5 Vs and design considerations, including scalability, reliability, security, cost, and limitations. Dataset-section ownership is pending. |
| Dec 7–8 | Oladapo trains and evaluates MLlib. Alex sets up the DynamoDB lookup when forecast output is available. Sara charts the verified results and explains what they mean for inventory planners. |
| Dec 9 | Alex compares DynamoDB values with Spark output. Oladapo and Alex verify reproducibility and cleanup. Sara assembles the report draft using Oladapo’s and Alex’s sections, diagram, and results. |
| Dec 9 or 11 | All three record over Zoom. The team will pick a time later. Sara presents the charts and business insights. |
| Dec 10 | Team finalizes the report. |
| Dec 11 | Team reviews and submits by 11:59 p.m. Eastern. |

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
- [ ] Record the 10–12 minute presentation with all three team members.

Store source data and generated outputs outside Git. Document the dataset acquisition process and use the assigned AWS region and services.
