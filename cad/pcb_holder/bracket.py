"""PCB holder, part 2 of 2: inlet ring and arm (printed).

The ring sits on the heatsink's 10 x 10 mm inlet post under the QMS push-fit
inlet: unscrew the inlet, fit the ring (1.1 mm clamping floor; 2.3 mm skirts
round the post stop it turning), screw the inlet back through it.  The inlet
sits 1.29 mm higher, as with Prusa's Loveboard mount.  Following Prusa's
``loveboard-mount-r2``, the outer collar rises 2.5 mm above the 1.1 mm floor
(to Z 121.8, 3.6 mm total above the post) around a Ø10.2 mm counterbore that
clears the fitting's 8 mm hex corners (Ø9.24 mm) while leaving 3.8 mm of hex
proud for a wrench.

The reinforced arm runs back from the collar 3 mm above the motor top to the
plate's motor side (``plate.py``), staying wholly on the printer-left side
(``X <= 1.8``) so the entire region above the motor beneath ``J4`` (``X = +3.0``)
is completely open air for the extruder motor cable.  There a 4 mm tab rises to
Z 126 against the plate; two M3x8 countersunk screws from the board side go
through the plate into DIN 562 square nuts dropped into slots from the tab's top.

Print on its rear face (the face against the plate, Y 26.5): the collar, arm and
tab grow straight up with a 45° transition ramp; the post pocket, counterbore
and nut slots open sideways (short bridges), no supports.

Run: ``.venv\\Scripts\\python -X utf8 -m cad.pcb_holder.bracket``.
"""

from __future__ import annotations

from pathlib import Path

from build123d import Box, BuildPart, BuildSketch, Cylinder, Locations, Mode, Plane, Polygon, Pos, Rot, extrude

from cad import interface as nx
from cad.common import export_part
from cad.pcb_holder import holder as h
from cad.render import PART_COLORS

NAME = "PCB_Holder_Bracket"
HERE = Path(__file__).resolve().parent

# Beefy outer collar around the 10 x 10 mm inlet post and QMS push-fit inlet (Prusa loveboard-mount-r2 style):
# 2.3 mm walls around the 10.4 mm post pocket, rising 2.5 mm above the 1.1 mm floor around a Ø10.2 mm counterbore.
RING_HALF_X: float = 7.5                           # 2.3 mm side walls (X -7.5..+7.5)
RING_Y: tuple[float, float] = (-7.5, 7.5)          # 2.3 mm front/rear walls
POST_CLEAR: float = 0.2
SKIRT_BOTTOM_Z: float = 116.5                      # sides/rear (clears heatsink shoulder Z 116 & idler Z 116.14)
FRONT_SKIRT_BOTTOM_Z: float = 117.0                # front: above the heatbreak screw holes (Z 116.69)
INLET_HOLE_D: float = 5.5                          # M5 thread through the 1.1 mm clamping floor
COLLAR_TOP_Z: float = h.RING_TOP_Z + 2.5           # 121.79: 3.6 mm above post; leaves 3.8 mm of 8 mm hex exposed
COLLAR_BORE_D: float = 10.2                        # clears lifted Ø9.24 mm hex corners (+0.48 mm radial)
# Arm: narrow beside the idler lever (X < -5.95 up to Z 113.5 at Y < 8, its screws to Y 11.8),
# wide behind it on the printer-left for the two joint screws; cut back to X <= 1.8 so
# the entire zone directly beneath J4 (X = +3.0) stays open air for the extruder motor cable.
ARM_FRONT_X: tuple[float, float] = (-5.0, 1.8)
ARM_REAR_X: tuple[float, float] = (-13.0, 1.8)
ARM_STEP_Y: float = 12.5
ARM_RAMP_START_Y: float = 17.0                     # 45° ramp from COLLAR_TOP_Z down to RING_TOP_Z before tab
TAB_X: tuple[float, float] = (-15.2, 1.8)          # left side of plate's tall part; >= 1.55 mm nut walls
TAB_FRONT_Y: float = 22.5
TAB_TOP_Z: float = 126.0                           # below the plate top (127.3)


def _box(x0, x1, y0, y1, z0, z1, mode=Mode.ADD):
    with Locations(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)):
        Box(x1 - x0, y1 - y0, z1 - z0, mode=mode)


def _hole_y(x, z, d, y0, y1):
    with Locations(Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0)):
        Cylinder(d / 2, y1 - y0, mode=Mode.SUBTRACT)


def build():
    top, collar_top, plate = h.RING_TOP_Z, COLLAR_TOP_Z, h.PLATE_FRONT_Y
    ramp_len = collar_top - top                    # 2.5 mm -> 45° slope (support-free printed on Y = plate)
    ramp_end_y = ARM_RAMP_START_Y + ramp_len       # 19.5 mm (3.0 mm clear in front of TAB_FRONT_Y = 22.5)
    sub = Mode.SUBTRACT
    with BuildPart() as part:
        # Front arm (raised to collar_top for 2.5x bending stiffness) + rear arm with 45° ramp down to top before tab
        _box(*ARM_FRONT_X, RING_Y[1] - 0.1, ARM_STEP_Y + 0.1, h.ARM_BOTTOM_Z, collar_top)
        _box(*ARM_REAR_X, ARM_STEP_Y, plate, h.ARM_BOTTOM_Z, top)
        # Raised rib over rear arm from ARM_STEP_Y to ARM_RAMP_START_Y with a 45° ramp down to top at ramp_end_y
        with BuildSketch(Plane.YZ.offset(ARM_REAR_X[0])) as sk:
            Polygon((ARM_STEP_Y, top - 0.1), (ramp_end_y, top - 0.1),
                    (ARM_RAMP_START_Y, collar_top), (ARM_STEP_Y, collar_top), align=None)
        extrude(amount=ARM_REAR_X[1] - ARM_REAR_X[0])
        _box(*TAB_X, TAB_FRONT_Y, plate, h.ARM_BOTTOM_Z, TAB_TOP_Z)
        # Beefy inlet collar rising to collar_top around the post and fitting, with 45° rear
        # transition gussets into the arm (100% support-free when printed on Y = plate) and chamfered front corners.
        left_gusset_y = RING_Y[1] + (RING_HALF_X - abs(ARM_FRONT_X[0]))   # 7.5 + 2.5 = 10.0 mm
        right_gusset_y = RING_Y[1] + (RING_HALF_X - ARM_FRONT_X[1])       # 7.5 + 5.7 = 13.2 mm
        c = 1.8                                                           # front corner chamfer (keeps >= 2.0 mm wall)
        with BuildSketch(Plane.XY.offset(SKIRT_BOTTOM_Z)) as sk_ring:
            Polygon(
                (-RING_HALF_X + c, RING_Y[0]),
                (RING_HALF_X - c, RING_Y[0]),
                (RING_HALF_X, RING_Y[0] + c),
                (RING_HALF_X, RING_Y[1]),
                (ARM_FRONT_X[1], right_gusset_y),
                (ARM_FRONT_X[0], left_gusset_y),
                (-RING_HALF_X, RING_Y[1]),
                (-RING_HALF_X, RING_Y[0] + c),
                align=None,
            )
        extrude(amount=collar_top - SKIRT_BOTTOM_Z)
        # Post pocket, shorter front skirt (clears heatbreak screws), M5 hole, and Ø10.2 hex counterbore
        p = nx.INLET_POST_HALF + POST_CLEAR
        _box(-p, p, -p, p, SKIRT_BOTTOM_Z - 0.1, nx.INLET_POST_TOP_Z, sub)
        _box(-RING_HALF_X - 0.1, RING_HALF_X + 0.1, RING_Y[0] - 0.1, -p, SKIRT_BOTTOM_Z - 0.1, FRONT_SKIRT_BOTTOM_Z,
             sub)
        with Locations((0.0, 0.0, (nx.INLET_POST_TOP_Z + top) / 2)):
            Cylinder(INLET_HOLE_D / 2, top - nx.INLET_POST_TOP_Z + 0.2, mode=sub)
        with Locations((0.0, 0.0, (top + collar_top) / 2)):
            Cylinder(COLLAR_BORE_D / 2, collar_top - top + 0.2, mode=sub)
        # Joint: screw holes through the tab, square nut slots open at its top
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
