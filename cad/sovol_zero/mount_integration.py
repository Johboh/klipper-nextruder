"""Sovol Zero integration: Nextruder + PCB on the mount, with the stock carriage parts we keep.

Composes the Nextruder reference, the populated board STEP (at its interface
position; the part that will hold it is not designed yet), the mount items
(``assembly.build()``), the stock belt clamps with their screws, both X limit
switch options at their places on the plate front (the stock switch,
``sovol_zero.x_switch_location()``, and the compact microswitch,
``sovol_zero.MICROSWITCH_ORIGIN``; only one is fitted) and a crop of the X
gantry, all in the Sovol world.  Writes ``Sovol_Zero_Mount_Integration.step``
(no frame) and ``renders/Sovol_Zero_Mount_Integration.png`` (fast preview
renderer, 3 views).

Run: ``.venv\\Scripts\\python -X utf8 -m cad.sovol_zero.mount_integration``.
"""

from __future__ import annotations

from pathlib import Path

from build123d import Box, Compound, Pos, export_step, import_step

from cad.preview import PreviewPart, render_preview
from cad.references.nextruder import load_nextruder
from cad.references.pcb import load_pcb
from cad.sovol_zero import sovol_zero as sz
from cad.sovol_zero.assembly import build as build_mount

HERE = Path(__file__).resolve().parent
OUT_STEP = HERE / "Sovol_Zero_Mount_Integration.step"
OUT_PNG = HERE / "renders" / "Sovol_Zero_Mount_Integration.png"
CROP = Pos(40.0, 200.0, 355.0) * Box(150.0, 160.0, 80.0)

NEXTRUDER = "Nextruder"
PCB = "PCB"
CLAMPS = "Belt clamps"
SWITCH = "Stock switch"
MICRO = "Micro (option)"
MICROSWITCH_STEP = Path(__file__).resolve().parents[1] / "references" / "x_microswitch_small.step"


def scene() -> tuple[list[tuple[str, Compound, tuple[float, float, float]]], list[Compound]]:
    """Return (toolhead + carriage items in the Sovol world, gantry crop)."""

    loc = sz.nextruder_location()
    items = [(NEXTRUDER, load_nextruder().moved(loc), (0.70, 0.72, 0.76)),
             (PCB, load_pcb().moved(loc), (0.15, 0.45, 0.25))]
    items += [(label, shape.moved(loc), color) for label, shape, color in build_mount()]
    stock = sz.leaf_solids(sz.STOCK_TOOL_MOUNT_STEP)
    items.append((CLAMPS, Compound(children=sz.select(stock, "06025", "GB-T-70")), (0.30, 0.45, 0.85)))
    items.append((SWITCH, Compound(children=sz.select(stock, "12019")).moved(sz.x_switch_location()),
                  (0.85, 0.20, 0.20)))
    items.append((MICRO, import_step(MICROSWITCH_STEP).moved(Pos(*sz.MICROSWITCH_ORIGIN)), (0.95, 0.75, 0.15)))
    gantry = []
    for shape in sz.select(sz.leaf_solids(sz.FRAME_STEP), "05048", "R256C", "MGN9HZ1C"):
        bb = shape.bounding_box()
        if bb.max.X < -40 or bb.min.X > 125 or bb.min.Y < 170:
            continue
        cut = shape & CROP
        if cut.solids():
            gantry.append(cut)
    return items, gantry


def main() -> None:
    items, gantry = scene()
    children = []
    for label, shape, _ in items:
        shape.label = label
        children.append(shape)
    export_step(Compound(children=children, label="Sovol_Zero_Mount_Integration"), str(OUT_STEP))
    parts = [PreviewPart(Compound(children=gantry), (0.50, 0.50, 0.54), "X beam / rail / block")]
    parts += [PreviewPart(shape, color, label) for label, shape, color in items]
    tip, stock = sz.NEXTRUDER_TIP, sz.STOCK_NOZZLE_TIP
    render_preview(parts, OUT_PNG,
                   views=[("Front-right", (0.8, 0.45, 1.0)), ("Left (front = right)", (-1.0, 0.0, 0.0)),
                          ("Rear-left", (-0.8, 0.5, -1.0))],
                   title=f"Sovol Zero: Nextruder on the 2-piece 5 mm mount (nozzle vs stock: "
                         f"X {tip[0] - stock[0]:+.2f}, up {tip[1] - stock[1]:+.2f}, front {tip[2] - stock[2]:+.2f} mm)",
                   up=(0.0, 1.0, 0.0), tolerance=0.4)
    print(f"wrote {OUT_STEP.name} and {OUT_PNG.name}")


if __name__ == "__main__":
    main()
