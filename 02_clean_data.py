"""
02_clean_data.py
----------------
Day 2: clean the raw "All Space Missions from 1957" dataset.

Every step here fixes a problem found by 01_profile_data.py:
  1. Drop the two leftover 'Unnamed' index columns, then drop duplicates.
     (The index columns made every row look unique and hid one duplicate.)
  2. Parse 'Datum' into real datetimes, using a fallback format for the
     rows that have no time of day.
  3. Turn the launch cost column (' Rocket', leading space) from text into
     numbers by removing commas and whitespace.
  4. Strip stray whitespace from 'Company Name'.

The cleaned data is saved to data/Space_Cleaned.csv for the next steps.

Usage:
    python 02_clean_data.py                                  # data/Space_Corrected.csv -> data/Space_Cleaned.csv
    python 02_clean_data.py path/to/raw.csv path/to/out.csv
"""

import sys

import pandas as pd

RAW_PATH = sys.argv[1] if len(sys.argv) > 1 else "data/Space_Corrected.csv"
CLEAN_PATH = sys.argv[2] if len(sys.argv) > 2 else "data/Space_Cleaned.csv"

# After removing " UTC", dates look like "Fri Aug 07, 2020 05:12"
FULL_DATE_FORMAT = "%a %b %d, %Y %H:%M"
# Some rows have no time of day, e.g. "Thu Aug 29, 2019"
DATE_ONLY_FORMAT = "%a %b %d, %Y"


def section(title):
    """Print a clear heading so the output is easy to scan."""
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)


df = pd.read_csv(RAW_PATH)
print(f"Loaded {RAW_PATH}: {df.shape[0]:,} rows x {df.shape[1]} columns")

# ---------------------------------------------------------------------------
# 1. Junk index columns and duplicates
# ---------------------------------------------------------------------------
section("1. DROP INDEX COLUMNS AND DUPLICATES")
index_cols = [c for c in df.columns if c.startswith("Unnamed")]
df = df.drop(columns=index_cols)
print(f"Dropped columns: {index_cols}")

rows_before = len(df)
df = df.drop_duplicates().reset_index(drop=True)
print(f"Rows: {rows_before:,} -> {len(df):,} "
      f"({rows_before - len(df)} duplicate removed)")

# ---------------------------------------------------------------------------
# 2. Dates
# ---------------------------------------------------------------------------
section("2. PARSE DATES ('Datum')")
datum = df["Datum"].str.replace(" UTC", "", regex=False)
parsed = pd.to_datetime(datum, format=FULL_DATE_FORMAT, errors="coerce")
print(f"Not parsed with full date+time format: {parsed.isna().sum()}")

# Rows with no time of day fail the first format, so try the date-only one.
parsed = parsed.fillna(pd.to_datetime(datum, format=DATE_ONLY_FORMAT,
                                      errors="coerce"))
df["Datum"] = parsed
print(f"Still unparsed after date-only fallback: {df['Datum'].isna().sum()}")
print(f"Date range: {df['Datum'].min()}  to  {df['Datum'].max()}")

# ---------------------------------------------------------------------------
# 3. Launch cost (' Rocket', millions of USD)
# ---------------------------------------------------------------------------
section("3. CONVERT LAUNCH COST TO NUMBERS")
rocket_col = [c for c in df.columns if c.strip() == "Rocket"][0]
print(f"Cost column name: {rocket_col!r}")
print(f"Non-missing text values before: {df[rocket_col].notna().sum()}")

df[rocket_col] = pd.to_numeric(
    df[rocket_col].str.replace(",", "", regex=False).str.strip(),
    errors="coerce",
)
print(f"Valid numeric values after: {df[rocket_col].notna().sum()}")
print(df[rocket_col].describe().round(2).to_string())

# ---------------------------------------------------------------------------
# 4. Company names
# ---------------------------------------------------------------------------
section("4. STRIP WHITESPACE FROM 'Company Name'")
df["Company Name"] = df["Company Name"].str.strip()
print(f"Unique companies: {df['Company Name'].nunique()}")

# ---------------------------------------------------------------------------
# Save
# ---------------------------------------------------------------------------
section("RESULT")
print(df.dtypes.to_string())
df.to_csv(CLEAN_PATH, index=False)
print(f"\nSaved {len(df):,} rows to {CLEAN_PATH}")
