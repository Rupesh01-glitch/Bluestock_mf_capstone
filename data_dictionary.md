# Bluestock Mutual Fund Analytics — Data Dictionary

## Architecture & Source Mapping

The `data/raw/` directory contains 10 numbered capstone CSV files (prefixed with ingestion timestamps/IDs) plus 6 live NAV CSVs fetched from `https://api.mfapi.in/mf/{code}`. All 10 capstone datasets are cleaned into `data/processed/` and loaded into `bluestock_mf.db` under a SQLite star schema:

- **Core star schema (6 tables):** `dim_fund`, `dim_date`, `fact_nav`, `fact_transactions`, `fact_performance`, `fact_aum`
- **Supporting fact tables (5 tables):** `fact_sip_inflows`, `fact_category_inflows`, `fact_industry_folios`, `fact_portfolio_holdings`, `fact_benchmark_indices` (included so all 10 cleaned CSVs have 1:1 row-count parity in SQLite; note that the Day 6 Power BI note mentions 8 tables, whereas the full source set comprises 10 CSVs / 11 SQLite tables including `dim_date`).

---

## Tables & Columns

### 1. `dim_fund` (`data/processed/fund_master.csv` ← `01_fund_master.csv`)
- **Rows:** 40 | **Primary Key:** `amfi_code`
- **Notes:** 10 fund houses, 2 categories (`Equity`, `Debt`), 12 sub-categories (note both `Index` and `Index/ETF` exist). `expense_ratio_pct` is stored in percentage points (`0.55` to `1.64`).

| Column | Type | Definition |
| --- | --- | --- |
| `amfi_code` | INTEGER (PK) | 6-digit AMFI scheme code |
| `fund_house` | TEXT | Asset Management Company (AMC) name |
| `scheme_name` | TEXT | Full mutual fund scheme name |
| `category` | TEXT | Broad asset class (`Equity`, `Debt`) |
| `sub_category` | TEXT | SEBI sub-category (`Large Cap`, `Mid Cap`, `Small Cap`, `Flexi Cap`, `ELSS`, `Liquid`, `Gilt`, etc.) |
| `plan` | TEXT | Plan type (`Direct`, `Regular`) |
| `launch_date` | TEXT | Scheme inception date (`YYYY-MM-DD`) |
| `benchmark` | TEXT | Official benchmark index label (e.g., `NIFTY 100 TRI`) |
| `expense_ratio_pct` | REAL | Total Expense Ratio in % (`0.55`–`1.64`) |
| `exit_load_pct` | REAL | Applicable exit load in % |
| `min_sip_amount` | INTEGER | Minimum SIP installment in INR |
| `min_lumpsum_amount` | INTEGER | Minimum lumpsum investment in INR |
| `fund_manager` | TEXT | Primary fund manager |
| `risk_category` | TEXT | SEBI riskometer grade (`Low` to `Very High`) |
| `sebi_category_code` | TEXT | Internal/SEBI category code |

### 2. `dim_date` (Generated from all date-keyed tables)
- **Primary Key:** `date`
- **Notes:** Covers the union of all distinct `YYYY-MM-DD` dates across `fact_nav`, `fact_transactions`, `fact_aum`, `fact_portfolio_holdings`, and `fact_benchmark_indices` (including weekend reporting dates such as `2023-09-30` in `fact_aum`).

| Column | Type | Definition |
| --- | --- | --- |
| `date` | TEXT (PK) | Calendar date (`YYYY-MM-DD`) |
| `year` | INTEGER | Calendar year |
| `quarter` | INTEGER | Calendar quarter (1–4) |
| `month` | INTEGER | Calendar month (1–12) |
| `year_month` | TEXT | Year-month key (`YYYY-MM`) |
| `day_of_week` | TEXT | Day name (Monday–Sunday) |
| `is_weekend` | INTEGER | `1` for Saturday/Sunday, else `0` |

### 3. `fact_nav` (`data/processed/nav_history.csv` ← `02_nav_history.csv`)
- **Rows:** 46,000 (40 funds × 1,150 business days) | **PK:** `(amfi_code, date)` | **FKs:** `amfi_code -> dim_fund`, `date -> dim_date`
- **Notes:** Cleaned via date parsing, sorting by `amfi_code, date`, business-day holiday forward-fill (`freq='B'`), deduplication, and `nav > 0` check. Kept on the 1,150-business-day grid (`2022-01-03` to `2026-05-29`) rather than expanding weekends so daily return volatility aligns with `benchmark_indices.csv`.

| Column | Type | Definition |
| --- | --- | --- |
| `amfi_code` | INTEGER (PK, FK) | AMFI scheme code |
| `date` | TEXT (PK, FK) | Trading date (`YYYY-MM-DD`) |
| `nav` | REAL | Net Asset Value per unit in INR (`> 0`) |

### 4. `fact_transactions` (`data/processed/investor_transactions.csv` ← `08_investor_transactions.csv`)
- **Rows:** 32,778 | **PK:** `transaction_id` | **FKs:** `amfi_code -> dim_fund`, `transaction_date -> dim_date`
- **Notes:** 5,000 unique investors across 12 states (`2024-01-01` to `2025-05-30`). Standardized `transaction_type` (`SIP`, `Lumpsum`, `Redemption`), validated `amount_inr > 0`, and checked `kyc_status` (`Verified`, `Pending`).

| Column | Type | Definition |
| --- | --- | --- |
| `transaction_id` | INTEGER (PK) | Surrogate auto-increment transaction key |
| `investor_id` | TEXT | Unique investor identifier (`INV...`) |
| `transaction_date` | TEXT (FK) | Transaction date (`YYYY-MM-DD`) |
| `amfi_code` | INTEGER (FK) | Target AMFI scheme code |
| `transaction_type` | TEXT | `SIP`, `Lumpsum`, or `Redemption` |
| `amount_inr` | INTEGER | Transaction value in INR (`> 0`) |
| `state` | TEXT | Investor state |
| `city` | TEXT | Investor city |
| `city_tier` | TEXT | AMFI city classification (`T30`, `B30`) |
| `age_group` | TEXT | Investor age bracket (`18-25`, `26-35`, `36-45`, `46-55`, `56+`) |
| `gender` | TEXT | Investor gender (`Male`, `Female`) |
| `annual_income_lakh` | REAL | Reported annual income (INR Lakhs) |
| `payment_mode` | TEXT | Payment channel (`UPI`, `Net Banking`, `Mandate`, `Cheque`) |
| `kyc_status` | TEXT | KYC verification state (`Verified`, `Pending`) |

### 5. `fact_performance` (`data/processed/scheme_performance.csv` ← `07_scheme_performance.csv`)
- **Rows:** 40 | **PK:** `amfi_code` | **FK:** `amfi_code -> dim_fund`
- **Notes:** `expense_ratio_pct` is stored in percentage points (`0.55`–`1.64`, all within `[0.1, 2.5]`). Three Liquid funds (`120507`, `120844`, `101208`) show high Sharpe ratios (`5.14`–`7.68`) due to low annualized volatility (`0.5%`).

| Column | Type | Definition |
| --- | --- | --- |
| `amfi_code` | INTEGER (PK, FK) | AMFI scheme code |
| `scheme_name` | TEXT | Scheme name |
| `fund_house` | TEXT | AMC name |
| `category` | TEXT | Scheme sub-category label |
| `plan` | TEXT | `Direct` or `Regular` |
| `return_1yr_pct` | REAL | 1-year annualized return (%) |
| `return_3yr_pct` | REAL | 3-year annualized CAGR (%) |
| `return_5yr_pct` | REAL | 5-year annualized CAGR (%) |
| `benchmark_3yr_pct` | REAL | 3-year benchmark return (%) |
| `alpha` | REAL | Jensen's Alpha vs benchmark |
| `beta` | REAL | Portfolio Beta vs benchmark |
| `sharpe_ratio` | REAL | Risk-adjusted return (Sharpe) |
| `sortino_ratio` | REAL | Downside-risk-adjusted return (Sortino) |
| `std_dev_ann_pct` | REAL | Annualized standard deviation (%) |
| `max_drawdown_pct` | REAL | Maximum peak-to-trough drawdown (%) |
| `aum_crore` | INTEGER | Scheme Assets Under Management (INR Crore) |
| `expense_ratio_pct` | REAL | Total Expense Ratio (%) |
| `morningstar_rating` | INTEGER | Rating (3–5) |
| `risk_grade` | TEXT | Risk grade (`Low` to `Very High`) |

### 6. `fact_aum` (`data/processed/aum_by_fund_house.csv` ← `03_aum_by_fund_house.csv`)
- **Rows:** 90 (10 fund houses × 9 reporting dates) | **PK:** `(date, fund_house)` | **FK:** `date -> dim_date`

| Column | Type | Definition |
| --- | --- | --- |
| `date` | TEXT (PK, FK) | Reporting quarter/period end date (`YYYY-MM-DD`) |
| `fund_house` | TEXT (PK) | AMC name |
| `aum_lakh_crore` | REAL | Total AMC AUM in INR Lakh Crore |
| `aum_crore` | INTEGER | Total AMC AUM in INR Crore |
| `num_schemes` | INTEGER | Number of active schemes at the AMC |

### 7. Supporting Fact Tables (5 additional processed CSVs)

- **`fact_sip_inflows`** (`monthly_sip_inflows.csv` ← `04_monthly_sip_inflows.csv`, 48 rows, PK `month`): Monthly industry SIP inflows (`sip_inflow_crore`), active SIP accounts (`active_sip_accounts_crore`), new SIP registrations (`new_sip_accounts_lakh`), SIP AUM (`sip_aum_lakh_crore`), and `yoy_growth_pct` (NULL for all 12 months of 2022 due to no 2021 baseline).
- **`fact_category_inflows`** (`category_inflows.csv` ← `05_category_inflows.csv`, 144 rows, PK `(month, category)`): Monthly net flows (`net_inflow_crore`) across 12 fund categories (`2024-04` to `2025-03`).
- **`fact_industry_folios`** (`industry_folio_count.csv` ← `06_industry_folio_count.csv`, 21 rows, PK `month`): Periodic industry folio counts in Crore (`total_folios_crore`, `equity_folios_crore`, `debt_folios_crore`, `hybrid_folios_crore`, `others_folios_crore`).
- **`fact_portfolio_holdings`** (`portfolio_holdings.csv` ← `09_portfolio_holdings.csv`, 322 rows, PK `(amfi_code, stock_symbol, portfolio_date)`, FKs `amfi_code -> dim_fund`, `portfolio_date -> dim_date`): Stock-level holdings (`stock_name`, `sector`, `weight_pct`, `market_value_cr`, `current_price_inr`). Covers 34 equity/index funds; the 6 Debt funds (`Gilt`, `Short Duration`, `Liquid`) are omitted.
- **`fact_benchmark_indices`** (`benchmark_indices.csv` ← `10_benchmark_indices.csv`, 8,050 rows, PK `(date, index_name)`, FK `date -> dim_date`): Daily close values (`close_value`) for 7 indices (`NIFTY50`, `NIFTY100`, `NIFTY_MIDCAP150`, `BSE_SMALLCAP`, `NIFTY500`, `CRISIL_LIQUID`, `CRISIL_GILT`) across 1,150 business days (`2022-01-03` to `2026-05-29`).

---

## Live API (`live_nav_fetch.py`) Source Note
Live JSON fetched from `https://api.mfapi.in/mf/{code}` for codes `125497`, `119551`, `120503`, `118632`, `119092`, `120841` is saved to `data/raw/live_nav_{code}.csv` (tracked in Git as of `6afde25`). Note that on live AMFI (`mfapi.in`), 5 of the 6 codes (`125497`, `119551`, `120503`, `119092`, `120841`) map to different schemes than the labels listed in the project prompt (only `118632` matches Nippon India Large Cap Direct).

## Derived Day 3 Outputs (`data/processed/`)
- **`alpha_beta.csv`** (40 rows × 16 cols): OLS regression of daily returns on `NIFTY100` (`alpha_daily`, `alpha_annual`, `alpha_annual_pct`, `beta`, `r_squared`, `p_value`, `std_err`) plus full-window annualized tracking error vs `NIFTY100` and `NIFTY50`.
- **`fund_scorecard.csv`** (40 rows × 35 cols): Combined metrics (`cagr_1y_pct`, `cagr_3y_pct`, `cagr_full_pct`, `sharpe_ratio`, `sortino_ratio`, `alpha_annual_pct`, `beta`, `max_drawdown_pct`, `peak_date`, `trough_date`) and 0–100 composite `score` (`30% 3Y return + 25% Sharpe + 20% Alpha + 15% inverse expense ratio + 10% inverse max drawdown`).
