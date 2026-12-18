"""Diagram 7: two 3x3 risk matrices (now, and after the recommended mitigations).

Likelihood on the vertical axis (High at the top), impact on the horizontal axis (High on the right).
Each threat is a chip in its cell. Colours come from Part A's trust palette.
"""

from __future__ import annotations

from html import escape

from generator.c4 import FONT, TEXT_COLOR, Trust
from generator.drawio import Box, Page

from . import band

FILE_NAME = "07-risk-matrix"

CELL_WIDTH, CELL_HEIGHT = 240, 275
CHIP_HEIGHT, CHIP_GAP = 24, 5
GRID_TOP = 175
LEFT_GRID_X = 150
GRID_GAP = 150  # space between the two grids, room for the second likelihood axis
LEVELS = {3: "High (3)", 2: "Medium (2)", 1: "Low (1)"}

BAND_COLOURS = {
    "High": Trust.NOT_TRUSTED,  # red
    "Medium": Trust.PARTLY_TRUSTED,  # amber
    "Low": Trust.TRUSTED,  # green
}

_TEXT: dict = {
    "text": 1, "html": 1, "whiteSpace": "wrap", "strokeColor": "none", "fillColor": "none",
    "fontFamily": FONT, "fontColor": TEXT_COLOR, "align": "left", "verticalAlign": "top",
}


def build(threats: list[dict]) -> Page:
    page = Page("Risk matrix")
    page.add_shape("title", _title(), _TEXT, Box(40, 20, 1500, 80))

    right_grid_x = LEFT_GRID_X + 3 * CELL_WIDTH + GRID_GAP
    _grid(page, "now", "Now: Part A as designed", LEFT_GRID_X, threats, "likelihood", "impact")
    _grid(page, "after", "After the recommended mitigations", right_grid_x, threats,
          "residual_likelihood", "residual_impact")
    _legend(page, GRID_TOP + 3 * CELL_HEIGHT + 90)
    return page


def _title() -> str:
    return (
        '<b style="font-size:20px">7 · Risk matrix: likelihood x impact, now and after mitigation</b>'
        '<div style="font-size:13px;color:#555555;margin-top:4px">'
        "The 15 threats of the STRIDE pass, rated with the scales in README section 6. "
        "Score = likelihood x impact (1 to 9). IDs match threats.csv and the README.</div>"
    )


def _grid(page: Page, key: str, heading: str, left: float, threats: list[dict], l_col: str, i_col: str) -> None:
    grid_width = 3 * CELL_WIDTH
    page.add_shape(f"{key}-heading", f"<b>{escape(heading)}</b>",
                   {**_TEXT, "fontSize": 16, "align": "center"}, Box(left, GRID_TOP - 50, grid_width, 30))

    for likelihood in (3, 2, 1):
        row_y = GRID_TOP + (3 - likelihood) * CELL_HEIGHT
        page.add_shape(f"{key}-l{likelihood}", escape(LEVELS[likelihood]),
                       {**_TEXT, "fontSize": 12, "align": "right", "verticalAlign": "middle"},
                       Box(left - 105, row_y, 95, CELL_HEIGHT))
        for impact in (1, 2, 3):
            score = likelihood * impact
            colour = BAND_COLOURS[band(score)]
            cell = Box(left + (impact - 1) * CELL_WIDTH, row_y, CELL_WIDTH, CELL_HEIGHT)
            page.add_shape(f"{key}-cell-{likelihood}{impact}", f"score {score}", {
                "rounded": 0, "html": 1, "whiteSpace": "wrap", "fillColor": colour.fill,
                "strokeColor": colour.stroke, "strokeWidth": 1.5, "fontFamily": FONT, "fontSize": 11,
                "fontColor": colour.stroke, "align": "right", "verticalAlign": "top",
                "spacingRight": 8, "spacingTop": 4,
            }, cell)
            in_cell = [t for t in threats if t[l_col] == likelihood and t[i_col] == impact]
            for index, threat in enumerate(sorted(in_cell, key=lambda t: t["rank"])):
                _chip(page, key, threat, colour, cell, index)

    axis_y = GRID_TOP + 3 * CELL_HEIGHT
    for impact in (1, 2, 3):
        page.add_shape(f"{key}-i{impact}", escape(LEVELS[impact]),
                       {**_TEXT, "fontSize": 12, "align": "center"},
                       Box(left + (impact - 1) * CELL_WIDTH, axis_y + 6, CELL_WIDTH, 20))
    page.add_shape(f"{key}-impact-axis", "<b>Impact →</b>", {**_TEXT, "fontSize": 13, "align": "center"},
                   Box(left, axis_y + 30, grid_width, 22))
    page.add_shape(f"{key}-likelihood-axis", "<b>↑ Likelihood</b>", {**_TEXT, "fontSize": 13, "align": "right"},
                   Box(left - 135, GRID_TOP - 24, 125, 22))


def _chip(page: Page, key: str, threat: dict, colour: Trust, cell: Box, index: int) -> None:
    box = Box(cell.x + 8, cell.y + 26 + index * (CHIP_HEIGHT + CHIP_GAP), cell.width - 16, CHIP_HEIGHT)
    label = f"<b>{escape(threat['id'])}</b> {escape(threat['title'])}"
    page.add_shape(f"{key}-{threat['id']}", label, {
        "rounded": 1, "arcSize": 20, "html": 1, "whiteSpace": "wrap", "fillColor": "#FFFFFF",
        "strokeColor": colour.stroke, "strokeWidth": 1.2, "fontFamily": FONT, "fontSize": 11,
        "fontColor": TEXT_COLOR, "align": "left", "verticalAlign": "middle", "spacingLeft": 6,
    }, box)


def _legend(page: Page, top: float) -> None:
    page.add_shape("legend-title", "<b>Legend</b>", {**_TEXT, "fontSize": 13}, Box(40, top, 200, 22))
    items = [
        ("High", "Score 6 to 9: High. Act before the first international series."),
        ("Medium", "Score 3 to 4: Medium. Plan within the next months."),
        ("Low", "Score 1 to 2: Low. Accept and monitor."),
    ]
    for index, (name, text) in enumerate(items):
        colour = BAND_COLOURS[name]
        x = 40 + index * 470
        page.add_shape(f"legend-swatch-{index}", "", {
            "rounded": 0, "html": 1, "fillColor": colour.fill, "strokeColor": colour.stroke, "strokeWidth": 1.5,
        }, Box(x, top + 32, 34, 22))
        page.add_shape(f"legend-text-{index}", escape(text), {**_TEXT, "fontSize": 12, "verticalAlign": "middle"},
                       Box(x + 44, top + 30, 410, 26))
    page.add_shape("legend-read", (
        "<b>How to read it:</b> each chip is one threat from threats.csv, placed by its likelihood (row) and "
        "impact (column). The left grid rates the risk with Part A's design as it is; the right grid shows the "
        "residual risk after the mitigations in README sections 11 and 12. A chip that stays in a red cell "
        "(T03) is a risk management must accept knowingly. Ties inside a cell are ordered by rank."
    ), {**_TEXT, "fontSize": 12}, Box(40, top + 70, 1380, 40))
