"""Tiny writer for draw.io files.

Knows only boxes, shapes, links and styles. The C4 look lives in c4.py.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

Style = dict[str, str | int | float]


def style_to_text(style: Style) -> str:
    return "".join(f"{key}={value};" for key, value in style.items())


@dataclass(frozen=True)
class Box:
    """Position and size of a shape on the page, in pixels."""

    x: float
    y: float
    width: float
    height: float

    @property
    def right(self) -> float:
        return self.x + self.width

    @property
    def bottom(self) -> float:
        return self.y + self.height

    @property
    def center_x(self) -> float:
        return self.x + self.width / 2

    @property
    def center_y(self) -> float:
        return self.y + self.height / 2


@dataclass
class Shape:
    id: str
    label: str
    style: Style
    box: Box


@dataclass
class Link:
    id: str
    source: Shape
    target: Shape
    label: str
    style: Style
    waypoints: list[tuple[float, float]] = field(default_factory=list)
    label_position: float = 0  # -1 = at the source, 0 = middle, 1 = at the target


class Page:
    """One draw.io page. Shapes are drawn in the order they are added."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.shapes: list[Shape] = []
        self.links: list[Link] = []

    def add_shape(self, shape_id: str, label: str, style: Style, box: Box) -> Shape:
        if any(existing.id == shape_id for existing in self.shapes):
            raise ValueError(f"Shape id '{shape_id}' is used twice on page '{self.name}'")
        shape = Shape(shape_id, label, style, box)
        self.shapes.append(shape)
        return shape

    def add_link(
        self,
        source: Shape,
        target: Shape,
        label: str,
        style: Style,
        waypoints: list[tuple[float, float]] | None = None,
        label_position: float = 0,
    ) -> Link:
        link_id = f"link-{len(self.links) + 1}"
        link = Link(link_id, source, target, label, style, waypoints or [], label_position)
        self.links.append(link)
        return link

    def bounds(self) -> Box:
        left = min(shape.box.x for shape in self.shapes)
        top = min(shape.box.y for shape in self.shapes)
        right = max(shape.box.right for shape in self.shapes)
        bottom = max(shape.box.bottom for shape in self.shapes)
        return Box(left, top, right - left, bottom - top)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        tree = ET.ElementTree(self._to_xml())
        ET.indent(tree, space="  ")
        tree.write(path, encoding="utf-8", xml_declaration=False)

    def _to_xml(self) -> ET.Element:
        page_size = self.bounds()
        mxfile = ET.Element("mxfile", host="generator", type="device")
        diagram = ET.SubElement(mxfile, "diagram", id=_slug(self.name), name=self.name)
        model = ET.SubElement(
            diagram,
            "mxGraphModel",
            grid="1",
            gridSize="10",
            guides="1",
            tooltips="1",
            connect="1",
            arrows="1",
            fold="1",
            page="1",
            pageScale="1",
            pageWidth=str(round(page_size.right)),
            pageHeight=str(round(page_size.bottom)),
            math="0",
            shadow="0",
        )
        root = ET.SubElement(model, "root")
        ET.SubElement(root, "mxCell", id="0")
        ET.SubElement(root, "mxCell", id="1", parent="0")
        for shape in self.shapes:
            root.append(_shape_xml(shape))
        for link in self.links:
            root.append(_link_xml(link))
        return mxfile


def _shape_xml(shape: Shape) -> ET.Element:
    cell = ET.Element(
        "mxCell",
        id=shape.id,
        value=shape.label,
        style=style_to_text(shape.style),
        vertex="1",
        parent="1",
    )
    ET.SubElement(
        cell,
        "mxGeometry",
        {
            "x": _number(shape.box.x),
            "y": _number(shape.box.y),
            "width": _number(shape.box.width),
            "height": _number(shape.box.height),
            "as": "geometry",
        },
    )
    return cell


def _link_xml(link: Link) -> ET.Element:
    cell = ET.Element(
        "mxCell",
        id=link.id,
        value=link.label,
        style=style_to_text(link.style),
        edge="1",
        parent="1",
        source=link.source.id,
        target=link.target.id,
    )
    geometry = ET.SubElement(cell, "mxGeometry", {"relative": "1", "as": "geometry"})
    if link.label_position:
        geometry.set("x", _number(link.label_position))
    if link.waypoints:
        points = ET.SubElement(geometry, "Array", {"as": "points"})
        for x, y in link.waypoints:
            ET.SubElement(points, "mxPoint", x=_number(x), y=_number(y))
    return cell


def _number(value: float) -> str:
    return str(round(value, 2)).removesuffix(".0")


def _slug(text: str) -> str:
    return "".join(char.lower() if char.isalnum() else "-" for char in text).strip("-")
