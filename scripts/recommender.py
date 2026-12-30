"""Return top-N mutual funds by Sharpe ratio for a target risk appetite (Low/Moderate/High)."""
import sys
from pathlib import Path
import pandas as pd

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "processed" / "scheme_performance.csv"


def recommend_funds(risk_appetite: str, top_n: int = 3) -> pd.DataFrame:
    level = risk_appetite.strip().lower()
    if level not in {"low", "moderate", "high"}:
        raise ValueError("risk_appetite must be one of: Low, Moderate, High")
    df = pd.read_csv(DATA_PATH)
    cols = ["amfi_code", "scheme_name", "category", "plan", "risk_grade", "sharpe_ratio", "return_3yr_pct", "expense_ratio_pct"]
    match = df[df["risk_grade"].str.lower() == level]
    return match.sort_values("sharpe_ratio", ascending=False)[cols].head(top_n).reset_index(drop=True)


if __name__ == "__main__":
    profiles = [sys.argv[1]] if len(sys.argv) > 1 else ["Low", "Moderate", "High"]
    for p in profiles:
        print(f"\n=== Top 3 Funds — {p.title()} Risk ===")
        print(recommend_funds(p).to_string(index=False))
