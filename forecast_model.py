"""Train the Group 10 M5 pilot forecast with Spark MLlib.

The script creates no AWS resources. Raw M5 files remain outside the repository.
"""
import argparse
import csv
from datetime import date
from pathlib import Path
import re

from pyspark.sql import SparkSession, Window, functions as F
from pyspark.ml import Pipeline
from pyspark.ml.feature import OneHotEncoder, StringIndexer, VectorAssembler
from pyspark.ml.regression import LinearRegression

STORES = ("CA_1", "TX_1")
DEPARTMENTS = ("FOODS_1", "FOODS_2", "FOODS_3")
VALIDATION_ISSUES = tuple(date.fromisoformat(x) for x in
    ("2016-03-27", "2016-04-03", "2016-04-10", "2016-04-17"))
TEST_ISSUES = tuple(date.fromisoformat(x) for x in
    ("2016-04-24", "2016-05-01", "2016-05-08", "2016-05-15"))
NUMERIC = (
    "horizon_day", "lag_0", "lag_7", "lag_14", "lag_28",
    "mean_7", "mean_14", "mean_28", "stddev_7",
    "baseline_units", "target_weekday", "target_month", "target_snap", "target_has_event",
)


def build_examples(spark, sales_path, calendar_path):
    sales = spark.read.option("header", True).option("inferSchema", False).csv(str(sales_path))
    raw_calendar = spark.read.option("header", True).option("inferSchema", False).csv(str(calendar_path))
    day_cols = [name for name in sales.columns if re.fullmatch(r"d_\d+", name)]
    if not day_cols or not {"id", "store_id", "dept_id", "cat_id"}.issubset(sales.columns):
        raise ValueError("Unexpected M5 sales schema.")
    if not {"d", "date", "snap_CA", "snap_TX", "event_name_1", "event_name_2"}.issubset(raw_calendar.columns):
        raise ValueError("Unexpected M5 calendar schema.")

    picked = sales.filter(
        (F.col("cat_id") == "FOODS") & F.col("store_id").isin(*STORES)
        & F.col("dept_id").isin(*DEPARTMENTS)
    ).select("id", "store_id", "dept_id", *day_cols)
    unpivoted = []
    for start in range(0, len(day_cols), 200):
        batch = day_cols[start:start + 200]
        stack_args = ", ".join(
            arg for name in batch for arg in (f"'{name}'", f"CAST({name} AS DOUBLE)")
        )
        unpivoted.append(picked.selectExpr(
            "id", "store_id", "dept_id",
            f"stack({len(batch)}, {stack_args}) AS (day_key, units)"
        ))
    long_sales = unpivoted[0]
    for batch_frame in unpivoted[1:]:
        long_sales = long_sales.unionByName(batch_frame)
    if long_sales.filter(F.col("units").isNull() | (F.col("units") < 0)).limit(1).count():
        raise ValueError("M5 sales contain blank, nonnumeric, or negative unit values.")
    calendar = raw_calendar.select(
        F.col("d").alias("day_key"),
        F.to_date("date", "yyyy-MM-dd").alias("date"),
        F.dayofweek(F.to_date("date", "yyyy-MM-dd")).cast("double").alias("weekday"),
        F.month(F.to_date("date", "yyyy-MM-dd")).cast("double").alias("month"),
        F.col("snap_CA").cast("double").alias("snap_CA"),
        F.col("snap_TX").cast("double").alias("snap_TX"),
        ((F.length(F.trim(F.coalesce("event_name_1", F.lit("")))) > 0)
         | (F.length(F.trim(F.coalesce("event_name_2", F.lit("")))) > 0))
        .cast("double").alias("has_event"),
    )
    joined = long_sales.join(calendar, "day_key", "left")
    if joined.filter(F.col("date").isNull()).limit(1).count():
        raise ValueError("Sales day key missing from calendar.")
    daily = joined.groupBy("store_id", "dept_id", "date").agg(F.sum("units").alias("units"))

    window = Window.partitionBy("store_id", "dept_id").orderBy("date")
    daily = (daily
        .withColumn("lag_0", F.col("units"))
        .withColumn("lag_7", F.lag("units", 7).over(window))
        .withColumn("lag_14", F.lag("units", 14).over(window))
        .withColumn("lag_28", F.lag("units", 28).over(window))
        .withColumn("mean_7", F.avg("units").over(window.rowsBetween(-6, 0)))
        .withColumn("mean_14", F.avg("units").over(window.rowsBetween(-13, 0)))
        .withColumn("mean_28", F.avg("units").over(window.rowsBetween(-27, 0)))
        .withColumn("stddev_7", F.stddev_pop("units").over(window.rowsBetween(-6, 0)))
    )
    horizon = (spark.createDataFrame([(n,) for n in range(1, 8)], ["horizon_day"])
        .select(F.col("horizon_day").cast("int").alias("horizon_day")))
    issues = (daily
        .filter((F.dayofweek("date") == 1) & F.col("lag_28").isNotNull())
        .withColumnRenamed("date", "forecast_date")
        .crossJoin(F.broadcast(horizon))
        .withColumn("target_date", F.expr("date_add(forecast_date, horizon_day)"))
    )
    targets = daily.select(
        "store_id", "dept_id", F.col("date").alias("target_date"),
        F.col("units").alias("actual_units")
    )
    baseline = daily.select(
        "store_id", "dept_id", F.col("date").alias("baseline_date"),
        F.col("units").alias("baseline_units")
    )
    target_calendar = calendar.select(
        F.col("date").alias("target_date"), "weekday", "month",
        "snap_CA", "snap_TX", "has_event"
    )
    examples = (issues
        .join(targets, ["store_id", "dept_id", "target_date"], "inner")
        .withColumn("baseline_date", F.expr("date_sub(target_date, 7)"))
        .join(baseline, ["store_id", "dept_id", "baseline_date"], "left")
        .drop("baseline_date")
        .join(target_calendar, "target_date", "left")
        .withColumn("target_weekday", F.col("weekday").cast("double"))
        .withColumn("target_month", F.col("month").cast("double"))
        .withColumn("target_snap", F.when(
            F.col("store_id").startswith("CA"), F.col("snap_CA")
        ).otherwise(F.col("snap_TX")))
        .withColumnRenamed("has_event", "target_has_event")
        .drop("weekday", "month", "snap_CA", "snap_TX")
        .filter(F.col("baseline_units").isNotNull())
    )
    return examples


def train_model(training):
    indexer = StringIndexer(
        inputCols=["store_id", "dept_id"],
        outputCols=["store_index", "dept_index"],
        handleInvalid="error",
    )
    encoder = OneHotEncoder(
        inputCols=["store_index", "dept_index"],
        outputCols=["store_vector", "dept_vector"],
        handleInvalid="error",
    )
    assembler = VectorAssembler(
        inputCols=list(NUMERIC) + ["store_vector", "dept_vector"],
        outputCol="features",
        handleInvalid="error",
    )
    regression = LinearRegression(
        featuresCol="features", labelCol="actual_units",
        predictionCol="raw_prediction", maxIter=100,
        regParam=0.1, elasticNetParam=0.0, standardization=True,
    )
    return Pipeline(stages=[indexer, encoder, assembler, regression]).fit(training)


def issue_rows(frame, issue_dates):
    return frame.filter(F.col("forecast_date").isin(
        *[F.lit(value.isoformat()).cast("date") for value in issue_dates]
    ))


def export_predictions(model, frame, destination):
    rows = (model.transform(frame)
        .withColumn("model_units", F.greatest(F.lit(0.0), F.col("raw_prediction")))
        .select(
            "store_id", "dept_id",
            F.date_format("forecast_date", "yyyy-MM-dd").alias("forecast_date"),
            F.date_format("target_date", "yyyy-MM-dd").alias("target_date"),
            "horizon_day", "actual_units", "baseline_units", "model_units",
        )
        .orderBy("store_id", "dept_id", "forecast_date", "horizon_day")
        .collect()
    )
    destination.parent.mkdir(parents=True, exist_ok=True)
    columns = [
        "store_id", "dept_id", "forecast_date", "target_date",
        "horizon_day", "actual_units", "baseline_units", "model_units",
    ]
    with destination.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(row.asDict() for row in rows)
    print(f"Exported {len(rows)} forecasts to {destination}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sales", type=Path, required=True)
    parser.add_argument("--calendar", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("forecast-output"))
    parser.add_argument(
        "--include-test", action="store_true",
        help="Use once model/features are frozen; refit through validation and export the held-out test window."
    )
    args = parser.parse_args()
    for path in (args.sales, args.calendar):
        if not path.is_file():
            parser.error(f"Input not found: {path}")

    spark = (SparkSession.builder.master("local[4]")
             .appName("MIS467-Group10-M5-Forecast")
             .config("spark.driver.memory", "2g")
             .config("spark.sql.shuffle.partitions", "16")
             .config("spark.sql.session.timeZone", "UTC").getOrCreate())
    try:
        examples = build_examples(spark, args.sales, args.calendar).cache()
        validation_start = F.lit(VALIDATION_ISSUES[0].isoformat()).cast("date")
        validation_training = examples.filter(
            (F.col("forecast_date") < validation_start)
            & (F.col("target_date") < validation_start)
        )
        validation = issue_rows(examples, VALIDATION_ISSUES)
        if validation.count() != 168:
            raise ValueError("Validation window must contain 168 paired predictions.")
        validation_model = train_model(validation_training)
        export_predictions(validation_model, validation, args.output_dir / "validation.csv")

        if args.include_test:
            test_start = F.lit(TEST_ISSUES[0].isoformat()).cast("date")
            final_training = examples.filter(
                (F.col("forecast_date") < test_start)
                & (F.col("target_date") < test_start)
            )
            test = issue_rows(examples, TEST_ISSUES)
            if test.count() != 168:
                raise ValueError("Test window must contain 168 paired predictions.")
            final_model = train_model(final_training)
            export_predictions(final_model, test, args.output_dir / "test.csv")
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
