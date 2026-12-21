# Bluestock Mutual Fund Analytics

End-to-end mutual fund analytics capstone covering data ingestion, cleaning, SQLite star-schema modeling, risk-adjusted performance scoring, exploratory analysis, advanced risk analytics, and Power BI reporting across 40 Indian mutual fund schemes (2022–2026).

## Project Progress (6-Day Roadmap)

- [x] **Day 1 — Setup & Ingestion:** Folders, `requirements.txt`, `scripts/data_ingestion.py`, `scripts/live_nav_fetch.py`, AMFI cross-validation.
- [x] **Day 2 — Cleaning, SQLite & Data Dictionary:** 10 cleaned CSVs in `data/processed/`, `sql/schema.sql`, `sql/queries.sql` (10 queries), `bluestock_mf.db` (11 tables), `data_dictionary.md`.
- [x] **Day 3 — Performance Analytics:** `notebooks/Performance_Analytics.ipynb` (executed), `data/processed/alpha_beta.csv`, `data/processed/fund_scorecard.csv`, `reports/benchmark_comparison.png`.
- [ ] **Day 4 — EDA & Visualization:** `notebooks/EDA_Analysis.ipynb` (15+ charts), exported PNGs, 10 Markdown findings.
- [ ] **Day 5 — Advanced Analytics:** `notebooks/Advanced_Analytics.ipynb`, `var_cvar_report.csv`, `recommender.py`, `rolling_sharpe_chart.png`.
- [ ] **Day 6 — Power BI Dashboard:** `bluestock_mf_dashboard.pbix`, `Dashboard.pdf`, 4 page PNG screenshots.

## Repository Structure

```text
Bluestock_mf_capstone/
├── data/
│   ├── raw/                     # 10 numbered source CSVs + 6 live mfapi.in NAV CSVs
│   └── processed/               # 10 cleaned CSVs + alpha_beta.csv + fund_scorecard.csv
├── notebooks/
│   └── Performance_Analytics.ipynb
├── scripts/
│   ├── data_ingestion.py        # Inspects all 10 raw CSVs & validates AMFI coverage
│   ├── live_nav_fetch.py        # Fetches live NAV JSON from api.mfapi.in
│   ├── data_cleaning.py         # Cleans raw CSVs into data/processed/
│   └── load_db.py               # Builds & loads bluestock_mf.db from sql/schema.sql
├── sql/
│   ├── schema.sql               # Star schema (6 core + 5 supporting tables)
│   └── queries.sql              # 10 analytical SQL queries
├── reports/
│   ├── benchmark_comparison.png # Top 5 scorecard funds vs NIFTY 50 & NIFTY 100 (3Y)
│   └── progress_log.md          # Milestone summary & data quality notes
├── dashboard/                   # Reserved for Day 6 Power BI deliverables (.gitkeep)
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

# 4. Day 3 — Execute Performance Analytics notebook
jupyter nbconvert --to notebook --execute --inplace notebooks/Performance_Analytics.ipynb
```

## Key Data Notes

- **Dataset scope:** 40 schemes across 10 fund houses, 1,150 business days (`2022-01-03` to `2026-05-29`), 32,778 investor transactions (`2024-01-01` to `2025-05-30`), 322 equity portfolio holdings (34 funds; 6 debt/liquid/gilt funds excluded), and 7 benchmark indices.
- **5Y CAGR:** `nav_history.csv` spans ~4.40 years, so `cagr_5y_pct` is left as `NaN` in `fund_scorecard.csv`; `cagr_full_pct` and `scheme_performance.return_5yr_pct` are retained alongside for reference.
- **NAV vs. benchmark correlation:** Daily return correlations across all 40 funds × 7 benchmarks fall in `[-0.063, +0.069]`, indicating the synthetic NAV and benchmark series were generated independently (`beta` ≈ `0`, `R² <= 0.003`).
- **Live API scheme codes:** On `api.mfapi.in`, 5 of the 6 fetched codes (`125497`, `119551`, `120503`, `119092`, `120841`) resolve to different schemes than the original prompt labels; only `118632` matches Nippon India Large Cap Direct.
- **SQLite schema count:** `bluestock_mf.db` contains 11 tables (6 core star-schema tables + 5 supporting fact tables for full 10-CSV parity). `data_dictionary.md` documents the difference versus the 8 tables referenced in the Day 6 outline.
