# Global Space Missions Analysis (1957–2020)

Exploratory data analysis of global space missions (1957–2020): cleaning, feature engineering, and trend analysis of 4,300+ launches in Python/pandas.

## Dataset

[All Space Missions from 1957](https://www.kaggle.com/datasets/agirlcoding/all-space-missions-from-1957) (Kaggle, scraped from nextspaceflight.com). 4,324 launches, 9 columns, 56 companies and agencies, from Sputnik 1 (Oct 1957) to Aug 2020. See [`data/README.md`](data/README.md) for how to get the file.

## Key findings

1. **Reliability was learned fast, then levelled off.** Success rate went from 31% in the 1950s to 79% in the 1960s. Since the 1970s every decade has been between 91% and 94%. Space Race era (1957–1991): 87.7%. Modern era (1992–2020): 92.7%.
2. **The Soviet programme dominated launch volume.** RVSN USSR alone made 1,777 launches, more than the next six providers combined. Including Baikonur, the USSR/Russia launched 2,099 times vs 1,351 for the USA.
3. **Launch activity peaked in 1971** (119 launches), fell to 37 in 2005, and recovered to 117 in 2018.
4. **Leadership has shifted to China and commercial providers.** RVSN USSR was the busiest provider every decade from the 1960s to the 1980s. CASC (China) led the 2010s, and CASC and SpaceX led 2020.
5. **Modern providers are the most reliable.** ULA has 99.3% across 140 launches. Early US military programmes are lowest (US Air Force 80.1%).
6. **New providers start rough and improve.** SpaceX was at 40% after 5 launches, 80% after 20, and 88% after 50. ISRO and CASC follow a similar curve.
7. **Cost data is thin and recent.** Only 22% of launches have a price, 78% of those from 2000 onwards. Median price ranges from about $30M (CASC, ISRO, Kosmotras) to $450M (NASA, mostly the Space Shuttle).

## Progress

- [x] **Profile the raw data** (`01_profile_data.py`)
- [x] **Clean the data** (`02_clean_data.py`)
- [x] **Feature engineering** (`NASA_Mission_Analysis.ipynb`, Day 3)
- [x] **Exploratory analysis: who launches and how reliably** (Day 4)
- [x] **Exploratory analysis: trends over time, window functions, cost** (Day 5)
- [x] **Summary of findings** (Day 6)
- [ ] Limitations and final polish

## Profiling: what the raw data looks like

`01_profile_data.py` only reads the data; it doesn't change anything. Main things it found:

- **Launch cost is 77.7% missing**, and not at random: 89% missing for retired rockets vs 26% for active ones, so any cost analysis leans toward modern launches.
- The cost column is named `' Rocket'` (leading space) and stored as text with trailing spaces and thousands commas (`'5,000.0 '`).
- **Two date formats** in `Datum`: 126 rows have no time of day and need a fallback format.
- **One hidden duplicate** (a CASC Long March 2D launch, Nov 2008) that only shows up after dropping the two leftover `Unnamed` index columns.
- `Location` doesn't always end in a country (e.g. "Barents Sea", "Pacific Ocean", "New Mexico").

## Cleaning: what changed

`02_clean_data.py` fixes the issues above and saves `data/Space_Cleaned.csv`:

- Dropped the two `Unnamed` index columns, then removed the hidden duplicate: **4,324 -> 4,323 rows**.
- Parsed `Datum` into real datetimes (stripped `' UTC'`, then a date-only fallback): **126 unparsed dates -> 0**.
- Converted launch cost to numbers after removing commas and spaces: **963 valid values**, mean ~$154M, max $5,000M.
- Stripped whitespace from `Company Name` (56 companies, unchanged).

## Feature engineering

The analysis continues in `NASA_Mission_Analysis.ipynb` (Google Colab). It repeats the profiling and cleaning steps, then adds:

- `Year`, `Decade`, `Month` from the launch date
- `Success`: 1 if the mission fully succeeded, else 0 (partial and prelaunch failures count as failures), so the column's mean is the success rate
- `Country`: the launch-site country, with non-country locations (Barents Sea, Gran Canaria, ...) mapped using the company that launched from them
- `Rocket Name` and `Payload`, split from `Detail`
- `Era`: Space Race (1957–1991) vs Modern (1992–2020)

## How to run

```bash
pip install -r requirements.txt
python 01_profile_data.py                     # reads data/Space_Corrected.csv
python 01_profile_data.py path/to/file.csv    # or pass a path
python 02_clean_data.py                       # writes data/Space_Cleaned.csv
```

Or open `NASA_Mission_Analysis.ipynb` in Google Colab, choose **Runtime → Run all**, and upload `Space_Corrected.csv` when asked.
