# Retail Store Sales — Project Requirements

Status: proposed implementation baseline | Course: Computational Tools for Data Science | Group 3

## 1. Objective and authority

Analyze retail sales data in a reproducible Jupyter Notebook. Discover data quality problems, choose and justify preprocessing and cleaning methods, create visualizations with analytical commentary, and propose actionable remediation strategies.

Sources of authority, in order:
1. `requirements/sim project.pdf` (official assignment).
2. The supplied lecture slides in `course-materials/` (course scope and terminology).
3. This file and `ANALYSIS_PLAN.md` (project-specific design choices).
4. The actual CSV and verified execution evidence (facts about data and results).

The assignment does not expressly require machine learning, predictive models, a web application, a database or Power BI. Exclude these from this implementation. Power BI is covered in the course, but not required by the provided brief. Do not invent additional instructor requirements.

## 2. Inputs and environment

- Original dataset: `data/raw/retail_store_sales.csv`, downloaded from Kaggle by the student. Record the exact dataset URL, publisher and license if available and verified; otherwise mark them unverified rather than guessing.
- Course references: all seven supplied files in `course-materials/` and the official assignment PDF.
- Runtime: verified Anaconda base environment, Python 3.14.6, Jupyter Notebook 7.5.7, pandas 3.0.3, NumPy 2.4.6, Matplotlib 3.11.0, Seaborn 0.13.2, SciPy 1.18.0 (reported by the setup agent; recheck in the actual notebook kernel).
- Use simple pandas/NumPy/Matplotlib/Seaborn code. SciPy is optional for justified statistical analysis. Avoid extra dependencies unless needed. Do not change the global environment without approval.

### Read-only baseline verified from the supplied CSV

| Metric | Value |
|---|---:|
| Rows | 12,575 |
| Columns | 11 |
| Missing cells | 7,229 |
| Rows with at least one missing value | 4,996 |
| Exact duplicate rows | 0 |
| Distinct Transaction IDs | 12,575 |
| Distinct customers | 25 |
| Categories | 8 |
| Observed distinct items | 200 |
| Date range | 2022-01-01 to 2025-01-18 |

SHA-256 of the uploaded raw CSV: `79181a5ac74a35dbf65063c3850c05183fdb7a15734859b2d8ac272c8b204a93`.
Recompute these facts from the local file before implementation. If the file differs, do not silently reuse the numbers; report the difference and reassess the plan.

## 3. Functional requirements

| ID | Requirement | Acceptance evidence |
|---|---|---|
| DS-R01 | Load original CSV and describe structure, columns, data types and source. | Notebook outputs with schema and row count. |
| DS-R02 | Perform initial EDA and diagnose missing values, duplicates, invalid values, consistency, and distributions. | Counts, percentages, descriptive statistics, patterns and charts. |
| DS-R03 | Investigate missingness and justify method per column, aligned with lectures 3, 4 and 7. | Missingness table, recovery rules, comparisons and limitations. |
| DS-R04 | Recover values from verified attribute dependencies before estimating unknowns. | Recorded rule checks, affected counts, provenance. |
| DS-R05 | Compare appropriate imputation methods for the unrecoverable numerical values. | Mean/median comparison, validation evidence and explicit method choice. |
| DS-R06 | Detect and interpret outliers and skewness; handle only when justified. | IQR, boxplots, skewness and documented decisions. |
| DS-R07 | Validate and export cleaned data, preserving the raw file. | Reconciled counts, assertions, cleaned CSV and before/after summary. |
| DS-R08 | Produce appropriate sales visualizations and analysis commentary. | Charts with labels, units where known, sample coverage and interpretations. |
| DS-R09 | Propose actionable remediation for detected quality issues. | Findings linked to practical actions and verification measures. |
| DS-R10 | Make the project reproducible and understandable to students. | Fresh-kernel execution, README, review report, simple notebook. |

## 4. Data integrity and analytical rules

- Preserve all original observed values unless an evidenced correction is documented. Never overwrite raw data.
- Use `Total Spent = Price Per Unit × Quantity` only after confirming it on observed complete triples, checking nonzero denominators and valid ranges.
- Use unambiguous `(Category, Price Per Unit) → Item` mappings only after checking for conflicts and coverage. Never guess ambiguous products.
- The 604 rows with both Quantity and Total Spent missing cannot be exactly reconstructed from the observed arithmetic alone. Estimated values must remain distinguishable from original and rule-recovered values.
- Missing Discount Applied must not be interpreted as False. Preserve unknowns in a nullable field and show Unknown explicitly in summaries. Do not infer discount amounts or net sales from a boolean flag.
- Do not assign MCAR/MAR/MNAR as proven solely from a missingness count or observed patterns.
- Do not drop valid high-value purchases just because IQR flags them. Do not force distributions to be normal.
- Use observed spending as the primary monetary metric; disclose its coverage and report estimated-inclusive totals separately. Do not label gross observed spending as profit or net revenue. Currency is unspecified unless verified.
- No fabricated output, unsupported causal claims, future trends or findings not calculated from the actual dataset.

## 5. Deliverables

Core submission package:
- `notebooks/retail_sales_analysis.ipynb` — executed notebook with code, Markdown and outputs.
- `data/processed/cleaned_retail_store_sales.csv` — cleaned data, with clear provenance flags and remaining unknowns documented.
- `README.md` and `requirements.txt` — run instructions and verified dependencies.

Internal quality and handoff files (not claimed to be instructor requirements):
- `tests/` — simple verification tests or script.
- `reports/quality_report.md`, `reports/testing_report.md`, `reports/code_review.md`.
- `deliverables/` — five member-specific PDFs after the final partition and names are confirmed.
- `handoff/status.json`, `handoff/manifest.json` — machine-readable completion and file inventory.

## 6. Quality gates

A project is implementation-ready for review only after a fresh-kernel Run All succeeds, data validation passes, before/after counts reconcile, charts and calculations match the data, and the reviewer checks course alignment and method justification. Review must use actual outputs, not assertions of completion. Delivery additionally requires five correctly assigned and visually checked PDFs. No claim of absolute error-free software is permitted.

## 7. Open items

- The supplied CSV was matched byte for byte to Ahmed Mohamed's Kaggle version 1 during publication. Kaggle lists CC BY-SA 4.0.
- Team member names and WhatsApp group name not supplied. No assignments to named people and no sending until those inputs are available.
- No separate instructor rubric or requirement for a Power BI dashboard or formal hypothesis test was supplied.
