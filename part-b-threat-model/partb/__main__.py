"""Write diagrams 7 and 8 to ../diagrams as .drawio files, from threats.csv.

Run from the part-b-threat-model folder:  python -m partb
"""

from . import DIAGRAM_DIR, ROOT, load_threats
from . import risk_matrix, threat_map


def main() -> None:
    threats = load_threats()
    for view in (risk_matrix, threat_map):
        path = DIAGRAM_DIR / f"{view.FILE_NAME}.drawio"
        view.build(threats).save(path)
        print(f"wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
