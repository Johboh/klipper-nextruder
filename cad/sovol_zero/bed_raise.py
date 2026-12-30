"""Sovol Zero bed raised ``BED_RAISE`` (9.6 mm) on two printed spacer blocks (``bed_spacer.py``).

Loads the bed reference (``cad/references/sovol_zero_bed.step``, see
``extract_bed_reference.py``) and splits it into

* the carriers that stay: the two Z slider connectors with their Z blocks,
  lead-screw nuts, thread inserts and screws (everything inside the connectors'
  X bands, except the bed's own screws);
* the two Z lead screws (Ø8, fixed to the frame: they do not move with the bed),
  which run up through the connectors and the spacers;
* the stock support-plate screws (4x M3x10 per side, Y 104.75..117.75), replaced
  by M3x20;
* the bed that is raised by ``BED_RAISE``: support plate, load-cell plate,
  heater, sheets, edge plate, wiper brush and their screws.

One spacer block per side sits on the connector top (Y 112.75) under its four
support-plate screws.
Writes ``Sovol_Zero_Bed_Raise.step`` (Sovol world) and
``renders/Sovol_Zero_Bed_Raise.png`` (left connector close up).

Run (after ``bed_spacer.py``): ``.venv\\Scripts\\python -X utf8 -m cad.sovol_zero.bed_raise``.
"""

from __future__ import annotations

from pathlib import Path

from build123d import Box, Compound, Cylinder, Pos, Rot, export_step, import_step

from cad.preview import PreviewPart, render_preview
from cad.sovol_zero import sovol_zero as sz

HERE = Path(__file__).resolve().parent
SPACER_STEP = HERE / "Sovol_Zero_Bed_Spacer.step"
OUT_STEP = HERE / "Sovol_Zero_Bed_Raise.step"
OUT_PNG = HERE / "renders" / "Sovol_Zero_Bed_Raise.png"

CARRIER_X: tuple[tuple[float, float], ...] = ((-95.0, -53.0), (127.9, 170.0))  # the two connectors
PLATE_SCREW_Y: tuple[float, float] = (104.75, 117.75)  # stock M3x10, head on the plate (top 114.75)
SEAT_Y: float = 112.7490        # measured connector boss top & support plate underside (112.75 rounded sank spacers 1 µm in)
SCREW_LENGTH: float = 20.0   # stock M3x10 + BED_RAISE (9.6 mm), rounded up to a stock length
SCREW_HEAD: tuple[float, float] = (5.5, 3.0)
SCREW_MINOR: float = 2.4

CARRIERS = "Z connectors, blocks, nuts (stay)"
LEAD_SCREWS = "Z lead screws (frame, fixed)"
BED = f"Bed (raised {sz.BED_RAISE:g} mm)"
SPACERS = f"Bed spacer blocks {sz.BED_RAISE:g} mm (printed, 2x)"
SCREWS = f"M3x{SCREW_LENGTH:g} (replace the M3x10)"


def _close(a: float, b: float) -> bool:
    return abs(a - b) < 0.05


def split() -> tuple[list[Compound], list[Compound], list[tuple[float, float]], list[Compound]]:
    """Return (carriers, bed, support-plate screw positions (X, Z), lead screws) at the reference pose."""

    carriers, bed, screws, leads = [], [], [], []
    for _, shape in sz.leaf_solids(sz.BED_STEP):
        bb = shape.bounding_box()
        if bb.size.Y > 100.0:                                   # the Z lead screws (240 mm long)
            leads.append(shape)
        elif _close(bb.min.Y, PLATE_SCREW_Y[0]) and _close(bb.max.Y, PLATE_SCREW_Y[1]):
            screws.append(((bb.min.X + bb.max.X) / 2, (bb.min.Z + bb.max.Z) / 2))
        elif any(x0 <= bb.min.X and bb.max.X <= x1 for x0, x1 in CARRIER_X) and bb.size.Y < 45.0:  # the M3x45 hang from the plate
            carriers.append(shape)
        else:
            bed.append(shape)
    assert len(leads) == 2, f"expected the 2 Z lead screws in {sz.BED_STEP.name}, found {len(leads)}"
    return carriers, bed, screws, leads


def scene(lift: float = 0.0) -> list[tuple[str, Compound, tuple[float, float, float]]]:
    """Carriers at the reference pose; bed, spacers and screws raised by BED_RAISE (+ lift for all but the
    lead screws, which stay with the frame)."""

    carriers, bed, screw_xz, leads = split()
    up = Pos(0, sz.BED_RAISE, 0)
    spacer = import_step(SPACER_STEP)
    spacers, screws = [], []
    for side in ([p for p in screw_xz if p[0] < 50.0], [p for p in screw_xz if p[0] >= 50.0]):
        cx, cz = (sum(p[i] for p in side) / len(side) for i in (0, 1))
        turn = Rot(0, 180, 0) if cx > 50.0 else Rot(0, 0, 0)  # relief on the outer side
        spacers.append(spacer.moved(Pos(cx, SEAT_Y, cz) * turn * Rot(-90, 0, 0)))
    for x, z in screw_xz:
        head_y = PLATE_SCREW_Y[1] - SCREW_HEAD[1] + sz.BED_RAISE
        screws.append(Pos(x, head_y + SCREW_HEAD[1] / 2, z) * Rot(90, 0, 0) * Cylinder(SCREW_HEAD[0] / 2, SCREW_HEAD[1]))
        screws.append(Pos(x, head_y - SCREW_LENGTH / 2, z) * Rot(90, 0, 0) * Cylinder(SCREW_MINOR / 2, SCREW_LENGTH))
    lift_all = Pos(0, lift, 0)
    return [
        (LEAD_SCREWS, Compound(children=leads), (0.70, 0.70, 0.72)),
        (CARRIERS, Compound(children=carriers).moved(lift_all), (0.45, 0.47, 0.52)),
        (BED, Compound(children=bed).moved(lift_all * up), (0.80, 0.72, 0.45)),
        (SPACERS, Compound(children=spacers).moved(lift_all), (0.95, 0.52, 0.12)),
        (SCREWS, Compound(children=screws).moved(lift_all), (0.15, 0.15, 0.17)),
    ]


def main() -> None:
    items = scene()
    children = []
    for label, shape, _ in items:
        shape.label = label
        children.append(shape)
    export_step(Compound(children=children, label="Sovol_Zero_Bed_Raise"), str(OUT_STEP))
    crop = Pos(-70.0, 112.0, 355.0) * Box(50.0, 50.0, 75.0)  # left connector
    cbb = crop.bounding_box()
    parts = []
    for label, shape, color in items:
        kept = []
        for s in shape.solids():
            bb = s.bounding_box()
            if (bb.max.X < cbb.min.X or bb.min.X > cbb.max.X
                    or bb.max.Y < cbb.min.Y or bb.min.Y > cbb.max.Y
                    or bb.max.Z < cbb.min.Z or bb.min.Z > cbb.max.Z):
                continue
            if (bb.min.X >= cbb.min.X and bb.max.X <= cbb.max.X
                    and bb.min.Y >= cbb.min.Y and bb.max.Y <= cbb.max.Y
                    and bb.min.Z >= cbb.min.Z and bb.max.Z <= cbb.max.Z):
                kept.append(s)
            else:
                cut = s & crop
                if cut.solids():
                    kept += cut.solids()
        if kept:
            parts.append(PreviewPart(Compound(children=kept), color, label))
    render_preview(parts, OUT_PNG,
                   views=[("Front-left", (-0.8, 0.45, 1.0)), ("Front-right", (0.8, 0.45, 1.0)),
                          ("Front", (0.0, 0.0, 1.0)), ("Rear-left", (-0.8, 0.45, -1.0))],
                   title=f"Sovol Zero bed raised {sz.BED_RAISE:g} mm: spacers under the support plate (left connector)",
                   up=(0.0, 1.0, 0.0), tolerance=0.25)
    print(f"wrote {OUT_STEP.name} and {OUT_PNG.name}")


if __name__ == "__main__":
    main()
