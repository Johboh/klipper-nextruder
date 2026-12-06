"""Sovol Zero mount: one-piece 3D-printable fit test of the two CNC parts.

Fuses the front plate (``mount_front_plate.py``) and the top bridge
(``mount_top_bridge.py``) at their assembly pose into one part, as can-loveboard
does with its ``*_FitTest_1Piece``.  Print it to check the fit on the printer
before machining: the belt clamps on the side tap holes, the bridge on the MGN9H
block, the Nextruder on the standoffs, the X limit switch reaching the left idler
seat (home X slowly, by hand first), and the motor clearance over the bridge.
All holes stay as in the CNC parts (the four joint holes are not needed); tap or
self-thread the Ø2.5 holes M3 in plastic.

It is a fit test, not a replacement for the aluminium parts: the Nextruder's
load cell probes by tapping the nozzle on the bed, and a plastic carriage flexes
and creeps.

Exported in the Nextruder frame at the assembly position.  Print with the
plate's front face on the print bed (the bridge then stands up from the plate's
rear face, no supports): PETG / ASA / PC(-CF), 0.2 mm layers, 5 perimeters.

Run (after both part scripts): ``.venv\\Scripts\\python -X utf8 -m cad.sovol_zero.mount_fit_test``.
"""

from __future__ import annotations

from pathlib import Path

from build123d import import_step

from cad.common import export_part
from cad.render import PART_COLORS

NAME = "Sovol_Zero_Mount_Fit_Test"
HERE = Path(__file__).resolve().parent
PLATE_STEP = HERE / "Sovol_Zero_Mount_Front_Plate.step"
BRIDGE_STEP = HERE / "Sovol_Zero_Mount_Top_Bridge.step"


def build():
    """Front plate fused with the top bridge (Nextruder frame, assembly position)."""

    part = import_step(PLATE_STEP).fuse(import_step(BRIDGE_STEP)).clean()
    assert len(part.solids()) == 1, f"fit test is {len(part.solids())} solids, expected 1"
    return part


def main() -> None:
    part = build()
    export_part(part, NAME, HERE, color=PART_COLORS["green"],
                label="Sovol Zero mount: one-piece fit test (3D print)")
    print(f"{NAME}: {part.volume:.0f} mm3, 1 solid")


if __name__ == "__main__":
    main()
