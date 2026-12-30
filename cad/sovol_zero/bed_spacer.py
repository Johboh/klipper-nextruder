"""Sovol Zero bed raise: printed 9.6 mm spacer block, one per side (2 needed, identical).

The Nextruder nozzle sits 9.41 mm higher than the stock nozzle
(``sovol_zero.NEXTRUDER_TIP``), more than the 2.45 mm the bed can rise before
its Z blocks reach the rail ends.  The bed support plate (a 2 mm sheet) is held
on each of the two Z slider connectors by 4x M3x10 in a 12 x 46 mm rectangle,
through the plate into a 3 mm tapped section of the connector.  The connector's
top is flat (Y 112.75) under the whole rectangle, except for a raised pad
(12.5 x 26 mm, 2 mm high, with two screw heads 3 mm high) between the screws on
the outer side.

One block per side under all four screws lifts the whole bed (support plate,
load-cell plate, heater, sheet, wiper) by ``BED_RAISE`` = 9.6 mm and spreads the
clamp load over 20 x 54 mm instead of four small rings.  A 3.5 mm relief on its
underside clears the pad and its screw heads (0.5 mm).  The Z lead screw (Ø8,
fixed to the frame, top at Y 127.40 with the bed at the top of its travel) runs
up through the block on the outer screw line, midway between the screws: a slot
(1.5 mm radial clearance) open to the outer edge lets it pass at every bed height,
and lets the block slide in sideways once the support plate is unscrewed and
lifted.  M3x20 screws replace the M3x10.  The bed can still rise 2.29 mm above
the new nozzle tip (2.10 mm stock).

Frame (as installed on the left connector): X = Sovol X, Y = Sovol -Z, Z = Sovol Y
(up), origin at the centre of the screw rectangle on the connector top; the
relief is on the -X (outer) side.  The right connector takes the same part
turned 180° about the vertical axis (the part is symmetric front to back).
Print upside down (the top face on the print bed, relief up, no supports):
ASA / PC / PETG-CF, 100 % infill or 6 perimeters; it sits 12 mm from the heater,
outside the heated area.  ``bed_raise.py`` places both.

Run: ``.venv\\Scripts\\python -X utf8 -m cad.sovol_zero.bed_spacer``.
"""

from __future__ import annotations

from pathlib import Path

from build123d import Box, BuildPart, Cylinder, Locations, Mode, Axis, fillet

from cad.common import export_part
from cad.render import PART_COLORS
from cad.sovol_zero import sovol_zero as sz

NAME = "Sovol_Zero_Bed_Spacer"
HERE = Path(__file__).resolve().parent

HEIGHT: float = sz.BED_RAISE
SCREW_PITCH: tuple[float, float] = (12.0, 46.0)  # X, Z of the support-plate screws (bed_raise.split)
MARGIN: float = 4.0                              # wall around each screw hole centre
HOLE_D: float = 3.4
CORNER_R: float = 3.0
# Raised pad + screw heads on the connector (left side, relative to the rectangle centre):
# X -12.25..0.25, Z -13..13, top 3.0 above the connector top; +0.5 mm clearance.
RELIEF_X: tuple[float, float] = (-6.0 - MARGIN, 0.75)
RELIEF_HALF_LENGTH: float = 13.5
RELIEF_HEIGHT: float = 3.5
# Z lead screw: Ø8 on the outer screw line (X -6 from the rectangle centre), midway along Z.
LEAD_SCREW_XZ: tuple[float, float] = (-SCREW_PITCH[0] / 2, 0.0)
LEAD_SCREW_D: float = 8.0
LEAD_SLOT_W: float = LEAD_SCREW_D + 2 * 1.5

SIZE: tuple[float, float] = (SCREW_PITCH[0] + 2 * MARGIN, SCREW_PITCH[1] + 2 * MARGIN)
HOLES: tuple[tuple[float, float], ...] = tuple((sx * SCREW_PITCH[0] / 2, sy * SCREW_PITCH[1] / 2)
                                              for sx in (-1, 1) for sy in (-1, 1))


def build():
    with BuildPart() as part:
        with Locations((0, 0, HEIGHT / 2)):
            Box(SIZE[0], SIZE[1], HEIGHT)
        fillet(part.edges().filter_by(Axis.Z), CORNER_R)
        with Locations(*[(x, y, HEIGHT / 2) for x, y in HOLES]):
            Cylinder(HOLE_D / 2, HEIGHT, mode=Mode.SUBTRACT)
        x0, x1 = RELIEF_X
        with Locations(((x0 + x1) / 2 - 0.5, 0, RELIEF_HEIGHT / 2)):  # runs out through the outer edge
            Box(x1 - x0 + 1.0, 2 * RELIEF_HALF_LENGTH, RELIEF_HEIGHT, mode=Mode.SUBTRACT)
        lx, lz = LEAD_SCREW_XZ
        with Locations((lx, lz, HEIGHT / 2)):                          # round end around the screw
            Cylinder(LEAD_SLOT_W / 2, HEIGHT, mode=Mode.SUBTRACT)
        out = -SIZE[0] / 2 - 1.0                                       # open through the outer edge
        with Locations(((lx + out) / 2, lz, HEIGHT / 2)):
            Box(lx - out, LEAD_SLOT_W, HEIGHT, mode=Mode.SUBTRACT)
    return part.part


def main() -> None:
    spacer = build()
    export_part(spacer, NAME, HERE, color=PART_COLORS["orange"],
                label=f"Sovol Zero: bed spacer block {HEIGHT:g} mm (printed, 2x)")
    print(f"{NAME}: {spacer.volume:.0f} mm3, {SIZE[0]:.0f} x {SIZE[1]:.0f} x {HEIGHT:g} mm")


if __name__ == "__main__":
    main()
