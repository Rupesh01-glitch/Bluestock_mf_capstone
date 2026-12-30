"""Audit all 10 raw source CSVs, explore fund_master, and validate AMFI coverage."""
import re
from pathlib import Path
import pandas as pd

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
EXPECTED = [
    "fund_master", "nav_history", "aum_by_fund_house", "monthly_sip_inflows",
    "category_inflows", "industry_folio_count", "scheme_performance",
    "investor_transactions", "portfolio_holdings", "benchmark_indices",
]

datasets = {}
for path in sorted(RAW_DIR.glob("*.csv")):
    if path.name.startswith("live_nav_"):
        continue
    m = re.search(r"\d{2}_([a-z_]+)\.csv$", path.name)
    key = m.group(1) if m else path.stem
    datasets[key] = (path.name, pd.read_csv(path))

notes = []
missing = [k for k in EXPECTED if k not in datasets]
if missing:
    notes.append(f"Missing datasets: {missing}")

print(f"Loaded {len(datasets)} CSVs from {RAW_DIR}\n")
for key, (fname, df) in datasets.items():
    print(f"--- {key} ({fname}) | {df.shape[0]} x {df.shape[1]} ---")
    print(df.dtypes.to_string())
    print(df.head(3).to_string(index=False), "\n")
    nulls = df.isnull().sum()
    if (nulls > 0).any():
        notes.append(f"{key}: nulls {nulls[nulls > 0].to_dict()}")
    if (dups := int(df.duplicated().sum())):
        notes.append(f"{key}: {dups} duplicate rows")

if "fund_master" in datasets:
    fm = datasets["fund_master"][1]
    print("--- fund_master exploration ---")
    for col in ["fund_house", "category", "sub_category", "risk_category"]:
        vals = sorted(fm[col].dropna().unique())
        print(f"{col} ({len(vals)}): {vals}")
    codes = fm["amfi_code"].dropna().astype(str)
    print(f"amfi_code: digits={codes.str.isdigit().all()}, lengths={codes.str.len().unique().tolist()}\n")
    if {"Index", "Index/ETF"}.issubset(fm["sub_category"].values):
        notes.append("fund_master: both 'Index' and 'Index/ETF' sub_category labels exist")

if {"fund_master", "nav_history", "portfolio_holdings"}.issubset(datasets):
    fm = datasets["fund_master"][1]
    fm_codes = set(fm["amfi_code"].dropna().astype(int))
    nh_codes = set(datasets["nav_history"][1]["amfi_code"].dropna().astype(int))
    ph_codes = set(datasets["portfolio_holdings"][1]["amfi_code"].dropna().astype(int))
    miss_nav = sorted(fm_codes - nh_codes)
    miss_ph = sorted(fm_codes - ph_codes)
    print("--- Data Quality Summary ---")
    print(f"AMFI codes: fund_master={len(fm_codes)}, nav_history={len(nh_codes)}, missing_in_nav={len(miss_nav)}, in_holdings={len(ph_codes)}")
    if miss_nav:
        notes.append(f"Missing in nav_history: {miss_nav}")
    if miss_ph:
        notes.append(f"portfolio_holdings omits {len(miss_ph)} Debt funds: {miss_ph}")

print("\nAnomalies / Notes:")
print("\n".join(f"- {n}" for n in notes) or "- None")
