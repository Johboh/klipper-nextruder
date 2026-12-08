"""Sovol Zero mount, CNC part 1 of 2: the 5 mm front plate (solid variant).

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

A small 2.2 x 4.5 mm rounded zip-tie slot sits at the top of the switch ear
(clear of both switches and the left belt clamp) to secure the endstop cable.
See ``mount_front_plate_hex.py`` for the optional hexagon-lightened variant.

Geometry is defined in Sovol world coordinates (``sovol_zero.py``) and exported
in the Nextruder frame at its assembly position.

CAM (5 mm 6061 plate; step by step for a Makera in ``README.md``):
* Op 1, front face up: all through holes (4x Ø3.4 joint holes with Ø6.0 x 2.2
  counterbores, 5x Ø2.5 tap holes: 3 standoffs + 2 stock switch, 2x Ø2.4 M2),
  2.2 x 4.5 mm ear zip-tie through-slot (T3 Ø2.0), outer contour;
  thread-mill or hand-tap the 5 tap holes M3.
* Op 2 / 3, part standing on its left / right edge: 2x M3 tap holes per edge
  (Ø2.5 x 6.5 deep, centred on the 5 mm thickness), tap M3.

Run: ``.venv\\Scripts\\python -X utf8 -m cad.sovol_zero.mount_front_plate``.
"""

from __future__ import annotations

from pathlib import Path

from build123d import (BuildPart, BuildSketch, Cylinder, Locations, Mode, Plane, Polygon,
                       Pos, Rot, SlotOverall, extrude, fillet)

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

# Small zip-tie through-slot on top of the X-endstop ear (cut with T3 Ø2.0 in Op 1):
# sits 2.0 mm below EAR_Y[1] (loop a 2.5 x 1.0 mm zip tie over the top edge inside the
# 2.34 mm gap under the left belt clamp, keeping X = 13.0 clear for X homing over-travel).
EAR_TIE_SLOT_CENTER: tuple[float, float] = (17.5, 167.3)
EAR_TIE_SLOT_SIZE: tuple[float, float] = (4.5, 2.2)  # width x height (R1.1 rounded ends)


def _ear_tie_slot():
    """2.2 x 4.5 mm rounded through-slot at the top of the X-endstop ear (Sovol world)."""

    cx, cy = EAR_TIE_SLOT_CENTER
    w, h = EAR_TIE_SLOT_SIZE
    with BuildPart() as sl:
        with BuildSketch(Plane.XY.offset(REAR_Z - 0.1)):
            with Locations((cx, cy)):
                SlotOverall(w, h)
        extrude(amount=THICKNESS + 0.2)
    return sl.part


def base_blank():
    """The uncut 5 mm front plate blank in Sovol world coordinates."""

    with BuildPart() as part:
        with BuildSketch(Plane.XY.offset(REAR_Z)) as sk:
            Polygon(*OUTLINE, align=None)
            inner = [v for v in sk.vertices() if any(abs(v.X - x) < 1e-6 and abs(v.Y - y) < 1e-6 for x, y in INNER_CORNERS)]
            outer = [v for v in sk.vertices() if v not in inner]
            fillet(outer, R_OUTER)
            fillet(inner, R_INNER)
        extrude(amount=THICKNESS)
    return part.part


def features() -> list[tuple[str, object]]:
    """What gets cut, one solid per hole/slot as machined (Sovol world): through holes, counterbores,
    the blind edge holes with their 118° drill points, and the ear zip-tie slot."""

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
    cuts.append(("ear tie slot", _ear_tie_slot()))
    return cuts


def build_world():
    """The solid plate in Sovol world coordinates."""

    plate = base_blank()
    cuts = features()
    check_hole_walls(cuts)
    for _, cut in cuts:
        plate -= cut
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
