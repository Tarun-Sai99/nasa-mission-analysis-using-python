# Global Space Missions Analysis (1957–2020)

Exploratory data analysis of **4,323 orbital launch attempts** by 56 companies and agencies, from Sputnik 1 (October 1957) to August 2020. It covers data profiling, cleaning, feature engineering, and trend analysis with window functions, in Python (pandas, matplotlib, seaborn).

**Questions answered:** How has launch activity changed since 1957? Who launches the most, and who is most reliable? How quickly do new launch providers become reliable? What do launches cost?

![Launch success rate over time](images/07_rolling_success_rate.png)

## Key findings

1. **Reliability was learned fast, then levelled off.** Success rate went from 31% in the 1950s to 79% in the 1960s. Since the 1970s every decade has been between 91% and 94%. Space Race era (1957–1991): 87.7%. Modern era (1992–2020): 92.7%.
2. **The Soviet programme dominated launch volume.** RVSN USSR alone made 1,777 launches, more than the next six providers combined. Including Baikonur, the USSR/Russia launched 2,099 times vs 1,351 for the USA.
3. **Launch activity peaked in 1971** (119 launches), fell to 37 in 2005, and recovered to 117 in 2018.
4. **Leadership has shifted to China and commercial providers.** RVSN USSR was the busiest provider every decade from the 1960s to the 1980s. CASC (China) led the 2010s, and CASC and SpaceX led 2020.
5. **Modern providers are the most reliable.** ULA has 99.3% across 140 launches. Early US military programmes are lowest (US Air Force 80.1%).
6. **New providers start rough and improve.** SpaceX was at 40% after 5 launches, 80% after 20, and 88% after 50. ISRO and CASC follow a similar curve.
7. **Cost data is thin and recent.** Only 22% of launches have a price, 78% of those from 2000 onwards. Median price ranges from about $30M (CASC, ISRO, Kosmotras) to $450M (NASA, mostly the Space Shuttle).

## Charts

| | |
|---|---|
| ![Launches per year](images/01_launches_per_year.png) | ![Cumulative launches by programme](images/06_cumulative_launches.png) |
| ![Success rate by company](images/04_success_by_company.png) | ![Learning curves](images/08_learning_curves.png) |
| ![Top providers](images/02_top_companies.png) | ![Median cost by company](images/09_cost_by_company.png) |

All 10 charts are in [`images/`](images/).

## Dataset

[All Space Missions from 1957](https://www.kaggle.com/datasets/agirlcoding/all-space-missions-from-1957) (Kaggle, scraped from nextspaceflight.com). 4,324 rows and 9 columns: company, location, date, rocket and payload, rocket status, launch cost, and mission outcome. The raw file is not committed. See [`data/README.md`](data/README.md) for how to get it.

## Approach

| Step | What was done | Where |
|---|---|---|
| 1. Profile | Shape, types, missing values, hidden duplicates, date formats | `01_profile_data.py`, notebook Day 1 |
| 2. Clean | Dropped index columns and 1 duplicate, parsed 2 date formats, converted cost text to numbers | `02_clean_data.py`, notebook Day 2 |
| 3. Features | Year/decade, 0/1 success flag, launch-site country, rocket/payload, era | notebook Day 3 |
| 4. EDA: reliability | Launch volume and success rate by decade, company, rocket and country | notebook Day 4 |
| 5. EDA: trends | Window functions (`cumsum`, `rolling`, `expanding`, `rank` within groups) and cost analysis | notebook Day 5 |
| 6. Findings | Written summary of results, limitations and next steps | notebook Days 6–7 |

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

## Cleaning: what changed

- Dropped the two `Unnamed` index columns, then removed the hidden duplicate: **4,324 → 4,323 rows**.
- Parsed `Datum` into real datetimes (stripped `' UTC'`, then a date-only fallback): **126 unparsed dates → 0**.
- Converted launch cost to numbers after removing commas and spaces: **963 valid values**, median $62M, max $5,000M.
- Stripped whitespace from `Company Name` (56 companies, unchanged).

## Feature engineering

New columns added in the notebook:

- `Year`, `Decade`, `Month` from the launch date
- `Success`: 1 if the mission fully succeeded, else 0 (partial and prelaunch failures count as failures), so the column's mean is the success rate
- `Country`: the launch-site country, with non-country locations (Barents Sea, Gran Canaria, ...) mapped using the company that launched from them
- `Rocket Name` and `Payload`, split from `Detail`
- `Era`: Space Race (1957–1991) vs Modern (1992–2020)

## Limitations

- **Cost is 77.7% missing, and not at random.** It's mostly missing for older rockets, so cost results describe recent, publicly priced launches only.
- **Success is strict.** Partial failures count as failures.
- **Country means launch-site country**, not the operator's nationality. Baikonur launches show as Kazakhstan, and Arianespace launches from French Guiana show as France.
- **2020 is a partial year** (January to August).
- **Company names reflect the organisation at the time.** RVSN USSR, VKS RF and Roscosmos are one continuous programme but are kept separate.

## Project structure

```
.
├── NASA_Mission_Analysis.ipynb   # full analysis (Colab): Days 1–7
├── 01_profile_data.py            # standalone profiling script
├── 02_clean_data.py              # standalone cleaning script
├── images/                       # charts saved by the notebook
├── data/README.md                # where to download the dataset
└── requirements.txt
```

## How to run

**Notebook (recommended):** open `NASA_Mission_Analysis.ipynb` in [Google Colab](https://colab.research.google.com/), choose **Runtime → Run all**, and upload `Space_Corrected.csv` when the first cell asks.

**Scripts:**

```bash
pip install -r requirements.txt
python 01_profile_data.py      # reads data/Space_Corrected.csv
python 02_clean_data.py        # writes data/Space_Cleaned.csv
```
