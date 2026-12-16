"""Render every diagram in ../diagrams to a PNG in ../images.

Uses Google Chrome in headless mode with the official draw.io viewer
(loaded from viewer.diagrams.net), so nothing extra has to be installed.
Needs an internet connection. Set CHROME=/path/to/chrome if Chrome lives elsewhere.

Run from the part-a-architecture folder:  python3 -m generator.export_png
"""

import html
import json
import math
import os
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIAGRAM_DIR = ROOT / "diagrams"
IMAGE_DIR = ROOT / "images"
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
VIEWER_SCRIPT = "https://viewer.diagrams.net/js/viewer-static.min.js"
MARGIN = 24  # white space around the diagram, in pixels
SCALE = 2  # 2 = sharp enough for print
RENDER_WAIT_MS = 15000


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


def _viewer_page(diagram_xml: str) -> str:
    config = {"xml": diagram_xml, "nav": False, "resize": False, "toolbar": "", "lightbox": False}
    return (
        '<!DOCTYPE html><html><head><meta charset="utf-8">'
        f"<style>html,body{{margin:0;padding:0;background:#ffffff}}"
        f".mxgraph{{margin:{MARGIN}px !important}}</style></head><body>"
        f'<div class="mxgraph" data-mxgraph="{html.escape(json.dumps(config))}"></div>'
        f'<script src="{VIEWER_SCRIPT}"></script></body></html>'
    )


def _rendered_size(page: Path) -> tuple[int, int]:
    dom = _run_chrome("--dump-dom", page.as_uri())
    size = re.search(r'class="mxgraph"[^>]*?width: ([\d.]+)px; height: ([\d.]+)px', dom)
    if size is None:
        raise RuntimeError(f"The draw.io viewer did not render {page.stem}. Are you online?")
    return math.ceil(float(size[1])), math.ceil(float(size[2]))


def _screenshot(page: Path, image: Path, width: int, height: int) -> None:
    _run_chrome(
        f"--window-size={width},{height}",
        f"--force-device-scale-factor={SCALE}",
        f"--screenshot={image}",
        page.as_uri(),
    )


def _run_chrome(*arguments: str) -> str:
    command = [
        CHROME,
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        f"--virtual-time-budget={RENDER_WAIT_MS}",
        *arguments,
    ]
    return subprocess.run(command, capture_output=True, text=True, check=True).stdout


if __name__ == "__main__":
    main()
