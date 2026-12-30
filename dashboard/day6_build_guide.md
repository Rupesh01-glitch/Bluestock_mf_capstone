# Day 6 — Power BI Desktop Build Guide (Deliverable D5)

Click-by-click setup from scratch to build `dashboard/bluestock_mf_dashboard.pbix`, export `reports/Dashboard.pdf`, and save 4 page PNG screenshots.

---

## 1. Load Data (`data/processed/`)

> **Dataset count note:** The project contains **10 source CSVs** (plus **3 derived CSVs**: `alpha_beta.csv`, `fund_scorecard.csv`, `var_cvar_report.csv`). Some earlier outlines mention 8 tables; load the needed CSVs directly from `data/processed/` so nothing is missing or fabricated.

1. Open Power BI Desktop → **Home → Get Data → Text/CSV** and import from `data/processed/` (in **Data Type Detection**, select **Based on entire dataset**):
   - Core: `fund_master.csv`, `nav_history.csv`, `aum_by_fund_house.csv`, `monthly_sip_inflows.csv`, `category_inflows.csv`, `industry_folio_count.csv`, `scheme_performance.csv`, `investor_transactions.csv`, `benchmark_indices.csv`.
   - Derived (recommended): `fund_scorecard.csv`, `var_cvar_report.csv`.
2. In **Model View**, add a shared date table (**Modeling → New table**):
   ```dax
   Dim_Date =
   ADDCOLUMNS(
       CALENDAR(DATE(2022, 1, 1), DATE(2026, 12, 31)),
       "Year", YEAR([Date]),
       "YearMonth", FORMAT([Date], "YYYY-MM"),
       "Month", FORMAT([Date], "MMM YYYY")
   )
   ```
   *(Mark as Date Table on `Dim_Date[Date]`.)*
3. Add a parsed `Date` column (`DATEVALUE([month] & "-01")`) in Power Query for `monthly_sip_inflows`, `category_inflows`, and `industry_folio_count` so they link cleanly to `Dim_Date[Date]`.
4. Verify **1-to-many** relationships:
   - `fund_master[amfi_code]` → `nav_history[amfi_code]`, `investor_transactions[amfi_code]`, `scheme_performance[amfi_code]` (1:1), `fund_scorecard[amfi_code]` (1:1), `var_cvar_report[amfi_code]` (1:1).
   - `Dim_Date[Date]` → `nav_history[date]`, `investor_transactions[transaction_date]`, `aum_by_fund_house[date]`, `benchmark_indices[date]`, and parsed `Date` on `monthly_sip_inflows`, `category_inflows`, `industry_folio_count`.
5. **View → Themes → Browse for themes** → import `dashboard/bluestock_theme.json`.
6. Create a blank `_Measures` table (**Enter data**) and paste the DAX measures from `dashboard/dax_measures.md`.

---

## 2. Build the 4 Report Pages (16:9 Canvas)

### Page 1 — Industry Overview
- **Header:** Title + Bluestock logo (top-left).
- **4 KPI Cards:** `[Total AMC AUM (Lakh Cr)]`, `[Latest SIP Inflow (Cr)]`, `[Latest Total Folios (Cr)]`, `[Active Schemes]`.
- **Line Chart:** `aum_by_fund_house[date]` (X) vs `SUM(aum_lakh_crore)` (Y), 2022–2025 trend.
- **Clustered Bar Chart:** `aum_by_fund_house[fund_house]` vs `[Total AMC AUM (Lakh Cr)]` (sorted desc; SBI at `₹12.50L Cr`).
- **Slicers (2):** `aum_by_fund_house[fund_house]`, `Dim_Date[YearMonth]` (dropdown/between).

### Page 2 — Fund Performance
- **Scatter Chart (Risk-Return):** X = `fund_scorecard[ann_vol_pct]`, Y = `fund_scorecard[cagr_3y_pct]`, Bubble Size = `scheme_performance[aum_crore]`, Legend = `fund_master[category]`, Details = `fund_master[scheme_name]`.
- **Table (Sortable Scorecard):** `overall_rank`, `scheme_name`, `fund_house`, `sub_category`, `plan`, `cagr_3y_pct`, `sharpe_ratio`, `alpha_annual_pct`, `expense_ratio_pct`, `max_drawdown_pct`, `score`.
- **Line Chart:** `Dim_Date[Date]` vs `[NAV Rebased (100)]`, `[NIFTY 50 Rebased (100)]`, `[NIFTY 100 Rebased (100)]`.
- **Slicers (3):** `fund_master[fund_house]`, `fund_master[category]`, `fund_master[plan]`.

### Page 3 — Investor Analytics
- **Horizontal Bar Chart:** `investor_transactions[state]` vs `[Total Tx Amount (Cr)]` (sorted desc).
- **Donut Chart:** `investor_transactions[transaction_type]` (`SIP`, `Lumpsum`, `Redemption`) vs `[Total Tx Amount (Cr)]`.
- **Clustered Column Chart:** `investor_transactions[age_group]` vs `[Avg SIP Ticket (INR)]`.
- **Line Chart:** `Dim_Date[YearMonth]` vs `[Tx Count]` (monthly transaction volume).
- **Slicers (3):** `investor_transactions[state]`, `investor_transactions[age_group]`, `investor_transactions[city_tier]`.

### Page 4 — SIP & Market Trends
- **Line & Clustered Column Chart (Dual-Axis):** Shared X = `Dim_Date[YearMonth]`, Column Y = `[Monthly SIP Inflow (Cr)]`, Line Y = `[NIFTY 50 Monthly Avg]` (filter `2022–2025`).
- **Matrix Heatmap:** Rows = `category_inflows[category]`, Columns = `category_inflows[month]`, Values = `[Total Category Net Inflow (Cr)]` + conditional formatting background color scale (`YlGnBu`).
- **Top 5 Bar Chart (FY25):** `category_inflows[category]` vs `[Total Category Net Inflow (Cr)]`, Visual filter → Top N = **5** by value.
- **Slicers (2):** `category_inflows[category]`, `Dim_Date[Year]`.

---

## 3. Interactivity & Polish
- **Drill-through page (`Fund Detail`):** Hide tab → add `fund_master[scheme_name]` to Drill-through fields → add `nav_history[date]` vs `nav_history[nav]` line chart + scheme KPI cards (`score`, `cagr_3y_pct`, `var_95_pct`, `expense_ratio_pct`). Right-click any fund on Page 2 table → Drill through → Fund Detail.
- **Tooltips:** Turn on custom/modern tooltips with units (`₹ Cr`, `₹ Lakh Cr`, `%`).
- **Optional logo:** Insert → Image (Bluestock logo PNG) in top-left header of each page.

---

## 4. Save & Export Deliverables
1. **File → Save As** → `dashboard/bluestock_mf_dashboard.pbix`
2. **File → Export → Export to PDF** → save as `reports/Dashboard.pdf`
3. Capture 4 clean full-page PNG screenshots (`1920×1080` or Win+Shift+S / browser print) into `dashboard/`:
   - `page1_industry_overview.png`
   - `page2_fund_performance.png`
   - `page3_investor_analytics.png`
   - `page4_sip_market_trends.png`
