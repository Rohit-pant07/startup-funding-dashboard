# Startup Funding in India

[Explore the live dashboard](https://rohit-pant-startup-funding.streamlit.app/) · [View the dataset](startup_cleaned.csv)

Which startups raised the most funding? Which investors appeared in the most rounds? This interactive Streamlit dashboard lets you compare those rankings and inspect the records behind them.

The dataset covers **2,818 funding rounds** across **2,296 startup names** from 3 April 2015 to 13 January 2020.

## Explore the dashboard

| View | What you can investigate |
| --- | --- |
| **Overview** | Compare monthly activity and rank startups, sectors, cities and round types by round count or reported funding. |
| **Startup** | Follow a company's funding over time, find its largest reported round and see which investors participated more than once. |
| **Investors** | Explore an investor's portfolio by company, sector, city and round type. |

All three views support year filtering and CSV export. For example, select **Startup → Swiggy → 2016** to inspect the three rounds that account for ₹470.25 crore in reported funding that year.

## Interpreting the data

- Each row represents one recorded funding round. The first and last years cover partial periods.
- Amounts are in ₹ crore. The dashboard treats 916 zero amounts as unreported. Those rounds count toward activity, while totals and averages use the 1,902 positive amounts.
- Investor charts show the full value of rounds an investor joined. Individual contributions are unknown, so adding values across investors can double-count shared rounds.
- Counts reflect names in the cleaned CSV. Spelling variations can separate records for the same company or investor.

## Run locally

Use Python 3.12 in a virtual environment.

```sh
git clone https://github.com/Rohit-pant07/startup-funding-dashboard.git
cd startup-funding-dashboard
python -m pip install -r requirements.txt
python -m streamlit run data.py
```

The dataset is included. No API keys are required.

## Project structure

- [data.py](data.py) builds the Streamlit interface and Altair charts.
- [funding.py](funding.py) prepares the data, matches investors and aggregates rounds with pandas.
- [test_dashboard.py](test_dashboard.py) checks calculations, filters and missing-data behavior.

Run the test suite with `python -m unittest -v test_dashboard`.
