"""Pull Nigeria labour data from the ILOSTAT and World Bank APIs.

I save each pull as a raw file (data/raw/api/) and as parquet (data/) with the
download date stamped on every row, so I can always tell which vintage a
number came from. Both sources are published under CC BY 4.0.
"""

from __future__ import annotations

import io
import json
from datetime import date
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "api"
OUT = ROOT / "data"

ILOSTAT_URL = "https://rplumber.ilo.org/data/indicator/"
# Unemployment rate by sex and age from household surveys (current ILO
# definition), annual and quarterly, plus ILO's modelled annual estimate.
ILOSTAT_INDICATORS = {
    "UNE_DEAP_SEX_AGE_RT_Q": "survey_quarterly",
    "UNE_DEAP_SEX_AGE_RT_A": "survey_annual",
    "UNE_2EAP_SEX_AGE_RT_A": "modelled_annual",
}

WORLD_BANK_URL = "https://api.worldbank.org/v2/country/NGA/indicator/{code}"
WORLD_BANK_INDICATORS = [
    "SL.UEM.TOTL.ZS",  # unemployment, % of labour force (modelled ILO estimate)
    "SL.TLF.TOTL.IN",  # labour force, total
    "SP.POP.TOTL",  # population, total
]

TIMEOUT = 60


def fetch_ilostat(indicator: str) -> pd.DataFrame:
    params = {"id": indicator, "ref_area": "NGA", "format": ".csv"}
    resp = requests.get(ILOSTAT_URL, params=params, timeout=TIMEOUT)
    resp.raise_for_status()
    text = resp.content.decode("utf-8-sig")
    (RAW / f"ilostat_{indicator}.csv").write_text(text, encoding="utf-8")
    df = pd.read_csv(io.StringIO(text), dtype=str)
    df["obs_value"] = pd.to_numeric(df["obs_value"], errors="coerce")
    df["series"] = ILOSTAT_INDICATORS[indicator]
    df["api_indicator"] = indicator
    return df


def fetch_world_bank(code: str) -> pd.DataFrame:
    params = {"format": "json", "per_page": 200}
    resp = requests.get(WORLD_BANK_URL.format(code=code), params=params, timeout=TIMEOUT)
    resp.raise_for_status()
    payload = resp.json()
    (RAW / f"worldbank_{code}.json").write_text(json.dumps(payload, indent=1), encoding="utf-8")
    meta, rows = payload[0], payload[1] or []
    df = pd.DataFrame(
        {
            "indicator_code": [r["indicator"]["id"] for r in rows],
            "indicator_name": [r["indicator"]["value"] for r in rows],
            "country_iso3": [r["countryiso3code"] for r in rows],
            "year": [int(r["date"]) for r in rows],
            "value": [r["value"] for r in rows],
        }
    )
    df["source_last_updated"] = meta.get("lastupdated")
    return df


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    today = date.today().isoformat()

    ilo = pd.concat([fetch_ilostat(i) for i in ILOSTAT_INDICATORS], ignore_index=True)
    ilo["download_date"] = today
    ilo.to_parquet(OUT / "ilostat_unemployment.parquet", index=False)
    print(f"ILOSTAT: {len(ilo):,} rows")

    wb = pd.concat([fetch_world_bank(c) for c in WORLD_BANK_INDICATORS], ignore_index=True)
    wb["download_date"] = today
    wb.to_parquet(OUT / "worldbank_indicators.parquet", index=False)
    print(f"World Bank: {len(wb):,} rows")


if __name__ == "__main__":
    main()
