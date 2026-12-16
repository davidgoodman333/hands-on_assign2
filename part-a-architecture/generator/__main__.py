"""Write every diagram to ../diagrams as a .drawio file.

Run from the part-a-architecture folder:  python3 -m generator
"""

from pathlib import Path

from .views import ALL_VIEWS

DIAGRAM_DIR = Path(__file__).resolve().parent.parent / "diagrams"


def main() -> None:
    for view in ALL_VIEWS:
        path = DIAGRAM_DIR / f"{view.FILE_NAME}.drawio"
        view.build().save(path)
        print(f"wrote {path.relative_to(DIAGRAM_DIR.parent)}")


if __name__ == "__main__":
    main()
