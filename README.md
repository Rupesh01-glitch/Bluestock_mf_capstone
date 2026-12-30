# Bluestock Mutual Fund Analytics Capstone (`v1.0`)

End-to-end mutual fund analytics project for the **Bluestock Fintech** internship (Project Manager: `yashkale`; Author: **Rupesh Singh**, B.Tech CSE). Covers automated ETL, SQLite star-schema modeling, exploratory analysis, risk-adjusted performance scoring, historical VaR/CVaR, cohort & SIP continuity analytics, a CLI fund recommender, Power BI handoff assets, an 18-page PDF report, and a 12-slide presentation across 40 Indian mutual fund schemes (2022–2026).

## Roadmap & Milestones

| Day | Date | Status | Milestone & Deliverables |
| --- | --- | --- | --- |
| **Day 1** | `19 Dec 2026` | Done | Setup & Data Ingestion — folders, `requirements.txt`, `scripts/data_ingestion.py`, `scripts/live_nav_fetch.py`, AMFI validation, 16 raw CSVs in `data/raw/`. |
| **Day 2** | `22 Dec 2026` | Done | Cleaning, SQLite Star Schema & Dictionary — 10 cleaned CSVs in `data/processed/`, `sql/schema.sql`, `sql/queries.sql` (10 queries), `bluestock_mf.db` (11 tables, gitignored), `data_dictionary.md`. |
| **Day 3** | `23 Dec 2026` | Done | Performance Analytics & Scorecard — `notebooks/Performance_Analytics.ipynb` (`252 / n_trading_days` CAGR), `alpha_beta.csv`, `fund_scorecard.csv`, `reports/benchmark_comparison.png`. |
| **Day 4** | `24 Dec 2026` | Done | Exploratory Data Analysis — `notebooks/EDA_Analysis.ipynb` (15 PNGs in `reports/` + 2 interactive Plotly views, 10 Markdown findings). |
| **Day 5** | `28 Dec 2026` | Done | Advanced Analytics, Cohorts & Recommender — `notebooks/Advanced_Analytics.ipynb`, `var_cvar_report.csv`, `scripts/recommender.py`, `reports/rolling_sharpe_chart.png`. |
| **Day 6** | `30 Dec 2026` | In Progress | Power BI Dashboard (D5) — `dashboard/bluestock_theme.json`, `dax_measures.md`, `day6_build_guide.md` ready; `.pbix`, `Dashboard.pdf`, and 4 GUI PNGs pending Power BI Desktop export. |
| **Day 7** | `30 Dec 2026` | Done | Final Release (D7) — `run_pipeline.py`, `reports/Final_Report.pdf` (18 pages), `reports/Bluestock_MF_Presentation.pptx` (12 slides), tagged `v1.0`. |

## Rubric Status (D1–D7)

| ID | Deliverable | Weight | Status | Notes |
| :--- | :--- | ---: | :--- | :--- |
| **D1** | ETL pipeline (`run_pipeline.py`, `scripts/*.py`) | 15% | Done | CWD-independent `pathlib` paths, `freq='B'` holiday `ffill` |
| **D2** | SQLite DB (`sql/schema.sql`, `queries.sql`) | 10% | Done | 11 tables / 88,830 rows local (`*.db` gitignored) |
| **D3** | EDA notebook (`EDA_Analysis.ipynb`) | 15% | Done | 15 PNGs + 2 Plotly views + 10 findings |
| **D4** | Performance metrics (`Performance_Analytics.ipynb`) | 15% | Done | `252 / n_trading_days` CAGR, Sharpe/Sortino, OLS Alpha/Beta |
| **D5** | Interactive dashboard (`dashboard/`) | 20% | In Progress | Theme, DAX & build guide ready; GUI exports pending |
| **D6** | Advanced analytics (`Advanced_Analytics.ipynb`) | 10% | Done | 95% VaR/CVaR, cohorts, SIP continuity, HHI, `recommender.py` |
| **D7** | Final report + slides (`reports/`) | 15% | Done | `Final_Report.pdf` (18 pages) + `Bluestock_MF_Presentation.pptx` (12 slides) |

## Repository Structure

```text
Bluestock_mf_capstone/
├── run_pipeline.py              # Master ETL runner (--skip-fetch | --db-only)
├── data/
│   ├── raw/                     # 10 numbered source CSVs + 6 live mfapi.in NAV CSVs
│   └── processed/               # 10 cleaned CSVs + alpha_beta, fund_scorecard, var_cvar_report
├── scripts/
│   ├── data_ingestion.py        # Audits raw CSVs & validates AMFI coverage
│   ├── live_nav_fetch.py        # Fetches live NAV JSON from api.mfapi.in
│   ├── data_cleaning.py         # Cleans CSVs into data/processed/
│   ├── load_db.py               # Builds & verifies bluestock_mf.db (11 tables)
│   └── recommender.py           # CLI fund recommender (Low / Moderate / High)
├── sql/
│   ├── schema.sql               # SQLite star schema (6 core + 5 supporting tables)
│   └── queries.sql              # 10 analytical SQL queries
├── notebooks/
│   ├── Performance_Analytics.ipynb
│   ├── EDA_Analysis.ipynb
│   └── Advanced_Analytics.ipynb
├── dashboard/
│   ├── bluestock_theme.json     # Power BI color theme JSON
│   ├── dax_measures.md          # DAX measures (explicit Cr / Lakh Cr units)
│   └── day6_build_guide.md      # Click-by-click Power BI Desktop guide
├── reports/
│   ├── Final_Report.pdf         # 18-page polished final capstone report
│   ├── Bluestock_MF_Presentation.pptx  # 12-slide widescreen presentation
│   ├── *.png                    # 17 exported analytical charts
│   └── progress_log.md          # Milestone summary & data quality notes
├── data_dictionary.md           # Full schema & derived output dictionary
└── requirements.txt             # Core Python dependencies
```

## Setup & Quick Run

```powershell
# 1. Create virtual environment & install dependencies
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 2. Run master ETL pipeline
python run_pipeline.py                 # Full run (includes live mfapi.in fetch)
python run_pipeline.py --skip-fetch    # Offline run using existing raw CSVs
python run_pipeline.py --db-only       # Rebuild local bluestock_mf.db only

# 3. Execute notebooks & recommender CLI
jupyter nbconvert --to notebook --execute --inplace notebooks/Performance_Analytics.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/EDA_Analysis.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/Advanced_Analytics.ipynb
python scripts/recommender.py High
```

## Dashboard (Power BI Desktop)

1. Open Power BI Desktop and follow [dashboard/day6_build_guide.md](dashboard/day6_build_guide.md).
2. Import `data/processed/*.csv` (*Data Type Detection: Based on entire dataset*), create `Dim_Date` & relationships, load `dashboard/bluestock_theme.json`, and paste measures from `dashboard/dax_measures.md`.
3. Export `dashboard/bluestock_mf_dashboard.pbix`, `reports/Dashboard.pdf`, and the 4 page screenshots (`page1_industry_overview.png`–`page4_sip_market_trends.png`).
4. **Published URL:** _Pending Power BI Service / Tableau Public upload (`<add URL after publishing>`)._

## Key Datasets & Data Notes

- **Core datasets (10 CSVs):** `fund_master` (40 schemes), `nav_history` (46,000 rows, 1,150 business days `2022-01-03` to `2026-05-29`), `aum_by_fund_house` (90 rows), `monthly_sip_inflows` (48 rows), `category_inflows` (144 rows), `industry_folio_count` (21 rows), `scheme_performance` (40 rows), `investor_transactions` (32,778 rows, 5,000 investors, `2024-01-01` to `2025-05-30`), `portfolio_holdings` (322 rows, 34 equity funds), and `benchmark_indices` (8,050 rows, 7 indices). See [data_dictionary.md](data_dictionary.md) for full column specs.
- **Derived outputs (3 CSVs):** `alpha_beta.csv`, `fund_scorecard.csv`, and `var_cvar_report.csv`.
- **Important caveats:** NAV and benchmark daily returns are effectively uncorrelated (`[-0.063, +0.069]`, OLS `R² ≤ 0.003`); NAV history covers ~4.40 years so exact 5Y CAGR is `NaN`; 5 of 6 live `api.mfapi.in` codes map to different real-world schemes than prompt labels; `*.db` stays gitignored locally.

## Optional Bonus Roadmap (+10 Marks Each)

- **B1:** Weekday 8 PM cron job (GitHub Actions / Task Scheduler) running `scripts/live_nav_fetch.py`
- **B2:** Lightweight Streamlit web app over `data/processed/`
- **B3:** 5-year Monte Carlo NAV simulation
- **B4:** Markowitz Efficient Frontier (5 funds)
- **B5:** Automated weekly HTML email report
