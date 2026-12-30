"""Sovol Zero mount, CNC part 2 of 2: the 5 mm top bridge on the MGN9H block.

Replaces the top of the stock slide plate: it sits on the X carriage block and
reaches 4.9 mm past the block's front face.  4x M3x8 countersunk screws
(ISO 10642, head Ø6.0 nominal, 90°) go into the block's tapped holes (3 mm of
thread, as stock), their heads 0.3 mm below the top face (Ø6.6 x 0.3 counterbore
over a 90° countersink to Ø6.0); the two rear countersinks open through the rear edge (on the
block's rear face).  The
front plate (``mount_front_plate.py``) bears on its front edge and is held by
4x M3x8 low-head screws from the plate's front counterbores into tapped holes in
that edge.

Geometry is defined in Sovol world coordinates and exported in the Nextruder
frame at its assembly position.

CAM (5 mm 6061 plate, nested with the front plate; step by step for a Makera in
``MACHINING.md``):
* Op 1, top face up: 4x Ø3.4 through holes, Ø6.6 x 0.3 counterbores over 90°
  countersinks to Ø6.0, 1x Ø2.5
  through hole for the PCB holder's foot (``interface.HOLDER_ANCHOR_HOLES``),
  thread M3; outer contour.  The M3x6 countersunk screw in it ends 1.2 mm above the carriage block.
* Op 4, part standing on its rear edge (front edge up): 4x M3 tap holes
  (Ø2.5 x 6.5 deep, centred on the 5 mm thickness), thread M3 6 mm deep.

Run: ``.venv\\Scripts\\python -X utf8 -m cad.sovol_zero.mount_top_bridge``.
"""

from __future__ import annotations

from pathlib import Path

from build123d import Box, BuildPart, Cone, Cylinder, Locations, Mode, Pos, Rot, fillet, Axis

from cad import interface as nx
from cad.common import check_hole_walls, drilled_hole, export_part
from cad.render import PART_COLORS
from cad.sovol_zero import sovol_zero as sz
from cad.sovol_zero.mount_front_plate import JOINT_X, JOINT_Y, M3_CLEAR, M3_TAP

NAME = "Sovol_Zero_Mount_Top_Bridge"
HERE = Path(__file__).resolve().parent

THICKNESS: float = nx.MOUNT_PLATE_THICKNESS
BOTTOM_Y: float = sz.X_BLOCK_Y[1]
# X: clear of the left clamp (1.5 mm) and of the front plate's upper right
# standoff screw head (Ø5.5 at X 63.9, 1.0 mm).
X_RANGE: tuple[float, float] = (25.0, 60.0)
Z_RANGE: tuple[float, float] = (sz.X_BLOCK_Z[0], sz.MOUNT_PLATE_REAR_Z)  # rear edge on the block's rear face
JOINT_TAP_DEPTH: float = 6.5
# ISO 10642 M3 head: Ø6.0 (actual), 90°.  It sits 0.3 mm below the top face (the PCB holder's foot
# rests there) in a Ø6.6 x 0.3 counterbore over a 90° countersink from Ø6.0: a 1.3 mm wide chamfer,
# within a 1/8" (Ø3.175) 90° chamfer bit; a plain countersink to Ø6.6 at the face (1.6 wide) is not.
CSINK_D: float = 6.0
CSINK_DEPTH: float = (CSINK_D - M3_CLEAR) / 2
HEAD_RECESS: tuple[float, float] = (6.6, 0.3)   # counterbore Ø, depth
R_OUTER: float = 2.0


def features() -> list[tuple[str, object]]:
    """What gets cut, one solid per hole as machined (Sovol world): the block screw holes with their
    counterbore and countersink, the PCB holder's M3, and the front edge's blind M3 holes with their 118°
    drill points."""

    rd, rh = HEAD_RECESS
    top = BOTTOM_Y + THICKNESS
    cuts = []
    for i, (x, z) in enumerate(sz.X_BLOCK_HOLES):
        cuts.append((f"block {i + 1}",
                     Pos(x, BOTTOM_Y + THICKNESS / 2, z) * Rot(90, 0, 0) * Cylinder(M3_CLEAR / 2, THICKNESS)
                     + Pos(x, top - rh - CSINK_DEPTH / 2, z) * Rot(-90, 0, 0) * Cone(M3_CLEAR / 2, CSINK_D / 2, CSINK_DEPTH)
                     + Pos(x, top - rh / 2, z) * Rot(-90, 0, 0) * Cylinder(rd / 2, rh)))
    loc = sz.nextruder_location()
    for i, (x, y) in enumerate(nx.HOLDER_ANCHOR_HOLES):   # PCB holder foot: M3 through (a blind one would leave 0.5 mm)
        p = (loc * Pos(x, y, nx.HOLDER_ANCHOR_SEAT_Z)).position
        cuts.append((f"holder {i + 1}", Pos(p.X, p.Y - THICKNESS / 2, p.Z) * Rot(90, 0, 0) * Cylinder(M3_TAP / 2, THICKNESS)))
    for i, x in enumerate(JOINT_X):                       # from the front edge, along -Z
        cuts.append((f"joint {i + 1}", Pos(x, JOINT_Y, Z_RANGE[1]) * drilled_hole(M3_TAP, JOINT_TAP_DEPTH)))
    return cuts


def build_world():
    """The bridge in Sovol world coordinates."""

    (x0, x1), (z0, z1) = X_RANGE, Z_RANGE
    with BuildPart() as part:
        with Locations(((x0 + x1) / 2, BOTTOM_Y + THICKNESS / 2, (z0 + z1) / 2)):
            Box(x1 - x0, THICKNESS, z1 - z0)
        # round only the two rear corners: the front edge sits flush on the plate's rear face
        fillet([e for e in part.edges().filter_by(Axis.Y) if abs(e.center().Z - z0) < 1e-6], R_OUTER)
    cuts = features()
    check_hole_walls(cuts)
    bridge = part.part
    for _, cut in cuts:
        bridge -= cut
    return bridge


def build():
    """The bridge in the Nextruder frame (assembly position)."""

    return build_world().moved(sz.nextruder_location().inverse())


def main() -> None:
    bridge = build()
    export_part(bridge, NAME, HERE, color=PART_COLORS["blue"], label="Sovol Zero mount: top bridge (5 mm CNC)")
    bb = build_world().bounding_box()
    print(f"{NAME}: {bridge.volume:.0f} mm3, {bridge.volume * 2.70e-3:.1f} g (6061), "
          f"{bb.size.X:.1f} x {bb.size.Z:.1f} x {bb.size.Y:.1f} mm")


if __name__ == "__main__":
    main()
