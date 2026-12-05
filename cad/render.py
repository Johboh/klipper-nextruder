"""Solid, black-outlined, multi-view PNG renderer for build123d shapes.

Each tessellated triangle is filled with the part colour (painter's algorithm,
far to near) and the hidden-line-removed visible edges are drawn on top in
black.  Several views are placed side by side in one PNG; each part in an
assembly can have its own colour.  Set ``shaded=True`` for flat directional
shading instead of uniform fills.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

from build123d import Compound, Drawing, Shape, Vector
from OCP.BRepTools import BRepTools
from PIL import Image, ImageDraw, ImageFont

Color = tuple[float, float, float]
RGB = tuple[int, int, int]
View = tuple[str, tuple[float, float, float]]

# Shared component palette so the same part keeps its colour in every render.
PART_COLORS: dict[str, Color] = {
    "blue": (0.30, 0.50, 0.75),
    "orange": (0.95, 0.52, 0.12),
    "teal": (0.12, 0.62, 0.62),
    "purple": (0.55, 0.35, 0.75),
    "green": (0.30, 0.65, 0.35),
    "gray": (0.55, 0.56, 0.58),
    "steel": (0.55, 0.62, 0.70),
    "red": (0.82, 0.30, 0.30),
}

# The first view is the isometric direction used by the preview renders.
DEFAULT_VIEWS: tuple[View, ...] = (
    ("Isometric", (1.0, -1.0, 1.0)),
    ("Front-right", (-1.0, -1.0, 1.0)),
    ("Rear-left", (1.0, 1.0, 1.0)),
)

AMBIENT: float = 0.42
SHADE_LEVELS: int = 32
DEFAULT_LINE_WEIGHT: float = 0.22

_FONT_CANDIDATES: tuple[str, ...] = (
    "C:/Windows/Fonts/segoeui.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
)


@dataclass(frozen=True)
class RenderPart:
    """One coloured component in a render.

    ``tolerance`` / ``angular_tolerance`` override the render-wide tessellation
    settings for this component.  Large reference assemblies can use a coarser
    mesh while the printed parts stay smooth.
    """

    shape: Shape
    color: Color
    label: str = ""
    tolerance: float | None = None
    angular_tolerance: float | None = None


def _rgb(color: Color, scale: float = 1.0) -> RGB:
    return tuple(
        max(0, min(255, round(c * scale * 255))) for c in color
    )  # type: ignore[return-value]


def _hex_to_rgb(hex_color: str) -> RGB:
    s = hex_color.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def _load_font(size_px: int, *, bold: bool = False) -> ImageFont.ImageFont:
    candidates = _FONT_CANDIDATES
    if bold:
        candidates = (
            "C:/Windows/Fonts/segoeuib.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            *_FONT_CANDIDATES,
        )
    for font_path in candidates:
        if Path(font_path).exists():
            try:
                return ImageFont.truetype(font_path, size_px)
            except OSError:
                continue
    return ImageFont.load_default(size=size_px)


def _view_basis(
    look_from: tuple[float, float, float],
) -> tuple[Vector, Vector, Vector]:
    view = Vector(look_from).normalized()
    up = Vector((0.0, 0.0, 1.0))
    right = up.cross(view)
    if right.length < 1e-9:  # looking straight down: pick a stable right axis
        right = Vector((1.0, 0.0, 0.0))
    right = right.normalized()
    screen_up = view.cross(right)
    return view, right, screen_up


def _edge_points(edge) -> list[tuple[float, float]]:
    """Sample a projected edge into 2D points."""

    length = edge.length
    if length < 1e-9:
        return []
    geometry = edge.geom_type.name
    if geometry == "LINE":
        count = 1
    else:
        count = max(4, min(96, int(length / 0.6) + 1))
    points = [edge.position_at(i / count) for i in range(count + 1)]
    return [(point.X, point.Y) for point in points]


def _legend_width(parts: Sequence[RenderPart], font_size: float) -> float:
    char_width = font_size * 0.55
    return sum(3.6 + 2.0 + len(part.label) * char_width + 7.0 for part in parts)


def render_png(
    parts: Sequence[RenderPart],
    path: str | Path,
    *,
    views: Sequence[View] = DEFAULT_VIEWS,
    title: str | None = None,
    legend: bool = True,
    tolerance: float = 0.5,
    angular_tolerance: float = 0.5,
    line_weight: float = DEFAULT_LINE_WEIGHT,
    background: str = "#ffffff",
    margin: float = 5.0,
    padding: float = 5.0,
    gap: float = 7.0,
    font_size: float = 3.2,
    shaded: bool = False,
    target_width_px: int = 1800,
    max_height_px: int = 1200,
    supersample: int = 2,
) -> Path:
    """Render *parts* into a single multi-view PNG at *path*."""

    parts = list(parts)
    if not parts:
        raise ValueError("render_png requires at least one part")

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    # Tessellate once per part.  Drop any prior fine STL mesh first so the
    # render uses the requested preview resolution.
    meshes: list[tuple[RenderPart, list[Vector], list[tuple[int, int, int]]]] = []
    for part in parts:
        BRepTools.Clean_s(part.shape.wrapped)
        part_tolerance = (
            part.tolerance if part.tolerance is not None else tolerance
        )
        part_angular = (
            part.angular_tolerance
            if part.angular_tolerance is not None
            else angular_tolerance
        )
        vertices, triangles = part.shape.tessellate(part_tolerance, part_angular)
        meshes.append((part, vertices, triangles))

    combined = Compound(children=[part.shape for part in parts])

    view_title_height = font_size * 1.8
    title_height = font_size * 2.0 if title else 0.0
    legend_height = font_size * 2.4 if legend and len(parts) > 1 else 0.0

    rendered_views: list[dict] = []
    for view_title, look_from in views:
        view, right, screen_up = _view_basis(look_from)
        light = (view * 0.9 + right * 0.35 + screen_up * 0.55).normalized()

        drawing = Drawing(
            combined, look_at=(0, 0, 0), look_from=look_from, with_hidden=False
        )

        triangles_out: list[tuple[float, RGB, list[tuple[float, float]]]] = []
        min_x = min_y = math.inf
        max_x = max_y = -math.inf

        for part, vertices, triangles in meshes:
            projected = [
                (vertex.dot(right), vertex.dot(screen_up), vertex.dot(view))
                for vertex in vertices
            ]
            for index_a, index_b, index_c in triangles:
                a = vertices[index_a]
                b = vertices[index_b]
                c = vertices[index_c]
                normal = (b - a).cross(c - a)
                if normal.length < 1e-12:
                    continue
                normal = normal.normalized()
                # build123d's tessellation uses consistent outward winding, so
                # dropping back faces leaves disjoint front-facing regions.
                if normal.dot(view) <= 0.0:
                    continue
                if shaded:
                    diffuse = max(0.0, normal.dot(light))
                    level = round(
                        (AMBIENT + (1.0 - AMBIENT) * diffuse) * SHADE_LEVELS
                    )
                    level = max(1, min(SHADE_LEVELS, level))
                    color = _rgb(part.color, level / SHADE_LEVELS)
                else:
                    color = _rgb(part.color)

                pa = projected[index_a]
                pb = projected[index_b]
                pc = projected[index_c]
                depth = (pa[2] + pb[2] + pc[2]) / 3.0
                polygon = [(pa[0], pa[1]), (pb[0], pb[1]), (pc[0], pc[1])]
                triangles_out.append((depth, color, polygon))
                for x, y in polygon:
                    min_x = min(min_x, x)
                    max_x = max(max_x, x)
                    min_y = min(min_y, y)
                    max_y = max(max_y, y)

        outlines: list[list[tuple[float, float]]] = []
        for edge in drawing.visible_lines.edges():
            points = _edge_points(edge)
            if len(points) < 2:
                continue
            for x, y in points:
                min_x = min(min_x, x)
                max_x = max(max_x, x)
                min_y = min(min_y, y)
                max_y = max(max_y, y)
            outlines.append(points)

        triangles_out.sort(key=lambda item: item[0])
        rendered_views.append(
            {
                "title": view_title,
                "min_x": min_x,
                "max_x": max_x,
                "min_y": min_y,
                "max_y": max_y,
                "triangles": triangles_out,
                "outlines": outlines,
            }
        )

    max_width = max(view["max_x"] - view["min_x"] for view in rendered_views)
    max_height = max(view["max_y"] - view["min_y"] for view in rendered_views)
    cell_width = max_width + 2.0 * padding
    cell_height = max_height + 2.0 * padding

    total_width = (
        2.0 * margin
        + len(rendered_views) * cell_width
        + (len(rendered_views) - 1) * gap
    )
    content_top = margin + title_height + view_title_height
    total_height = (
        content_top
        + cell_height
        + (legend_height if legend_height else 0.0)
        + margin
    )

    px_per_mm = min(target_width_px / total_width, max_height_px / total_height)
    out_w = max(1, round(total_width * px_per_mm))
    out_h = max(1, round(total_height * px_per_mm))
    ss = max(1, supersample)
    s = px_per_mm * ss

    img = Image.new("RGB", (out_w * ss, out_h * ss), _hex_to_rgb(background))
    draw = ImageDraw.Draw(img)

    title_font = _load_font(max(12, round(font_size * 1.25 * s)), bold=True)
    label_font = _load_font(max(10, round(font_size * s)))

    if title:
        draw.text(
            ((total_width / 2.0) * s, (margin + font_size * 0.9) * s),
            title,
            fill=(17, 17, 17),
            font=title_font,
            anchor="mm",
        )

    stroke_w = max(1, round(line_weight * s))
    for index, view in enumerate(rendered_views):
        cell_x = margin + index * (cell_width + gap)
        view_width = view["max_x"] - view["min_x"]
        view_height = view["max_y"] - view["min_y"]
        translate_x = (
            cell_x + padding + (max_width - view_width) / 2.0 - view["min_x"]
        )
        translate_y = (
            content_top
            + padding
            + (max_height - view_height) / 2.0
            + view["max_y"]
        )

        draw.text(
            (
                (cell_x + cell_width / 2.0) * s,
                (content_top - font_size * 0.75) * s,
            ),
            view["title"],
            fill=(34, 34, 34),
            font=label_font,
            anchor="mm",
        )

        for _, color, polygon in view["triangles"]:
            pts = [((translate_x + x) * s, (translate_y - y) * s) for x, y in polygon]
            draw.polygon(pts, fill=color, outline=color)

        for pts_mm in view["outlines"]:
            pts = [((translate_x + x) * s, (translate_y - y) * s) for x, y in pts_mm]
            draw.line(pts, fill=(17, 17, 17), width=stroke_w, joint="curve")

    if legend_height:
        legend_y = content_top + cell_height + font_size * 0.4
        total_legend_width = _legend_width(parts, font_size)
        legend_x = (total_width - total_legend_width) / 2.0
        swatch_w = max(1, round(0.15 * s))
        for part in parts:
            draw.rectangle(
                [
                    legend_x * s,
                    legend_y * s,
                    (legend_x + 3.6) * s,
                    (legend_y + 3.6) * s,
                ],
                fill=_rgb(part.color),
                outline=(17, 17, 17),
                width=swatch_w,
            )
            legend_x += 5.6
            if part.label:
                draw.text(
                    (legend_x * s, (legend_y + 1.8) * s),
                    part.label,
                    fill=(34, 34, 34),
                    font=label_font,
                    anchor="lm",
                )
                legend_x += len(part.label) * font_size * 0.55 + 7.0
            else:
                legend_x += 7.0

    if ss > 1:
        img = img.resize((out_w, out_h), Image.Resampling.LANCZOS)
    img.save(path, format="PNG", optimize=True)
    return path


def main(argv: Sequence[str] | None = None) -> None:
    """Render a standalone STEP file to a multi-view PNG from the CLI."""

    import argparse

    from build123d import import_step

    parser = argparse.ArgumentParser(description="Render a STEP file to PNG.")
    parser.add_argument("step_path", type=Path)
    parser.add_argument("png_path", type=Path)
    parser.add_argument("--title", default=None)
    parser.add_argument("--color", default="gray", choices=tuple(PART_COLORS))
    args = parser.parse_args(argv)

    shape = import_step(args.step_path)
    render_png(
        [RenderPart(shape, PART_COLORS[args.color], args.title or args.step_path.stem)],
        args.png_path,
        title=args.title or args.step_path.stem,
        legend=False,
    )


if __name__ == "__main__":
    main()
