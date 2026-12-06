"""Sovol Zero mount, CNC part 2 of 2: the 5 mm top bridge on the MGN9H block.

Replaces the top of the stock slide plate: it sits on the X carriage block and
reaches 4.9 mm past the block's front face.  4x M3x8 countersunk screws
(ISO 10642, head Ø6.0 nominal, 90°) go into the block's tapped holes (3 mm of
thread, as stock), their heads just below the top face in 90° countersinks
(Ø6.6 at the face); the two rear countersinks open through the rear edge (on the
block's rear face).  The
front plate (``mount_front_plate.py``) bears on its front edge and is held by
4x M3x8 low-head screws from the plate's front counterbores into tapped holes in
that edge.

Geometry is defined in Sovol world coordinates and exported in the Nextruder
frame at its assembly position.

CAM (Makera, 5 mm 6061/6082 plate, nested with the front plate):
* Op 1, top face up: 4x Ø3.4 through holes, 90° countersinks to Ø6.6 (chamfer
  / countersink bit), 1x Ø2.5 x 4.5 blind hole for the PCB holder's foot
  (``interface.HOLDER_ANCHOR_HOLES``, tap M3 with a bottoming tap, >= 3.5 mm of
  thread; the carriage block is underneath), outer contour.
* Op 2, part standing on its rear edge (front edge up): 4x M3 tap holes
  (Ø2.5 x 6.5 deep, centred on the 5 mm thickness), tap M3.

Run: ``.venv\\Scripts\\python -X utf8 -m cad.sovol_zero.mount_top_bridge``.
"""

from __future__ import annotations

from pathlib import Path

from build123d import Box, BuildPart, Cone, Cylinder, Locations, Mode, Pos, Rot, fillet, Axis

from cad import interface as nx
from cad.common import export_part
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
CSINK_D: float = 6.6      # ISO 10642 M3: head Ø6.0 (actual), 90°: sits 0.3 mm below the face
CSINK_DEPTH: float = (CSINK_D - M3_CLEAR) / 2
R_OUTER: float = 2.0
ANCHOR_TAP_DEPTH: float = 4.5   # of 5: the block is underneath


def build_world():
    """The bridge in Sovol world coordinates."""

    (x0, x1), (z0, z1) = X_RANGE, Z_RANGE
    with BuildPart() as part:
        with Locations(((x0 + x1) / 2, BOTTOM_Y + THICKNESS / 2, (z0 + z1) / 2)):
            Box(x1 - x0, THICKNESS, z1 - z0)
        # round only the two rear corners: the front edge sits flush on the plate's rear face
        fillet([e for e in part.edges().filter_by(Axis.Y) if abs(e.center().Z - z0) < 1e-6], R_OUTER)
        for x, z in sz.X_BLOCK_HOLES:
            with Locations(Pos(x, BOTTOM_Y + THICKNESS / 2, z) * Rot(90, 0, 0)):
                Cylinder(M3_CLEAR / 2, THICKNESS, mode=Mode.SUBTRACT)
            with Locations(Pos(x, BOTTOM_Y + THICKNESS - CSINK_DEPTH / 2, z) * Rot(-90, 0, 0)):  # local +Z = up
                Cone(M3_CLEAR / 2, CSINK_D / 2, CSINK_DEPTH, mode=Mode.SUBTRACT)
        loc = sz.nextruder_location()
        for x, y in nx.HOLDER_ANCHOR_HOLES:                # PCB holder foot: blind M3 from the top
            p = (loc * Pos(x, y, nx.HOLDER_ANCHOR_SEAT_Z)).position
            with Locations(Pos(p.X, p.Y - ANCHOR_TAP_DEPTH / 2, p.Z) * Rot(90, 0, 0)):
                Cylinder(M3_TAP / 2, ANCHOR_TAP_DEPTH, mode=Mode.SUBTRACT)
        for x in JOINT_X:
            with Locations((x, JOINT_Y, z1 - JOINT_TAP_DEPTH / 2)):
                Cylinder(M3_TAP / 2, JOINT_TAP_DEPTH, mode=Mode.SUBTRACT)
    return part.part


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
