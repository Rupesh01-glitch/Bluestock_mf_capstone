"""Fetch live NAV history from api.mfapi.in and save raw CSVs under data/raw/."""
from pathlib import Path
import pandas as pd
import requests

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
SCHEMES = {
    125497: "HDFC Top 100 Direct",
    119551: "SBI Bluechip",
    120503: "ICICI Bluechip",
    118632: "Nippon Large Cap",
    119092: "Axis Bluechip",
    120841: "Kotak Bluechip",
}

RAW_DIR.mkdir(parents=True, exist_ok=True)
for code, label in SCHEMES.items():
    payload = requests.get(f"https://api.mfapi.in/mf/{code}", timeout=20)
    payload.raise_for_status()
    body = payload.json()
    meta = body.get("meta", {})
    df = pd.DataFrame(body.get("data", []))
    if not df.empty:
        df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y", errors="coerce")
        df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
        df = df.dropna(subset=["date", "nav"]).sort_values("date").reset_index(drop=True)
        df.insert(0, "amfi_code", code)
        df["scheme_name"] = meta.get("scheme_name", "")
        df["fund_house"] = meta.get("fund_house", "")
        df["date"] = df["date"].dt.strftime("%Y-%m-%d")
    out = RAW_DIR / f"live_nav_{code}.csv"
    df.to_csv(out, index=False)
    last = f"{df['date'].iloc[-1]} (NAV={df['nav'].iloc[-1]})" if not df.empty else "N/A"
    print(f"[{code}] {label} -> API: '{meta.get('scheme_name', 'UNKNOWN')}' | {len(df)} rows | latest={last}")
