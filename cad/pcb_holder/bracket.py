"""PCB holder, part 2 of 2: inlet ring and arm (printed).

The ring sits on the heatsink's 10 x 10 mm inlet post under the QMS push-fit
inlet: unscrew the inlet, fit the ring (1.1 mm floor; skirts round the post stop
it turning), screw the inlet back through it.  The inlet sits 1.1 mm higher, as
with Prusa's Loveboard mount; nothing surrounds its hex, so a wrench still fits.
The arm runs back from the ring 3 mm above the motor top (as on Prusa's mount)
to the plate's motor side (``plate.py``).  There a 4 mm tab rises to Z 126 against the plate; two M3x8 countersunk screws from the
board side go through the plate into DIN 562 square nuts dropped into slots from
the tab's top.  The motor cable rises from the motor's rear left through an
8 x 9.5 mm slot in the arm and the tab (open toward the plate: lay the cable in
before fitting the plate), over the plate's top edge and into ``J4``.

Print on its rear face (the face against the plate, Y 26.5): the ring, arm and
tab grow straight up; the post pocket and nut slots open sideways (short
bridges), the front skirt bridges 10 mm between the side skirts, the cable slot 8 mm.  No supports.

Run: ``.venv\\Scripts\\python -X utf8 -m cad.pcb_holder.bracket``.
"""

from __future__ import annotations

from pathlib import Path

from build123d import Box, BuildPart, Cylinder, Locations, Mode, Pos, Rot

from cad import interface as nx
from cad.common import export_part
from cad.pcb_holder import holder as h
from cad.render import PART_COLORS

NAME = "PCB_Holder_Bracket"
HERE = Path(__file__).resolve().parent

RING_HALF_X: float = 6.2
RING_Y: tuple[float, float] = (-6.7, 6.0)
POST_CLEAR: float = 0.2
SKIRT_BOTTOM_Z: float = 116.5                      # sides (heatsink shoulder at Z 116 beside the post)
FRONT_SKIRT_BOTTOM_Z: float = 117.0                # front: above the heatbreak screw holes (Z 116.69)
INLET_HOLE_D: float = 5.5                          # M5 thread through the floor
# Arm: narrow beside the idler lever (X < -5.95 up to Z 113.5 at Y < 8, its screws to Y 11.8),
# wide behind it for the left joint screw.
ARM_FRONT_X: tuple[float, float] = (-5.0, 15.0)
ARM_REAR_X: tuple[float, float] = (-13.0, 15.0)
ARM_STEP_Y: float = 12.5
TAB_X: tuple[float, float] = (-14.6, 10.2)         # in front of the plate's tall part (X <= 10.3)
TAB_FRONT_Y: float = 22.5
TAB_TOP_Z: float = 126.0                           # below the plate top (127.3)
# The motor cable leaves the motor top at its rear left (Prusa's Loveboard mount leaves X < ~6 open
# there) and rises in front of the plate to J4 on the board's top edge (X -3.3..9.3, mouth up).
# Between the joint nut slots (X <= -8.15, >= 3.65), open to the plate: lay the cable in, then fit the plate.
CABLE_SLOT_X: tuple[float, float] = (-6.0, 2.0)
CABLE_SLOT_FRONT_Y: float = 17.0


def _box(x0, x1, y0, y1, z0, z1, mode=Mode.ADD):
    with Locations(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)):
        Box(x1 - x0, y1 - y0, z1 - z0, mode=mode)


def _hole_y(x, z, d, y0, y1):
    with Locations(Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0)):
        Cylinder(d / 2, y1 - y0, mode=Mode.SUBTRACT)


def build():
    top, plate = h.RING_TOP_Z, h.PLATE_FRONT_Y
    sub = Mode.SUBTRACT
    with BuildPart() as part:
        _box(*ARM_FRONT_X, RING_Y[1] - 0.1, ARM_STEP_Y + 0.1, h.ARM_BOTTOM_Z, top)
        _box(*ARM_REAR_X, ARM_STEP_Y, plate, h.ARM_BOTTOM_Z, top)
        _box(*TAB_X, TAB_FRONT_Y, plate, h.ARM_BOTTOM_Z, TAB_TOP_Z)
        _box(-RING_HALF_X, RING_HALF_X, *RING_Y, SKIRT_BOTTOM_Z, top)
        # ring: post pocket, shorter front skirt, inlet thread hole
        p = nx.INLET_POST_HALF + POST_CLEAR
        _box(-p, p, -p, p, SKIRT_BOTTOM_Z - 0.1, nx.INLET_POST_TOP_Z, sub)
        _box(-RING_HALF_X - 0.1, RING_HALF_X + 0.1, RING_Y[0] - 0.1, -p, SKIRT_BOTTOM_Z - 0.1, FRONT_SKIRT_BOTTOM_Z,
             sub)
        with Locations((0.0, 0.0, (nx.INLET_POST_TOP_Z + top) / 2)):
            Cylinder(INLET_HOLE_D / 2, top - nx.INLET_POST_TOP_Z + 0.2, mode=sub)
        # motor cable: a slot up through the rear arm and the tab, open to the plate (closed by it)
        _box(*CABLE_SLOT_X, CABLE_SLOT_FRONT_Y, plate + 0.1, h.ARM_BOTTOM_Z - 0.1, TAB_TOP_Z + 0.1, sub)
        # joint: screw holes through the tab, square nut slots open at its top
        w, t = h.NUT_SLOT
        for x, z in h.JOINT_XZ:
            _hole_y(x, z, h.M3_CLEAR, TAB_FRONT_Y - 0.1, plate + 0.1)
            _box(x - w / 2, x + w / 2, h.JOINT_NUT_Y - t / 2, h.JOINT_NUT_Y + t / 2, z - w / 2, TAB_TOP_Z + 0.1, sub)
    return part.part


def main() -> None:
    bracket = build()
    export_part(bracket, NAME, HERE, color=PART_COLORS["purple"], label="PCB holder bracket (printed)")
    bb = bracket.bounding_box()
    print(f"{NAME}: {bracket.volume:.0f} mm3 ({bracket.volume * 1.27e-3:.1f} g PETG), "
          f"X {bb.min.X:.1f}..{bb.max.X:.1f} Y {bb.min.Y:.1f}..{bb.max.Y:.1f} Z {bb.min.Z:.1f}..{bb.max.Z:.1f}; "
          f"inlet lifted {h.INLET_LIFT:.2f} mm")


if __name__ == "__main__":
    main()
