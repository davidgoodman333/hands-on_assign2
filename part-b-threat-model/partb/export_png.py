"""Render diagrams 7 and 8 (../diagrams/*.drawio) to PNGs in ../images.

Reuses Part A's export helpers (headless Google Chrome plus the official draw.io viewer from
viewer.diagrams.net), pointed at Part B's own folders. Needs Google Chrome and an internet connection.
Part A's default Chrome path is the macOS one, so on Windows this module sets CHROME to the usual
Windows install path before Part A's module reads it. Set CHROME yourself if Chrome lives elsewhere.

Run from the part-b-threat-model folder:  python -m partb.export_png
"""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

from . import DIAGRAM_DIR, IMAGE_DIR, ROOT

WINDOWS_CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
if "CHROME" not in os.environ and os.name == "nt" and WINDOWS_CHROME.exists():
    os.environ["CHROME"] = str(WINDOWS_CHROME)

from generator.export_png import MARGIN, _rendered_size, _screenshot, _viewer_page  # noqa: E402


def main() -> None:
    IMAGE_DIR.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as temp_dir:
        for diagram in sorted(DIAGRAM_DIR.glob("*.drawio")):
            page = Path(temp_dir) / f"{diagram.stem}.html"
            page.write_text(_viewer_page(diagram.read_text(encoding="utf-8")), encoding="utf-8")
            width, height = _rendered_size(page)
            image = IMAGE_DIR / f"{diagram.stem}.png"
            _screenshot(page, image, width + 2 * MARGIN, height + 2 * MARGIN)
            print(f"wrote {image.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
