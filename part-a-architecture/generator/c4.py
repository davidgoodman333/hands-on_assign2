"""C4 notation (https://c4model.com) on top of the draw.io writer.

Every diagram is drawn with these shapes, colours and legend,
so the notation stays the same across all six diagrams.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from html import escape
from pathlib import Path

from .drawio import Box, Page, Shape, Style

FONT = "Helvetica"
TEXT_COLOR = "#1F1F1F"
LINE_COLOR = "#555555"
OUT_OF_SCOPE_COLOR = "#9E9E9E"
LEGEND_COLUMNS = 4
LEGEND_CELL_WIDTH = 290

Side = tuple[float, float]  # a point on a shape border: (0, 0) top left ... (1, 1) bottom right


class Kind(Enum):
    PERSON = "Person"
    SYSTEM = "Software system"
    CONTAINER = "Container"
    COMPONENT = "Component"
    DATA_STORE = "Data store"
    EXTERNAL = "External system"


@dataclass(frozen=True)
class Element:
    """A thing that appears in the diagrams. The id is the same everywhere."""

    id: str
    name: str
    kind: Kind
    description: str
    technology: str = ""
    out_of_scope: bool = False


class Trust(Enum):
    """Trust zones. Every line that crosses a zone border crosses a trust boundary."""

    NOT_TRUSTED = ("Not trusted", "#C0392B", "#FDF3F2")
    PARTLY_TRUSTED = ("Partly trusted", "#B7770F", "#FEF8EC")
    TRUSTED = ("Trusted", "#1E7E45", "#F0F8F3")

    def __init__(self, label: str, stroke: str, fill: str) -> None:
        self.label = label
        self.stroke = stroke
        self.fill = fill


@dataclass(frozen=True)
class _Look:
    fill: str
    stroke: str
    font: str
    width: int
    height: int
    shape: Style
    legend: str


_ROUNDED: Style = {"rounded": 1, "arcSize": 6}
_CYLINDER: Style = {"shape": "cylinder3", "size": 12, "boundedLbl": 1}

# Standard C4 colours.
_LOOKS: dict[Kind, _Look] = {
    Kind.PERSON: _Look("#08427B", "#052E56", "#FFFFFF", 210, 200, {"shape": "mxgraph.c4.person2"},
                       "Person (a role, not one individual)"),
    Kind.SYSTEM: _Look("#1168BD", "#0B4884", "#FFFFFF", 250, 130, _ROUNDED, "Our software system"),
    Kind.CONTAINER: _Look("#438DD5", "#2E6295", "#FFFFFF", 240, 120, _ROUNDED,
                          "Container: an app or service we run"),
    Kind.COMPONENT: _Look("#85BBF0", "#5D82A8", "#000000", 230, 120, _ROUNDED,
                          "Component: a module inside the core app"),
    Kind.DATA_STORE: _Look("#438DD5", "#2E6295", "#FFFFFF", 240, 130, _CYLINDER, "Data store we run"),
    Kind.EXTERNAL: _Look("#8C8C8C", "#6B6B6B", "#FFFFFF", 240, 120, _ROUNDED,
                         "External system (run by someone else)"),
}

_TEXT_STYLE: Style = {
    "text": 1,
    "html": 1,
    "whiteSpace": "wrap",
    "strokeColor": "none",
    "fillColor": "none",
    "align": "left",
    "verticalAlign": "top",
    "fontFamily": FONT,
    "fontColor": TEXT_COLOR,
}

_LINK_STYLE: Style = {
    "edgeStyle": "orthogonalEdgeStyle",
    "rounded": 1,
    "html": 1,
    "endArrow": "blockThin",
    "endFill": 1,
    "endSize": 10,
    "strokeWidth": 1.5,
    "strokeColor": LINE_COLOR,
    "fontFamily": FONT,
    "fontSize": 11,
    "fontColor": TEXT_COLOR,
    "labelBackgroundColor": "#FFFFFF",
    "jumpStyle": "arc",
    "jumpSize": 10,
}

_ZONE_LOOK: Style = {"dashed": 1, "dashPattern": "10 6", "strokeWidth": 2, "fontSize": 13, "fontStyle": 1}
_BOUNDARY_LOOK: Style = {
    "dashed": 1, "dashPattern": "4 4", "strokeWidth": 1.5, "strokeColor": "#666666", "fillColor": "none",
    "fontColor": "#444444", "fontSize": 12, "fontStyle": 1,
}
_NODE_LOOK: Style = {"strokeWidth": 1.5, "strokeColor": "#7A7A7A", "fillColor": "#FFFFFF", "fontSize": 12}
_NOTE_LOOK: Style = {"fillColor": "#FFFFFF", "strokeColor": "#B0B0B0", "arcSize": 4, "spacing": 10}
_OUT_OF_SCOPE_LOOK: Style = {
    "fillColor": "#FFFFFF", "strokeColor": OUT_OF_SCOPE_COLOR, "fontColor": "#6B6B6B", "dashed": 1,
}
_OUT_OF_SCOPE_LINK: Style = {"dashed": 1, "strokeColor": OUT_OF_SCOPE_COLOR, "fontColor": "#6B6B6B"}


def _box_style(look: Style, align: str = "left", label_left: int = 10) -> Style:
    """Shared style of zones, boundaries, deployment nodes and notes: text starts top left."""
    return {
        "rounded": 1,
        "arcSize": 2,
        "absoluteArcSize": 1,
        "html": 1,
        "whiteSpace": "wrap",
        "align": align,
        "verticalAlign": "top",
        "spacingLeft": label_left,
        "spacingTop": 4,
        "fontFamily": FONT,
        "fontColor": TEXT_COLOR,
        "connectable": 0,
        **look,
    }


class C4Page:
    """One C4 diagram: title, trust zones, elements, links and an automatic legend."""

    def __init__(self, name: str, title: str, subtitle: str) -> None:
        self._page = Page(name)
        self._page.add_shape("title", _title_label(title, subtitle), _TEXT_STYLE, Box(40, 20, 1200, 70))
        self._kinds: set[Kind] = set()
        self._zones: set[Trust] = set()
        self._has_boundary = False
        self._has_node = False
        self._has_out_of_scope = False
        self._area_count = 0

    # Areas. Draw them before the elements inside, so they sit behind them.

    def zone(
        self, trust: Trust, title: str, x: float, y: float, width: float, height: float, label_left: int = 10
    ) -> Shape:
        """A coloured trust zone. `label_left` moves the title to the right, e.g. away from a line."""
        self._zones.add(trust)
        look = {**_ZONE_LOOK, "strokeColor": trust.stroke, "fillColor": trust.fill, "fontColor": trust.stroke}
        label = f"{escape(trust.label.upper())} · {escape(title)}"
        return self._add_area("zone", label, _box_style(look, label_left=label_left), Box(x, y, width, height))

    def boundary(
        self, title: str, x: float, y: float, width: float, height: float, align: str = "left"
    ) -> Shape:
        """A C4 boundary: groups parts that belong together. Says nothing about trust."""
        self._has_boundary = True
        return self._add_area("boundary", escape(title), _box_style(_BOUNDARY_LOOK, align), Box(x, y, width, height))

    def node(self, title: str, technology: str, x: float, y: float, width: float, height: float) -> Shape:
        """A C4 deployment node: a place where things run (AWS account, network, server)."""
        self._has_node = True
        label = f"<b>{escape(title)}</b>"
        if technology:
            label += f' <span style="font-size:11px;color:#555555">[Deployment node: {escape(technology)}]</span>'
        return self._add_area("node", label, _box_style(_NODE_LOOK), Box(x, y, width, height))

    # Things inside the areas

    def add(
        self,
        element: Element,
        x: float,
        y: float,
        width: float | None = None,
        height: float | None = None,
        description: str | None = None,
        key: str | None = None,
    ) -> Shape:
        """Place an element. `description` replaces the catalog text on this diagram only.
        `key` is needed only when the same element appears twice on one page."""
        look = _LOOKS[element.kind]
        self._kinds.add(element.kind)
        style: Style = {
            **look.shape,
            "html": 1,
            "whiteSpace": "wrap",
            "fontFamily": FONT,
            "fillColor": look.fill,
            "strokeColor": look.stroke,
            "fontColor": look.font,
            "spacing": 8,
        }
        if element.kind is Kind.PERSON:
            style.update({"verticalAlign": "bottom", "spacingBottom": 10})
        if element.out_of_scope:
            self._has_out_of_scope = True
            style.update(_OUT_OF_SCOPE_LOOK)
        box = Box(x, y, width or look.width, height or look.height)
        return self._page.add_shape(key or element.id, _element_label(element, description), style, box)

    def note(self, html: str, x: float, y: float, width: float, height: float, font_size: int = 12) -> Shape:
        """A plain explanation box. `html` is trusted markup written in the views."""
        style = _box_style({**_NOTE_LOOK, "fontSize": font_size})
        return self._add_area("note", html, style, Box(x, y, width, height))

    def link(
        self,
        source: Shape,
        target: Shape,
        text: str,
        how: str = "",
        *,
        out_of_scope: bool = False,
        direct: bool = False,
        straight: str | None = None,
        at: float | None = None,
        exit: Side | None = None,
        entry: Side | None = None,
        waypoints: list[tuple[float, float]] | None = None,
        label_position: float = 0,
    ) -> None:
        """Draw an arrow from source to target.

        text, how       what moves, and how it is sent or protected (shown as [how])
        direct          one straight line, also diagonal
        straight        "horizontal" or "vertical": a right-angled arrow kept in one straight line
        at              the exact x or y of that straight line
        exit, entry     where the arrow leaves and enters the shapes
        Use "\\n" in text for a line break.
        """
        style: Style = dict(_LINK_STYLE)
        if direct:
            style.update({"edgeStyle": "none", "rounded": 0})
        if out_of_scope:
            self._has_out_of_scope = True
            style.update(_OUT_OF_SCOPE_LINK)
        if straight:
            style.update(_straight_anchors(source.box, target.box, straight, at))
        if exit:
            style.update({"exitX": exit[0], "exitY": exit[1], "exitDx": 0, "exitDy": 0})
        if entry:
            style.update({"entryX": entry[0], "entryY": entry[1], "entryDx": 0, "entryDy": 0})
        label = _multiline(text)
        if how:
            label += f'<br><i style="font-size:10px;color:#555555">[{_multiline(how)}]</i>'
        self._page.add_link(source, target, label, style, waypoints, label_position)

    def save(self, path: Path) -> None:
        self._add_legend()
        self._page.save(path)

    def _add_area(self, kind: str, label: str, style: Style, box: Box) -> Shape:
        self._area_count += 1
        return self._page.add_shape(f"{kind}-{self._area_count}", label, style, box)

    def _legend_items(self) -> list[tuple[Style, str, tuple[float, float]]]:
        """(swatch style, text, swatch size) for everything used on this page."""
        items = []
        for kind in Kind:
            if kind in self._kinds:
                look = _LOOKS[kind]
                size = (22, 24) if kind is Kind.PERSON else (34, 22)
                items.append(({**look.shape, "fillColor": look.fill, "strokeColor": look.stroke}, look.legend, size))
        for trust in Trust:
            if trust in self._zones:
                swatch = {"dashed": 1, "strokeWidth": 2, "strokeColor": trust.stroke, "fillColor": trust.fill}
                items.append((swatch, f"{trust.label} zone (trust boundary)", (34, 22)))
        if self._has_node:
            items.append((dict(_NODE_LOOK), "Deployment node: where things run", (34, 22)))
        if self._has_boundary:
            items.append((dict(_BOUNDARY_LOOK), "Boundary: parts that belong together", (34, 22)))
        line = {"shape": "line", "strokeWidth": 2, "strokeColor": LINE_COLOR}
        items.append((line, "Arrow: request or data, see label", (34, 22)))
        if self._has_out_of_scope:
            dashed_line = {**line, "dashed": 1, "strokeColor": OUT_OF_SCOPE_COLOR}
            items.append((dashed_line, "Dashed / white: out of scope, named only", (34, 22)))
        return items

    def _add_legend(self) -> None:
        top = self._page.bounds().bottom + 30
        self._page.add_shape("legend-title", "<b>Legend</b>", {**_TEXT_STYLE, "fontSize": 13}, Box(40, top, 200, 22))
        text_style = {**_TEXT_STYLE, "fontSize": 12, "verticalAlign": "middle"}
        for index, (swatch, text, (width, height)) in enumerate(self._legend_items()):
            row, column = divmod(index, LEGEND_COLUMNS)
            x = 40 + column * LEGEND_CELL_WIDTH
            y = top + 30 + row * 34
            self._page.add_shape(f"legend-swatch-{index}", "", {**swatch, "html": 1}, Box(x, y, width, height))
            self._page.add_shape(
                f"legend-text-{index}", escape(text), text_style, Box(x + 44, y - 2, LEGEND_CELL_WIDTH - 50, 26)
            )


def _element_label(element: Element, description: str | None) -> str:
    text = element.description if description is None else description
    tag = f"{element.id} · [{element.kind.value}]"
    parts = [
        f'<b style="font-size:14px">{escape(element.name)}</b>',
        f'<div style="font-size:11px">{escape(tag)}</div>',
    ]
    if text:
        parts.append(f'<div style="font-size:12px;margin-top:6px">{_multiline(text)}</div>')
    if element.technology:
        parts.append(
            f'<div style="font-size:10.5px;font-style:italic;margin-top:4px">{escape(element.technology)}</div>'
        )
    return "".join(parts)


def _title_label(title: str, subtitle: str) -> str:
    return (
        f'<b style="font-size:20px">{escape(title)}</b>'
        f'<div style="font-size:13px;color:#555555;margin-top:4px">{escape(subtitle)}</div>'
    )


def _multiline(text: str) -> str:
    return escape(text).replace("\n", "<br>")


def _straight_anchors(source: Box, target: Box, direction: str, at: float | None) -> Style:
    """Exit and entry points that make a right-angled arrow one straight line."""
    if direction == "horizontal":
        line = _pick_line(max(source.y, target.y), min(source.bottom, target.bottom), at, direction)
        forward = source.center_x < target.center_x
        return {
            "exitX": 1 if forward else 0,
            "exitY": round((line - source.y) / source.height, 4),
            "entryX": 0 if forward else 1,
            "entryY": round((line - target.y) / target.height, 4),
        }
    if direction == "vertical":
        line = _pick_line(max(source.x, target.x), min(source.right, target.right), at, direction)
        forward = source.center_y < target.center_y
        return {
            "exitX": round((line - source.x) / source.width, 4),
            "exitY": 1 if forward else 0,
            "entryX": round((line - target.x) / target.width, 4),
            "entryY": 0 if forward else 1,
        }
    raise ValueError(f"Unknown direction '{direction}', use 'horizontal' or 'vertical'")


def _pick_line(low: float, high: float, at: float | None, direction: str) -> float:
    if low >= high:
        raise ValueError(f"The shapes do not overlap, so a {direction} straight line is impossible")
    line = (low + high) / 2 if at is None else at
    if not low <= line <= high:
        raise ValueError(f"Line position {line} is outside the shared range {low}-{high}")
    return line
