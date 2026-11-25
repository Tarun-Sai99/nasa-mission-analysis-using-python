"""
01_profile_data.py
------------------
Day 1: load the "All Space Missions from 1957" dataset and profile it.

This script only LOOKS at the data. It does not clean or change anything.
The goal is to understand the shape, types, gaps and quirks of the raw
file so the cleaning step (Day 2) is based on evidence.

Usage:
    python 01_profile_data.py                          # uses data/Space_Corrected.csv
    python 01_profile_data.py path/to/Space_Corrected.csv
"""

import sys

import pandas as pd

# Default location of the raw file. Override by passing a path on the command line.
DATA_PATH = sys.argv[1] if len(sys.argv) > 1 else "data/Space_Corrected.csv"

# The date format used in the "Datum" column, e.g. "Fri Aug 07, 2020 05:12 UTC"
FULL_DATE_FORMAT = "%a %b %d, %Y %H:%M UTC"
# Some rows have no time of day, e.g. "Thu Aug 29, 2019"
DATE_ONLY_FORMAT = "%a %b %d, %Y"


def section(title):
    """Print a clear heading so the output is easy to scan."""
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)


# ---------------------------------------------------------------------------
# 1. Load the raw data
# ---------------------------------------------------------------------------
df = pd.read_csv(DATA_PATH)

section("1. SHAPE AND COLUMNS")
print(f"Rows: {df.shape[0]:,}   Columns: {df.shape[1]}")
# repr() shows hidden whitespace in column names, e.g. ' Rocket'
for col in df.columns:
    print(f"  {col!r}")

section("2. FIRST 5 ROWS")
print(df.head().to_string())

section("3. DATA TYPES")
print(df.dtypes.to_string())

# ---------------------------------------------------------------------------
# 2. Missing values
# ---------------------------------------------------------------------------
section("4. MISSING VALUES")
missing = pd.DataFrame({
    "missing_count": df.isna().sum(),
    "missing_pct": (df.isna().mean() * 100).round(2),
})
print(missing.to_string())

# ---------------------------------------------------------------------------
# 3. Duplicates
# ---------------------------------------------------------------------------
section("5. DUPLICATE ROWS")
print(f"Exact duplicate rows (all columns): {df.duplicated().sum()}")

# The first two columns are just row numbers left over from earlier exports,
# so they make every row look unique. Ignore them to find real duplicates.
index_cols = [c for c in df.columns if c.startswith("Unnamed")]
content = df.drop(columns=index_cols)
dupes = content[content.duplicated(keep=False)]
print(f"Duplicate rows ignoring index columns {index_cols}: "
      f"{content.duplicated().sum()}")
if not dupes.empty:
    print(dupes.to_string())

# Are the two leftover index columns identical to each other?
if len(index_cols) == 2:
    same = (df[index_cols[0]] == df[index_cols[1]]).all()
    print(f"\n{index_cols[0]!r} identical to {index_cols[1]!r}: {same}")

# ---------------------------------------------------------------------------
# 4. Categorical columns
# ---------------------------------------------------------------------------
section("6. UNIQUE VALUE COUNTS")
print(df.nunique().to_string())

for col in ["Status Rocket", "Status Mission"]:
    section(f"7. VALUE COUNTS: {col}")
    print(df[col].value_counts().to_string())

section("8. TOP 15 COMPANIES BY NUMBER OF LAUNCHES")
print(df["Company Name"].value_counts().head(15).to_string())

# Location looks like "Pad, Site, State, Country". The last part should be the
# country, but some rows end in something else (a sea, a state, a test range).
section("9. LAST PART OF 'Location' (intended to be the country)")
last_part = df["Location"].str.split(",").str[-1].str.strip()
print(last_part.value_counts().to_string())

# Detail looks like "Rocket name | Payload name"
section("10. 'Detail' FORMAT CHECK")
has_pipe = df["Detail"].str.contains("|", regex=False)
print(f"Rows with 'rocket | payload' format: {has_pipe.sum()} of {len(df)}")

# ---------------------------------------------------------------------------
# 5. The ' Rocket' column (launch cost, in millions of USD)
# ---------------------------------------------------------------------------
# Find the column even though its name has a leading space.
rocket_col = [c for c in df.columns if c.strip() == "Rocket"][0]

section(f"11. COST COLUMN {rocket_col!r}")
cost_raw = df[rocket_col].dropna()
print(f"Stored as dtype: {df[rocket_col].dtype} (should be numeric)")
print(f"Non-missing values: {len(cost_raw)}")
print(f"Sample raw values: {cost_raw.head().tolist()}")

has_trailing_space = cost_raw.str.endswith(" ").sum()
print(f"Values with trailing whitespace: {has_trailing_space}")

has_comma = cost_raw[cost_raw.str.contains(",")]
print(f"Values with a thousands separator: {has_comma.unique().tolist()}")

# Try converting to numbers (without saving the result) to see what breaks.
cost_num = pd.to_numeric(cost_raw.str.strip().str.replace(",", ""), errors="coerce")
print(f"Values that still fail numeric conversion: {cost_num.isna().sum()}")
print("\nSummary of cost (millions USD) after a trial conversion:")
print(cost_num.describe().round(2).to_string())

# Is cost missing more often for older launches?
section("12. COST MISSING BY ROCKET STATUS")
print(df[rocket_col].isna().groupby(df["Status Rocket"]).mean()
      .mul(100).round(1).rename("pct_missing").to_string())

# ---------------------------------------------------------------------------
# 6. Dates
# ---------------------------------------------------------------------------
section("13. DATE PARSING ('Datum')")
print(f"Stored as dtype: {df['Datum'].dtype} (should be datetime)")

full = pd.to_datetime(df["Datum"], format=FULL_DATE_FORMAT, errors="coerce")
failed = df.loc[full.isna(), "Datum"]
print(f"Parsed with full date+time format: {full.notna().sum()}")
print(f"Failed full format: {len(failed)}")
print(f"Examples of failures: {failed.head(5).tolist()}")

date_only = pd.to_datetime(failed, format=DATE_ONLY_FORMAT, errors="coerce")
print(f"Of those, parse as date only (no time): {date_only.notna().sum()}")
print(f"Still unparseable after both formats: {date_only.isna().sum()}")

all_dates = full.fillna(pd.to_datetime(df["Datum"], format=DATE_ONLY_FORMAT,
                                       errors="coerce"))
print(f"\nDate range: {all_dates.min()}  to  {all_dates.max()}")

section("14. LAUNCHES PER DECADE (sanity check of the date range)")
print((all_dates.dt.year // 10 * 10).value_counts().sort_index().to_string())

print("\nProfiling complete. No data was modified.")
