-- Bluestock Mutual Fund Analytics: 10 Practical SQL Queries

-- 1. Top 5 funds by AUM
SELECT
    f.amfi_code,
    f.scheme_name,
    f.fund_house,
    f.sub_category,
    f.plan,
    p.aum_crore,
    p.return_3yr_pct,
    p.morningstar_rating
FROM fact_performance p
JOIN dim_fund f ON f.amfi_code = p.amfi_code
ORDER BY p.aum_crore DESC
LIMIT 5;

-- 2. Monthly average NAV per fund
SELECT
    d.year_month,
    f.amfi_code,
    f.scheme_name,
    ROUND(AVG(n.nav), 4) AS avg_nav,
    ROUND(MIN(n.nav), 4) AS min_nav,
    ROUND(MAX(n.nav), 4) AS max_nav
FROM fact_nav n
JOIN dim_date d ON d.date = n.date
JOIN dim_fund f ON f.amfi_code = n.amfi_code
GROUP BY d.year_month, f.amfi_code, f.scheme_name
ORDER BY f.amfi_code, d.year_month;

-- 3. Monthly SIP inflows and YoY growth
SELECT
    month,
    sip_inflow_crore,
    active_sip_accounts_crore,
    new_sip_accounts_lakh,
    sip_aum_lakh_crore,
    yoy_growth_pct
FROM fact_sip_inflows
ORDER BY month;

-- 4. Investor transactions summary by state
SELECT
    state,
    COUNT(*) AS tx_count,
    COUNT(DISTINCT investor_id) AS unique_investors,
    SUM(amount_inr) AS total_amount_inr,
    ROUND(AVG(amount_inr), 2) AS avg_ticket_inr,
    SUM(CASE WHEN transaction_type = 'SIP' THEN amount_inr ELSE 0 END) AS sip_amount_inr,
    SUM(CASE WHEN transaction_type = 'Lumpsum' THEN amount_inr ELSE 0 END) AS lumpsum_amount_inr,
    SUM(CASE WHEN transaction_type = 'Redemption' THEN amount_inr ELSE 0 END) AS redemption_amount_inr
FROM fact_transactions
GROUP BY state
ORDER BY total_amount_inr DESC;

-- 5. Low-cost funds with expense ratio < 1% (stored as percentage, < 1.0)
SELECT
    f.amfi_code,
    f.scheme_name,
    f.fund_house,
    f.sub_category,
    f.plan,
    f.expense_ratio_pct,
    p.return_3yr_pct,
    p.sharpe_ratio
FROM dim_fund f
JOIN fact_performance p ON p.amfi_code = f.amfi_code
WHERE f.expense_ratio_pct < 1.0
ORDER BY f.expense_ratio_pct ASC, p.return_3yr_pct DESC;

-- 6. Fund house AUM ranking as of latest reporting date
SELECT
    a.date,
    a.fund_house,
    a.aum_lakh_crore,
    a.aum_crore,
    a.num_schemes,
    ROUND(100.0 * a.aum_crore / SUM(a.aum_crore) OVER (), 2) AS market_share_pct
FROM fact_aum a
WHERE a.date = (SELECT MAX(date) FROM fact_aum)
ORDER BY a.aum_crore DESC;

-- 7. Category-wise net inflows summary (FY 2024-25)
SELECT
    category,
    COUNT(*) AS months_reported,
    ROUND(SUM(net_inflow_crore), 2) AS total_net_inflow_crore,
    ROUND(AVG(net_inflow_crore), 2) AS avg_monthly_inflow_crore,
    ROUND(MIN(net_inflow_crore), 2) AS min_monthly_inflow_crore,
    ROUND(MAX(net_inflow_crore), 2) AS max_monthly_inflow_crore
FROM fact_category_inflows
GROUP BY category
ORDER BY total_net_inflow_crore DESC;

-- 8. Direct vs Regular plan comparison by sub-category
SELECT
    f.sub_category,
    f.plan,
    COUNT(*) AS scheme_count,
    ROUND(AVG(f.expense_ratio_pct), 2) AS avg_expense_ratio_pct,
    ROUND(AVG(p.return_3yr_pct), 2) AS avg_return_3yr_pct,
    ROUND(AVG(p.alpha), 2) AS avg_alpha,
    ROUND(AVG(p.sharpe_ratio), 2) AS avg_sharpe
FROM dim_fund f
JOIN fact_performance p ON p.amfi_code = f.amfi_code
GROUP BY f.sub_category, f.plan
ORDER BY f.sub_category, f.plan;

-- 9. City tier (T30 vs B30) activity and KYC pending rate
SELECT
    city_tier,
    COUNT(*) AS tx_count,
    COUNT(DISTINCT investor_id) AS unique_investors,
    SUM(amount_inr) AS total_amount_inr,
    ROUND(100.0 * SUM(CASE WHEN kyc_status = 'Pending' THEN 1 ELSE 0 END) / COUNT(*), 2) AS kyc_pending_pct
FROM fact_transactions
GROUP BY city_tier
ORDER BY total_amount_inr DESC;

-- 10. Top 10 equity sector exposures across held portfolios
SELECT
    h.sector,
    COUNT(DISTINCT h.amfi_code) AS funds_holding,
    COUNT(DISTINCT h.stock_symbol) AS distinct_stocks,
    ROUND(SUM(h.market_value_cr), 2) AS total_market_value_cr,
    ROUND(AVG(h.weight_pct), 2) AS avg_holding_weight_pct
FROM fact_portfolio_holdings h
JOIN dim_fund f ON f.amfi_code = h.amfi_code
GROUP BY h.sector
ORDER BY total_market_value_cr DESC
LIMIT 10;
