import glob
import os
import re
import pandas as pd

RAW_DIR = os.path.join("data", "raw")

EXPECTED_DATASETS = [
    "fund_master",
    "nav_history",
    "aum_by_fund_house",
    "monthly_sip_inflows",
    "category_inflows",
    "industry_folio_count",
    "scheme_performance",
    "investor_transactions",
    "portfolio_holdings",
    "benchmark_indices",
]


def load_raw_datasets(raw_dir: str = RAW_DIR) -> dict[str, tuple[str, pd.DataFrame]]:
    datasets = {}
    for path in sorted(glob.glob(os.path.join(raw_dir, "*.csv"))):
        fname = os.path.basename(path)
        if fname.startswith("live_nav_"):
            continue
        match = re.search(r"\d{2}_([a-z_]+)\.csv$", fname)
        key = match.group(1) if match else os.path.splitext(fname)[0]
        datasets[key] = (fname, pd.read_csv(path))
    return datasets


def inspect_datasets(datasets: dict[str, tuple[str, pd.DataFrame]]) -> list[str]:
    anomalies = []
    print(f"Loaded {len(datasets)} source CSV files from {RAW_DIR}\n")

    missing_keys = [k for k in EXPECTED_DATASETS if k not in datasets]
    if missing_keys:
        anomalies.append(f"Missing expected datasets: {missing_keys}")

    for key, (fname, df) in datasets.items():
        print("=" * 72)
        print(f"DATASET: {key} ({fname})")
        print(f"Shape: {df.shape[0]} rows x {df.shape[1]} cols")
        print("Dtypes:\n" + df.dtypes.to_string())
        print("\nHead(3):\n" + df.head(3).to_string(index=False))

        nulls = df.isnull().sum()
        nulls = nulls[nulls > 0]
        dup_count = int(df.duplicated().sum())
        if not nulls.empty:
            anomalies.append(f"{key}: nulls in {nulls.to_dict()}")
        if dup_count > 0:
            anomalies.append(f"{key}: {dup_count} duplicate rows")
        print()

    return anomalies


def explore_fund_master(fm: pd.DataFrame) -> list[str]:
    notes = []
    print("=" * 72)
    print("FUND MASTER EXPLORATION")
    for col in ["fund_house", "category", "sub_category", "risk_category"]:
        if col in fm.columns:
            vals = sorted(fm[col].dropna().unique().tolist())
            print(f"- {col} ({len(vals)}): {vals}")

    codes = fm["amfi_code"].dropna().astype(str)
    lengths = codes.str.len().unique().tolist()
    all_digits = codes.str.isdigit().all()
    print(f"- amfi_code format: digits_only={all_digits}, lengths={lengths}, sample={codes.head(5).tolist()}")

    if "Index" in fm["sub_category"].values and "Index/ETF" in fm["sub_category"].values:
        notes.append("fund_master: both 'Index' and 'Index/ETF' sub_category labels present")
    return notes


def validate_cross_dataset(datasets: dict[str, tuple[str, pd.DataFrame]]) -> list[str]:
    notes = []
    fm = datasets["fund_master"][1]
    nh = datasets["nav_history"][1]
    ph = datasets["portfolio_holdings"][1]

    fm_codes = set(fm["amfi_code"].dropna().astype(int))
    nh_codes = set(nh["amfi_code"].dropna().astype(int))
    ph_codes = set(ph["amfi_code"].dropna().astype(int))

    missing_in_nav = sorted(fm_codes - nh_codes)
    extra_in_nav = sorted(nh_codes - fm_codes)
    missing_in_ph = sorted(fm_codes - ph_codes)

    print("\n" + "=" * 72)
    print("DATA QUALITY SUMMARY")
    print(f"- fund_master AMFI codes: {len(fm_codes)}")
    print(f"- nav_history AMFI codes: {len(nh_codes)}")
    print(f"- fund_master codes missing in nav_history: {len(missing_in_nav)}")
    print(f"- extra nav_history codes not in fund_master: {len(extra_in_nav)}")
    print(f"- portfolio_holdings AMFI codes: {len(ph_codes)} (missing {len(missing_in_ph)} debt/liquid/gilt funds)")

    if missing_in_nav:
        notes.append(f"Codes in fund_master missing from nav_history: {missing_in_nav}")
    if missing_in_ph:
        missing_cats = fm[fm["amfi_code"].isin(missing_in_ph)][["amfi_code", "sub_category"]].to_dict("records")
        notes.append(f"portfolio_holdings omits {len(missing_in_ph)} Debt funds: {missing_cats}")
    return notes


def main() -> None:
    datasets = load_raw_datasets()
    anomalies = inspect_datasets(datasets)
    if "fund_master" in datasets:
        anomalies.extend(explore_fund_master(datasets["fund_master"][1]))
    if {"fund_master", "nav_history", "portfolio_holdings"}.issubset(datasets):
        anomalies.extend(validate_cross_dataset(datasets))

    print("\nAnomalies / Notes:")
    if anomalies:
        for item in anomalies:
            print(f"  * {item}")
    else:
        print("  * None")


if __name__ == "__main__":
    main()
