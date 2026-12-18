import os
import sqlite3
import pandas as pd
from sqlalchemy import create_engine, event, text

PROCESSED_DIR = os.path.join("data", "processed")
SCHEMA_PATH = os.path.join("sql", "schema.sql")
DB_PATH = "bluestock_mf.db"

CSV_TO_TABLE = [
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


def build_dim_date(frames: dict[str, pd.DataFrame]) -> pd.DataFrame:
    date_series = [
        frames["nav_history.csv"]["date"],
        frames["investor_transactions.csv"]["transaction_date"],
        frames["aum_by_fund_house.csv"]["date"],
        frames["portfolio_holdings.csv"]["portfolio_date"],
        frames["benchmark_indices.csv"]["date"],
    ]
    all_dates = pd.to_datetime(pd.concat(date_series, ignore_index=True).dropna().unique())
    all_dates = all_dates.sort_values()

    return pd.DataFrame({
        "date": all_dates.strftime("%Y-%m-%d"),
        "year": all_dates.year,
        "quarter": all_dates.quarter,
        "month": all_dates.month,
        "year_month": all_dates.strftime("%Y-%m"),
        "day_of_week": all_dates.day_name(),
        "is_weekend": (all_dates.day_of_week >= 5).astype(int),
    })


def main() -> None:
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        schema_sql = f.read()

    # Initialize schema cleanly via sqlite3 executescript
    with sqlite3.connect(DB_PATH) as conn:
        conn.executescript(schema_sql)

    engine = create_engine(f"sqlite:///{DB_PATH}")

    @event.listens_for(engine, "connect")
    def _enable_fk(dbapi_conn, _conn_record):
        dbapi_conn.execute("PRAGMA foreign_keys = ON;")

    frames = {
        csv_name: pd.read_csv(os.path.join(PROCESSED_DIR, csv_name))
        for csv_name, _ in CSV_TO_TABLE
    }
    dim_date_df = build_dim_date(frames)

    with engine.begin() as conn:
        # Load dimensions before fact tables to satisfy foreign keys
        frames["fund_master.csv"].to_sql("dim_fund", conn, if_exists="append", index=False)
        dim_date_df.to_sql("dim_date", conn, if_exists="append", index=False)

        for csv_name, table_name in CSV_TO_TABLE[1:]:
            frames[csv_name].to_sql(
                table_name, conn, if_exists="append", index=False, chunksize=5000
            )

    print(f"Loaded SQLite database: {DB_PATH}\n")
    print(f"{'Table':<26} {'CSV Rows':>10} {'DB Rows':>10} {'Match':>8}")
    print("-" * 58)
    with engine.connect() as conn:
        dim_date_db = conn.execute(text("SELECT COUNT(*) FROM dim_date")).scalar_one()
        assert dim_date_db == len(dim_date_df), f"dim_date mismatch: {dim_date_db} != {len(dim_date_df)}"
        print(f"{'dim_date':<26} {len(dim_date_df):>10} {dim_date_db:>10} {'OK':>8}")

        for csv_name, table_name in CSV_TO_TABLE:
            csv_rows = len(frames[csv_name])
            db_rows = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}")).scalar_one()
            assert db_rows == csv_rows, f"{table_name} mismatch: {db_rows} != {csv_rows}"
            print(f"{table_name:<26} {csv_rows:>10} {db_rows:>10} {'OK':>8}")


if __name__ == "__main__":
    main()
