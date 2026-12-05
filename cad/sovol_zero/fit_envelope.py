"""Sovol Zero fit preview: Nextruder at stock nozzle height, gantry, PCB envelope.

Writes ``renders/Sovol_Zero_Envelope_Fit.png``.  Run from the repository root:
``.venv\\Scripts\\python -m cad.sovol_zero.fit_envelope``.
"""

from __future__ import annotations

from pathlib import Path

from build123d import Box, Compound, Cylinder, Pos, Rot

from cad import interface as nx
from cad.preview import PreviewPart, render_preview
from cad.references.nextruder import load_nextruder
from cad.sovol_zero import sovol_zero as sz

HERE = Path(__file__).resolve().parent
OUT = HERE / "renders" / "Sovol_Zero_Envelope_Fit.png"
CROP = Pos(46.0, 200.0, 355.0) * Box(130.0, 160.0, 70.0)  # gantry around the toolhead


def nbox(x: tuple[float, float], y: tuple[float, float], z: tuple[float, float]) -> Box:
    """Box given in Nextruder-frame ranges (placed later with the Nextruder location)."""
    return Pos((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2) * Box(x[1] - x[0], y[1] - y[0], z[1] - z[0])


def main() -> None:
    loc = sz.nextruder_location()
    frame = sz.leaf_solids(sz.FRAME_STEP)
    gantry = []
    for shape in sz.select(frame, "05048", "R256C", "MGN9HZ1C"):
        bb = shape.bounding_box()
        if bb.max.X < -25 or bb.min.X > 115 or bb.min.Y < 170:
            continue  # keep the X gantry near the toolhead only
        cut = shape & CROP
        if cut.solids():
            gantry.append(cut)
    clamps = sz.select(sz.leaf_solids(sz.STOCK_TOOL_MOUNT_STEP), "06025")

    standoffs = Compound(children=[
        Pos(x, nx.HEATSINK_REAR_Y + nx.STANDOFF_LENGTH / 2, z) * Rot(90, 0, 0) * Cylinder(2.75, nx.STANDOFF_LENGTH)
        for x, z in nx.STANDOFF_HOLES])
    pcb = nbox(nx.PCB_X, (nx.PCB_FCU_Y, nx.PCB_BCU_Y), nx.PCB_Z)
    stock = nbox(nx.STOCK_LOVEBOARD_X, (nx.PCB_BCU_Y + 0.3, nx.PCB_BCU_Y + 1.8), nx.STOCK_LOVEBOARD_Z)
    zone = nbox((-27.0, 22.0), (nx.MOTOR_REAR_Y + 0.5, 50.0), (60.0, nx.CARRIAGE_ZONE_MAX_Z))
    bed = Pos((sz.BED_SHEET_X[0] + sz.BED_SHEET_X[1]) / 2 + 5, sz.BED_SHEET_TOP_Y - 0.2, 360.0) * Box(120.0, 0.4, 90.0)

    parts = [
        PreviewPart(load_nextruder().moved(loc), (0.66, 0.70, 0.76), "Nextruder (nozzle at stock height)"),
        PreviewPart(Compound(children=gantry), (0.50, 0.50, 0.54), "X beam / rail / block"),
        PreviewPart(Compound(children=clamps), (0.30, 0.50, 0.85), "Stock belt clamps"),
        PreviewPart(bed, (0.85, 0.75, 0.35), "Bed sheet (top of travel)"),
        PreviewPart(standoffs.moved(loc), (0.85, 0.20, 0.20), f"{nx.STANDOFF_LENGTH:g} mm standoffs"),
        PreviewPart(zone.moved(loc), (0.95, 0.55, 0.15), "Carriage zone (printer-specific)"),
        PreviewPart(stock.moved(loc), (0.10, 0.55, 0.35), "Stock Loveboard 61x44"),
        PreviewPart(pcb.moved(loc), (0.20, 0.75, 0.80), "PCB envelope 80x43"),
    ]
    render_preview(parts, OUT, views=[("Rear-left iso", (-0.8, 0.5, -1.0)),
                                      ("Side (front = left)", (1.0, 0.0, 0.0)),
                                      ("Rear", (0.0, 0.0, -1.0))],
                   title="Sovol Zero: Nextruder at stock nozzle height, stock Loveboard vs PCB envelope",
                   up=(0.0, 1.0, 0.0))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
