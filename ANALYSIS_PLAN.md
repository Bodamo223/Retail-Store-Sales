# Analysis Plan — Retail Store Sales

Status: proposed notebook design; no cleaning or implementation performed by this design phase.

## 1. Notebook layout and execution contract

Create one notebook at `notebooks/retail_sales_analysis.ipynb`. Run from the notebooks directory and load `../data/raw/retail_store_sales.csv` using `pathlib`. Use Markdown headings and short code cells, in order, with simple English text and technical terms consistent with the course. Each analysis section should explain the question, method, actual result and implication. No oversized framework or hidden notebook state. Keep reusable helpers small and readable.

| Section | Cell groups (suggested) | Output / objective |
|---|---|---|
| 01. Introduction | Markdown: title, objective, source, business questions | Scope and dataset description |
| 02. Setup and data loading | Imports, paths, read_csv, head, shape, info | Raw dataframe and schema |
| 03. Initial EDA | describe, nunique, value_counts, date coverage | Initial summary and distributions |
| 04. Data quality assessment | isna, missing %, missing combinations, duplicated, unique IDs, valid ranges, category checks | Quality baseline and missingness visualization |
| 05. Missing values investigation | Check patterns by category/channel/date; relationship and mapping checks | Evidence, MCAR/MAR/MNAR limitations |
| 06. Deterministic recovery | Copy raw data; recover unit price, then missing item | Recovered counts and provenance |
| 07. Imputation comparison | Compare mean and median of quantity, inspect distribution, compare variance, optionally fixed-seed masked evaluation | Justified estimated quantity method |
| 08. Complete cleaning | Apply selected quantity estimate, derive estimated total, convert dates and discount dtype, preserve unknown discount | Analysis-ready dataframe and estimate flags |
| 09. Outliers and skewness | Histograms, skewness, boxplots, IQR bounds and anomaly inspection | Explain why valid anomalies remain; optional sensitivity comparison |
| 10. Validation and quality comparison | Assertions, before/after quality table, descriptive statistics | Verified row and field consistency |
| 11. Sales analysis and visualizations | Aggregations and charts based on available variables | Business findings and coverage |
| 12. Remediation and conclusion | Markdown summary grounded in actual findings | Practical actions, limitations and conclusion |
| 13. Export | to_csv, check exported file | Cleaned CSV and reproducibility evidence |

The ordering and cell grouping are design recommendations, not an instructor-imposed cell count. If a minor reordering is required for correct execution, document it.

## 2. Data quality baseline

| Column | Missing | Role / expected type |
|---|---:|---|
| Transaction ID | 0 | Unique transaction key, string |
| Customer ID | 0 | Customer identifier, string |
| Category | 0 | Categorical |
| Item | 1,213 | Categorical |
| Price Per Unit | 609 | Positive numerical |
| Quantity | 604 | Positive integer count |
| Total Spent | 604 | Numerical spending amount |
| Payment Method | 0 | Categorical |
| Location | 0 | Sales channel (Online/In-store) |
| Transaction Date | 0 | Date |
| Discount Applied | 4,199 | Nullable boolean |

Key observed patterns: 609 rows lack both Item and Price Per Unit; their Quantity and Total Spent are known. Another 604 rows lack Item, Quantity and Total Spent; their unit price is known. The remaining 11,362 rows contain complete numerical triples. Verify all numbers again during execution.

## 3. Recovery and imputation decision tree

1. Preserve `df_raw` and create a working copy. Capture the original missing-value masks before modifying the copy.
2. Validate `Price Per Unit × Quantity == Total Spent` on complete triples with a documented floating-point tolerance. Baseline: 11,362/11,362 match.
3. Recover missing unit price from `Total Spent / Quantity` only when operands and result are valid. Baseline candidate count: 609.
4. Build an item lookup from originally observed Category, Price Per Unit and Item values. Check uniqueness for each category-price pair and item-price mapping. Baseline: 200 unique mappings, all 1,213 missing items match after price recovery. Apply only verified mappings; leave ambiguous/unmatched cases unresolved and report them.
5. For Quantity missing in 604 rows, compare mean and median imputation, using the observed distribution and the lecture criteria. Observed mean ≈ 5.5364, median = 6, variance ≈ 8.1675. Enforce integer quantities (observed range 1–10). Note that mean rounded and median are both 6 for this file, so they may produce identical results; show this rather than inventing a difference. Optional: compare a category-level estimate if justified by actual group statistics. A fixed-seed masked evaluation on known rows may be used as a simple extra check, with MAE and explicit limitations; it does not prove how missingness arose.
6. Select the simplest defensible method; report its effect on mean, variance and distributions. Do not prefer a method solely because it reduces variance.
7. Calculate missing Total Spent using the selected estimated Quantity and known price. Label it estimated, not recovered exactly. Keep the original observed spending subtotal for primary analysis.
8. Keep Discount Applied nullable. Use `Unknown` as a display category, not as a claim that a discount was not applied. Do not use forward/backward fill across unrelated transactions. Document the reason for not imputing discount flags.

Suggested provenance columns: `price_recovered`, `item_recovered`, `quantity_estimated`, `total_spent_estimated`, `discount_unknown`. Boolean flags must be based on the original missing masks and actual transformations. Do not treat source IDs as numerical measures.

## 4. Outlier analysis

For Price Per Unit, Quantity and Total Spent calculate skewness and IQR (Q1, Q3, IQR, lower/upper fences, flagged count) on observed data first. Baseline skewness ≈ -0.035, -0.012, 0.831; IQR flags = 0, 0, 60 respectively. For observed Total Spent, upper fence is 403.5. Check flagged records against arithmetic, category, price and quantity validity. Retain legitimate records; explain why. Recompute on the final dataset only as a comparison and distinguish observed from estimated values. Do not delete, cap or transform monetary values unless evidence requires it. A Q-Q plot or transformation demonstration is optional, not necessary for descriptive sales totals. Formal inferential tests are not mandatory; only use them if there is a well-defined question and assumptions are checked.

## 5. Visualizations and business questions

Use a restrained set of meaningful charts, not a chart for every column. Each chart needs a title, readable labels, legend where needed, and Markdown commentary derived from its computed output.

| Question | Proposed chart / metric | Data coverage |
|---|---|---|
| Which columns have missing values? | Bar chart of counts or percentages before cleaning | Raw dataset |
| How did cleaning change quality? | Before/after bar chart or table; show estimates and unresolved unknowns | Raw vs processed |
| How is spending distributed? | Histogram and boxplot; flagged values | Observed Total Spent; optional estimated comparison |
| Which categories generate the most recorded spending? | Sorted bar chart | Observed Total Spent |
| How does recorded spending change over time? | Monthly line chart; label January 2025 as a partial month | Observed Total Spent with valid dates |
| Which products sell the most units? | Top-item bar chart | Observed Quantity, with recovered item identities identified |
| How are payment methods and channels used? | Bar chart of transaction counts | All valid transactions |
| What is the average recorded transaction spending? | KPI/table, optionally channel comparison | Observed Total Spent, not all transactions |
| How might imputation affect spending totals? | Comparison table: observed subtotal, estimated contribution, combined estimate | Explicit separate figures |

Do not use the correlation of Total Spent with its multiplicative inputs as evidence of causation. Do not claim profit, discounts saved, or net revenue without evidence. Show the number of known versus estimated rows alongside spending metrics. Explain that this dataset is not evidence about a particular real business unless its provenance establishes that.

## 6. Validation checklist

- Raw SHA-256 unchanged.
- Row counts and transaction IDs unchanged unless a separately documented and evidenced correction requires otherwise (no duplicates at baseline).
- Observed numerical values unchanged; observed nonmissing item/category values unchanged.
- Recovered and estimated values satisfy arithmetic, positive price, integer quantity and reasonable observed-domain rules.
- Compare exact duplicate counts, missing counts, invalid counts, mean, median, variance and IQR counts before/after. Keep unresolved missing discount flags visible.
- Date parsing succeeds for all valid original dates; date range and partial months reported.
- Provenance flags reconcile with original missingness and actual fills.
- Observed spending subtotal equals the raw observed subtotal (baseline 1,552,071 in unspecified currency units). Estimated contribution calculated separately; combined = observed + estimated.
- Charts and narrative use the same final verified values. Exported CSV can be reloaded, with missing discount values still distinguishable from False.

## 7. Remediation strategies

Link each recommendation to an actual finding and measurable quality check. Candidate actions: require transaction quantity and unit price at data entry; validate total automatically; use a consistent product catalog and unique category/item keys; require explicit discount status with an allowed Unknown state for legacy data; prevent duplicate transaction IDs; monitor missingness by field and sales channel; audit unusual transactions instead of deleting them. Retain only recommendations that fit the observed evidence and distinguish suggestions from existing business practices.

## 8. Course alignment

- Lecture 1: objectives, EDA, interpretation and storytelling.
- Lecture 2: Python, pandas, NumPy, descriptive statistics, grouping and visualization.
- Lectures 3–4: discovery, data quality, missing values, attribute dependencies, transformation and validation.
- Lectures 5–6: skewness, distributions, IQR and outlier treatment.
- Lecture 7: imputation choice, mean/median/mode, forward/backward fill limitations and duplicates.
- Lectures 8–9: chart selection, interpretation and relationships. Inferential analysis only when supported and useful.
- Power BI: course reference, outside current project scope unless instructor requirements change.
