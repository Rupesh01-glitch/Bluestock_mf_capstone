import glob
import os
import pandas as pd

raw_files = sorted(glob.glob("data/raw/*.csv"))
datasets = {}

print("=== 1. LOADING & INSPECTING CSV DATASETS ===")
for path in raw_files:
    name = os.path.basename(path)
    df = pd.read_csv(path)
    datasets[name] = df

    print(f"\n--- {name} ---")
    print("Shape:", df.shape)
    print("Dtypes:\n", df.dtypes)
    print("Head:\n", df.head(3))
    print("Nulls:\n", df.isnull().sum()[df.isnull().sum() > 0])
    print("Duplicate rows:", df.duplicated().sum())

# --- 2. EXPLORE FUND MASTER ---
# Update filename/column names below if your CSV uses slightly different names
if "fund_master.csv" in datasets:
    fm = datasets["fund_master.csv"]
    print("\n=== 2. FUND MASTER EXPLORATION ===")
    for col in ["fund_house", "category", "sub_category", "risk_grade"]:
        if col in fm.columns:
            print(f"Unique {col} ({fm[col].nunique()}):", fm[col].unique()[:10])

# --- 3. VALIDATE AMFI CODES ---
if "fund_master.csv" in datasets and "nav_history.csv" in datasets:
    fm = datasets["fund_master.csv"]
    nh = datasets["nav_history.csv"]

    # Update 'amfi_code' if the column is named 'scheme_code' in your files
    code_col = "amfi_code" if "amfi_code" in fm.columns else "scheme_code"
    fm_codes = set(fm[code_col].dropna().unique())
    nh_codes = set(nh[code_col].dropna().unique())

    missing_in_nav = fm_codes - nh_codes
    print("\n=== 3. DATA QUALITY SUMMARY ===")
    print(f"Total codes in fund_master: {len(fm_codes)}")
    print(f"Total codes in nav_history: {len(nh_codes)}")
    print(f"Codes in fund_master missing from nav_history: {len(missing_in_nav)}")
    if missing_in_nav:
        print("Missing codes:", list(missing_in_nav)[:20])