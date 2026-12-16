# Task Plan — Retail Store Sales

Status: planned | Do not mark a task complete without actual evidence.

## 1. Engineering execution backlog

| ID | Task | Dependencies | Suggested role | Acceptance evidence |
|---|---|---|---|---|
| DS-00 | Verify source files, CSV checksum, Jupyter kernel and available runtime | None | Orchestrator | Verified inputs and environment |
| DS-01 | Create notebook setup, initial EDA and data quality assessment | DS-00 | Data Science Engineer | Executed profiling cells and quality baseline |
| DS-02 | Investigate missingness and validate deterministic recovery rules | DS-01 | Data Science Engineer | Mapping and arithmetic checks, counts |
| DS-03 | Compare quantity imputation and document selection | DS-02 | Data Science Engineer | Comparison and provenance-aware estimates |
| DS-04 | Complete cleaning, typing, validation and processed export | DS-03 | Data Science Engineer | Cleaned CSV and validated assertions |
| DS-05 | Inspect distributions, skewness and outliers | DS-01 for raw; DS-04 for final | Data Science Engineer or independent analyst | IQR evidence and treatment rationale |
| DS-06 | Produce sales visualizations, analytical commentary and remediation | DS-04, DS-05 | Data Science Engineer | Calculated metrics and charts |
| DS-07 | Execute full notebook in fresh kernel; validate export and test results | DS-04, DS-06 | QA Engineer | Real execution log, test report |
| DS-08 | Independent review of assignment coverage, code, methodology and results | DS-07 | Reviewer | Review report; no unresolved material defects |
| DS-09 | Fix defects and rerun affected tests; final gate | DS-08 | Implementer + QA | Passing test evidence and review resolution |
| DS-10 | Partition the final notebook into five discussion parts and rank them | DS-09 | Technical Writer | Exact section-to-task mapping |
| DS-11 | Assign names and create five member PDFs | DS-10, team roster | Technical Writer / PDF Designer | Five verified, readable PDFs |
| DS-12 | Prepare handoff inventory and status | DS-11 | Orchestrator | File manifest and evidence |
| DS-13 | Deliver approved files to explicitly named WhatsApp group | DS-12, group and authorization | Delivery Agent (Codex, if supported) | Delivery log and verified send status |

DS-13 is outside Antigravity's implementation scope. Stop before sending if the authorized destination, delivery permissions, or ability to verify the result is missing.

## 2. Parallel execution under limited quota

Roles are logical responsibilities, not a requirement to spawn one session per row. Use one main orchestrator and at most two concurrent workers as a default resource budget. Prefer fewer sessions if quota is limited. Use parallelism only for independent work:

- During DS-01, a read-only worker may inspect the course requirements or plan tests. Avoid both workers repeating full EDA.
- DS-02 through DS-04 are sequential because recovery, imputation and cleaning depend on one another.
- Raw outlier analysis in DS-05 can be drafted separately from imputation, but final analysis must use verified final data.
- QA planning can overlap implementation; actual final tests must use the final integrated notebook.
- Only one worker edits the canonical notebook. Other workers return bounded findings or separate temporary snippets. Integrate once.
- After the review gate, independent PDF parts may be drafted in parallel if available quota permits; use one shared layout and verify every PDF.
- Save checkpoints and evidence after each completed phase. If Antigravity's quota is exhausted, a capable replacement tool can resume the next incomplete task from the handoff state instead of repeating the analysis.

## 3. Provisional team discussion partition

This is a discussion allocation, not the execution dependency order. Final boundaries and difficulty depend on the implemented notebook. No names are assigned yet.

| Rank (hardest first) | Part | Difficulty (provisional) | Coverage |
|---|---|---:|---|
| 1 | Missing Values, Recovery and Imputation | 10/10 | Sections 05–07: missingness, relationships, recovery, imputation comparison |
| 2 | Outliers, Skewness and Distributions | 9/10 | Section 09: statistics, plots, outlier decisions |
| 3 | Data Visualization and Business Insights | 8/10 | Sections 11–12: sales questions, plots, interpretation, recommendations |
| 4 | Data Cleaning, Validation and Export | 7/10 | Sections 08, 10, 13: transformations, consistency checks, final dataset |
| 5 | Data Loading and Initial EDA | 4/10 | Sections 01–04: dataset, libraries, loading, baseline profiling and quality detection |

At DS-10, reconcile actual cell headings and numbers so every main notebook section belongs to one discussion part. Include only minimal dependency recap in other parts. Ask the project owner for the roster and any member-specific assignment preference if missing; never invent people.

## 4. Definition of done

A task is done only when its output exists, applicable checks pass and the checkpoint records evidence. States: `pending`, `in_progress`, `passed`, `blocked`, `not_applicable`. A blocked optional item may be omitted with justification; a blocked required gate cannot be bypassed. Record the next task and actionable blocker. Do not promise perfect correctness or mark reviews complete when review was not performed.
