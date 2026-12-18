"""Consistency checks for Part B. Prints OK, or the list of problems (and exits with code 1).

Run from the part-b-threat-model folder:  python -m partb.check

1. Every ID in `components` and `mitigation_components` exists in Part A's catalog.py.
2. score = likelihood x impact, residual_score = residual_likelihood x residual_impact, the band matches
   README section 6, and the residual score is not higher than the score.
3. All six STRIDE letters appear as stride_primary; all three agent types appear.
4. The ranks follow the ranking rule (score first, then likelihood; exposure is a documented judgement),
   and the top 5 in top5-for-executive-summary.md are the five best-ranked threats, in order.
5. Every threat ID in README.md, the two .md files and the diagrams exists in threats.csv, and every threat
   appears in the README inventory with the same likelihood, impact and score.
6. The STRIDE coverage matrix in README section 4 has no empty cells (and names every threat at least once).
7. Every Part A hand-over item in README section 17 points to at least one threat ID.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from . import DIAGRAM_DIR, ROOT, band, load_threats

from generator import catalog  # noqa: E402  (Part A is on sys.path once partb is imported)
from generator.c4 import Element  # noqa: E402

README = ROOT / "README.md"
TOP5 = ROOT / "top5-for-executive-summary.md"
REQUESTS = ROOT / "requests-for-member-a.md"
THREAT_ID = re.compile(r"\bT\d{2}\b")
STRIDE_LETTERS = set("STRIDE")
AGENT_TYPES = {"external", "insider", "accidental"}


def main() -> None:
    threats = load_threats()
    checks = [
        ("1 component IDs", _check_component_ids),
        ("2 scores and bands", _check_scores),
        ("3 STRIDE letters and agent types", _check_categories),
        ("4 ranking and top 5", _check_ranks),
        ("5 threat IDs and README inventory", _check_mentions),
        ("6 coverage matrix", _check_coverage_matrix),
        ("7 hand-over items", _check_handover),
    ]
    problems = []
    for name, check in checks:
        found = check(threats)
        print(f"check {name}: {'OK' if not found else f'{len(found)} problem(s)'}")
        problems += [f"[{name}] {problem}" for problem in found]
    if problems:
        print(f"\n{len(problems)} problem(s):")
        for problem in problems:
            print(f" - {problem}")
        sys.exit(1)
    print(f"\nOK: {len(threats)} threats, all {len(checks)} checks passed.")


# 1 ---------------------------------------------------------------------------------------------

def _check_component_ids(threats: list[dict]) -> list[str]:
    known = {value.id for value in vars(catalog).values() if isinstance(value, Element)}
    problems = []
    for threat in threats:
        for column in ("components", "mitigation_components"):
            for element_id in threat[column].split():
                if element_id not in known:
                    problems.append(f"{threat['id']}: {column} names '{element_id}', which is not in catalog.py")
    return problems


# 2 ---------------------------------------------------------------------------------------------

def _check_scores(threats: list[dict]) -> list[str]:
    problems = []
    for threat in threats:
        tid = threat["id"]
        for column in ("likelihood", "impact", "residual_likelihood", "residual_impact"):
            if threat[column] not in (1, 2, 3):
                problems.append(f"{tid}: {column} is {threat[column]}, must be 1, 2 or 3")
        if threat["score"] != threat["likelihood"] * threat["impact"]:
            problems.append(f"{tid}: score {threat['score']} is not likelihood x impact")
        if threat["residual_score"] != threat["residual_likelihood"] * threat["residual_impact"]:
            problems.append(f"{tid}: residual_score {threat['residual_score']} is not residual L x residual I")
        if threat["band"] != band(threat["score"]):
            problems.append(f"{tid}: band '{threat['band']}' should be '{band(threat['score'])}'")
        if threat["residual_score"] > threat["score"]:
            problems.append(f"{tid}: residual score {threat['residual_score']} is higher than score {threat['score']}")
    return problems


# 3 ---------------------------------------------------------------------------------------------

def _check_categories(threats: list[dict]) -> list[str]:
    problems = []
    primaries = {threat["stride_primary"] for threat in threats}
    for letter in sorted(STRIDE_LETTERS - primaries):
        problems.append(f"no threat has STRIDE '{letter}' as its primary category")
    agents: set[str] = set()
    for threat in threats:
        if threat["stride_primary"] not in STRIDE_LETTERS:
            problems.append(f"{threat['id']}: stride_primary '{threat['stride_primary']}' is not a STRIDE letter")
        if threat["stride_secondary"] and threat["stride_secondary"] not in STRIDE_LETTERS:
            problems.append(f"{threat['id']}: stride_secondary '{threat['stride_secondary']}' is not a STRIDE letter")
        types = set(threat["agent_type"].split())
        if not types or not types <= AGENT_TYPES:
            problems.append(f"{threat['id']}: agent_type '{threat['agent_type']}' must use {sorted(AGENT_TYPES)}")
        agents |= types
    for agent in sorted(AGENT_TYPES - agents):
        problems.append(f"no threat has agent type '{agent}'")
    return problems


# 4 ---------------------------------------------------------------------------------------------

def _check_ranks(threats: list[dict]) -> list[str]:
    problems = []
    ranks = [threat["rank"] for threat in threats]
    if sorted(ranks) != list(range(1, len(threats) + 1)):
        problems.append(f"ranks must be 1 to {len(threats)}, each once; found {sorted(ranks)}")
    for better, worse in zip(threats, threats[1:]):
        if (better["score"], better["likelihood"]) < (worse["score"], worse["likelihood"]):
            problems.append(
                f"rank {better['rank']} ({better['id']}, score {better['score']}, L {better['likelihood']}) is "
                f"ranked above {worse['id']} (score {worse['score']}, L {worse['likelihood']})"
            )
    expected = [threat["id"] for threat in threats[:5]]
    headings = [line for line in _read(TOP5).splitlines() if line.startswith("### ")]
    listed = [match.group(0) for line in headings if (match := THREAT_ID.search(line))]
    if listed != expected:
        problems.append(f"top 5 headings in {TOP5.name} list {listed}, expected {expected}")
    return problems


# 5 ---------------------------------------------------------------------------------------------

def _check_mentions(threats: list[dict]) -> list[str]:
    problems = []
    known = {threat["id"] for threat in threats}
    files = [README, TOP5, REQUESTS, *sorted(DIAGRAM_DIR.glob("*.drawio"))]
    for path in files:
        for tid in sorted(set(THREAT_ID.findall(_read(path))) - known):
            problems.append(f"{path.name} mentions {tid}, which is not in threats.csv")

    rows = _table_rows(_section(_read(README), "inventory"))
    if not rows:
        return problems + ["README has no inventory table between <!-- inventory:start --> and <!-- inventory:end -->"]
    header, *body = rows
    try:
        columns = {name: header.index(name) for name in ("ID", "L", "I", "Score")}
    except ValueError:
        return problems + [f"inventory table needs the columns ID, L, I and Score; found {header}"]
    seen = {}
    for row in body:
        seen[row[columns["ID"]]] = (row[columns["L"]], row[columns["I"]], row[columns["Score"]])
    for threat in threats:
        expected = (str(threat["likelihood"]), str(threat["impact"]), str(threat["score"]))
        if threat["id"] not in seen:
            problems.append(f"{threat['id']} is missing from the README inventory table")
        elif seen[threat["id"]] != expected:
            problems.append(f"{threat['id']}: README inventory says L, I, score = {seen[threat['id']]}, "
                            f"threats.csv says {expected}")
    for tid in sorted(set(seen) - known):
        problems.append(f"README inventory lists {tid}, which is not in threats.csv")
    return problems


# 6 ---------------------------------------------------------------------------------------------

def _check_coverage_matrix(threats: list[dict]) -> list[str]:
    rows = _table_rows(_section(_read(README), "coverage"))
    if len(rows) < 2:
        return ["README has no coverage matrix between <!-- coverage:start --> and <!-- coverage:end -->"]
    header, *body = rows
    problems = []
    for row in body:
        if len(row) != len(header):
            problems.append(f"row '{row[0]}' has {len(row)} cells, the header has {len(header)}")
        for column, cell in zip(header[1:], row[1:]):
            if not cell:
                problems.append(f"row '{row[0]}', column '{column}' is empty")
    named = set(THREAT_ID.findall(_section(_read(README), "coverage")))
    for threat in threats:
        if threat["id"] not in named:
            problems.append(f"{threat['id']} does not appear in the coverage matrix")
    return problems


# 7 ---------------------------------------------------------------------------------------------

def _check_handover(threats: list[dict]) -> list[str]:
    rows = _table_rows(_section(_read(README), "handover"))
    if len(rows) < 2:
        return ["README has no hand-over table between <!-- handover:start --> and <!-- handover:end -->"]
    problems = []
    for row in rows[1:]:
        if not THREAT_ID.search(row[-1]):
            problems.append(f"hand-over item '{row[0]}' has no threat ID in its last column")
    return problems


# helpers ---------------------------------------------------------------------------------------

def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.exists() else ""


def _section(text: str, name: str) -> str:
    match = re.search(rf"<!-- {name}:start -->(.*?)<!-- {name}:end -->", text, re.S)
    return match.group(1) if match else ""


def _table_rows(text: str) -> list[list[str]]:
    """Markdown table rows as lists of cell texts, without the separator row."""
    rows = []
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if all(re.fullmatch(r":?-+:?", cell) for cell in cells):
            continue
        rows.append(cells)
    return rows


if __name__ == "__main__":
    main()
