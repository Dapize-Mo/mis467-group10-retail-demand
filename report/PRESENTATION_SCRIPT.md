# Group 10 presentation script (10–12 minutes)

**Recording:** Friday, December 11, at class time, over Zoom. All three speak. Record in Zoom with screen share on (Zoom → Record → Record to this computer or the cloud).

Each person covers the part they built. Read naturally; you don't need to say it word for word. Times are targets.

| Part | Speaker | Time | On screen |
| --- | --- | --- | --- |
| 1. Problem, data, 5 Vs | Sara | 0:00–2:00 | Report sections 1–3 |
| 2. Architecture | Dapo | 2:00–3:00 | `report/architecture_final.png` |
| 3. Spark and the forecast model | Dapo | 3:00–6:00 | `forecast_model.py`, verifier run, Figure 4 |
| 4. S3, Athena and DynamoDB | Alex | 6:00–8:45 | `sql/athena_queries.sql`, `evidence/`, `dynamodb_lookup.py` |
| 5. Insights and recommendations | Sara | 8:45–10:45 | Figures 2 and 3, Section 7 |
| 6. Limits and close | Dapo | 10:45–11:30 | Section 9 |

## Do we need a live demo?

No live AWS demo is needed, and it isn't possible: the S3 bucket, Glue table and DynamoDB table were deleted after the evidence was captured to avoid charges. The assignment asks us to *demonstrate the key technical components* in a recorded video, so we show real artifacts on screen:

- **Dapo:** runs the verifier live (`python verify_forecast_export.py handoff/forecast_test.csv --split test`). It needs no raw data or AWS and prints the test MAE/RMSE in a few seconds. Also shows `outputs/logs/heldout-run.log` from the actual Spark run.
- **Alex:** shows the SQL, the Athena query notes (query ID, rows, data scanned), `dynamodb_lookup.py` and `evidence/lookup_check.json`, plus any console screenshots he has. Say plainly that the resources were deleted after the demo.
- **Sara:** shows the charts. Optionally runs `python report/make_charts.py` to show they regenerate from the test file.

Say "historical test forecasts" rather than "current forecasts" every time.

---

## 1. Sara: problem, data and 5 Vs (about 2:00)

> Hi, we're Group 10: Sara, Dapo and Alex. Our project is *From Retail Demand Data to Better Inventory Decisions*.
>
> Retailers have to decide where to put inventory before customers show up. Planners can't check every store and department every day, so our questions were: how well can historical sales forecast near-term demand by store and department, and where should planners look first before a busy day?
>
> We used the public M5 Forecasting dataset from Kaggle, which is Walmart daily unit sales. We used two structured CSV files. The sales file has 30,490 item-store rows with 1,941 daily sales columns starting in January 2011, and the calendar file has dates, events and SNAP indicators. To keep it manageable, we focused on the three FOODS departments in two stores, CA_1 and TX_1. That's 2,874 item-store series, which we added up into six store-department series for forecasting.
>
> On the 5 Vs: the full file is about 122 MB and becomes tens of millions of rows once you reshape it to one row per item per day, so **volume** is why we used Spark and S3. **Velocity** is a design point for us, since we used historical batch data, but the same pipeline could run daily. **Variety** comes from mixing sales, calendar, events and store hierarchies. For **veracity**, we checked counts, duplicates, calendar matches and checksums at every step, and the big caveat is that sales aren't the same as demand when items sell out. The **value** is helping planners decide where to check inventory first.
>
> Dapo will walk through the architecture and the model.

## 2. Dapo: architecture (about 1:00)

*Show `report/architecture_final.png`.*

> Here's the system as we actually built it. Grey boxes ran locally; orange boxes ran in AWS us-east-1.
>
> We download the M5 CSVs from Kaggle into a local folder. Along the top, PySpark filters to our stores and departments, reshapes the wide table into daily rows, joins the calendar, and aggregates to daily store-department totals. Spark's Parquet writer failed on Windows, so DuckDB writes the Parquet and Spark reads it back to verify the counts. That curated file goes to S3, and Alex registers it in Glue and queries it with Athena.
>
> Along the bottom, Spark MLlib builds features from the same raw data, trains the forecast, and exports it. An independent script checks it, and it's converted to one item per store and department for DynamoDB, where a planner can look it up.
>
> The dashed box is our checkpoint, where we uploaded the raw files to S3 and confirmed them with a checksum round trip.

## 3. Dapo: Spark and the forecast model (about 3:00)

*Show `forecast_model.py` briefly, then the terminal.*

> The model predicts daily units for each of the six series, one to seven days ahead. Features are recent sales lags, rolling averages, calendar fields for the target day, the store and department, and last week's sales for the same weekday.
>
> Our baseline is simple: repeat the sales from the same weekday one week earlier. A model has to beat that to be useful.
>
> We split by time so the model never saw the future. We tuned only on validation dates from March 27 to April 17, 2016, froze the features, and then scored the test period, April 24 to May 15, once. Each split has 168 forecasts: six series, four weekly issue dates, seven horizons.
>
> Our first model was actually worse than the baseline, with validation MAE 134 versus 91. Adding last week's sales as a feature fixed most of that and brought it to 84.

*Run:* `python verify_forecast_export.py handoff/forecast_test.csv --split test`

> This is our independent verifier. It checks that all 168 forecasts are present, with no duplicates or bad dates, and recalculates the error itself. On the held-out test, the baseline MAE is 103.68 and our MLlib model is 98.16. That's 5.3% lower, and RMSE is 5% lower.

*Show Figure 4 (error by horizon).*

> It's a modest gain, and it isn't everywhere. The model beat the baseline on 80 of the 168 individual forecasts. By horizon, it's better early in the week but worse at days five and six, which are Friday and Saturday. Both methods struggle most on Sunday, the busiest day. So we treat it as an aid for planners, not a replacement.
>
> Alex will show how the data and forecasts got into AWS.

## 4. Alex: S3, Athena and DynamoDB (about 2:45)

*Show `report/architecture_final.png` (orange side), then the files.*

> I handled the AWS side in us-east-1. I set up access with an IAM user instead of the root account, and a $1 monthly cost budget.
>
> For **S3**, I created a bucket, uploaded the verified forecast file to the curated area, and confirmed it in the listing. Then I stored the curated daily-sales Parquet under `curated/daily_sales/`. Before using any handoff files, I checked their SHA-256 hashes against the manifest, and they matched.

*Show `sql/athena_queries.sql`.*

> For **Glue and Athena**, I created a database and one external table, `retail_demand.daily_sales`, on top of that Parquet. The count query returned 11,646 rows and 9,312,215 units, which exactly matches the handoff. Then this weekday query groups sales by store, department and weekday. It returned 42 rows, six series times seven days, and scanned about 56 KB, so it cost essentially nothing.
>
> The finding: Saturday and Sunday are the two busiest days in every one of the six series, 21 to 50% above Monday to Thursday.

*Show `dynamodb_lookup.py`, then `evidence/lookup_check.json`.*

> For **DynamoDB**, I made an on-demand table, `retail_forecast_lookup`, keyed by store and department, like `CA_1#FOODS_1`. Each item holds the seven-day forecast, the issue date and the model version. This script loads the six items, then looks one up and compares every day against the source. All seven days matched, and a key that doesn't exist correctly returns nothing. These are historical test forecasts from May 15, 2016, not live predictions.
>
> After capturing the evidence, I deleted the bucket, the Glue table and database, and the DynamoDB table so nothing keeps running or billing.
>
> Sara will tie the results back to the business.

## 5. Sara: insights and recommendations (about 2:00)

*Show Figure 3 (weekday demand), then Figure 2 (error by series).*

> Here's what this means for a planner.
>
> First, **weekends are the peak**. Across the six series, Sunday averaged about 6,900 units a day versus about 4,600 on Thursday, roughly 50% higher. Alex's query shows this holds over the full five-year history. Sunday forecasts also had the largest errors, so weekends need the most attention.
>
> Second, **FOODS_3 carries the volume**, about 2,000 units a day versus 450 and 300 for the other departments. Its errors are the biggest in units but small relative to its size.
>
> Third, **the model helps in some series and not others**. It clearly beat the baseline for FOODS_2 in both stores and FOODS_3 in Texas, but the simple baseline was better for FOODS_1.
>
> Fourth, **the model under-forecasts**, by about 34 units a day on average, and under-forecasting is the riskier direction for inventory.
>
> So we recommend: check inventory on Friday before the weekend peak, start with FOODS_3, add a safety margin to the forecast, use the model and baseline together and double-check where they disagree, and always combine forecasts with real stock and shipment data.

## 6. Dapo: limits and close (about 0:45)

> A few honest limits. Our scope is narrow: two stores, three departments, and a four-week test window, which is too short to judge holidays. M5 records sales, not true demand, and has no inventory data, so we can't measure stockouts or set order quantities. And the DynamoDB lookup serves historical test forecasts, not live ones.
>
> With more time, we'd add prices and promotions, test over a longer period, expand to all ten stores, and pick the best method per series.
>
> Everything is in our public GitHub repo, including the code, SQL, evidence and run steps. Thanks for watching.

---

## Before recording checklist

- [ ] Dapo: terminal open in the repo folder; verifier command ready; `report/architecture_final.png` and the charts open.
- [ ] Alex: `sql/athena_queries.sql`, `evidence/weekday_query_info.txt`, `evidence/lookup_check.json` and `dynamodb_lookup.py` open; console screenshots ready if you have them.
- [ ] Sara: report open at Sections 6–7 with Figures 2 and 3.
- [ ] No AWS keys, account IDs or personal file paths visible on screen.
- [ ] Check the length after recording: it must be 10–12 minutes.
