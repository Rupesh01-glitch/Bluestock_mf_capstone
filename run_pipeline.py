"""Master ETL runner for Bluestock Mutual Fund Analytics."""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCRIPTS = ROOT / "scripts"


def run_step(label: str, script_name: str) -> None:
    print(f"\n==> {label} ({script_name})")
    subprocess.run([sys.executable, str(SCRIPTS / script_name)], cwd=ROOT, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Bluestock MF ETL pipeline")
    parser.add_argument("--skip-fetch", action="store_true", help="Skip live api.mfapi.in fetch")
    parser.add_argument("--db-only", action="store_true", help="Only rebuild SQLite DB from processed CSVs")
    args = parser.parse_args()

    if args.db_only:
        run_step("Load SQLite DB", "load_db.py")
        return

    run_step("Ingest & validate raw CSVs", "data_ingestion.py")
    if not args.skip_fetch:
        run_step("Fetch live NAVs (mfapi.in)", "live_nav_fetch.py")
    run_step("Clean datasets into data/processed/", "data_cleaning.py")
    run_step("Load SQLite DB", "load_db.py")
    print("\nPipeline complete.")


if __name__ == "__main__":
    main()
