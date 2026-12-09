# Run the checkpoint notebook

The [starter notebook](MIS467_Group10_Checkpoint_Starter.ipynb) was the shared source for the checkpoint. For the completed checks, run [the verification snapshot](Group10_Checkpoint_Verification_Snapshot.ipynb).

**Colab.** Open the notebook from GitHub in Colab using the private-repository option, or upload a downloaded copy. Run the PySpark setup cell if needed. Save reviewed edits back to the GitHub branch.

**Local Jupyter.** Use the course Python environment with Jupyter, PySpark, and a Java runtime compatible with your PySpark version. Launch Jupyter from the checkout and open the notebook.

Download `sales_train_evaluation.csv` and `calendar.csv` from the [M5 data page](https://www.kaggle.com/competitions/m5-forecasting-accuracy/data). Put them in the ignored `data/` folder or set `DATA` to their location. Keep raw data, credentials, and generated Parquet outside Git.

Start by loading both inputs and profiling the keys. Then implement the pilot filter, reshape, calendar join, and checkpoint checks in the marked cells. Capture results after running against the real inputs.
