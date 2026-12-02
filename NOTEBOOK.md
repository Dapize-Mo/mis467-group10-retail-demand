# Run the checkpoint notebook

The [starter notebook](https://github.com/Dapize-Mo/mis467-group10-retail-demand/blob/checkpoint-starter/MIS467_Group10_Checkpoint_Starter.ipynb) is the shared source. Work from the `checkpoint-starter` branch.

**Colab.** Open the notebook from GitHub in Colab using the private-repository option, or upload a downloaded copy. Run the PySpark setup cell if needed. Save reviewed edits back to the GitHub branch.

**Local Jupyter.** Use the course Python environment with Jupyter, PySpark, and a Java runtime compatible with your PySpark version. Launch Jupyter from the checkout and open the notebook.

Download `sales_train_evaluation.csv` and `calendar.csv` from the [M5 data page](https://www.kaggle.com/competitions/m5-forecasting-accuracy/data). Put them in the ignored `data/` folder or set `DATA` to their location. Keep raw data, credentials, and generated Parquet outside Git.

Start by loading both inputs and profiling the keys. Then implement the pilot filter, reshape, calendar join, and checkpoint checks in the marked cells. Capture results after running against the real inputs.
