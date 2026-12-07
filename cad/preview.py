"""Fast Z-buffered flat-shaded preview renderer for large fit/clearance scenes.

``cad.render.render_png`` draws exact hidden-line outlines, which takes many
minutes on the full Nextruder and printer reference assemblies.  This renderer
tessellates once and rasterizes every triangle through an exact per-pixel NumPy
Z-buffer with camera-relative key + fill lighting and subtle silhouette edges.
Use it for integration/fit previews; individual parts keep using ``cad.render``.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from build123d import Shape, Vector
from PIL import Image, ImageDraw, ImageFont

from cad._zbuf import rasterize_zbuffer

Color = tuple[float, float, float]
View = tuple[str, tuple[float, float, float]]

TILE_PX: int = 760
AMBIENT: float = 0.34
KEY_WEIGHT: float = 0.54
FILL_WEIGHT: float = 0.12
FONT: str = "C:/Windows/Fonts/segoeui.ttf"
FONT_BOLD: str = "C:/Windows/Fonts/segoeuib.ttf"


@dataclass(frozen=True)
class PreviewPart:
    shape: Shape
    color: Color
    label: str = ""


def _font(path: str, size: int) -> ImageFont.ImageFont:
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default(size=size)


def _tessellate(shape: Shape, tolerance: float) -> tuple[np.ndarray, np.ndarray]:
    """Return ``(verts (V, 3) float64, tris (T, 3) int32)``."""

    try:
        verts, tris = shape.tessellate(tolerance, 0.6)
    except AttributeError:  # a face without triangulation: mesh face by face, skip failures
        verts = []
        tris = []
        for face in shape.faces():
            try:
                fv, ft = face.tessellate(tolerance, 0.6)
            except AttributeError:
                continue
            offset = len(verts)
            verts += fv
            tris += [(a + offset, b + offset, c + offset) for a, b, c in ft]
    if not verts or not tris:
        return np.empty((0, 3), dtype=np.float64), np.empty((0, 3), dtype=np.int32)
    v_arr = np.array([(v.X, v.Y, v.Z) for v in verts], dtype=np.float64)
    t_arr = np.array(tris, dtype=np.int32)
    return v_arr, t_arr


def _basis(
    look_from: tuple[float, float, float], up: tuple[float, float, float]
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    view = Vector(look_from).normalized()
    right = Vector(up).cross(view)
    if right.length < 1e-9:
        right = Vector(1, 0, 0)
    right = right.normalized()
    screen_up = view.cross(right)
    return (
        np.array([view.X, view.Y, view.Z], dtype=np.float64),
        np.array([right.X, right.Y, right.Z], dtype=np.float64),
        np.array([screen_up.X, screen_up.Y, screen_up.Z], dtype=np.float64),
    )


def _layout_legend(
    parts: Sequence[PreviewPart],
    draw: ImageDraw.ImageDraw,
    font: ImageFont.ImageFont,
    max_width: int,
    margin_x: int = 40,
) -> list[list[tuple[Color, str, int]]]:
    """Wrap labelled parts into legend rows that fit within ``max_width``."""

    rows: list[list[tuple[Color, str, int]]] = []
    cur: list[tuple[Color, str, int]] = []
    x = margin_x
    limit = max_width - margin_x
    for part in parts:
        if not part.label:
            continue
        item_w = 30 + int(draw.textlength(part.label, font=font)) + 24
        if cur and x + item_w > limit:
            rows.append(cur)
            cur = []
            x = margin_x
        cur.append((part.color, part.label, item_w))
        x += item_w
    if cur:
        rows.append(cur)
    return rows


def render_preview(
    parts: Sequence[PreviewPart],
    path: str | Path,
    views: Sequence[View],
    *,
    title: str = "",
    up: tuple[float, float, float] = (0.0, 0.0, 1.0),
    tolerance: float = 0.8,
    tile_px: int = TILE_PX,
    cols: int | None = None,
    supersample: int = 2,
    edge_darken: float = 0.42,
) -> Path:
    """Render *parts* into one PNG with one Z-buffered tile per view (common scale)."""

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    parts = list(parts)
    if not parts or not views:
        raise ValueError("render_preview requires parts and views")

    # Pre-tessellate once and build per-triangle vertex & normal arrays.
    tri_verts_list: list[np.ndarray] = []
    tri_norms_list: list[np.ndarray] = []
    tri_colors_list: list[np.ndarray] = []
    tri_pids_list: list[np.ndarray] = []

    for pid, part in enumerate(parts):
        verts, tris = _tessellate(part.shape, tolerance)
        if len(tris) == 0:
            continue
        tv = verts[tris]  # (T, 3, 3)
        raw_n = np.cross(tv[:, 1] - tv[:, 0], tv[:, 2] - tv[:, 0])
        n_len = np.linalg.norm(raw_n, axis=1)
        keep = n_len > 1e-12
        if not np.any(keep):
            continue
        tv = tv[keep]
        norms = raw_n[keep] / n_len[keep, None]
        tri_verts_list.append(tv)
        tri_norms_list.append(norms)
        tri_colors_list.append(np.broadcast_to(np.array(part.color, dtype=np.float64), (len(tv), 3)).copy())
        tri_pids_list.append(np.full(len(tv), pid, dtype=np.int32))

    all_tv = np.concatenate(tri_verts_list, axis=0)      # (N, 3, 3)
    all_norms = np.concatenate(tri_norms_list, axis=0)   # (N, 3)
    all_colors = np.concatenate(tri_colors_list, axis=0) # (N, 3)
    all_pids = np.concatenate(tri_pids_list, axis=0)     # (N,)

    # Project all views first to find a common scale across tiles.
    projected_views = []
    for view_title, look_from in views:
        view, right, screen_up = _basis(look_from, up)
        px = all_tv @ right      # (N, 3)
        py = all_tv @ screen_up  # (N, 3)
        pz = all_tv @ view       # (N, 3)

        # Camera-relative key + fill light with two-sided normal flip so rear
        # and underside views remain evenly lit and readable.
        ndotv = all_norms @ view
        norms = np.where(ndotv[:, None] < 0.0, -all_norms, all_norms)
        key_dir = 0.65 * view + 0.35 * right + 0.55 * screen_up
        key_dir /= np.linalg.norm(key_dir)
        fill_dir = 0.35 * view - 0.50 * right - 0.25 * screen_up
        fill_dir /= np.linalg.norm(fill_dir)
        shade = (
            AMBIENT
            + KEY_WEIGHT * np.maximum(0.0, norms @ key_dir)
            + FILL_WEIGHT * np.maximum(0.0, norms @ fill_dir)
        )
        rgb = np.clip(all_colors * shade[:, None] * 255.0, 0.0, 255.0).astype(np.uint8)
        box = (float(px.min()), float(px.max()), float(py.min()), float(py.max()))
        projected_views.append((view_title, px, py, pz, rgb, box))

    pad_px = 18
    usable_px = tile_px - 2 * pad_px
    scale = min(
        min(usable_px / max(1e-9, b[1] - b[0]), usable_px / max(1e-9, b[3] - b[2]))
        for *_, b in projected_views
    )

    n_views = len(projected_views)
    if cols is None:
        cols = 3 if n_views >= 5 else (2 if n_views == 4 else n_views)
    rows = math.ceil(n_views / cols)

    gap_x = 36
    gap_y = 48
    margin_x = 40
    header_h = 64 if title else 24
    view_label_h = 34

    width = cols * tile_px + (cols - 1) * gap_x + 2 * margin_x
    font = _font(FONT, 22)
    legend_font = _font(FONT, 20)
    tmp_draw = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    legend_rows = _layout_legend(parts, tmp_draw, legend_font, width, margin_x=margin_x)
    legend_row_h = 34
    legend_h = (len(legend_rows) * legend_row_h + 28) if legend_rows else 20

    height = header_h + rows * (view_label_h + tile_px) + (rows - 1) * gap_y + legend_h + 24

    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    if title:
        draw.text((margin_x, 16), title, fill=(17, 17, 17), font=_font(FONT_BOLD, 26))

    ss = max(1, supersample)
    tile_ss = tile_px * ss
    scale_ss = scale * ss

    for i, (view_title, px, py, pz, rgb, box) in enumerate(projected_views):
        r, c = divmod(i, cols)
        ox = margin_x + c * (tile_px + gap_x)
        oy_label = header_h + r * (view_label_h + tile_px + gap_y)
        oy = oy_label + view_label_h
        draw.text((ox, oy_label), view_title, fill=(34, 34, 34), font=font)

        cx = (box[0] + box[1]) * 0.5
        cy = (box[2] + box[3]) * 0.5
        sx = tile_ss * 0.5 + (px - cx) * scale_ss
        sy = tile_ss * 0.5 - (py - cy) * scale_ss
        xy = np.stack((sx, sy), axis=2)  # (N, 3, 2)

        tile_arr = rasterize_zbuffer(
            tile_ss,
            tile_ss,
            xy,
            pz,
            rgb,
            bg_rgb=(255, 255, 255),
            part_ids=all_pids,
            edge_darken=edge_darken,
        )
        tile_img = Image.fromarray(tile_arr, mode="RGB")
        if ss > 1:
            tile_img = tile_img.resize((tile_px, tile_px), Image.Resampling.LANCZOS)
        img.paste(tile_img, (ox, oy))

    if legend_rows:
        y0 = height - legend_h + 4
        for row_idx, row in enumerate(legend_rows):
            x = margin_x
            y = y0 + row_idx * legend_row_h
            for color, label, item_w in row:
                swatch = tuple(int(255 * ch) for ch in color)
                draw.rectangle((x, y + 4, x + 22, y + 26), fill=swatch, outline=(17, 17, 17))
                draw.text((x + 30, y + 1), label, fill=(34, 34, 34), font=legend_font)
                x += item_w

    img.save(path, format="PNG", optimize=True)
    return path
