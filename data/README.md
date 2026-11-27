# Data — obtain your own copies

The three raw CSV files and the derived `cleaned_data.xlsx` workbook are
**deliberately not included** in this repository. Their exact source URLs and
redistribution licences could not be verified, so publishing them would be a
rights risk. The code, screenshots, narration and configuration are all
published; the data is not.

## Files the app expects

Put these exact filenames in this folder before running the app:

| Filename | Rows | Used for | Source status |
| --- | ---: | --- | --- |
| `Fact_TelcoChurn.csv` | 7,043 | Pages 1, 2, 5, 6, 7, 9, 10 | The workbook's `Cleaning_Notes` says this came from Kaggle. No licence or canonical URL was recorded, so it is not redistributed here. |
| `Fact_TelecomCustomer.csv` | 100,000 | Pages 3, 8, 9 | Source and licence are not documented in the supplied files. Not redistributed. |
| `Dim_Smartphones.csv` | 980 | Pages 4, 5, 8, 9 | Source and licence are not documented in the supplied files. Not redistributed. |

`data_loader.py` reads these files directly. It does **not** join them: they
have different populations, grains and ID spaces.

## How to obtain them

1. Find a public copy of the **Telco Customer Churn** dataset (commonly listed
   as the IBM Telco churn sample on Kaggle) and download the CSV.
2. Find public copies of a **100,000-row telecom customer usage** dataset with
   a binary `churn` column and a **980-model smartphone catalogue** with a
   `brand_name` column and a 5G field.
3. Check the licence and attribution terms on the page you downloaded from.
   Only use data you are allowed to use.
4. Rename the files to the exact names in the table above and place them here.

The audited numbers in `README.md`, `calculations.py` and the video are tied to
the original copies used to build the project. A different download — even with
the same name — can produce different values. `app.py` prints a `[validation]`
line for four key counts on startup; check that each one says `OK`.

## cleaning notes

The supplied `cleaned_data.xlsx` documented these transformations, now encoded
in the Python source:

- Telco `TotalCharges` had 11 blank strings; they were coerced to numeric and
  filled with `0`, so no rows were dropped. `SeniorCitizen` was mapped from
  0/1 to No/Yes. `TenureGroup` bins tenure into `0-12m (New)`, `13-24m`,
  `25-48m`, `49m+ (Loyal)`. Add-on service counts feed `CustomerValueSegment`.
- Smartphone spec text was standardised into `_clean` columns; `PriceSegment`,
  `is_5G` and `ValueForMoneyScore` were derived once.
- Telecom churn is recoded from `1`/`0` to `Yes`/`No` in `data_loader.py` for
  chart labels only; the statistic is unchanged.

No licence is asserted for any of the three datasets.
