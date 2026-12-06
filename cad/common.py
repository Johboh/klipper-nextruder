"""Shared build123d output helpers.

Every part script exports its STEP and STL next to the script (the paths the
project READMEs link to) and a solid-colour multi-view PNG into ``renders/``.
"""

from __future__ import annotations

from pathlib import Path

import math
from itertools import combinations

from build123d import Cone, Cylinder, Location, Pos, Shape, export_step, export_stl
from OCP.gp import gp_Trsf

from cad.render import RenderPart, render_png

DEFAULT_PART_COLOR: tuple[float, float, float] = (0.38, 0.55, 0.75)
DRILL_POINT_ANGLE: float = 118.0
# Least metal between two machined features of one part (holes, counterbores, drill points).
MIN_HOLE_WALL: float = 0.8


def drilled_hole(d: float, depth: float) -> Shape:
    """A blind drilled hole entering at the origin along -Z: ``depth`` at full Ø, then the 118° drill point."""

    tip = d / 2 / math.tan(math.radians(DRILL_POINT_ANGLE / 2))
    return Pos(0, 0, -depth / 2) * Cylinder(d / 2, depth) + Pos(0, 0, -depth - tip / 2) * Cone(0.0, d / 2, tip)


def check_hole_walls(features: list[tuple[str, Shape]], min_wall: float = MIN_HOLE_WALL) -> float:
    """Raise if any two machined features (each a solid of what gets cut) leave less than ``min_wall``; return the least."""

    least, bad = math.inf, []
    for (na, a), (nb, b) in combinations(features, 2):
        w = a.distance_to(b)
        least = min(least, w)
        if w < min_wall:
            bad.append(f"{na} <-> {nb}: {w:.2f} mm")
    if bad:
        raise AssertionError(f"walls under {min_wall} mm between holes: " + "; ".join(bad))
    return least


def matrix_location(
    matrix: tuple[tuple[float, float, float], ...],
    translation: tuple[float, float, float],
) -> Location:
    """Return a build123d Location from a 3x3 rotation matrix + translation."""

    trsf = gp_Trsf()
    trsf.SetValues(
        matrix[0][0], matrix[0][1], matrix[0][2], translation[0],
        matrix[1][0], matrix[1][1], matrix[1][2], translation[1],
        matrix[2][0], matrix[2][1], matrix[2][2], translation[2],
    )
    return Location(trsf)


def export_part(
    part: Shape,
    name: str,
    script_dir: str | Path,
    *,
    color: tuple[float, float, float] = DEFAULT_PART_COLOR,
    label: str | None = None,
) -> tuple[Path, Path, Path]:
    """Export STEP, STL and a solid multi-view PNG for *part*.

    The STEP/STL are written beside the calling script; the PNG preview is
    written to ``renders/<name>.png``.  Returns ``(step_path, stl_path,
    png_path)``.
    """

    script_dir = Path(script_dir)
    renders = script_dir / "renders"
    renders.mkdir(parents=True, exist_ok=True)

    step_path = script_dir / f"{name}.step"
    stl_path = script_dir / f"{name}.stl"
    png_path = renders / f"{name}.png"

    export_step(part, str(step_path))
    export_stl(part, str(stl_path), tolerance=0.005)

    render_png(
        [RenderPart(part, color, label or name)],
        png_path,
        title=label or name,
        legend=False,
    )

    return step_path, stl_path, png_path
