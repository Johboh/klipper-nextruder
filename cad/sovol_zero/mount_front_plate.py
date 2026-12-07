"""Sovol Zero mount, CNC part 1 of 2: the 5 mm front plate.

The Nextruder hangs on the plate's front face on 3x 10 mm M3 male-female
standoffs: their male studs screw into M3 tapped holes in the plate, and the
Nextruder's screws (through its heatsink fan and heatsink) go into their female
ends.  The plate hangs from the top bridge (``mount_top_bridge.py``) on the
MGN9H block.  It sits between the two stock belt clamps, centred on their screw
line: each side edge carries the clamp's two M3 tapped holes, so the clamps
bolt on unchanged with their stock M3x12 screws.  The lower left ear carries the
X limit switch on its front face, so the plunger strikes the left X idler seat
(``sovol_zero.py``, two options):

* the stock switch, 2x M3 tapped holes (M3x10 from the front);
* the compact 12.6 x 6.5 mm lever microswitch, 2x Ø2.4 holes (M2x12, nuts behind).

Geometry is defined in Sovol world coordinates (``sovol_zero.py``) and exported
in the Nextruder frame at its assembly position.

CAM (5 mm 6061 plate; step by step for a Makera in ``README.md``):
* Op 1, front face up: all through holes (4x Ø3.4 joint holes with Ø6.0 x 2.2
  counterbores, 5x Ø2.5 tap holes: 3 standoffs + 2 stock switch, 2x Ø2.4 M2),
  2.0 mm deep x 10.0 mm wide curved cable channel pocket, outer contour;
  thread-mill or hand-tap the 5 tap holes M3.
* Op 2 / 3, part standing on its left / right edge: 2x M3 tap holes per edge
  (Ø2.5 x 6.5 deep, centred on the 5 mm thickness), tap M3.

Run: ``.venv\\Scripts\\python -X utf8 -m cad.sovol_zero.mount_front_plate``.
"""

from __future__ import annotations

from pathlib import Path

from build123d import (BuildLine, BuildPart, BuildSketch, CenterArc, Cylinder, Line, Locations, Mode, Plane, Polygon,
                       Pos, Rot, extrude, fillet, make_face)

from cad import interface as nx
from cad.common import check_hole_walls, drilled_hole, export_part
from cad.render import PART_COLORS
from cad.sovol_zero import sovol_zero as sz

NAME = "Sovol_Zero_Mount_Front_Plate"
HERE = Path(__file__).resolve().parent

THICKNESS: float = nx.MOUNT_PLATE_THICKNESS
REAR_Z: float = sz.MOUNT_PLATE_REAR_Z
TIP = sz.NEXTRUDER_TIP

M3_CLEAR: float = 3.4
M3_TAP: float = 2.5
M2_CLEAR: float = 2.4
CBORE_D: float = 6.0      # DIN 7984 / ISO 7380 M3 head Ø5.5 / 5.7
CBORE_DEPTH: float = 2.2  # head 2.0 / 1.65
SIDE_TAP_DEPTH: float = sz.BELT_CLAMP_SCREW_IN_PART + 0.5
R_OUTER: float = 2.0
R_INNER: float = 2.0      # >= tool radius (3.175 mm end mill)

# Outline (Sovol X, Y).  The left and right edges between the clamps are the
# clamp inner faces; the top stays MOUNT_PLATE_MAX_Z_UNDER_MOTOR above the tip,
# i.e. 1.5 mm under the motor.  The lower left ear holds the X limit switch; its
# left edge stays 3.65 mm right of the stock plunger (the seat rib at Y 152.5..153.5
# stands 1.93 mm proud for Z <= 364, + 1 mm over-travel + clearance).
LEFT_X, RIGHT_X = sz.BELT_CLAMP_INNER_X
TOP_Y: float = TIP[1] + nx.MOUNT_PLATE_MAX_Z_UNDER_MOTOR
BODY_BOTTOM_Y: float = 165.0
EAR_X: tuple[float, float] = (13.0, 31.0)
EAR_Y: tuple[float, float] = (145.5, 170.4)  # top + inner radius stays under the left clamp
OUTLINE: tuple[tuple[float, float], ...] = (
    (LEFT_X, TOP_Y), (LEFT_X, EAR_Y[1]), (EAR_X[0], EAR_Y[1]), (EAR_X[0], EAR_Y[0]),
    (EAR_X[1], EAR_Y[0]), (EAR_X[1], BODY_BOTTOM_Y), (RIGHT_X, BODY_BOTTOM_Y), (RIGHT_X, TOP_Y),
)
INNER_CORNERS: tuple[tuple[float, float], ...] = ((LEFT_X, EAR_Y[1]), (EAR_X[1], BODY_BOTTOM_Y))

# Holes (Sovol X, Y)
STANDOFF_HOLES = tuple((TIP[0] + x, TIP[1] + z) for x, z in nx.STANDOFF_HOLES)
JOINT_Y: float = sz.X_BLOCK_Y[1] + nx.MOUNT_PLATE_THICKNESS / 2  # mid-thickness of the top bridge
# 33.5, not 32.5: the left joint's counterbore left 0.09 mm over the upper left clamp hole's drill point.
JOINT_X: tuple[float, ...] = (33.5, 42.0, 49.0, 57.5)
SWITCH_HOLES = sz.x_switch_holes()            # stock switch, M3 tapped
MICROSWITCH_HOLES = sz.MICROSWITCH_HOLES       # compact microswitch, M2 clearance


# Front-face curved cable channel for the heater cartridge & thermistor leads (Op 1 pocket, 2.0 mm deep,
# 10.0 mm wide, zero hard corners): a smooth 90° circular arc centred on (LEFT_X, BODY_BOTTOM_Y), running
# perpendicularly from the bottom edge (X 39.98..49.98) to the left edge (Y 181.50..191.50, midway between
# the two blind left belt-clamp holes with >= 4.5 mm solid aluminum wall to every hole and 2.7 mm outside
# the centre standoff's 5.5 AF hex seat).
CHANNEL_DEPTH: float = 2.0
CHANNEL_R_INNER: float = 16.5
CHANNEL_WIDTH: float = 10.0
CHANNEL_R_OUTER: float = CHANNEL_R_INNER + CHANNEL_WIDTH
CHANNEL_EXIT_R: float = 2.0    # smooth blend where the channel opens onto the bottom and left plate edges
CHANNEL_EXTEND: float = 5.0    # past the plate edges so the pocket opens cleanly with rounded exit lips


def _cable_channel():
    """2.0 mm deep smooth curved cable channel cut into the front face (Sovol world).

    Built as a single seam-free 2D profile (two concentric 90° arcs joined tangentially to
    perpendicular exit extensions); ``build_world()`` then applies R 2.0 mm fillets to all
    four exit corners so cables never meet a sharp edge.
    """

    front = REAR_Z + THICKNESS
    cx, cy = LEFT_X, BODY_BOTTOM_Y
    r0, r1 = CHANNEL_R_INNER, CHANNEL_R_OUTER
    ext = CHANNEL_EXTEND
    with BuildPart() as ch:
        with BuildSketch(Plane.XY.offset(front - CHANNEL_DEPTH)):
            with BuildLine():
                # Inner boundary: left exit -> 90°..0° inner arc -> bottom exit
                Line((cx - ext, cy + r0), (cx, cy + r0))
                CenterArc((cx, cy), r0, 90.0, -90.0)
                Line((cx + r0, cy), (cx + r0, cy - ext))
                # Connect bottom exit across width to outer boundary
                Line((cx + r0, cy - ext), (cx + r1, cy - ext))
                # Outer boundary: bottom exit -> 0°..90° outer arc -> left exit
                Line((cx + r1, cy - ext), (cx + r1, cy))
                CenterArc((cx, cy), r1, 0.0, 90.0)
                Line((cx, cy + r1), (cx - ext, cy + r1))
                # Close across left exit
                Line((cx - ext, cy + r1), (cx - ext, cy + r0))
            make_face()
        extrude(amount=CHANNEL_DEPTH + 0.5)
    return ch.part


def features() -> list[tuple[str, object]]:
    """What gets cut, one solid per hole/pocket as machined (Sovol world): through holes, counterbores,
    the blind edge holes with their 118° drill points, and the front-face curved cable channel."""

    mid_z, front = REAR_Z + THICKNESS / 2, REAR_Z + THICKNESS
    cuts = []
    for name, pts, d in (("standoff", STANDOFF_HOLES, M3_TAP), ("switch", SWITCH_HOLES, M3_TAP),
                         ("microswitch", MICROSWITCH_HOLES, M2_CLEAR)):
        cuts += [(f"{name} {i + 1}", Pos(x, y, mid_z) * Cylinder(d / 2, THICKNESS)) for i, (x, y) in enumerate(pts)]
    for i, x in enumerate(JOINT_X):
        cuts.append((f"joint {i + 1}", Pos(x, JOINT_Y, mid_z) * Cylinder(M3_CLEAR / 2, THICKNESS)
                     + Pos(x, JOINT_Y, front - CBORE_DEPTH / 2) * Cylinder(CBORE_D / 2, CBORE_DEPTH)))
    for side, x0, rot in (("left", LEFT_X, Rot(0, -90, 0)), ("right", RIGHT_X, Rot(0, 90, 0))):  # local -Z -> inward
        for i, y in enumerate(sz.BELT_CLAMP_SCREW_Y):
            cuts.append((f"{side} clamp {i + 1}", Pos(x0, y, sz.BELT_CLAMP_SCREW_Z) * rot * drilled_hole(M3_TAP, SIDE_TAP_DEPTH)))
    cuts.append(("cable channel", _cable_channel()))
    return cuts


def build_world():
    """The plate in Sovol world coordinates."""

    with BuildPart() as part:
        with BuildSketch(Plane.XY.offset(REAR_Z)) as sk:
            Polygon(*OUTLINE, align=None)
            inner = [v for v in sk.vertices() if any(abs(v.X - x) < 1e-6 and abs(v.Y - y) < 1e-6 for x, y in INNER_CORNERS)]
            outer = [v for v in sk.vertices() if v not in inner]
            fillet(outer, R_OUTER)
            fillet(inner, R_INNER)
        extrude(amount=THICKNESS)
    cuts = features()
    check_hole_walls(cuts)
    plate = part.part
    for _, cut in cuts:
        plate -= cut
    # Smooth R 2.0 mm exit blends where the cable channel vertical walls meet the bottom and left plate edges
    front = REAR_Z + THICKNESS
    exit_edges = [
        e for e in plate.edges()
        if abs(e.bounding_box().min.Z - (front - CHANNEL_DEPTH)) < 0.05
        and abs(e.bounding_box().max.Z - front) < 0.05
        and e.bounding_box().size.X < 0.05 and e.bounding_box().size.Y < 0.05
        and (abs(e.bounding_box().min.Y - BODY_BOTTOM_Y) < 0.05 or abs(e.bounding_box().min.X - LEFT_X) < 0.05)
    ]
    if exit_edges:
        plate = fillet(exit_edges, CHANNEL_EXIT_R)
    return plate


def build():
    """The plate in the Nextruder frame (assembly position)."""

    return build_world().moved(sz.nextruder_location().inverse())


def main() -> None:
    plate = build()
    export_part(plate, NAME, HERE, color=PART_COLORS["steel"], label="Sovol Zero mount: front plate (5 mm CNC)")
    bb = build_world().bounding_box()
    print(f"{NAME}: {plate.volume:.0f} mm3, {plate.volume * 2.70e-3:.1f} g (6061), "
          f"{bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm")


if __name__ == "__main__":
    main()
