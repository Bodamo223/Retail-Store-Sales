# Retail Store Sales

Group 3 · Computational Tools for Data Science

Explore 12,575 retail transactions, recover values with documented rules, compare ways to fill missing values, and use sales charts to identify patterns.

## 1. Download the project

1. Open the [GitHub repository](https://github.com/Bodamo223/Retail-Store-Sales).
2. Select **Code → Download ZIP**, or use the [direct ZIP download](https://github.com/Bodamo223/Retail-Store-Sales/archive/refs/heads/main.zip).
3. In File Explorer, right-click the ZIP, choose **Extract All**, and open the extracted folder that contains `README.md`.

If you already have Git, you can run this instead.

    git clone https://github.com/Bodamo223/Retail-Store-Sales.git

## 2. Set up Anaconda on Windows

1. Download and install [Anaconda Distribution for Windows](https://www.anaconda.com/download).
2. Open **Anaconda Navigator** from the Windows Start menu to see your environments and apps.
3. Open **Anaconda Prompt** from the Start menu to install the project packages and start Jupyter with the right Python.
4. In File Explorer, open the extracted project folder and copy its full address. In Anaconda Prompt, enter the following command with your own folder address. Keep the quotes if there are spaces.

       cd /d "D:\Downloads\Retail-Store-Sales-main"

5. Create and activate a small environment, install the pinned packages and start Jupyter. If you have already created the environment, start with the activation command.

       conda create -n retail_sales_analysis python=3.14 pip -y
       conda activate retail_sales_analysis
       python -m pip install -r requirements.txt
       python -m ipykernel install --sys-prefix --name python3 --display-name "Python 3 (ipykernel)"
       python -m notebook

The project was tested on Windows with Python 3.14.6 in Anaconda base. Reproduction uses Jupyter Notebook and IPykernel for execution, pandas and NumPy for analysis, Matplotlib for charts, and nbformat, nbclient, jupyter-client and Pillow for automated verification. See [requirements.txt](requirements.txt) for the versions and supported range.

## 3. Run the notebook

1. In the Jupyter browser tab, open **notebooks → retail_sales_analysis.ipynb**.
2. In **Kernel → Change Kernel**, select **Python 3 (ipykernel)** from the activated environment if Jupyter asks.
3. Select **Kernel → Restart Kernel and Run All Cells**, then confirm. Wait until the last cell finishes. Tables, charts and explanations are displayed below the cells that produce them.
4. After the full run, click an individual cell and press **Shift+Enter** to run it and move to the next cell. Earlier cells load the data and define variables for later ones.

Look for the final export and reload summary. All 12,575 transactions remain. Blank discount values mean the source did not provide a discount status. The 604 imputed quantities are estimates. The main sales charts use recorded spending, and January 2025 covers 18 days.

## Dataset and project folders

The repository includes the input CSV and its cleaned export. Read the [dataset source and license](data/README.md) for the Kaggle listing, version and attribution. If you need to restore the input, download the dataset from [Kaggle](https://www.kaggle.com/datasets/ahmedmohamed2003/retail-store-sales-dirty-for-data-cleaning), unzip it and place `retail_store_sales.csv` in `data/raw/`.

| Folder | What to find there |
|---|---|
| [notebooks/](notebooks/) | Notebook with saved tables and charts |
| [data/raw/](data/raw/) | Original dataset |
| [data/processed/](data/processed/) | Cleaned CSV recreated by the final notebook section |
| [tests/](tests/) | Existing automated checks |
| [reports/](reports/) | Test results, methodology review, requirements coverage and discussion roles |
| [deliverables/](deliverables/) | Instructions for getting an educational PDF from the team lead |
| [requirements/](requirements/) and [course-materials/](course-materials/) | Instructions for getting the assignment and lectures from the course |

## Team discussion responsibilities

| Rank | Responsibility | Notebook sections |
|---:|---|---|
| 1 | Missing Values, Recovery and Imputation | 05–07, cells 8–14 |
| 2 | Skewness, IQR and Outlier Interpretation | 09, cells 17–20 |
| 3 | Sales Visualization and Remediation | 11–12, cells 24–29 |
| 4 | Cleaning, Validation and CSV Export | 08, 10, 13, cells 15–16, 21–23, 30 |
| 5 | Data Loading and Initial EDA | 01–04, cells 1–7 |

Use the [discussion allocation](reports/team_task_distribution.md) to find your assigned cells. The team lead has the named roster and the original educational PDFs.

## Common problems

- **The notebook is missing in Jupyter.** Check that you extracted the ZIP and started Jupyter in the folder containing this README.
- **A package is missing.** Stop Jupyter, activate `retail_sales_analysis`, run the install command again, then restart Jupyter from the same prompt and select the Python kernel.
- **The CSV is missing.** Confirm that `data/raw/retail_store_sales.csv` is present. Keep the notebook in `notebooks/`.
- **A name is undefined or a chart is missing.** Use **Restart Kernel and Run All Cells** so setup and analysis run in order.
- **The export is locked.** Close the cleaned CSV in Excel and run the export cell again.

To run the automated checks, open another Anaconda Prompt, activate the same environment and change to the project folder.

    python -X utf8 tests/verify_project.py

See the [testing report](reports/testing_report.md) and [code review](reports/code_review.md) for the original checks. The publication copy keeps the analysis and saved numerical outputs. Original report hashes describe the locally reviewed artifacts before publication edits.
