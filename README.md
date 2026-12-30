# Bluestock Mutual Fund Analytics

End-to-end mutual fund analytics capstone covering data ingestion, cleaning, SQLite star-schema modeling, risk-adjusted performance scoring, exploratory analysis, advanced risk analytics, and Power BI reporting across 40 Indian mutual fund schemes (2022–2026).

## Project Progress (6-Day Roadmap)

| Day | Date | Status | Milestone & Deliverables |
| --- | --- | --- | --- |
| **Day 1** | `19 Dec 2026` | Done | Setup & Data Ingestion — folders, `requirements.txt`, `scripts/data_ingestion.py`, `scripts/live_nav_fetch.py`, AMFI cross-validation. |
| **Day 2** | `22 Dec 2026` | Done | Data Cleaning, SQLite Star Schema & Data Dictionary — 10 cleaned CSVs in `data/processed/`, `sql/schema.sql`, `sql/queries.sql` (10 queries), `bluestock_mf.db` (11 tables), `data_dictionary.md`. |
| **Day 3** | `23 Dec 2026` | Done | Performance Analytics & Fund Scorecard — `notebooks/Performance_Analytics.ipynb` (executed), `data/processed/alpha_beta.csv`, `data/processed/fund_scorecard.csv`, `reports/benchmark_comparison.png`. |
| **Day 4** | `24 Dec 2026` | Done | Exploratory Data Analysis (EDA) & Charts — `notebooks/EDA_Analysis.ipynb` (executed, 15 PNGs in `reports/` + 2 interactive Plotly views, 10 Markdown findings). |
| **Day 5** | `28 Dec 2026` | Done | Advanced Analytics, Cohorts & Recommender — `notebooks/Advanced_Analytics.ipynb` (executed), `data/processed/var_cvar_report.csv`, `scripts/recommender.py`, `reports/rolling_sharpe_chart.png`. |
| **Day 6** | `30 Dec 2026` | In Progress | Power BI Dashboard (D5) — theme (`bluestock_theme.json`), DAX (`dax_measures.md`), and build guide (`day6_build_guide.md`) ready; `.pbix`, `Dashboard.pdf`, and 4 page PNGs pending Power BI Desktop export. |

## Rubric Status (D1–D7, Updated `30 Dec 2026`)

| ID | Deliverable | Format | Weight | Status | Location / Notes |
| :--- | :--- | :--- | ---: | :--- | :--- |
| **D1** | ETL pipeline script | `.py` | 15% | Done | `scripts/data_ingestion.py`, `live_nav_fetch.py`, `data_cleaning.py` (CWD-independent `pathlib` paths, `freq='B'` holiday `ffill`) |
| **D2** | SQLite database | `.db` | 10% | Done | `sql/schema.sql`, `sql/queries.sql` (10 queries), `scripts/load_db.py` (rebuilds local gitignored `bluestock_mf.db`, 11 tables / 88,830 rows) |
| **D3** | EDA notebook | `.ipynb` | 15% | Done | `notebooks/EDA_Analysis.ipynb` (15 PNGs in `reports/` + 2 Plotly views, 10 Markdown findings) |
| **D4** | Performance metrics | `.ipynb` + CSVs | 15% | Done | `notebooks/Performance_Analytics.ipynb` (CAGR updated to `252 / n_trading_days`), `alpha_beta.csv`, `fund_scorecard.csv`, `benchmark_comparison.png` |
| **D5** | Interactive dashboard | `.pbix` | 20% | In Progress | `dashboard/` ready (`bluestock_theme.json`, `dax_measures.md`, `day6_build_guide.md`); GUI export of `.pbix` / PDF / 4 PNGs remaining |
| **D6** | Advanced analytics | `.ipynb` | 10% | Done | `notebooks/Advanced_Analytics.ipynb`, `var_cvar_report.csv`, `scripts/recommender.py`, `rolling_sharpe_chart.png` |
| **D7** | Final report + slides | `.pdf` + `.pptx` | 15% | Upcoming | Not started |

## Bonus Challenges (Optional, +10 Marks Each)

- **B1** — Cron job for weekday 8 PM `mfapi.in` fetch *(fastest quick win via Task Scheduler / GitHub Actions)*
- **B2** — Streamlit web app alternative to Power BI *(strong interactive demo fallback)*
- **B3** — 5-year Monte Carlo NAV simulation
- **B4** — Markowitz Efficient Frontier (5 funds)
- **B5** — Automated weekly HTML email report

## Repository Structure

```text
Bluestock_mf_capstone/
├── data/
│   ├── raw/                     # 10 numbered source CSVs + 6 live mfapi.in NAV CSVs
│   └── processed/               # 10 cleaned CSVs + alpha_beta, fund_scorecard, var_cvar_report
├── notebooks/
│   ├── Performance_Analytics.ipynb
│   ├── EDA_Analysis.ipynb
│   └── Advanced_Analytics.ipynb
├── scripts/
│   ├── data_ingestion.py        # Inspects all 10 raw CSVs & validates AMFI coverage
│   ├── live_nav_fetch.py        # Fetches live NAV JSON from api.mfapi.in
│   ├── data_cleaning.py         # Cleans raw CSVs into data/processed/
│   ├── load_db.py               # Builds & loads bluestock_mf.db from sql/schema.sql
│   └── recommender.py           # CLI fund recommender by risk appetite (Low/Moderate/High)
├── sql/
│   ├── schema.sql               # Star schema (6 core + 5 supporting tables)
│   └── queries.sql              # 10 analytical SQL queries
├── reports/
│   ├── benchmark_comparison.png # Top 5 scorecard funds vs NIFTY 50 & NIFTY 100 (3Y)
│   └── progress_log.md          # Milestone summary & data quality notes
├── dashboard/                   # Day 6 Power BI theme, DAX measures & build guide (.pbix/PNGs pending)
├── data_dictionary.md           # Table, column, and derived output definitions
├── requirements.txt             # Core Python dependencies
└── bluestock_mf.db              # Local SQLite database (gitignored; rebuild via load_db.py)
```

## Quick Run

```powershell
# 1. Environment setup (Windows PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 2. Day 1 — Audit raw CSVs & refresh live mfapi.in NAV snapshots
python scripts/data_ingestion.py
python scripts/live_nav_fetch.py

# 3. Day 2 — Clean datasets & build SQLite database
python scripts/data_cleaning.py
python scripts/load_db.py

# 4. Day 3–5 — Execute notebooks & run recommender CLI
jupyter nbconvert --to notebook --execute --inplace notebooks/Performance_Analytics.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/EDA_Analysis.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/Advanced_Analytics.ipynb
python scripts/recommender.py High
```

## Key Data Notes

- **Dataset scope:** 40 schemes across 10 fund houses, 1,150 business days (`2022-01-03` to `2026-05-29`), 32,778 investor transactions (`2024-01-01` to `2025-05-30`), 322 equity portfolio holdings (34 funds; 6 debt/liquid/gilt funds excluded), and 7 benchmark indices.
- **5Y CAGR:** `nav_history.csv` spans ~4.40 years, so `cagr_5y_pct` is left as `NaN` in `fund_scorecard.csv`; `cagr_full_pct` and `scheme_performance.return_5yr_pct` are retained alongside for reference.
- **NAV vs. benchmark correlation:** Daily return correlations across all 40 funds × 7 benchmarks fall in `[-0.063, +0.069]`, indicating the synthetic NAV and benchmark series were generated independently (`beta` ≈ `0`, `R² <= 0.003`).
- **Live API scheme codes:** On `api.mfapi.in`, 5 of the 6 fetched codes (`125497`, `119551`, `120503`, `119092`, `120841`) resolve to different schemes than the original prompt labels; only `118632` matches Nippon India Large Cap Direct.
- **SQLite schema count:** `bluestock_mf.db` contains 11 tables (6 core star-schema tables + 5 supporting fact tables for full 10-CSV parity). `data_dictionary.md` documents the difference versus the 8 tables referenced in the Day 6 outline.
