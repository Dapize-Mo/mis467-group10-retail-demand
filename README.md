# MIS 46700 Group 10 · Retail Demand Forecasting

Forecast daily retail unit sales by store and department using historical M5 data. Start with one category across two stores.

## Technical checkpoint · December 4

The [checkpoint branch](https://github.com/Dapize-Mo/mis467-group10-retail-demand/tree/checkpoint-starter) holds the verified notebook, architecture, and Spark/S3 evidence. The team is preparing the PDF for Brightspace.

## Final implementation status

- [x] Verify full-history local Spark aggregation for the six pilot series. It produced 11,646 daily totals and preserved 9,312,215 units.
- [x] Independently check the prior-week validation baseline. MAE was 90.92 units and RMSE was 134.01 units.
- [ ] Export curated results, publish them to S3, and run the Glue Catalog/Athena queries.
- [ ] Train and evaluate Spark MLlib against the baseline using identical holdout rows. The [forecast export verifier](https://github.com/Dapize-Mo/mis467-group10-retail-demand/tree/forecast-validation) checks output coverage and metrics.
- [ ] Publish a forecast to DynamoDB and verify the lookup against the model output.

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
