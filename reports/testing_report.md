# Independent testing report

The native Codex QA agent ran the canonical notebook from the `notebooks/` working directory using Jupyter's `python3` kernelspec. The kernelspec points to `the active Anaconda Python interpreter` (Anaconda base, Python 3.14.6). The verified environment included Jupyter Notebook 7.5.7, nbclient 0.11.0, pandas 3.0.3, NumPy 2.4.6 and Matplotlib 3.11.0.

**Result:** 56 assertions passed in three fresh kernels, exit code 0. The two plain runs executed all 30 code cells in sequence. The instrumented run checked seven labelled axes across six figures. The original local execution log is kept by the project team.

- Notebook SHA-256: `e817631a591da2f0d3686c405eea23d426a257bb5ee2a9eaa0a1d5e20fe323d4`
- Processed CSV SHA-256: `00d95bfd76af80898461eb71e9f9f67245d69d30c5443d788271ed2c03835a27`

## Repeat the checks

From the project root in PowerShell, run:

```powershell
python -B tests/verify_project.py
```

The QA script clears output in memory and runs two unmodified copies in separate fresh kernels. It checks execution order, compares outputs with the submitted notebook, and compares CSV bytes across runs. The script then executes an instrumented copy in a third fresh kernel. Instrumentation reads Matplotlib axes and in-kernel pandas objects without modifying the submitted notebook. Independent expectations use Python's standard-library CSV reader, Decimal, statistics and explicit percentile interpolation.

## Evidence

- Raw CSV SHA-256 baseline: `79181a5ac74a35dbf65063c3850c05183fdb7a15734859b2d8ac272c8b204a93`.
- The independent CSV reader found 12,575 transactions and 11 original fields. It found 7,229 missing cells across 4,996 rows, no exact duplicates and no repeated transaction IDs.
- All 11,362 complete arithmetic triples matched exactly by independent Decimal calculation. The product catalog contained 200 conflict-free mappings. Row-level checks traced 609 prices and 1,213 items to their rule-based recovery and 604 quantities and amounts to estimation.
- The exported dataset keeps observed values and ID order. The only remaining blanks are 4,199 unknown discounts. The three discount states and all five flags are checked separately.
- Observed spending contributes 1,552,071 across 11,971 transactions. The 604 estimated amounts contribute 85,296, for a combined 1,637,367. The independent average observed purchase is 129.652577.
- The observed spending IQR upper fence is 403.50 and identifies 60 records. The cleaned fence is 402.00 and also identifies 60. All original observed amounts are preserved.
- The test recomputes mean, median, sample variance, skewness and IQR for the three numerical measures before and after cleaning. It checks the independent median estimate of 6, both methods' variance and both holdout MAEs.
- The chart probe checks title and axis text, missing bars, all 20 histogram bins, 60 boxplot fliers, eight category amounts, 37 monthly points, the partial-month legend, five item bars and six payment bars. The checked amounts also support the notebook commentary on coverage, top category, peak month, leading item and cash counts.

## Failures and repairs

The first QA attempt passed 28 source, export and reproducibility assertions. The appended QA probe then failed when pandas tried to serialize a monthly PeriodIndex. The QA agent converted the period labels to strings only in the probe. The canonical notebook completed both initial fresh runs independently of that probe.

The second QA attempt passed 54 assertions. Its chart audit printer encountered a Windows CP1252 encoding error on a Unicode minus sign in a tick label. The printer now uses JSON escapes for unsupported characters, preserving the tick label and allowing the remaining checksum assertions to run.

The next retry and its diagnostic rerun isolated a Jupyter stream-message boundary difference in cell 19. One execution bundled two consecutive stdout lines in a single message while another sent two messages. Both had identical text and display MIME hashes. The QA script now merges adjacent messages on the same stream before comparison. It compares all resulting text, chart images and display content unchanged. No notebook correction was needed for these QA harness failures.

The Windows pyzmq runtime emitted a Proactor event-loop adapter warning. The message states that it starts a selector thread to support the needed operation. Kernel executions continued.
