# Group 10 Final Project Proposal
## From Retail Demand Data to Better Inventory Decisions
**Course:** MIS 46700, Big Data and Cloud Computing
**Team:** Group 10: Dapo Olaniyan and Alex Okano
## Business Problem
Retailers operating at the scale of Amazon or Walmart must decide how much product to position across many locations. Demand varies over time, by product, and by location. Poor forecasts can contribute to stockouts, excess inventory, and avoidable pressure on distribution. We ask: how well can historical sales data forecast near-term product demand by store, and where should inventory and distribution planners pay closer attention? Amazon and Walmart provide business context only. We do not use or claim access to any company's private operational data.
## Proposed Dataset
We propose the public M5 Forecasting - Accuracy dataset on Kaggle (https://www.kaggle.com/c/m5-forecasting-accuracy). It contains historical daily unit sales for 3,049 Walmart products in 10 stores in California, Texas, and Wisconsin, with product category and department fields, calendar and event information, and weekly selling prices. This supports analysis by time, product, and location. It does not include inventory levels or shipment records, so planning implications will be inferred from forecast demand and will not measure actual stockouts or shipment performance. Before use, we will verify the files, fields, and terms of use. We may narrow the work to a subset of categories or stores to fit the project timeline and budget.
## Analytical Objectives
- Profile the data and check for missing values, duplicates, invalid dates, and inconsistent identifiers.
- Aggregate demand by store and product category or department.
- Compare a simple historical baseline with a time-based forecasting method.
- Evaluate both on a held-out later period using MAE and RMSE, and identify where errors are largest.
- Summarize results in a small dashboard or report that supports inventory and distribution planning discussion.
## Initial Approach: Five Technical Components
Service choices are preliminary and depend on course account permissions, region, and project requirements.
- **1. Ingestion and storage:** Load the source files into an Amazon S3 data lake, keep an unchanged raw copy, and record the source and retrieval date.
- **2. Processing and data quality:** Use AWS Glue or PySpark to reshape daily sales, join calendar and price data, run quality checks, and write partitioned Parquet files.
- **3. Analytics and modeling:** Use Amazon Athena for queries, and Spark or Python for aggregation, the baseline, and forecast evaluation.
- **4. Serving and visualization:** Save summary tables for a lightweight dashboard or clear charts of demand, forecasts, and errors.
- **5. Security, reliability, and cost:** Apply least-privilege access, make reruns safe where practical, avoid oversized or continuously running resources, and document cleanup of billable resources.
## Implementation Plan
- **Week 1:** Verify the dataset, ingest a sample, document the schema and quality checks, build the raw-to-clean transformation, test a baseline, and collect evidence for the technical checkpoint.
- **Week 2:** Complete the pipeline and forecast comparison, report results, limitations, cost and scalability, refine the architecture diagram, confirm reproducibility and cleanup, and prepare documentation and the presentation.
## Team Responsibilities
Both members will share decisions on scope and design, review code, interpret results, and prepare the report and presentation. As an initial plan, one member will lead data discovery and quality checks and the other will lead the cloud pipeline and analytics. We will assign these lead roles as work begins.
*AI assistance disclosure: AI tools were used to help draft and organize this proposal.*
