"""Save the dashboard's two charts as PNG images for the README and the write-up.

Uses kaleido, which drives the Chrome or Edge already installed on the machine.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "dashboard"))

import charts  # noqa: E402

OUT = ROOT / "docs"


def main() -> None:
    OUT.mkdir(exist_ok=True)
    targets = {
        "headline_chart.png": (charts.headline_chart(), 1200, 640),
        "q4_2020_three_definitions.png": (charts.bridge_chart(), 1000, 400),
    }
    for name, (fig, width, height) in targets.items():
        fig.update_layout(width=width, height=height)
        fig.write_image(OUT / name, scale=2)
        print(f"[chart] {name} -> docs/{name}")


if __name__ == "__main__":
    main()
