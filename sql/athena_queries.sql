-- MIS 467 Group 10 - Alex: Athena queries for daily_sales (curated Parquet)
-- Bucket: mis467-g10-alex-57496317, region us-east-1, database retail_demand

-- 1. Database
CREATE DATABASE IF NOT EXISTS retail_demand;

-- 2. External table over curated Parquet
CREATE EXTERNAL TABLE IF NOT EXISTS retail_demand.daily_sales (
  store_id string,
  dept_id string,
  sales_date date,
  units_sold bigint
)
STORED AS PARQUET
LOCATION 's3://mis467-g10-alex-57496317/curated/daily_sales/';

-- 3. Check: expect 11646 rows and 9312215 total units
SELECT COUNT(*) AS n_rows, SUM(units_sold) AS total_units
FROM retail_demand.daily_sales;

-- 4. Weekday analysis (ISO weekday: 1 = Monday ... 7 = Sunday)
-- Expect 42 rows: six store-department series x seven weekdays
SELECT
  store_id,
  dept_id,
  day_of_week(sales_date) AS weekday_iso,
  COUNT(*) AS observations,
  AVG(units_sold) AS mean_units
FROM retail_demand.daily_sales
GROUP BY store_id, dept_id, day_of_week(sales_date)
ORDER BY store_id, dept_id, weekday_iso;
