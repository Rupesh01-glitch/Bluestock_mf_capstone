"""Clean all 10 raw CSVs into data/processed/ with business-day NAV forward-fill."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR, PROC_DIR = ROOT / "data" / "raw", ROOT / "data" / "processed"
TX_MAP = {"sip": "SIP", "lumpsum": "Lumpsum", "redemption": "Redemption"}
KYC_OK = {"Verified", "Pending"}


def find_raw(key):
    matches = [p for p in sorted(RAW_DIR.glob(f"*{key}.csv")) if not p.name.startswith("live_nav_")]
    if not matches:
        raise FileNotFoundError(f"Missing raw CSV for '{key}' in {RAW_DIR}")
    return matches[0]


def prep(df, date_cols=(), month_cols=(), int_cols=(), float_cols=(), coerce_cols=()):
    df = df.copy()
    for c in df.select_dtypes(include=["object", "string"]).columns:
        df[c] = df[c].astype("string").str.strip()
    for c in date_cols:
        df[c] = pd.to_datetime(df[c], errors="raise").dt.strftime("%Y-%m-%d")
    for c in month_cols:
        df[c] = pd.to_datetime(df[c], format="%Y-%m", errors="raise").dt.strftime("%Y-%m")
    for c in int_cols:
        df[c] = pd.to_numeric(df[c], errors="raise").astype(int)
    for c in float_cols:
        df[c] = pd.to_numeric(df[c], errors="raise")
    for c in coerce_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


def clean_nav(df):
    df = prep(df, int_cols=["amfi_code"], coerce_cols=["nav"])
    df["date"] = pd.to_datetime(df["date"], errors="raise")
    df = df.sort_values(["amfi_code", "date"]).drop_duplicates(["amfi_code", "date"], keep="last")
    df = df[df["nav"] > 0]
    # Reindex onto business days to forward-fill holiday gaps without adding 0%-return weekends.
    b_dates = pd.date_range(df["date"].min(), df["date"].max(), freq="B")
    parts = []
    for code, g in df.groupby("amfi_code", sort=True):
        g = g.set_index("date").reindex(b_dates)
        g["amfi_code"], g["nav"] = code, g["nav"].ffill()
        parts.append(g.dropna(subset=["nav"]).reset_index(names="date")[["amfi_code", "date", "nav"]])
    out = pd.concat(parts, ignore_index=True)
    out["date"] = out["date"].dt.strftime("%Y-%m-%d")
    return out.sort_values(["amfi_code", "date"]).reset_index(drop=True)


def clean_tx(df):
    df = prep(df, date_cols=["transaction_date"], int_cols=["amfi_code"], coerce_cols=["amount_inr", "annual_income_lakh"]).drop_duplicates()
    df["transaction_type"] = df["transaction_type"].str.lower().map(TX_MAP)
    if df["transaction_type"].isna().any():
        raise ValueError("Unexpected transaction_type values")
    if set(df["kyc_status"].dropna().unique()) - KYC_OK:
        raise ValueError("Unexpected kyc_status values")
    df = df[df["amount_inr"] > 0].copy()
    df["amount_inr"] = df["amount_inr"].astype(int)
    return df.sort_values(["transaction_date", "investor_id", "amfi_code"]).reset_index(drop=True)


def clean_perf(df):
    floats = ["return_1yr_pct", "return_3yr_pct", "return_5yr_pct", "benchmark_3yr_pct", "alpha", "beta", "sharpe_ratio", "sortino_ratio", "std_dev_ann_pct", "max_drawdown_pct", "expense_ratio_pct"]
    df = prep(df, int_cols=["amfi_code", "aum_crore", "morningstar_rating"], float_cols=floats).drop_duplicates(["amfi_code"])
    # expense_ratio_pct is stored as percentage points (0.55 to 1.64 -> 0.55% to 1.64%)
    bad_er = df[~df["expense_ratio_pct"].between(0.1, 2.5)]
    if not bad_er.empty:
        print(f"[WARN] expense_ratio_pct outside [0.1, 2.5]: {len(bad_er)} rows")
    hi_sh = df[df["sharpe_ratio"] > 4.0][["amfi_code", "scheme_name", "sharpe_ratio", "std_dev_ann_pct"]]
    if not hi_sh.empty:
        print("[INFO] High Sharpe (>4.0) low-vol schemes:\n" + hi_sh.to_string(index=False))
    return df.sort_values("amfi_code").reset_index(drop=True)


def main():
    PROC_DIR.mkdir(parents=True, exist_ok=True)
    jobs = {
        "fund_master": lambda d: prep(d, date_cols=["launch_date"], int_cols=["amfi_code", "min_sip_amount", "min_lumpsum_amount"], float_cols=["expense_ratio_pct", "exit_load_pct"]).drop_duplicates(["amfi_code"]).sort_values("amfi_code"),
        "nav_history": clean_nav,
        "aum_by_fund_house": lambda d: prep(d, date_cols=["date"], int_cols=["aum_crore", "num_schemes"], float_cols=["aum_lakh_crore"]).drop_duplicates(["date", "fund_house"]).sort_values(["date", "fund_house"]),
        "monthly_sip_inflows": lambda d: prep(d, month_cols=["month"], int_cols=["sip_inflow_crore"], coerce_cols=["active_sip_accounts_crore", "new_sip_accounts_lakh", "sip_aum_lakh_crore", "yoy_growth_pct"]).drop_duplicates(["month"]).sort_values("month"),
        "category_inflows": lambda d: prep(d, month_cols=["month"], float_cols=["net_inflow_crore"]).drop_duplicates(["month", "category"]).sort_values(["month", "category"]),
        "industry_folio_count": lambda d: prep(d, month_cols=["month"], float_cols=[c for c in d.columns if c != "month"]).drop_duplicates(["month"]).sort_values("month"),
        "scheme_performance": clean_perf,
        "investor_transactions": clean_tx,
        "portfolio_holdings": lambda d: prep(d, date_cols=["portfolio_date"], int_cols=["amfi_code"], float_cols=["weight_pct", "market_value_cr", "current_price_inr"]).drop_duplicates(["amfi_code", "stock_symbol", "portfolio_date"]).query("weight_pct > 0").sort_values(["amfi_code", "weight_pct"], ascending=[True, False]),
        "benchmark_indices": lambda d: prep(d, date_cols=["date"], float_cols=["close_value"]).drop_duplicates(["date", "index_name"]).query("close_value > 0").sort_values(["index_name", "date"]),
    }
    for key, fn in jobs.items():
        raw = pd.read_csv(find_raw(key))
        clean = fn(raw).reset_index(drop=True)
        out = PROC_DIR / f"{key}.csv"
        clean.to_csv(out, index=False)
        print(f"[CLEANED] {key}: {len(raw)} -> {len(clean)} rows")


if __name__ == "__main__":
    main()
