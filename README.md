# MIS 46700 Group 10 · Retail Demand Forecasting

Forecast daily retail unit sales by store and department using historical M5 data. Start with one category across two stores.

## Technical checkpoint · December 4

The original checkpoint PDF was submitted at 5:07 p.m. Eastern. A revision with the updated roster and disclosure was resubmitted on December 4. The [checkpoint branch](https://github.com/Dapize-Mo/mis467-group10-retail-demand/tree/checkpoint-starter) holds the notebook, architecture, and Spark/S3 evidence.

## Final implementation status

- [x] Reproduce the full-history totals and prior-week validation baseline using the independent Python verifier on the checkpoint branch.
- [ ] Export curated results to S3 and run Glue Catalog/Athena queries.
- [ ] Train and evaluate Spark MLlib on matched holdout rows.
- [ ] Publish a forecast to DynamoDB and verify the lookup against the model output.

## Remaining work · December 5–11

| Dates | Owners and deliverables |
| --- | --- |
| Dec 5–6 | Oladapo exports daily sales to S3. Alex registers and queries the Athena table. Report lead drafts dataset, 5 Vs, and design considerations. |
| Dec 7–8 | Oladapo trains and evaluates MLlib. Alex sets up the DynamoDB lookup when forecast output is available. Report lead creates charts and drafts business insights. |
| Dec 9 | Alex compares DynamoDB values with Spark output. Oladapo and Alex verify reproducibility and cleanup. Report lead assembles the draft. |
| Dec 10 | All three finish the report and record the presentation. |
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
