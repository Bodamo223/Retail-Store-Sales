# Independent code and methodology review

**Result: Passed.** The Codex reviewer agent worked independently of the notebook author. This review covers the executed notebook, cleaned CSV, chart outputs, README and package list. The dedicated QA agent reports fresh-kernel and assertion results separately.

## Evidence reviewed

- [Assignment acquisition](../requirements/README.md) and the [requirements traceability matrix](requirements_coverage.md). All official requirements have notebook evidence. Section 01 links the matching Kaggle listing and records the source; the version and license were verified at publication.
- [Executed notebook](../notebooks/retail_sales_analysis.ipynb). All 30 code cells have orderly execution counts and no error outputs. There are six persisted figure outputs with visible axis labels and appropriate titles. The chart set includes a histogram and a boxplot in one figure.
- A separate calculation used the standard-library CSV reader, Decimal arithmetic and sample variance. It confirmed 12,575 identical ordered transaction IDs, zero changes to observed source field values, 7,229 original blanks and 4,199 remaining blanks. The raw SHA-256 is `79181a5ac74a35dbf65063c3850c05183fdb7a15734859b2d8ac272c8b204a93`.
- Independent recalculation confirmed 200 unique category-price keys, a 6-unit quantity median, 60 observed and 60 final spending flags, and spending fences of 403.50 and 402.00. It also confirmed all category spending sums, the January 2022 recorded peak of 52,911.50, the partial January 2025 sum of 25,548.50, the top item with 693 observed units, and the payment counts for both channels.
- [README](../README.md) identifies the Anaconda kernel, project folder, Restart and Run All action, dataset paths and interpretation of estimates and unknown discounts.

## Methodology and teaching

| Course material | Review conclusion |
|---|---|
| Lectures 1–2, analysis and Python | The notebook follows a clear question-to-result order. DataFrames, descriptive statistics and group summaries use named variables and short cells. |
| Lectures 3–4, wrangling and missing values | Missingness patterns are examined before treatment. The MCAR, MAR and MNAR explanation avoids inferring the mechanism from observational counts. Verified arithmetic and product relationships support recovery before any estimate. |
| Lectures 5–6, distributions and outliers | Skewness and visual shape are interpreted together. IQR fences are treated as flags and supported by a plausibility check on flagged amounts. All transactions are retained. |
| Lecture 7, imputation and duplicates | A held-out comparison fits each fill on training quantities only. Both methods tie at 2.4536 MAE and produce 6 units. The median is used for the final fit. Repeated center values shrink variance. The notebook distinguishes the held-out result from accuracy on genuinely missing rows. |
| Lectures 8–9, visual and inferential analysis | Bar charts answer comparison questions and a line chart presents the time series. Recorded amounts form the main analysis, while estimates are disclosed separately. The partial final month is annotated, and the narrative avoids unsupported causal or financial claims. |

Nullable Boolean discounts preserve missing values. Recovery and estimate flags support a straightforward explanation of value provenance. The notebook avoids requiring a statistics package beyond pandas and NumPy. The more technical operations, such as lookup joins, two-key grouping and IQR fences, have nearby explanations and visible outputs.

## Findings resolved

| Finding | Verified resolution |
|---|---|
| Section 07 draft gave filled quantity variance as 7.8037. | The executed comparison and narrative now agree at 7.7850. |
| Section 09 draft said there were 57 final spending flags. | The final table and narrative both show 60, with the final upper fence at 402.00. |
| Section 11 payment legend overlapped the Online bars. | The refreshed saved figure places its legend to the right of the plotting area. Reopened PNG shows unobstructed bar tops and readable labels. |

The remaining unknown discount status, unspecified currency and unknown true values behind the 604 estimates are limitations of the data described in the notebook.
