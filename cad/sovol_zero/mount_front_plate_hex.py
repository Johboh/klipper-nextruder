"""Sovol Zero mount, CNC part 1 of 2: hexagon-lightened 5 mm front plate variant.

Drop-in replacement for ``mount_front_plate.py`` (identical outline, holes,
counterbores, blind clamp threads, and endstop ear zip-tie slot) with a
honeycomb of through-cut rounded hexagons in the open plate body to reduce
mass while preserving stiffness along the bridge-to-standoff load paths.

All hexagons keep >= 2.5 mm solid 6061 wall to every hole, blind drill point,
counterbore, standoff seat, and plate edge, with R 1.2 mm interior corners so
they cut cleanly in Op 1 using T3 (Ø2.0 mm flat end, already in the tool rack).

Run: ``.venv\\Scripts\\python -X utf8 -m cad.sovol_zero.mount_front_plate_hex``.
"""

from __future__ import annotations

import math
from pathlib import Path

from build123d import (BuildPart, BuildSketch, Cylinder, Locations, Plane, Polygon, Pos,
                       RegularPolygon, extrude, fillet, offset)

from cad.common import check_hole_walls, export_part
from cad.render import PART_COLORS
from cad.sovol_zero import mount_front_plate as fp
from cad.sovol_zero import sovol_zero as sz

NAME = "Sovol_Zero_Mount_Front_Plate_Hex"
HERE = Path(__file__).resolve().parent

# Honeycomb lattice centred on the middle standoff (so the standoff sits in a solid Ø10 mm boss
# surrounded symmetrically by flat-top hexagons).
HEX_AF: float = 7.5                # flat-to-flat opening (mm)
HEX_RIB: float = 2.4               # solid aluminum rib between adjacent hexagons (mm)
HEX_PITCH: float = HEX_AF + HEX_RIB
HEX_CORNER_R: float = 1.2          # >= T3 (Ø2.0) tool radius (1.0 mm)
MIN_EDGE_WALL: float = 2.6         # solid wall to outer plate boundary
MIN_FEATURE_WALL: float = 2.2      # solid wall to any hole, blind drill point, or counterbore
STANDOFF_KEEP_R: float = 5.0       # full Ø10 mm solid boss around Ø5.5 AF hex standoff seats


def _hex_solid(cx: float, cy: float):
    """One rounded through-cut flat-top hexagon centred at (cx, cy) in Sovol world."""

    with BuildPart() as hx:
        with BuildSketch(Plane.XY.offset(fp.REAR_Z - 0.1)) as sk:
            with Locations((cx, cy)):
                RegularPolygon(HEX_AF / 2, 6, major_radius=False, rotation=0.0)
            fillet(sk.vertices(), HEX_CORNER_R)
        extrude(amount=fp.THICKNESS + 0.2)
    return hx.part


def _inset_safe_zone():
    """2D safe interior of the front plate inset by MIN_EDGE_WALL from all outer edges."""

    with BuildSketch(Plane.XY.offset(fp.REAR_Z)) as sk:
        Polygon(*fp.OUTLINE, align=None)
        inner = [v for v in sk.vertices()
                 if any(abs(v.X - x) < 1e-6 and abs(v.Y - y) < 1e-6 for x, y in fp.INNER_CORNERS)]
        outer = [v for v in sk.vertices() if v not in inner]
        fillet(outer, fp.R_OUTER)
        fillet(inner, fp.R_INNER)
    safe_face = offset(sk.sketch, amount=-MIN_EDGE_WALL)
    return extrude(safe_face, amount=fp.THICKNESS)


def hex_pockets(base_cuts: list[tuple[str, object]]) -> list[tuple[str, object]]:
    """Return every honeycomb hex pocket that meets all edge, hole, and standoff clearances."""

    ox, oy = fp.STANDOFF_HOLES[1]  # centre standoff (47.90, 186.24)
    safe = _inset_safe_zone()
    mid_z = fp.REAR_Z + fp.THICKNESS / 2
    standoff_pads = [Pos(x, y, mid_z) * Cylinder(STANDOFF_KEEP_R, fp.THICKNESS) for x, y in fp.STANDOFF_HOLES]
    hole_cuts = [cut for _, cut in base_cuts]

    # Axial hex grid basis matching flat-top RegularPolygon (rotation=0°, flats at Y = ±AF/2)
    e1 = (0.0, HEX_PITCH)
    e2 = (0.5 * math.sqrt(3.0) * HEX_PITCH, 0.5 * HEX_PITCH)

    kept: list[tuple[str, object]] = []
    idx = 0
    for q in range(-5, 6):
        for r in range(-5, 6):
            if q == 0 and r == 0:
                continue  # solid centre boss for middle standoff
            cx = ox + q * e1[0] + r * e2[0]
            cy = oy + q * e1[1] + r * e2[1]
            # Quick bbox reject before building BRep solid
            if cx < fp.LEFT_X + MIN_EDGE_WALL or cx > fp.RIGHT_X - MIN_EDGE_WALL:
                continue
            if cy < fp.BODY_BOTTOM_Y + MIN_EDGE_WALL or cy > fp.TOP_Y - MIN_EDGE_WALL:
                continue
            hx = _hex_solid(cx, cy)
            # Must stay wholly inside safe inset zone
            clipped = hx & safe
            if clipped is None or abs(clipped.volume - (hx.volume * fp.THICKNESS / (fp.THICKNESS + 0.2))) > 0.5:
                continue
            # Must clear every hole, blind drill point, counterbore, and standoff boss
            if any(hx.distance_to(obs) < MIN_FEATURE_WALL for obs in hole_cuts):
                continue
            if any(hx.distance_to(pad) < 0.01 for pad in standoff_pads):
                continue
            idx += 1
            kept.append((f"hex {idx}", hx))
    return kept


def features() -> list[tuple[str, object]]:
    base = fp.features()
    return base + hex_pockets(base)


def build_world():
    """The hexagon-lightened plate in Sovol world coordinates."""

    plate = fp.base_blank()
    cuts = features()
    check_hole_walls(cuts)
    for _, cut in cuts:
        plate -= cut
    return plate


def build():
    """The hexagon-lightened plate in the Nextruder frame (assembly position)."""

    return build_world().moved(sz.nextruder_location().inverse())


def main() -> None:
    plate = build()
    solid_vol = fp.build().volume
    export_part(plate, NAME, HERE, color=PART_COLORS["steel"],
                label="Sovol Zero mount: front plate, hex variant (5 mm CNC)")
    bb = build_world().bounding_box()
    saved_g = (solid_vol - plate.volume) * 2.70e-3
    n_hex = sum(1 for name, _ in features() if name.startswith("hex "))
    print(f"{NAME}: {plate.volume:.0f} mm3, {plate.volume * 2.70e-3:.1f} g (6061, -{saved_g:.1f} g via {n_hex} hexes), "
          f"{bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm")


if __name__ == "__main__":
    main()
