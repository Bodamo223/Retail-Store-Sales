# Data quality report

Evidence comes from the executed notebook, sections 02–10 and 13. The original CSV SHA-256 is `79181a5ac74a35dbf65063c3850c05183fdb7a15734859b2d8ac272c8b204a93`. Preflight identified Python 3.14.6 in Anaconda base and the `python3` kernelspec pointing to that interpreter.

| Check | Input | Cleaned | Treatment |
|---|---:|---:|---|
| Rows | 12,575 | 12,575 | Retained in original order |
| Missing cells | 7,229 | 4,199 | 3,030 fields filled with recorded provenance |
| Missing item | 1,213 | 0 | Recovered from a 200-entry category and price lookup with zero conflicts |
| Missing unit price | 609 | 0 | Recovered as observed total divided by observed quantity |
| Missing quantity | 604 | 0 | Estimated as six units |
| Missing total | 604 | 0 | Estimated from the imputed quantity and known price |
| Unknown discount | 4,199 | 4,199 | Preserved as nullable boolean |
| Exact duplicates | 0 | 0 | No rows removed |
| Duplicate transaction IDs | 0 | 0 | Preserved unique identifiers |
| IQR spending flags | 60 | 60 | Kept valid high amounts |

All 11,362 complete input triples matched the amount rule with an absolute tolerance of 0.000001. The observed price range was 5–41 and the observed quantity range was 1–10. Observed spending had a skew of 0.831 and an upper IQR fence of 403.50. The checked high-value transactions passed the arithmetic and range rules.

The rounded mean and median both yield six units. The fixed held-out comparison produced MAE 2.4536 units for both methods. Quantity sample variance decreased from 8.1675 to 7.7850 with the fill. The observed missingness patterns do not establish a missingness mechanism. No discount was guessed.

Recorded spending was 1,552,071 across 11,971 transactions. The estimated contribution was 85,296. The combined amount was 1,637,367. Currency and discount amounts are unspecified. The cleaned CSV reloaded with 12,575 rows and 16 columns and matched the notebook table in values and data types.
