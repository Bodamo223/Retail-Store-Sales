# Requirements traceability

Authority is the one-page [Computational tools project assignment](../requirements/README.md). Group 3 is assigned Retail Store Sales. Evidence refers to [the executed notebook](../notebooks/retail_sales_analysis.ipynb). Cell numbers below are Jupyter execution counts.

## Official assignment

| Requirement | Notebook section | Implementation and executed evidence |
|---|---|---|
| Use the assigned dataset from Kaggle | 01–02 | The notebook links the matching Kaggle catalog page and loads the supplied 12,575 × 11 local CSV. Cells 1–2 show the sample and schema. Publication verified the exact source as Kaggle version 1, CC BY-SA 4.0. |
| Perform EDA | 03–05, 09 | Cell 3 profiles numeric distributions, distinct identifiers and date range. Cells 4–8 inspect missingness and validity. Cells 18–20 measure skewness and IQR and plot the observed spending distribution. |
| Identify data quality issues | 04–06, 09 | Cells 4–8 detect 7,229 blanks, joint patterns and group rates, with zero detected duplicates and value-rule violations. Cells 9–12 check the amount rule and catalog uniqueness. Cells 18–20 find 60 observed high-spending flags. |
| Determine appropriate preprocessing and cleaning methods | 05–10, 13 | Trace co-missingness, verify dependencies, recover 609 unit prices and 1,213 item IDs, compare mean and median for 604 quantity estimates, flag estimated totals, and preserve 4,199 unknown discount flags. Cells 21–23 compare the original and processed data. Cell 30 checks the export after reload. |
| Create visualizations with analytical insights and commentary | 04, 09, 11 | Cells 7 and 20 plot missingness and spending distribution. Cells 24–29 separate recorded and estimated spending and visualize category, month, observed units and payment channel. The adjacent commentary interprets the results and calls out coverage and the partial final month. |
| Propose actionable remediation for anomalies or issues | 12 | The remediation table links observed issues to controls and checks for catalog matches, quantity entry, arithmetic, discount completeness, exceptional purchases and duplicate IDs. |

## Project requirements

| ID | Notebook section | Evidence |
|---|---|---|
| DS-R01 | 01–02 | Kaggle reference, field meanings, CSV sample and schema. |
| DS-R02 | 03–06, 09 | Numeric summary, missing percentages and joint patterns, duplicates, validity rules, observed dependency, histogram and boxplot. |
| DS-R03 | 04–08 | Missingness by category, channel and year, cautious interpretation of MCAR/MAR/MNAR, treatment for each affected column. |
| DS-R04 | 06 | 11,362 complete amount triples agree. No catalog mapping conflicts. All 609 missing prices and 1,213 missing items are recovered with flags. |
| DS-R05 | 07–08 | Mean 5.5364 and median 6 both give an integer fill of 6. Both give held-out MAE 2.4536. Sample variance falls from 8.1675 to 7.7850, with limitations explained. |
| DS-R06 | 09 | Observed spending skewness is 0.831. The upper fence is 403.50 with 60 flags. All flagged transactions reconcile with the amount rule. The final fence is 402.00 with 60 flags. All rows are retained. |
| DS-R07 | 08, 10, 13 | Nullable types, before-and-after table and rule checks, 12,575 retained IDs, and a 12,575 × 16 reloaded CSV. |
| DS-R08 | 11 | 1,552,071 recorded over 11,971 transactions, 85,296 estimated separately, and four labeled sales figures. |
| DS-R09 | 12 | Issue, action and verification measure for each remediation topic. |
| DS-R10 | 01–13 | Short linear cells, simple English, verified Anaconda kernel, and reproducibility instructions in the [README](../README.md). See the [testing report](testing_report.md) for independent execution. |
