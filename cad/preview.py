"""Fast flat-shaded preview renderer for large fit/clearance scenes.

``cad.render.render_png`` draws exact hidden-line outlines, which takes many
minutes on the full Nextruder and printer reference assemblies.  This renderer
tessellates once and paints triangles back to front (painter's algorithm, no
outlines), which is enough to judge fit and clearances.  Use it only for
integration/fit previews; part renders keep using ``cad.render``.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from build123d import Shape, Vector
from PIL import Image, ImageDraw, ImageFont

Color = tuple[float, float, float]
View = tuple[str, tuple[float, float, float]]

TILE_PX: int = 800
AMBIENT: float = 0.45
LIGHT: tuple[float, float, float] = (0.4, 0.8, 0.6)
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


def _tessellate(shape: Shape, tolerance: float) -> tuple[list[Vector], list[tuple[int, int, int]]]:
    try:
        return shape.tessellate(tolerance, 0.6)
    except AttributeError:  # a face without triangulation: mesh face by face, skip failures
        verts: list[Vector] = []
        tris: list[tuple[int, int, int]] = []
        for face in shape.faces():
            try:
                fv, ft = face.tessellate(tolerance, 0.6)
            except AttributeError:
                continue
            offset = len(verts)
            verts += fv
            tris += [(a + offset, b + offset, c + offset) for a, b, c in ft]
        return verts, tris


def _basis(look_from: tuple[float, float, float], up: tuple[float, float, float]) -> tuple[Vector, Vector, Vector]:
    view = Vector(look_from).normalized()
    right = Vector(up).cross(view)
    if right.length < 1e-9:
        right = Vector(1, 0, 0)
    right = right.normalized()
    return view, right, view.cross(right)


def render_preview(
    parts: Sequence[PreviewPart],
    path: str | Path,
    views: Sequence[View],
    *,
    title: str = "",
    up: tuple[float, float, float] = (0.0, 0.0, 1.0),
    tolerance: float = 0.8,
    tile_px: int = TILE_PX,
) -> Path:
    """Render *parts* into one PNG with one tile per view (common scale)."""

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    light = Vector(LIGHT).normalized()
    meshes = [(_tessellate(p.shape, tolerance), p.color) for p in parts]

    tiles = []
    for view_title, look_from in views:
        view, right, screen_up = _basis(look_from, up)
        polys = []
        xs: list[float] = []
        ys: list[float] = []
        for (verts, tris), color in meshes:
            proj = [(p.dot(right), p.dot(screen_up), p.dot(view)) for p in verts]
            for a, b, c in tris:
                normal = (verts[b] - verts[a]).cross(verts[c] - verts[a])
                if normal.length < 1e-12:
                    continue
                normal = normal.normalized()
                if normal.dot(view) < 0:
                    normal = -normal
                shade = AMBIENT + (1 - AMBIENT) * max(0.0, normal.dot(light))
                pa, pb, pc = proj[a], proj[b], proj[c]
                polys.append(((pa[2] + pb[2] + pc[2]) / 3, ((pa[0], pa[1]), (pb[0], pb[1]), (pc[0], pc[1])),
                              tuple(int(255 * min(1.0, ch * shade)) for ch in color)))
                xs += [pa[0], pb[0], pc[0]]
                ys += [pa[1], pb[1], pc[1]]
        tiles.append((view_title, polys, (min(xs), max(xs), min(ys), max(ys))))

    scale = min(min(tile_px / max(1e-9, b[1] - b[0]), tile_px / max(1e-9, b[3] - b[2])) for _, _, b in tiles)
    font = _font(FONT, 22)
    width = len(tiles) * (tile_px + 40) + 40
    height = tile_px + 210
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    draw.text((20, 10), title, fill="black", font=_font(FONT_BOLD, 28))
    for i, (view_title, polys, box) in enumerate(tiles):
        ox, oy = 40 + i * (tile_px + 40), 90
        cx, cy = (box[0] + box[1]) / 2, (box[2] + box[3]) / 2
        draw.text((ox, 55), view_title, fill="black", font=font)
        for _, tri, col in sorted(polys, key=lambda t: t[0]):
            draw.polygon([(ox + tile_px / 2 + (x - cx) * scale, oy + tile_px / 2 - (y - cy) * scale) for x, y in tri],
                         fill=col)
    x = 40
    for part in parts:
        if not part.label:
            continue
        draw.rectangle((x, height - 55, x + 22, height - 33), fill=tuple(int(255 * c) for c in part.color),
                       outline="black")
        draw.text((x + 30, height - 60), part.label, fill="black", font=font)
        x += 45 + int(draw.textlength(part.label, font=font))
    img.save(path)
    return path
