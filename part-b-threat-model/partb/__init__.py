"""Part B (threat model): reads threats.csv and reuses Part A's diagram code without changing it.

Part A's generator is imported from ../part-a-architecture. Python is told not to write
__pycache__ folders, so importing it leaves Part A's folder untouched.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parent.parent  # part-b-threat-model/
PART_A = ROOT.parent / "part-a-architecture"
THREATS_CSV = ROOT / "threats.csv"
DIAGRAM_DIR = ROOT / "diagrams"
IMAGE_DIR = ROOT / "images"

if str(PART_A) not in sys.path:
    sys.path.insert(0, str(PART_A))

INT_COLUMNS = (
    "likelihood", "impact", "score", "rank", "residual_likelihood", "residual_impact", "residual_score",
)


def load_threats() -> list[dict]:
    """All rows of threats.csv, numbers as int, sorted by rank."""
    # utf-8-sig also reads files that Excel or PowerShell saved with a byte-order mark
    with THREATS_CSV.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    for row in rows:
        for column in INT_COLUMNS:
            row[column] = int(row[column])
    return sorted(rows, key=lambda row: row["rank"])


def band(score: int) -> str:
    """Score bands from README section 6: 6-9 High, 3-4 Medium, 1-2 Low."""
    if score >= 6:
        return "High"
    if score >= 3:
        return "Medium"
    return "Low"
