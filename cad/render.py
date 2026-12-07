"""Solid, black-outlined, multi-view PNG renderer for build123d shapes.

Each tessellated triangle is filled with the part colour via an exact per-pixel
NumPy Z-buffer and the hidden-line-removed visible edges are drawn on top in
black.  Several views are laid out in one PNG (single row or 2D grid); each
part in an assembly can have its own colour.  Set ``shaded=True`` for flat
directional shading instead of uniform fills.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

import numpy as np
from build123d import Compound, Drawing, Shape, Vector
from OCP.BRepTools import BRepTools
from PIL import Image, ImageDraw, ImageFont

from cad._zbuf import rasterize_zbuffer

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
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    view = Vector(look_from).normalized()
    up = Vector((0.0, 0.0, 1.0))
    right = up.cross(view)
    if right.length < 1e-9:  # looking straight down: pick a stable right axis
        right = Vector((1.0, 0.0, 0.0))
    right = right.normalized()
    screen_up = view.cross(right)
    return (
        np.array([view.X, view.Y, view.Z], dtype=np.float64),
        np.array([right.X, right.Y, right.Z], dtype=np.float64),
        np.array([screen_up.X, screen_up.Y, screen_up.Z], dtype=np.float64),
    )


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


def _wrap_legend_mm(
    parts: Sequence[RenderPart], font_size: float, max_width_mm: float
) -> list[list[tuple[RenderPart, float]]]:
    """Group legend entries into rows that fit inside ``max_width_mm``."""

    char_width = font_size * 0.56
    rows: list[list[tuple[RenderPart, float]]] = []
    cur: list[tuple[RenderPart, float]] = []
    used = 0.0
    for part in parts:
        item_w = 3.6 + 2.0 + len(part.label) * char_width + 7.0
        if cur and used + item_w > max_width_mm:
            rows.append(cur)
            cur = []
            used = 0.0
        cur.append((part, item_w))
        used += item_w
    if cur:
        rows.append(cur)
    return rows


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
    max_height_px: int = 1400,
    supersample: int = 2,
    cols: int | None = None,
) -> Path:
    """Render *parts* into a single multi-view PNG at *path*."""

    parts = list(parts)
    if not parts:
        raise ValueError("render_png requires at least one part")

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    # Tessellate once per part.  Drop any prior fine STL mesh first so the
    # render uses the requested preview resolution.
    tri_verts_list: list[np.ndarray] = []
    tri_norms_list: list[np.ndarray] = []
    tri_colors_list: list[np.ndarray] = []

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
        if not vertices or not triangles:
            continue
        v_arr = np.array([(v.X, v.Y, v.Z) for v in vertices], dtype=np.float64)
        t_arr = np.array(triangles, dtype=np.int32)
        tv = v_arr[t_arr]
        raw_n = np.cross(tv[:, 1] - tv[:, 0], tv[:, 2] - tv[:, 0])
        n_len = np.linalg.norm(raw_n, axis=1)
        keep = n_len > 1e-12
        if not np.any(keep):
            continue
        tv = tv[keep]
        norms = raw_n[keep] / n_len[keep, None]
        tri_verts_list.append(tv)
        tri_norms_list.append(norms)
        tri_colors_list.append(
            np.broadcast_to(np.array(part.color, dtype=np.float64), (len(tv), 3)).copy()
        )

    all_tv = np.concatenate(tri_verts_list, axis=0)
    all_norms = np.concatenate(tri_norms_list, axis=0)
    all_colors = np.concatenate(tri_colors_list, axis=0)

    combined = Compound(children=[part.shape for part in parts])

    rendered_views: list[dict] = []
    for view_title, look_from in views:
        view, right, screen_up = _view_basis(look_from)
        light = 0.9 * view + 0.35 * right + 0.55 * screen_up
        light /= np.linalg.norm(light)

        drawing = Drawing(
            combined, look_at=(0, 0, 0), look_from=look_from, with_hidden=False
        )

        px = all_tv @ right
        py = all_tv @ screen_up
        pz = all_tv @ view

        if shaded:
            ndotv = all_norms @ view
            norms = np.where(ndotv[:, None] < 0.0, -all_norms, all_norms)
            diffuse = np.maximum(0.0, norms @ light)
            level = np.clip(
                np.round((AMBIENT + (1.0 - AMBIENT) * diffuse) * SHADE_LEVELS),
                1.0,
                float(SHADE_LEVELS),
            )
            rgb = np.clip(
                np.round(all_colors * (level[:, None] / SHADE_LEVELS) * 255.0),
                0.0,
                255.0,
            ).astype(np.uint8)
        else:
            rgb = np.clip(np.round(all_colors * 255.0), 0.0, 255.0).astype(np.uint8)

        min_x = float(px.min())
        max_x = float(px.max())
        min_y = float(py.min())
        max_y = float(py.max())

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

        rendered_views.append(
            {
                "title": view_title,
                "min_x": min_x,
                "max_x": max_x,
                "min_y": min_y,
                "max_y": max_y,
                "px": px,
                "py": py,
                "pz": pz,
                "rgb": rgb,
                "outlines": outlines,
            }
        )

    n_views = len(rendered_views)
    if cols is None:
        cols = 3 if n_views >= 5 else (2 if n_views == 4 else n_views)
    rows = math.ceil(n_views / cols)

    max_width = max(view["max_x"] - view["min_x"] for view in rendered_views)
    max_height = max(view["max_y"] - view["min_y"] for view in rendered_views)
    cell_width = max_width + 2.0 * padding
    cell_height = max_height + 2.0 * padding

    view_title_height = font_size * 1.8
    title_height = font_size * 2.0 if title else 0.0

    total_width = 2.0 * margin + cols * cell_width + (cols - 1) * gap
    legend_rows = (
        _wrap_legend_mm(parts, font_size, total_width - 2.0 * margin)
        if legend and len(parts) > 1
        else []
    )
    legend_row_h = font_size * 2.1
    legend_height = (
        (len(legend_rows) * legend_row_h + font_size * 0.6) if legend_rows else 0.0
    )

    row_stride = view_title_height + cell_height + gap
    grid_top = margin + title_height
    grid_height = rows * (view_title_height + cell_height) + (rows - 1) * gap
    total_height = grid_top + grid_height + legend_height + margin

    px_per_mm = min(target_width_px / total_width, max_height_px / total_height)
    out_w = max(1, round(total_width * px_per_mm))
    out_h = max(1, round(total_height * px_per_mm))
    ss = max(1, supersample)
    s = px_per_mm * ss

    bg_rgb = _hex_to_rgb(background)
    img = Image.new("RGB", (out_w * ss, out_h * ss), bg_rgb)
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
    cell_w_px = max(1, math.ceil(cell_width * s))
    cell_h_px = max(1, math.ceil(cell_height * s))

    for index, view in enumerate(rendered_views):
        r, c = divmod(index, cols)
        cell_x = margin + c * (cell_width + gap)
        cell_y = grid_top + r * row_stride + view_title_height

        view_width = view["max_x"] - view["min_x"]
        view_height = view["max_y"] - view["min_y"]
        local_tx = padding + (max_width - view_width) / 2.0 - view["min_x"]
        local_ty = padding + (max_height - view_height) / 2.0 + view["max_y"]

        draw.text(
            (
                (cell_x + cell_width / 2.0) * s,
                (cell_y - font_size * 0.75) * s,
            ),
            view["title"],
            fill=(34, 34, 34),
            font=label_font,
            anchor="mm",
        )

        # Rasterize triangle fills in the cell via exact per-pixel Z-buffer
        sx = (local_tx + view["px"]) * s
        sy = (local_ty - view["py"]) * s
        xy = np.stack((sx, sy), axis=2)
        cell_arr = rasterize_zbuffer(
            cell_w_px, cell_h_px, xy, view["pz"], view["rgb"], bg_rgb=bg_rgb
        )
        paste_x = round(cell_x * s)
        paste_y = round(cell_y * s)
        img.paste(Image.fromarray(cell_arr, mode="RGB"), (paste_x, paste_y))

        # Draw exact HLR visible outlines on top (same sub-pixel offset as paste)
        for pts_mm in view["outlines"]:
            pts = [
                (paste_x + (local_tx + x) * s, paste_y + (local_ty - y) * s)
                for x, y in pts_mm
            ]
            draw.line(pts, fill=(17, 17, 17), width=stroke_w, joint="curve")

    if legend_rows:
        swatch_w = max(1, round(0.15 * s))
        base_y = grid_top + grid_height + font_size * 0.5
        for row_idx, row in enumerate(legend_rows):
            row_w = sum(w for _, w in row) - 7.0
            legend_x = (total_width - row_w) / 2.0
            legend_y = base_y + row_idx * legend_row_h
            for part, item_w in row:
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
                if part.label:
                    draw.text(
                        ((legend_x + 5.6) * s, (legend_y + 1.8) * s),
                        part.label,
                        fill=(34, 34, 34),
                        font=label_font,
                        anchor="lm",
                    )
                legend_x += item_w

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
