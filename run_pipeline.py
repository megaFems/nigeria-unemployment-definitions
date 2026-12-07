"""Run the whole pipeline in one go:
ILOSTAT + World Bank APIs -> parquet -> NBS quote check -> dbt build (models + tests) -> dashboard CSVs
-> chart images.

Usage (from the repository root, with the project environment):
    .venv/Scripts/python run_pipeline.py                  # Windows
    .venv/bin/python run_pipeline.py                      # macOS / Linux
    .venv/Scripts/python run_pipeline.py --no-download    # rebuild from files already downloaded
    .venv/Scripts/python run_pipeline.py --no-images      # skip the PNG export (needs Chrome or Edge)

Any failed check stops the run before the dashboard files and images are written.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "pipeline"))

import ingest  # noqa: E402
import make_charts  # noqa: E402
import verify_nbs_quotes  # noqa: E402

DB = ROOT / "data" / "unemployment.duckdb"
EXPORT_DIR = ROOT / "dashboard" / "data"
# table -> sort key, so each export is identical from run to run (clean diffs)
EXPORTS = {
    "mart_headline_timeline": "period_start, method_code, rate_id",
    "mart_q4_2020_bridge": "display_order",
    "mart_rate_comparisons": "display_order",
    "mart_metric_definitions": "method_code",
}


def run_dbt() -> None:
    # dbt runs as its own process, so it releases the DuckDB file before the export step opens it.
    bin_dir = Path(sys.executable).parent
    dbt = next((p for p in (bin_dir / "dbt.exe", bin_dir / "dbt") if p.exists()), None)
    if dbt is None:
        sys.exit("STOP: dbt is not installed in this Python. Run with the project environment (.venv); see README.")
    result = subprocess.run([str(dbt), "build", "--project-dir", "dbt", "--profiles-dir", "dbt"], cwd=ROOT)
    if result.returncode != 0:
        sys.exit("STOP: dbt build failed (a model or a test did not pass). See the output above.")


def export_marts() -> None:
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(DB), read_only=True) as con:
        con.execute("SET enable_progress_bar = false")
        for table, order in EXPORTS.items():
            out = EXPORT_DIR / f"{table}.csv"
            con.execute(
                f"COPY (SELECT * FROM main.{table} ORDER BY {order}) TO '{out.as_posix()}' (HEADER, DELIMITER ',')"
            )
            rows = con.execute(f"SELECT COUNT(*) FROM main.{table}").fetchone()[0]
            print(f"[export] {table}: {rows:,} rows -> {out.relative_to(ROOT)}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--no-download", action="store_true", help="skip the API calls and use the parquet files on disk")
    parser.add_argument("--no-images", action="store_true", help="skip saving the chart PNGs in docs/")
    args = parser.parse_args()

    if args.no_download:
        print("[1/5] ingest skipped (--no-download)")
    else:
        print("[1/5] ingest: ILOSTAT + World Bank")
        ingest.main()

    print("[2/5] checking NBS figures against the report PDFs")
    if verify_nbs_quotes.main() != 0:
        sys.exit("STOP: an NBS figure does not match its cited page.")

    print("[3/5] dbt build (models + tests)")
    run_dbt()

    print("[4/5] exporting marts for the dashboard")
    export_marts()

    if args.no_images:
        print("[5/5] chart images skipped (--no-images)")
    else:
        print("[5/5] saving chart images")
        make_charts.main()
    print("Done: every step and test passed.")


if __name__ == "__main__":
    main()
