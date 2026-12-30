# Bluestock MF Analytics — Power BI DAX Measures

All measure names include explicit units (`Cr` vs `Lakh Cr`) and match the exact table/column names loaded from `data/processed/*.csv`.

> **Unit Distinction:** `aum_by_fund_house` holds **AMC-level** totals (`aum_lakh_crore` and `aum_crore`), while `scheme_performance` holds **scheme-level** AUM (`aum_crore`). Never sum AMC-level and scheme-level AUM together.

## Page 1 — Industry Overview

```dax
Total AMC AUM (Lakh Cr) =
VAR MaxDate = MAX(aum_by_fund_house[date])
RETURN CALCULATE(SUM(aum_by_fund_house[aum_lakh_crore]), aum_by_fund_house[date] = MaxDate)

Total AMC AUM (Cr) =
VAR MaxDate = MAX(aum_by_fund_house[date])
RETURN CALCULATE(SUM(aum_by_fund_house[aum_crore]), aum_by_fund_house[date] = MaxDate)

Latest SIP Inflow (Cr) =
VAR MaxMonth = MAX(monthly_sip_inflows[month])
RETURN CALCULATE(SUM(monthly_sip_inflows[sip_inflow_crore]), monthly_sip_inflows[month] = MaxMonth)

Total SIP Inflows Selected (Cr) = SUM(monthly_sip_inflows[sip_inflow_crore])

Latest SIP AUM (Lakh Cr) =
VAR MaxMonth = MAX(monthly_sip_inflows[month])
RETURN CALCULATE(SUM(monthly_sip_inflows[sip_aum_lakh_crore]), monthly_sip_inflows[month] = MaxMonth)

Latest Total Folios (Cr) =
VAR MaxMonth = MAX(industry_folio_count[month])
RETURN CALCULATE(SUM(industry_folio_count[total_folios_crore]), industry_folio_count[month] = MaxMonth)

Active Schemes = DISTINCTCOUNT(fund_master[amfi_code])
```

## Page 2 — Fund Performance

```dax
Total Scheme AUM (Cr) = SUM(scheme_performance[aum_crore])
Avg 3Y CAGR (%) = AVERAGE(fund_scorecard[cagr_3y_pct])
Avg Sharpe Ratio = AVERAGE(fund_scorecard[sharpe_ratio])
Avg Expense Ratio (%) = AVERAGE(fund_master[expense_ratio_pct])
Avg Scorecard = AVERAGE(fund_scorecard[score])

NAV Rebased (100) =
VAR FirstDate = CALCULATE(MIN(nav_history[date]), ALLSELECTED(Dim_Date[Date]))
VAR StartNAV = CALCULATE(AVERAGE(nav_history[nav]), nav_history[date] = FirstDate)
VAR CurrNAV = AVERAGE(nav_history[nav])
RETURN DIVIDE(CurrNAV, StartNAV) * 100

NIFTY 50 Rebased (100) =
VAR FirstDate = CALCULATE(MIN(benchmark_indices[date]), ALLSELECTED(Dim_Date[Date]))
VAR StartVal = CALCULATE(AVERAGE(benchmark_indices[close_value]), benchmark_indices[index_name] = "NIFTY50", benchmark_indices[date] = FirstDate)
VAR CurrVal = CALCULATE(AVERAGE(benchmark_indices[close_value]), benchmark_indices[index_name] = "NIFTY50")
RETURN DIVIDE(CurrVal, StartVal) * 100

NIFTY 100 Rebased (100) =
VAR FirstDate = CALCULATE(MIN(benchmark_indices[date]), ALLSELECTED(Dim_Date[Date]))
VAR StartVal = CALCULATE(AVERAGE(benchmark_indices[close_value]), benchmark_indices[index_name] = "NIFTY100", benchmark_indices[date] = FirstDate)
VAR CurrVal = CALCULATE(AVERAGE(benchmark_indices[close_value]), benchmark_indices[index_name] = "NIFTY100")
RETURN DIVIDE(CurrVal, StartVal) * 100
```

## Page 3 — Investor Analytics

```dax
Total Tx Amount (Cr) = DIVIDE(SUM(investor_transactions[amount_inr]), 10000000)
Total SIP Tx Amount (Cr) =
CALCULATE(DIVIDE(SUM(investor_transactions[amount_inr]), 10000000), investor_transactions[transaction_type] = "SIP")

Avg SIP Ticket (INR) =
CALCULATE(AVERAGE(investor_transactions[amount_inr]), investor_transactions[transaction_type] = "SIP")

Tx Count = COUNTROWS(investor_transactions)
Unique Investors = DISTINCTCOUNT(investor_transactions[investor_id])

KYC Pending (%) =
DIVIDE(
    CALCULATE(COUNTROWS(investor_transactions), investor_transactions[kyc_status] = "Pending"),
    COUNTROWS(investor_transactions)
) * 100
```

## Page 4 — SIP & Market Trends

```dax
Monthly SIP Inflow (Cr) = SUM(monthly_sip_inflows[sip_inflow_crore])
Avg SIP YoY Growth (%) = AVERAGE(monthly_sip_inflows[yoy_growth_pct])
NIFTY 50 Monthly Avg =
CALCULATE(AVERAGE(benchmark_indices[close_value]), benchmark_indices[index_name] = "NIFTY50")

Total Category Net Inflow (Cr) = SUM(category_inflows[net_inflow_crore])
```
