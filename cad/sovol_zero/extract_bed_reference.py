"""Extract the Sovol Zero bed from Sovol's full printer STEP into ``cad/references/``.

Reads Sovol's ``SOVOL_ZERO_3D_full.step`` (not in the repository, ~110 MB; from
https://github.com/Sovol3d/SOVOL-ZERO) and
writes ``cad/references/sovol_zero_bed.step``: every part of the moving bed
(sheet, magnetic sheet, heater, edge plate, load-cell plate, support plate,
screws, wiper brush) and what carries it (the two Z slider connectors, their
MGN9 Z blocks and lead-screw nuts), at the same pose as the other references
(sheet top Y 129.65).  The two Z lead screws reach far outside the bed box but
run up through the connectors (and the bed spacers), so they are kept whole.  The STEP writer drops the part names (every solid is
"SOLID"); ``bed_raise.py`` tells the parts apart by position.

Run: ``.venv\\Scripts\\python -X utf8 -m cad.sovol_zero.extract_bed_reference <SOVOL_ZERO_3D_full.step>``.
"""

from __future__ import annotations

import sys
from pathlib import Path

from build123d import Compound, export_step

from cad.sovol_zero import sovol_zero as sz

# Bed vicinity (Sovol world); rails, lead screws and frame screws reach outside it.
BOX_X: tuple[float, float] = (-95.0, 170.0)
BOX_Y: tuple[float, float] = (60.0, 132.0)
BOX_Z: tuple[float, float] = (240.0, 460.0)


def main(full_step: str) -> None:
    keep = []
    for label, shape in sz.leaf_solids(Path(full_step)):
        bb = shape.bounding_box()
        inside = (BOX_X[0] <= bb.min.X and bb.max.X <= BOX_X[1] and BOX_Y[0] <= bb.min.Y and bb.max.Y <= BOX_Y[1]
                  and BOX_Z[0] <= bb.min.Z and bb.max.Z <= BOX_Z[1])
        lead_screw = "lead_screw" in label and "nut" not in label
        if inside or lead_screw:
            shape.label = label
            keep.append(shape)
    export_step(Compound(children=keep, label="Sovol_Zero_Bed"), str(sz.BED_STEP))
    print(f"wrote {sz.BED_STEP.name}: {len(keep)} parts")


if __name__ == "__main__":
    main(sys.argv[1])
