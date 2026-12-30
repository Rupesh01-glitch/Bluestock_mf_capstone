"""Build bluestock_mf.db from sql/schema.sql and verify CSV row-count parity."""
import sqlite3
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, event, text

ROOT = Path(__file__).resolve().parent.parent
PROC_DIR = ROOT / "data" / "processed"
SCHEMA_PATH = ROOT / "sql" / "schema.sql"
DB_PATH = ROOT / "bluestock_mf.db"

TABLES = [
    ("fund_master.csv", "dim_fund"),
    ("nav_history.csv", "fact_nav"),
    ("investor_transactions.csv", "fact_transactions"),
    ("scheme_performance.csv", "fact_performance"),
    ("aum_by_fund_house.csv", "fact_aum"),
    ("monthly_sip_inflows.csv", "fact_sip_inflows"),
    ("category_inflows.csv", "fact_category_inflows"),
    ("industry_folio_count.csv", "fact_industry_folios"),
    ("portfolio_holdings.csv", "fact_portfolio_holdings"),
    ("benchmark_indices.csv", "fact_benchmark_indices"),
]

with sqlite3.connect(DB_PATH) as c:
    c.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))

engine = create_engine(f"sqlite:///{DB_PATH}")
event.listen(engine, "connect", lambda dbapi, _: dbapi.execute("PRAGMA foreign_keys = ON;"))

frames = {csv: pd.read_csv(PROC_DIR / csv) for csv, _ in TABLES}
dates = pd.to_datetime(pd.concat([
    frames["nav_history.csv"]["date"],
    frames["investor_transactions.csv"]["transaction_date"],
    frames["aum_by_fund_house.csv"]["date"],
    frames["portfolio_holdings.csv"]["portfolio_date"],
    frames["benchmark_indices.csv"]["date"],
]).dropna().unique()).sort_values()

dim_date = pd.DataFrame({
    "date": dates.strftime("%Y-%m-%d"),
    "year": dates.year, "quarter": dates.quarter, "month": dates.month,
    "year_month": dates.strftime("%Y-%m"),
    "day_of_week": dates.day_name(),
    "is_weekend": (dates.day_of_week >= 5).astype(int),
})

with engine.begin() as conn:
    frames["fund_master.csv"].to_sql("dim_fund", conn, if_exists="append", index=False)
    dim_date.to_sql("dim_date", conn, if_exists="append", index=False)
    for csv, table in TABLES[1:]:
        frames[csv].to_sql(table, conn, if_exists="append", index=False, chunksize=5000)

with engine.connect() as conn:
    for table, expected in [("dim_date", len(dim_date))] + [(t, len(frames[c])) for c, t in TABLES]:
        actual = conn.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar_one()
        assert actual == expected, f"{table}: {actual} != {expected}"
        print(f"{table:<26} {expected:>8} == {actual:<8} OK")
