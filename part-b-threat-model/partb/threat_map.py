"""Diagram 8: Part A's component diagram (diagram 2) with a badge for every threat that hits a part.

Part A's diagram is built in memory with its own code (generator.views.components.build) and saved
only into Part B's diagrams folder. Part A's files are never written.
"""

from __future__ import annotations

from generator import c4, catalog
from generator.c4 import FONT, C4Page, Element, Kind, Trust
from generator.drawio import Box
from generator.views import components

from . import band

FILE_NAME = "08-threat-map"
TITLE = "8 · Where the threats hit: threats on the component diagram"
SUBTITLE = (
    "Part A's diagram 2, unchanged, with a badge for every threat in threats.csv that hits a part. "
    "Badge colour = risk band now. IDs match the README and threats.csv."
)

BADGE_WIDTH, BADGE_HEIGHT, BADGE_GAP = 31, 18, 3
BADGES_PER_ROW = 3
NOTE_BOX = Box(650, 1480, 340, 150)

BAND_COLOURS = {"High": Trust.NOT_TRUSTED, "Medium": Trust.PARTLY_TRUSTED, "Low": Trust.TRUSTED}


def build(threats: list[dict]) -> C4Page:
    page = components.build()
    inner = page._page  # C4Page keeps its draw.io page private; we only add shapes and change the title
    shapes = {shape.id: shape for shape in inner.shapes}
    shapes["title"].label = c4._title_label(TITLE, SUBTITLE)

    kinds = {value.id: value.kind for value in vars(catalog).values() if isinstance(value, Element)}
    hits: dict[str, list[dict]] = {}
    for threat in threats:
        for element_id in threat["components"].split():
            hits.setdefault(element_id, []).append(threat)

    not_drawn = []
    for element_id, element_threats in sorted(hits.items()):
        if kinds.get(element_id) is Kind.PERSON:
            continue  # people are not badged; their threats sit on the parts they use
        shape = shapes.get(element_id)
        if shape is None:
            not_drawn.append((element_id, element_threats))
            continue
        ordered = sorted(element_threats, key=lambda t: t["id"])
        for threat, box in zip(ordered, _badge_boxes(shape.box, len(ordered))):
            inner.add_shape(f"badge-{element_id}-{threat['id']}", threat["id"], _badge_style(threat), box)

    page.note(_note_html(not_drawn), NOTE_BOX.x, NOTE_BOX.y, NOTE_BOX.width, NOTE_BOX.height)
    return page


def _badge_boxes(part: Box, count: int) -> list[Box]:
    """Badges sit on the top edge of a part: up to three at the left end, up to three at the right end.

    The middle of the top edge stays free, because Part A's arrows enter and leave there.
    More than six badges would go into further rows above.
    """
    step = BADGE_WIDTH + BADGE_GAP
    boxes = []
    for index in range(count):
        row, slot = divmod(index, 2 * BADGES_PER_ROW)
        y = part.y - BADGE_HEIGHT / 2 - row * (BADGE_HEIGHT + BADGE_GAP)
        in_row = min(count - row * 2 * BADGES_PER_ROW, 2 * BADGES_PER_ROW)
        if slot < BADGES_PER_ROW:
            x = part.x + 6 + slot * step
        else:
            right_count = in_row - BADGES_PER_ROW
            x = part.right - 6 - (right_count - (slot - BADGES_PER_ROW)) * step + BADGE_GAP
        boxes.append(Box(x, y, BADGE_WIDTH, BADGE_HEIGHT))
    return boxes


def _badge_style(threat: dict) -> dict:
    colour = BAND_COLOURS[band(threat["score"])]
    return {
        "rounded": 1, "arcSize": 30, "html": 1, "whiteSpace": "wrap", "fillColor": colour.stroke,
        "strokeColor": "#FFFFFF", "strokeWidth": 1, "fontFamily": FONT, "fontSize": 10, "fontStyle": 1,
        "fontColor": "#FFFFFF", "align": "center", "verticalAlign": "middle", "spacing": 0,
    }


def _swatch(text: str, trust: Trust) -> str:
    return (
        f'<span style="background-color:{trust.stroke};color:#FFFFFF;font-weight:bold;'
        f'padding:0 3px">{text}</span>'
    )


def _note_html(not_drawn: list[tuple[str, list[dict]]]) -> str:
    missing = "; ".join(
        f"{element_id} ({', '.join(t['id'] for t in element_threats)})" for element_id, element_threats in not_drawn
    )
    text = (
        "<b>Threat badges.</b> Each badge on the top edge of a part names a threat from threats.csv that hits "
        "that part. Colour = risk band with Part A's design as it is: "
        f"{_swatch('High', Trust.NOT_TRUSTED)} 6-9, {_swatch('Medium', Trust.PARTLY_TRUSTED)} 3-4, "
        f"{_swatch('Low', Trust.TRUSTED)} 1-2. People are not badged; their threats sit on the parts they use."
    )
    if missing:
        text += f" Not drawn in this diagram: {missing}."
    return text
