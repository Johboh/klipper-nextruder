"""Sovol Zero integration: Nextruder + PCB on the mount, with the stock carriage parts we keep.

Composes the Nextruder reference (its filament inlet raised by the PCB holder's
ring), the PCB holder plate and bracket (``cad/pcb_holder``) with their screws
and square nuts, the populated board STEP on the plate, the mount items
(``assembly.build()``), the stock belt clamps with their screws, both X limit
switch options at their places on the plate front (the stock switch,
``sovol_zero.x_switch_location()``, and the compact microswitch,
``sovol_zero.MICROSWITCH_ORIGIN``; only one is fitted), both part-cooling
options (``cad/part_cooling``: printed part, blower and screws per blower; only
one is fitted; its frame replaces the heatsink fan's two left screws and the
Nextruder's upper-right M3x25, and the hotend turns to ``interface.HOTEND_ANGLE``)
and a crop of the X gantry, all in the Sovol world.  Writes
``Sovol_Zero_Mount_Integration.step`` (no frame) and
``renders/Sovol_Zero_Mount_Integration.png`` (fast preview renderer, 3 views,
with the 5020 option).

Run: ``.venv\\Scripts\\python -X utf8 -m cad.sovol_zero.mount_integration``.
"""

from __future__ import annotations

from pathlib import Path

from build123d import Box, Compound, Pos, export_step, import_step

from cad import interface as nx
from cad.part_cooling import cooling
from cad.preview import PreviewPart, render_preview
from cad.references.blowers import BLOWERS
from cad.references.nextruder import load_nextruder
from cad.pcb_holder import bracket as holder_bracket
from cad.pcb_holder import holder
from cad.pcb_holder import plate as holder_plate
from cad.references.pcb import load_pcb
from cad.sovol_zero import sovol_zero as sz
from cad.sovol_zero import assembly as asm

HERE = Path(__file__).resolve().parent
OUT_STEP = HERE / "Sovol_Zero_Mount_Integration.step"
OUT_PNG = HERE / "renders" / "Sovol_Zero_Mount_Integration.png"
CROP = Pos(40.0, 200.0, 355.0) * Box(150.0, 160.0, 80.0)

NEXTRUDER = "Nextruder"
PCB = "PCB"
HOLDER_PLATE = "PCB holder plate"
HOLDER_BRACKET = "PCB holder bracket"
HOLDER_SCREWS = "Holder screws (2x M3x6 H1/H2, 2x M3x8 csk, M3x6 csk foot)"
HOLDER_NUTS = "Holder M3 square nuts"
HOLDER_PLATE_STEP = holder_plate.HERE / f"{holder_plate.NAME}.step"
HOLDER_BRACKET_STEP = holder_bracket.HERE / f"{holder_bracket.NAME}.step"
CLAMPS = "Belt clamps"
SWITCH = "Stock switch"
MICRO = "Micro (option)"
MICROSWITCH_STEP = Path(__file__).resolve().parents[1] / "references" / "x_microswitch_small.step"
COOLING_SHOWN = "5020"                     # the option in the render


def cooling_labels(name: str) -> tuple[str, str, str]:
    """(printed part, blower, screws) labels of one part-cooling option."""

    return f"Part cooling {name}", f"Blower {name}", f"Cooling screws {name}"


def _replaced_by_cooling(s) -> bool:
    """The Nextruder's upper-right M3x25 (Nextruder frame): every cooling frame brings an M3x30 in its place."""

    x, _, z = s.bounding_box().center()
    return abs(x - cooling.POSTS[2][0]) < 3.0 and abs(z - cooling.POSTS[2][1]) < 3.0


def scene() -> tuple[list[tuple[str, Compound, tuple[float, float, float]]], list[Compound]]:
    """Return (toolhead + carriage items in the Sovol world, gantry crop)."""

    loc = sz.nextruder_location()
    screws, nuts = holder.hardware()
    nextruder = load_nextruder(inlet_lift=holder.INLET_LIFT, hotend_angle=nx.HOTEND_ANGLE, fan_screws=False)
    items = [(NEXTRUDER, nextruder.moved(loc), (0.70, 0.72, 0.76)),
             (PCB, load_pcb().moved(loc), (0.18, 0.56, 0.30)),
             (HOLDER_PLATE, import_step(HOLDER_PLATE_STEP).moved(loc), (0.12, 0.62, 0.62)),
             (HOLDER_BRACKET, import_step(HOLDER_BRACKET_STEP).moved(loc), (0.55, 0.35, 0.75)),
             (HOLDER_SCREWS, Compound(children=screws).moved(loc), (0.15, 0.15, 0.17)),
             (HOLDER_NUTS, Compound(children=nuts).moved(loc), (0.55, 0.56, 0.58))]
    for label, shape, color in asm.build():
        if label == asm.NEXTRUDER_SCREWS:
            kept = [s for s in shape.solids() if not _replaced_by_cooling(s)]
            assert len(kept) == len(shape.solids()) - 2, "expected the upper-right M3x25 (head + shank)"
            shape = Compound(children=kept)
        items.append((label, shape.moved(loc), color))
    for name, b in BLOWERS.items():
        part, blower, screws = cooling_labels(name)
        items += [(part, import_step(cooling.HERE / f"Part_Cooling_{name}.step").moved(loc), (0.95, 0.52, 0.12)),
                  (blower, cooling.blower(b).moved(loc), (0.25, 0.27, 0.30)),
                  (screws, Compound(children=cooling.hardware(b)).moved(loc), (0.15, 0.15, 0.17))]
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
    hidden = {x for name in BLOWERS if name != COOLING_SHOWN for x in cooling_labels(name)}
    parts += [PreviewPart(shape, color, label) for label, shape, color in items if label not in hidden]
    tip, stock = sz.REAL_NOZZLE_TIP, sz.STOCK_NOZZLE_TIP
    render_preview(parts, OUT_PNG,
                   views=[("Front-right", (0.8, 0.45, 1.0)),
                          ("Front-left", (-0.8, 0.45, 1.0)),
                          ("Left (front = right)", (-1.0, 0.0, 0.0)),
                          ("Rear-left", (-0.8, 0.45, -1.0)),
                          ("Rear-right", (0.8, 0.45, -1.0)),
                          ("Right (front = left)", (1.0, 0.0, 0.0))],
                   title=f"Sovol Zero: Nextruder on the 2-piece 5 mm mount (nozzle vs stock: "
                         f"X {tip[0] - stock[0]:+.2f}, up {tip[1] - stock[1]:+.2f}, front {tip[2] - stock[2]:+.2f} mm)",
                   up=(0.0, 1.0, 0.0), tolerance=0.4)
    print(f"wrote {OUT_STEP.name} and {OUT_PNG.name}")


if __name__ == "__main__":
    main()
