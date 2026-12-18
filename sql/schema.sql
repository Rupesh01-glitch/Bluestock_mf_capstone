-- Bluestock Mutual Fund Analytics: SQLite Star Schema
PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS fact_benchmark_indices;
DROP TABLE IF EXISTS fact_portfolio_holdings;
DROP TABLE IF EXISTS fact_industry_folios;
DROP TABLE IF EXISTS fact_category_inflows;
DROP TABLE IF EXISTS fact_sip_inflows;
DROP TABLE IF EXISTS fact_aum;
DROP TABLE IF EXISTS fact_performance;
DROP TABLE IF EXISTS fact_transactions;
DROP TABLE IF EXISTS fact_nav;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_fund;

-- Dimension: Mutual Fund Schemes
CREATE TABLE dim_fund (
    amfi_code           INTEGER PRIMARY KEY,
    fund_house          TEXT NOT NULL,
    scheme_name         TEXT NOT NULL,
    category            TEXT NOT NULL,
    sub_category        TEXT NOT NULL,
    plan                TEXT NOT NULL,
    launch_date         TEXT NOT NULL,
    benchmark           TEXT NOT NULL,
    expense_ratio_pct   REAL NOT NULL,
    exit_load_pct       REAL NOT NULL,
    min_sip_amount      INTEGER NOT NULL,
    min_lumpsum_amount  INTEGER NOT NULL,
    fund_manager        TEXT NOT NULL,
    risk_category       TEXT NOT NULL,
    sebi_category_code  TEXT NOT NULL
);

-- Dimension: Calendar Dates across all date-keyed facts
CREATE TABLE dim_date (
    date        TEXT PRIMARY KEY,
    year        INTEGER NOT NULL,
    quarter     INTEGER NOT NULL,
    month       INTEGER NOT NULL,
    year_month  TEXT NOT NULL,
    day_of_week TEXT NOT NULL,
    is_weekend  INTEGER NOT NULL
);

-- Fact: Daily Scheme NAVs
CREATE TABLE fact_nav (
    amfi_code   INTEGER NOT NULL,
    date        TEXT NOT NULL,
    nav         REAL NOT NULL CHECK (nav > 0),
    PRIMARY KEY (amfi_code, date),
    FOREIGN KEY (amfi_code) REFERENCES dim_fund(amfi_code),
    FOREIGN KEY (date) REFERENCES dim_date(date)
);

-- Fact: Investor Transactions
CREATE TABLE fact_transactions (
    transaction_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    investor_id         TEXT NOT NULL,
    transaction_date    TEXT NOT NULL,
    amfi_code           INTEGER NOT NULL,
    transaction_type    TEXT NOT NULL CHECK (transaction_type IN ('SIP', 'Lumpsum', 'Redemption')),
    amount_inr          INTEGER NOT NULL CHECK (amount_inr > 0),
    state               TEXT NOT NULL,
    city                TEXT NOT NULL,
    city_tier           TEXT NOT NULL,
    age_group           TEXT NOT NULL,
    gender              TEXT NOT NULL,
    annual_income_lakh  REAL NOT NULL,
    payment_mode        TEXT NOT NULL,
    kyc_status          TEXT NOT NULL CHECK (kyc_status IN ('Verified', 'Pending')),
    FOREIGN KEY (amfi_code) REFERENCES dim_fund(amfi_code),
    FOREIGN KEY (transaction_date) REFERENCES dim_date(date)
);

-- Fact: Scheme Performance Snapshot
CREATE TABLE fact_performance (
    amfi_code           INTEGER PRIMARY KEY,
    scheme_name         TEXT NOT NULL,
    fund_house          TEXT NOT NULL,
    category            TEXT NOT NULL,
    plan                TEXT NOT NULL,
    return_1yr_pct      REAL NOT NULL,
    return_3yr_pct      REAL NOT NULL,
    return_5yr_pct      REAL NOT NULL,
    benchmark_3yr_pct   REAL NOT NULL,
    alpha               REAL NOT NULL,
    beta                REAL NOT NULL,
    sharpe_ratio        REAL NOT NULL,
    sortino_ratio       REAL NOT NULL,
    std_dev_ann_pct     REAL NOT NULL,
    max_drawdown_pct    REAL NOT NULL,
    aum_crore           INTEGER NOT NULL,
    expense_ratio_pct   REAL NOT NULL,
    morningstar_rating  INTEGER NOT NULL,
    risk_grade          TEXT NOT NULL,
    FOREIGN KEY (amfi_code) REFERENCES dim_fund(amfi_code)
);

-- Fact: Fund House AUM Over Time
CREATE TABLE fact_aum (
    date            TEXT NOT NULL,
    fund_house      TEXT NOT NULL,
    aum_lakh_crore  REAL NOT NULL,
    aum_crore       INTEGER NOT NULL,
    num_schemes     INTEGER NOT NULL,
    PRIMARY KEY (date, fund_house),
    FOREIGN KEY (date) REFERENCES dim_date(date)
);

-- Supporting Fact Tables (for full 10-CSV parity)
CREATE TABLE fact_sip_inflows (
    month                       TEXT PRIMARY KEY,
    sip_inflow_crore            INTEGER NOT NULL,
    active_sip_accounts_crore   REAL NOT NULL,
    new_sip_accounts_lakh       REAL NOT NULL,
    sip_aum_lakh_crore          REAL NOT NULL,
    yoy_growth_pct              REAL
);

CREATE TABLE fact_category_inflows (
    month               TEXT NOT NULL,
    category            TEXT NOT NULL,
    net_inflow_crore    REAL NOT NULL,
    PRIMARY KEY (month, category)
);

CREATE TABLE fact_industry_folios (
    month               TEXT PRIMARY KEY,
    total_folios_crore  REAL NOT NULL,
    equity_folios_crore REAL NOT NULL,
    debt_folios_crore   REAL NOT NULL,
    hybrid_folios_crore REAL NOT NULL,
    others_folios_crore REAL NOT NULL
);

CREATE TABLE fact_portfolio_holdings (
    amfi_code           INTEGER NOT NULL,
    stock_symbol        TEXT NOT NULL,
    stock_name          TEXT NOT NULL,
    sector              TEXT NOT NULL,
    weight_pct          REAL NOT NULL,
    market_value_cr     REAL NOT NULL,
    current_price_inr   REAL NOT NULL,
    portfolio_date      TEXT NOT NULL,
    PRIMARY KEY (amfi_code, stock_symbol, portfolio_date),
    FOREIGN KEY (amfi_code) REFERENCES dim_fund(amfi_code),
    FOREIGN KEY (portfolio_date) REFERENCES dim_date(date)
);

CREATE TABLE fact_benchmark_indices (
    date        TEXT NOT NULL,
    index_name  TEXT NOT NULL,
    close_value REAL NOT NULL,
    PRIMARY KEY (date, index_name),
    FOREIGN KEY (date) REFERENCES dim_date(date)
);

CREATE INDEX idx_fact_nav_date ON fact_nav(date);
CREATE INDEX idx_fact_tx_amfi ON fact_transactions(amfi_code);
CREATE INDEX idx_fact_tx_date ON fact_transactions(transaction_date);
CREATE INDEX idx_fact_tx_state ON fact_transactions(state);
