# Group 10 presentation script (10–12 minutes)

**Recording:** Friday, December 11, 3:30 PM Eastern, over Zoom. All three speak. Dapo shares **only the slides window** (Zoom → Share Screen → pick the PowerPoint window, not the whole screen) and records to the cloud with active speaker on, so everyone's camera shows. Each speaker talks over their own slides; nobody switches windows.

Each person covers the part they built. Read naturally; you don't need to say it word for word. Times are targets.

| Part | Speaker | Time | Slides |
| --- | --- | --- | --- |
| 1. Problem, data, 5 Vs | Sara | 0:00–2:00 | 1–3 |
| 2. Architecture | Dapo | 2:00–3:00 | 4 |
| 3. Spark and the forecast model | Dapo | 3:00–6:00 | 5 (results table, error-by-horizon chart, verifier output) |
| 4. S3, Athena and DynamoDB | Alex | 6:00–8:45 | 6 |
| 5. Insights and recommendations | Sara | 8:45–10:45 | 7–8 |
| 6. Limits and close | Dapo | 10:45–11:30 | 9 |

Slides: `Group10_Presentation.pptx` in the team OneDrive folder (MIS 467 Group 10 / Final Submission). Each speaker's lines are in the speaker notes.

## Do we need a live demo?

No live AWS demo is needed, and it isn't possible: the S3 bucket, Glue table and DynamoDB table were deleted after the evidence was captured to avoid charges. The assignment asks us to *demonstrate the key technical components* in a recorded video. We do that with real outputs on the slides, so the recording stays on one window:

- **Dapo (slide 5):** the verifier's real terminal output (`evidence/verifier_test_output.txt` and `.png`, from `python verify_forecast_export.py handoff/forecast_test.csv --split test`). It checks all 168 test forecasts and recalculates MAE/RMSE.
- **Alex (slide 6):** the Athena count and weekday query results and the DynamoDB lookup check, with the repo files listed (`sql/athena_queries.sql`, `evidence/`, `dynamodb_lookup.py`). Console screenshots go on slide 6 if he has them. Say plainly that the resources were deleted after the demo.
- **Sara (slides 7–8):** the weekday-demand and error-by-series charts, generated from the test file by `report/make_charts.py`.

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

*Slide 4.*

> Here's the system as we actually built it. Grey boxes ran locally; orange boxes ran in AWS us-east-1.
>
> We download the M5 CSVs from Kaggle into a local folder. Along the top, PySpark filters to our stores and departments, reshapes the wide table into daily rows, joins the calendar, and aggregates to daily store-department totals. Spark's Parquet writer failed on Windows, so DuckDB writes the Parquet and Spark reads it back to verify the counts. That curated file goes to S3, and Alex registers it in Glue and queries it with Athena.
>
> Along the bottom, Spark MLlib builds features from the same raw data, trains the forecast, and exports it. An independent script checks it, and it's converted to one item per store and department for DynamoDB, where a planner can look it up.
>
> The dashed box is our checkpoint, where we uploaded the raw files to S3 and confirmed them with a checksum round trip.

## 3. Dapo: Spark and the forecast model (about 3:00)

*Slide 5.*

> The model predicts daily units for each of the six series, one to seven days ahead. Features are recent sales lags, rolling averages, calendar fields for the target day, the store and department, and last week's sales for the same weekday.
>
> Our baseline is simple: repeat the sales from the same weekday one week earlier. A model has to beat that to be useful.
>
> We split by time so the model never saw the future. We tuned only on validation dates from March 27 to April 17, 2016, froze the features, and then scored the test period, April 24 to May 15, once. Each split has 168 forecasts: six series, four weekly issue dates, seven horizons.
>
> Our first model was actually worse than the baseline, with validation MAE 134 versus 91. Adding last week's sales as a feature fixed most of that and brought it to 84.

*Point to the terminal output under the chart.*

> This is our independent verifier, run on the exported forecasts. It checks that all 168 forecasts are present, with no duplicates or bad dates, and recalculates the error itself. On the held-out test, the baseline MAE is 103.68 and our MLlib model is 98.16. That's 5.3% lower, and RMSE is 5% lower.

*Point to the error-by-horizon chart.*

> It's a modest gain, and it isn't everywhere. The model beat the baseline on 80 of the 168 individual forecasts. By horizon, it's better early in the week but worse at days five and six, which are Friday and Saturday. Both methods struggle most on Sunday, the busiest day. So we treat it as an aid for planners, not a replacement.
>
> Alex will show how the data and forecasts got into AWS.

## 4. Alex: S3, Athena and DynamoDB (about 2:45)

*Slide 6.*

> I handled the AWS side in us-east-1. I set up access with an IAM user instead of the root account, and a $1 monthly cost budget.
>
> For **S3**, I created a bucket, uploaded the verified forecast file to the curated area, and confirmed it in the listing. Then I stored the curated daily-sales Parquet under `curated/daily_sales/`. Before using any handoff files, I checked their SHA-256 hashes against the manifest, and they matched.

> For **Glue and Athena**, I created a database and one external table, `retail_demand.daily_sales`, on top of that Parquet. The count query returned 11,646 rows and 9,312,215 units, which exactly matches the handoff. Then the weekday query groups sales by store, department and weekday. It returned 42 rows, six series times seven days, and scanned about 56 KB, so it cost essentially nothing.
>
> The finding: Saturday and Sunday are the two busiest days in every one of the six series, 21 to 50% above Monday to Thursday.

> For **DynamoDB**, I made an on-demand table, `retail_forecast_lookup`, keyed by store and department, like `CA_1#FOODS_1`. Each item holds the seven-day forecast, the issue date and the model version. The lookup script loads the six items, then looks one up and compares every day against the source. All seven days matched, and a key that doesn't exist correctly returns nothing. These are historical test forecasts from May 15, 2016, not live predictions.
>
> After capturing the evidence, I deleted the bucket, the Glue table and database, and the DynamoDB table so nothing keeps running or billing.
>
> The SQL, the evidence and the lookup script are all in our GitHub repo, listed at the bottom of the slide. Sara will tie the results back to the business.

## 5. Sara: insights and recommendations (about 2:00)

*Slide 7, then slide 8 for the recommendations.*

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

- [ ] Dapo: `Group10_Presentation.pptx` open; share only the PowerPoint window; start cloud recording with active speaker on.
- [ ] Everyone: camera on; speaker notes or this script open on your own screen to read from.
- [ ] Alex: send console screenshots (cleanup listing, Billing) before the call if you have them, so they can go on slide 6.
- [ ] Nothing besides the slides is shared, so no AWS keys, account IDs or file paths can show.
- [ ] Check the length after recording: it must be 10–12 minutes.
