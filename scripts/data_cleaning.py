import glob
import os
import re
import pandas as pd

RAW_DIR = os.path.join("data", "raw")
PROCESSED_DIR = os.path.join("data", "processed")

VALID_TX_TYPES = {"sip": "SIP", "lumpsum": "Lumpsum", "redemption": "Redemption"}
VALID_KYC = {"Verified", "Pending"}


def find_raw_file(dataset_key: str) -> str:
    pattern = os.path.join(RAW_DIR, f"*{dataset_key}.csv")
    matches = [p for p in sorted(glob.glob(pattern)) if not os.path.basename(p).startswith("live_nav_")]
    if not matches:
        raise FileNotFoundError(f"Could not find raw CSV for '{dataset_key}' in {RAW_DIR}")
    return matches[0]


def strip_strings(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].astype("string").str.strip()
    return df


def clean_fund_master(df: pd.DataFrame) -> pd.DataFrame:
    df = strip_strings(df).drop_duplicates(subset=["amfi_code"])
    df["amfi_code"] = pd.to_numeric(df["amfi_code"], errors="raise").astype(int)
    df["launch_date"] = pd.to_datetime(df["launch_date"], errors="raise").dt.strftime("%Y-%m-%d")
    for col in ["expense_ratio_pct", "exit_load_pct"]:
        df[col] = pd.to_numeric(df[col], errors="raise")
    for col in ["min_sip_amount", "min_lumpsum_amount"]:
        df[col] = pd.to_numeric(df[col], errors="raise").astype(int)
    return df.sort_values("amfi_code").reset_index(drop=True)


def clean_nav_history(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["amfi_code"] = pd.to_numeric(df["amfi_code"], errors="raise").astype(int)
    df["date"] = pd.to_datetime(df["date"], errors="raise")
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")

    df = df.sort_values(["amfi_code", "date"]).drop_duplicates(subset=["amfi_code", "date"], keep="last")
    df = df[df["nav"] > 0]

    # Reindex each fund onto the business-day grid and forward-fill holiday gaps without adding 0%-return weekends.
    b_dates = pd.date_range(df["date"].min(), df["date"].max(), freq="B")
    filled = []
    for code, grp in df.groupby("amfi_code", sort=True):
        g = grp.set_index("date").reindex(b_dates)
        g["amfi_code"] = code
        g["nav"] = g["nav"].ffill()
        g = g.dropna(subset=["nav"]).reset_index().rename(columns={"index": "date"})
        filled.append(g[["amfi_code", "date", "nav"]])

    out = pd.concat(filled, ignore_index=True)
    out["date"] = out["date"].dt.strftime("%Y-%m-%d")
    return out.sort_values(["amfi_code", "date"]).reset_index(drop=True)


def clean_investor_transactions(df: pd.DataFrame) -> pd.DataFrame:
    df = strip_strings(df).drop_duplicates()
    df["amfi_code"] = pd.to_numeric(df["amfi_code"], errors="raise").astype(int)
    df["transaction_date"] = pd.to_datetime(df["transaction_date"], errors="raise").dt.strftime("%Y-%m-%d")
    df["amount_inr"] = pd.to_numeric(df["amount_inr"], errors="coerce")
    df["annual_income_lakh"] = pd.to_numeric(df["annual_income_lakh"], errors="coerce")

    df["transaction_type"] = df["transaction_type"].str.lower().map(VALID_TX_TYPES)
    bad_tx = df["transaction_type"].isna().sum()
    if bad_tx:
        raise ValueError(f"Unexpected transaction_type values: {bad_tx} rows")

    bad_kyc = set(df["kyc_status"].dropna().unique()) - VALID_KYC
    if bad_kyc:
        raise ValueError(f"Unexpected kyc_status values: {bad_kyc}")

    df = df[df["amount_inr"] > 0].copy()
    df["amount_inr"] = df["amount_inr"].astype(int)
    return df.sort_values(["transaction_date", "investor_id", "amfi_code"]).reset_index(drop=True)


def clean_scheme_performance(df: pd.DataFrame) -> pd.DataFrame:
    df = strip_strings(df).drop_duplicates(subset=["amfi_code"])
    df["amfi_code"] = pd.to_numeric(df["amfi_code"], errors="raise").astype(int)
    num_cols = [
        "return_1yr_pct", "return_3yr_pct", "return_5yr_pct", "benchmark_3yr_pct",
        "alpha", "beta", "sharpe_ratio", "sortino_ratio", "std_dev_ann_pct",
        "max_drawdown_pct", "aum_crore", "expense_ratio_pct", "morningstar_rating",
    ]
    for col in num_cols:
        df[col] = pd.to_numeric(df[col], errors="raise")

    # expense_ratio_pct is stored in percentage units (e.g., 0.55 to 1.64 -> 0.55% to 1.64%)
    out_of_range = df[(df["expense_ratio_pct"] < 0.1) | (df["expense_ratio_pct"] > 2.5)]
    if not out_of_range.empty:
        print(f"[WARN] scheme_performance expense_ratio_pct outside [0.1, 2.5]: {len(out_of_range)} rows")

    high_sharpe = df[df["sharpe_ratio"] > 4.0][["amfi_code", "scheme_name", "sharpe_ratio", "std_dev_ann_pct"]]
    if not high_sharpe.empty:
        print("[INFO] High Sharpe (>4.0) low-volatility schemes flagged:")
        print(high_sharpe.to_string(index=False))

    df["aum_crore"] = df["aum_crore"].astype(int)
    df["morningstar_rating"] = df["morningstar_rating"].astype(int)
    return df.sort_values("amfi_code").reset_index(drop=True)


def clean_aum(df: pd.DataFrame) -> pd.DataFrame:
    df = strip_strings(df).drop_duplicates(subset=["date", "fund_house"])
    df["date"] = pd.to_datetime(df["date"], errors="raise").dt.strftime("%Y-%m-%d")
    df["aum_lakh_crore"] = pd.to_numeric(df["aum_lakh_crore"], errors="raise")
    df["aum_crore"] = pd.to_numeric(df["aum_crore"], errors="raise").astype(int)
    df["num_schemes"] = pd.to_numeric(df["num_schemes"], errors="raise").astype(int)
    return df.sort_values(["date", "fund_house"]).reset_index(drop=True)


def clean_monthly_sip(df: pd.DataFrame) -> pd.DataFrame:
    df = strip_strings(df).drop_duplicates(subset=["month"])
    df["month"] = pd.to_datetime(df["month"], format="%Y-%m", errors="raise").dt.strftime("%Y-%m")
    for col in ["sip_inflow_crore"]:
        df[col] = pd.to_numeric(df[col], errors="raise").astype(int)
    for col in ["active_sip_accounts_crore", "new_sip_accounts_lakh", "sip_aum_lakh_crore", "yoy_growth_pct"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df.sort_values("month").reset_index(drop=True)


def clean_category_inflows(df: pd.DataFrame) -> pd.DataFrame:
    df = strip_strings(df).drop_duplicates(subset=["month", "category"])
    df["month"] = pd.to_datetime(df["month"], format="%Y-%m", errors="raise").dt.strftime("%Y-%m")
    df["net_inflow_crore"] = pd.to_numeric(df["net_inflow_crore"], errors="raise")
    return df.sort_values(["month", "category"]).reset_index(drop=True)


def clean_industry_folios(df: pd.DataFrame) -> pd.DataFrame:
    df = strip_strings(df).drop_duplicates(subset=["month"])
    df["month"] = pd.to_datetime(df["month"], format="%Y-%m", errors="raise").dt.strftime("%Y-%m")
    for col in df.columns:
        if col != "month":
            df[col] = pd.to_numeric(df[col], errors="raise")
    return df.sort_values("month").reset_index(drop=True)


def clean_portfolio_holdings(df: pd.DataFrame) -> pd.DataFrame:
    df = strip_strings(df).drop_duplicates(subset=["amfi_code", "stock_symbol", "portfolio_date"])
    df["amfi_code"] = pd.to_numeric(df["amfi_code"], errors="raise").astype(int)
    df["portfolio_date"] = pd.to_datetime(df["portfolio_date"], errors="raise").dt.strftime("%Y-%m-%d")
    for col in ["weight_pct", "market_value_cr", "current_price_inr"]:
        df[col] = pd.to_numeric(df[col], errors="raise")
    df = df[df["weight_pct"] > 0].copy()
    return df.sort_values(["amfi_code", "weight_pct"], ascending=[True, False]).reset_index(drop=True)


def clean_benchmark_indices(df: pd.DataFrame) -> pd.DataFrame:
    df = strip_strings(df).drop_duplicates(subset=["date", "index_name"])
    df["date"] = pd.to_datetime(df["date"], errors="raise").dt.strftime("%Y-%m-%d")
    df["close_value"] = pd.to_numeric(df["close_value"], errors="raise")
    df = df[df["close_value"] > 0].copy()
    return df.sort_values(["index_name", "date"]).reset_index(drop=True)


CLEANERS = {
    "fund_master": clean_fund_master,
    "nav_history": clean_nav_history,
    "aum_by_fund_house": clean_aum,
    "monthly_sip_inflows": clean_monthly_sip,
    "category_inflows": clean_category_inflows,
    "industry_folio_count": clean_industry_folios,
    "scheme_performance": clean_scheme_performance,
    "investor_transactions": clean_investor_transactions,
    "portfolio_holdings": clean_portfolio_holdings,
    "benchmark_indices": clean_benchmark_indices,
}


def main() -> None:
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    for key, cleaner in CLEANERS.items():
        raw_path = find_raw_file(key)
        raw_df = pd.read_csv(raw_path)
        clean_df = cleaner(raw_df)
        out_path = os.path.join(PROCESSED_DIR, f"{key}.csv")
        clean_df.to_csv(out_path, index=False)
        print(f"[CLEANED] {key}: {len(raw_df)} -> {len(clean_df)} rows -> {out_path}")


if __name__ == "__main__":
    main()
