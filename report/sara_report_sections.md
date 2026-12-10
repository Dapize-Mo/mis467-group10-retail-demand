# Group 10 Report: Sara's Sections (Draft)

*MIS 46700 Final Project, From Retail Demand Data to Better Inventory Decisions. Sections: Data Understanding, Big Data Justification (5 Vs), Business Insights, Design Considerations. Items in [brackets] still need input from Alex or Oladapo.*

## 1. Data Understanding

**Source and acquisition.** The project uses the public M5 Forecasting (Accuracy) dataset from Kaggle (https://www.kaggle.com/competitions/m5-forecasting-accuracy/data), which contains historical daily unit sales for products sold in Walmart stores. Each teammate downloaded the files with their own Kaggle account for coursework use, and the raw files are not redistributed in our repository. We used two files: `sales_train_evaluation.csv` (121,736,518 bytes) and `calendar.csv` (103,469 bytes). We recorded SHA-256 checksums of both inputs so any teammate can confirm they are working from identical data. We did not use the price file in this project.

**Structure and data types.** Both files are structured, tabular CSV data; no semi-structured or unstructured data is involved. The sales file is in a wide format with 30,490 item-store rows and 1,947 columns: item, department, category, store and state identifiers plus 1,941 daily sales columns starting January 29, 2011. The calendar file has 1,969 daily rows and 14 columns covering dates, weekdays, events and SNAP (food-assistance) indicators. A sales-day key links the two files.

**Pilot scope.** To keep the first run manageable, we limited the analysis to the three FOODS departments (FOODS_1, FOODS_2, FOODS_3) in two stores, CA_1 and TX_1. That is 2,874 item-store series (1,437 per store), which PySpark reshaped from wide to long format with one row per item, store and day. The 28-day checkpoint sample (April 25 to May 22, 2016) expanded to 80,472 rows and 153,178 units. For modeling, sales were aggregated to daily totals for six store-department series.

**Data quality.** We checked quality at each stage and recorded the results:

| Check | Result |
| --- | --- |
| Duplicate store-item keys in the pilot | 0 |
| Sales-day keys without exactly one calendar match | 0 |
| Invalid daily sales values in the sample | 0 |
| Row count and unit total after reshape, calendar join and Parquet read-back | 80,472 rows and 153,178 units at every stage |
| Parquet checksum after S3 upload and download | Identical SHA-256 |

The main limitation is what the data does not contain. M5 records **units sold**, not true demand, and has no inventory, shipment, or stockout data. A day with low sales could mean low demand or an empty shelf, and we cannot tell which. The data also contains no customer-level or personal information.

## 2. Big Data Justification (5 Vs)

Our pilot is small by design, but the full M5 problem and a real retailer's version of it show why big data tools matter.

- **Volume.** The full sales file is about 122 MB, covers 30,490 item-store series and expands to tens of millions of item-day rows when reshaped to one row per item per day. Our pilot reshaped 2,874 series into 80,472 rows for a 28-day window; the same job over every store, item and day would be orders of magnitude larger. A real retailer adds more stores, SKUs, prices and years. Spark and S3 let the same pipeline scale out without redesign, while a single laptop spreadsheet would not.
- **Velocity.** Retail sales arrive continuously from registers and online orders, and planners need forecasts refreshed before each busy period. Our prototype processes historical batch data, so this V is a design consideration rather than something we demonstrated. The same pipeline could run on a daily schedule, and DynamoDB supports the fast, repeated lookups a planner would make each morning.
- **Variety.** The data we used is structured, but it combines different kinds of information: sales time series, calendar and event fields, SNAP indicators, and product and store hierarchies. A production system could add prices, promotions, weather and inventory feeds in different formats.
- **Veracity.** Data quality drives trust in forecasts. We validated the data with independent counts, duplicate-key and calendar-match checks, and checksums. The biggest veracity issue is conceptual: recorded sales understate true demand when items are out of stock.
- **Value.** The value is helping planners decide which stores and departments need an inventory check before a predictable busy day, and which forecasts deserve a second look (see Section 3).

**Why cloud and big data tools.** Amazon S3 gives low-cost, durable storage for raw and processed data. PySpark handles the reshape and join as data grows. Athena allows SQL analysis directly on files in S3 without managing servers. DynamoDB provides fast key-based lookup of the latest forecast. Spark MLlib trains the forecasting model on the same platform. Each service is pay-per-use, which suits a student prototype and a production system alike.

## 3. Business Insights

These findings come from Oladapo's verified held-out test export (`handoff/forecast_test.csv`): 168 forecasts covering six store-department series, four weekly issue dates (April 24 to May 15, 2016) and seven forecast horizons. The baseline repeats sales from the same weekday one week earlier. The model is a Spark MLlib linear regression. Figures below can be regenerated with `report/make_charts.py`.

**Overall accuracy.** On the held-out test, MLlib lowered mean absolute error (MAE) from 103.68 to 98.16 units per day (5.3% lower) and root mean squared error (RMSE) from 156.36 to 148.48 units (5.0% lower). The validation period showed a similar but larger improvement (MAE 90.92 to 84.30). This is a modest gain. The model is better on average, but it beat the baseline on only 80 of the 168 individual forecasts, so it should be treated as a decision aid rather than a replacement for planner judgment.

![Forecast error by store and department](charts/chart1_error_by_series.png)

**Insight 1: Weekends are the predictable peak, and they are also hardest to forecast.** Across the six series, average daily sales were highest on Sunday (about 6,944 units) and Saturday (about 6,563), compared with about 4,608 on Thursday, roughly 51% higher on Sunday. Sunday forecasts (the seven-day-ahead horizon) also carried the largest errors, around 190 to 200 units per day for both methods, about twice the error of midweek days. Planners should schedule inventory checks for Friday and Saturday and review the Sunday forecast most carefully.

![Average daily units by weekday](charts/chart2_weekday_demand.png)

**Insight 2: FOODS_3 carries the volume, so it deserves the first check.** FOODS_3 averaged about 1,986 units per day across the two stores, versus 449 for FOODS_2 and 300 for FOODS_1. Its absolute errors are also the largest (about 170 units per day for the model), though that is small relative to its volume (roughly 7% error at CA_1 and 11% at TX_1). FOODS_1 has smaller absolute errors but larger percentage errors (about 19% at CA_1 and 26% at TX_1), so forecasts for this smaller department are the least reliable in relative terms.

**Insight 3: The model helps in some series and hurts in others.** The model beat the baseline in three of six series: CA_1 FOODS_2 (61 vs 71 MAE), TX_1 FOODS_2 (57 vs 83) and TX_1 FOODS_3 (171 vs 207). It was worse for CA_1 FOODS_1 (64 vs 43) and TX_1 FOODS_1 (66 vs 51), and about even for CA_1 FOODS_3 (170 vs 168). The prior-week baseline is hard to beat for the smaller FOODS_1 series. A practical system could pick the better method per series after more validation.

![Forecast error by horizon](charts/chart3_error_by_horizon.png)

**Insight 4: The model tends to under-forecast.** On average the model predicted 34 units per day below actual sales (the baseline was 16 below). The largest gap was CA_1 FOODS_3, about 111 units per day too low. For inventory, under-forecasting is the costlier direction, since it can lead to shortages. Planners should treat the model as a conservative estimate and add a safety margin for busy days.

**How a planner would use this.** Each week, the lookup returns the seven-day forecast for a store and department. The planner flags days where the forecast is well above a typical day (for example weekends), checks current inventory and incoming shipments for those departments, starting with FOODS_3, and double-checks forecasts where the model and the prior-week baseline disagree strongly. The forecast prioritizes checks; it does not say how much to order, because M5 has no inventory or shipment data.

**[Alex: add Athena results here, for example which weekdays are regularly busiest by store and department, and a sentence on the DynamoDB lookup demo.]**

## 4. Design Considerations

**Scalability.** The architecture separates storage (S3), processing (PySpark), analytics (Athena) and serving (DynamoDB), so each layer can scale independently. Spark runs the same code on a laptop or a cluster, S3 and Athena scale with data size, and on-demand DynamoDB handles variable lookup traffic. Scaling from two stores to all ten M5 stores, prices and the full history is mostly a matter of running the same pipeline on more data, though the feature and model steps would need to be re-tested.

**Reliability and data integrity.** We checked the pipeline with independent counts rather than trusting any single tool. Row counts and unit totals matched after reshape, calendar join and Parquet read-back, and SHA-256 checksums matched after the S3 round trip. When Spark's Parquet writer failed on Windows because of a missing Hadoop dependency, we used DuckDB to write the pilot file and verified it by reading it back in Spark. Forecast exports were checked with an independent verification script, `verify_forecast_export.py`, and the model was tuned only on validation dates, with the test period scored once after features were frozen. A production version would add scheduled runs, monitoring and automatic retries.

**Security and governance.** S3 buckets are private with Block Public Access on, and data is organized into `raw/`, `processed/`, `curated/` and `athena-results/` prefixes, with raw files left unchanged. We use least-privilege access for the services involved and keep credentials, tokens and raw data out of Git. Screenshots are redacted for account IDs and local paths. The dataset contains no personal data. See `DATA_GOVERNANCE.md`.

**Cost.** The project runs on a small student AWS account with a budget alert configured. We use on-demand DynamoDB and Athena over small Parquet files, and all temporary resources (buckets, Glue tables, Athena output, DynamoDB tables) are deleted after evidence is captured, with a follow-up listing to confirm nothing remains. [Alex/Oladapo: add actual cost observed, if any.]

**Limitations and trade-offs.**

- **Narrow scope.** Two stores, three departments, one four-week test window and four issue dates. Results describe these series and dates, not all retail demand, and four weeks of testing is too short to say how the model handles holidays or seasonal changes.
- **Sales are not demand.** M5 has no inventory, shipment or stockout data, so we cannot measure actual stockouts or recommend order quantities.
- **Simple model, no prices.** A linear regression is easy to explain but limited, and we left out prices and promotions to verify the sales and calendar pipeline first.
- **Historical forecasts.** The DynamoDB lookup serves historical evaluation forecasts, not live predictions for future dates.
- **Local workaround.** The DuckDB step was a pragmatic fix for the Windows environment; the final workflow needs a reproducible export to S3.

## Sources

Kaggle, M5 Forecasting - Accuracy competition data: https://www.kaggle.com/competitions/m5-forecasting-accuracy/data. Team repository: mis467-group10-retail-demand (handoff notes, data governance and implementation plan).
