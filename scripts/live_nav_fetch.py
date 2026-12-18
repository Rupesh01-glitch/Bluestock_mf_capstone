import os
import pandas as pd
import requests

RAW_DIR = os.path.join("data", "raw")

SCHEMES = {
    125497: "HDFC Top 100 Direct (requested label)",
    119551: "SBI Bluechip (requested label)",
    120503: "ICICI Bluechip (requested label)",
    118632: "Nippon Large Cap (requested label)",
    119092: "Axis Bluechip (requested label)",
    120841: "Kotak Bluechip (requested label)",
}


def fetch_scheme_nav(amfi_code: int, timeout: int = 20) -> tuple[dict, pd.DataFrame]:
    url = f"https://api.mfapi.in/mf/{amfi_code}"
    resp = requests.get(url, timeout=timeout)
    resp.raise_for_status()
    payload = resp.json()

    meta = payload.get("meta", {})
    records = payload.get("data", [])
    df = pd.DataFrame(records)
    if df.empty:
        return meta, df

    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y", errors="coerce")
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
    df = df.dropna(subset=["date", "nav"]).sort_values("date").reset_index(drop=True)
    df.insert(0, "amfi_code", amfi_code)
    df["scheme_name"] = meta.get("scheme_name", "")
    df["fund_house"] = meta.get("fund_house", "")
    df["date"] = df["date"].dt.strftime("%Y-%m-%d")
    return meta, df


def main() -> None:
    os.makedirs(RAW_DIR, exist_ok=True)
    for code, label in SCHEMES.items():
        meta, df = fetch_scheme_nav(code)
        out_path = os.path.join(RAW_DIR, f"live_nav_{code}.csv")
        df.to_csv(out_path, index=False)
        api_name = meta.get("scheme_name", "UNKNOWN")
        latest_date = df["date"].iloc[-1] if not df.empty else "N/A"
        latest_nav = df["nav"].iloc[-1] if not df.empty else "N/A"
        print(
            f"[{code}] {label} -> API: '{api_name}' | "
            f"rows={len(df)}, latest={latest_date} (NAV={latest_nav}) -> {out_path}"
        )


if __name__ == "__main__":
    main()
