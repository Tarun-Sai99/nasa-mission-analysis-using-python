# Global Space Missions Analysis (1957–2020)

Exploratory data analysis of global space missions (1957–2020): cleaning, feature engineering, and trend analysis of 4,300+ launches in Python/pandas.

## Dataset

[All Space Missions from 1957](https://www.kaggle.com/datasets/agirlcoding/all-space-missions-from-1957) (Kaggle, scraped from nextspaceflight.com). 4,324 launches, 9 columns, 56 companies and agencies, from Sputnik 1 (Oct 1957) to Aug 2020. See [`data/README.md`](data/README.md) for how to get the file.

## Progress

- [x] **Profile the raw data** (`01_profile_data.py`)
- [ ] Clean the data
- [ ] Feature engineering
- [ ] Exploratory analysis and visualizations
- [ ] Summary of findings

## Profiling: what the raw data looks like

`01_profile_data.py` only reads the data; it doesn't change anything. Main things it found:

- **Launch cost is 77.7% missing**, and not at random: 89% missing for retired rockets vs 26% for active ones, so any cost analysis leans toward modern launches.
- The cost column is named `' Rocket'` (leading space) and stored as text with trailing spaces and thousands commas (`'5,000.0 '`).
- **Two date formats** in `Datum`: 126 rows have no time of day and need a fallback format.
- **One hidden duplicate** (a CASC Long March 2D launch, Nov 2008) that only shows up after dropping the two leftover `Unnamed` index columns.
- `Location` doesn't always end in a country (e.g. "Barents Sea", "Pacific Ocean", "New Mexico").

## How to run

```bash
pip install -r requirements.txt
python 01_profile_data.py                     # reads data/Space_Corrected.csv
python 01_profile_data.py path/to/file.csv    # or pass a path
```
