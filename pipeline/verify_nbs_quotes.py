"""Check that every NBS figure I typed in appears, word for word, on the page I cited.

For each row in dbt/seeds/nbs_figures.csv that has match_text, I extract the text of the cited PDF
page with pdftotext and look for that exact text (ignoring line breaks and extra spaces). The text
contains the figure itself, so a typo in the seed value or the page number makes this fail.

The PDFs are not in the repo (NBS states no open licence), so they must be downloaded into
data/raw/nbs/ first; see README. The Q4 2020 report is scanned images with no text layer, so its
figures are checked by the arithmetic test in dbt (tests/assert_q4_2020_counts_add_up.sql) instead.

Exit code 1 if any quote is missing, so run_pipeline.py stops.
"""

from __future__ import annotations

import csv
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEEDS = ROOT / "dbt" / "seeds"
PDF_DIR = ROOT / "data" / "raw" / "nbs"


def normalise(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def page_text(pdf: Path, page: int) -> str:
    out = subprocess.run(
        ["pdftotext", "-f", str(page), "-l", str(page), str(pdf), "-"],
        capture_output=True, check=True,
    )
    return normalise(out.stdout.decode("utf-8", errors="replace"))


def figure_in_quote(value: str, quote: str) -> bool:
    """The seed value must itself appear in the quoted text (e.g. 5.0 in '... at 5.0%')."""
    return re.search(rf"(?<![\d.]){re.escape(value)}(?![\d])", quote) is not None


def main() -> int:
    if shutil.which("pdftotext") is None:
        print("STOP: pdftotext (Xpdf or Poppler) is needed to check the NBS quotes.")
        return 1

    with open(SEEDS / "nbs_reports.csv", newline="", encoding="utf-8") as f:
        reports = {r["report_id"]: r for r in csv.DictReader(f)}
    with open(SEEDS / "nbs_figures.csv", newline="", encoding="utf-8") as f:
        figures = [r for r in csv.DictReader(f) if r["match_text"].strip()]

    missing_pdfs = sorted({reports[r["report_id"]]["local_file"] for r in figures
                           if not (PDF_DIR / reports[r["report_id"]]["local_file"]).exists()})
    if missing_pdfs:
        print("STOP: these NBS PDFs are not in data/raw/nbs/ yet (see README for the links):")
        for name in missing_pdfs:
            print(f"  - {name}")
        return 1

    failures = 0
    cache: dict[tuple[str, int], str] = {}
    for row in figures:
        pdf = PDF_DIR / reports[row["report_id"]]["local_file"]
        page = int(row["pdf_page"])
        key = (pdf.name, page)
        if key not in cache:
            cache[key] = page_text(pdf, page)
        quote = normalise(row["match_text"])
        value = row["value"]
        ok = quote in cache[key] and figure_in_quote(value, quote)
        failures += not ok
        print(f"[{'ok' if ok else 'MISSING'}] {row['figure_id']}: {value} on {pdf.name} p{page}")

    print(f"\n{len(figures) - failures} of {len(figures)} NBS quotes found on the cited page.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
