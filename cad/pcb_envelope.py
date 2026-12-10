"""PCB outline review plot in the Nextruder frame.

Reads ``hardware/v1/klipper-nextruder.kicad_pcb`` (Edge.Cuts, the mounting hole
and the connector positions) and draws it seen from the front (X right, Z up),
over the heatsink, the motor, the stock Loveboard and the stock connector
positions.  The board's parts face the rear, so this is KiCad's view mirrored.  Writes ``renders/PCB_Envelope.png``.  Run from the
repository root: ``.venv\\Scripts\\python -m cad.pcb_envelope``.
"""

from __future__ import annotations

import math
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, Rectangle  # noqa: E402

from cad import interface as nx  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PCB = ROOT / "hardware" / "v1" / "klipper-nextruder.kicad_pcb"
OUT = Path(__file__).resolve().parent / "renders" / "PCB_Envelope.png"

# Stock Loveboard Nextruder connectors, (X, Z) in the Nextruder frame.
STOCK_CONNECTORS = {
    "J1": (-25.6, 97.39), "J5": (-25.6, 87.99), "J6": (-25.6, 76.69), "J12": (-17.3, 94.49),
    "P1": (-11.4, 106.39), "J4": (2.1, 105.79), "J14": (25.6, 92.59), "J2": (25.4, 80.69),
}
NUM = r"(-?[\d.]+)"


def _n(x: float, y: float) -> tuple[float, float]:
    return nx.kicad_to_nextruder(x, y)


def _arc_points(a, m, b, n: int = 16) -> list[tuple[float, float]]:
    """Points along the circular arc through a, m, b (start, mid, end)."""
    (ax_, ay), (bx, by), (cx, cy) = a, m, b
    d = 2 * (ax_ * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    ux = ((ax_**2 + ay**2) * (by - cy) + (bx**2 + by**2) * (cy - ay) + (cx**2 + cy**2) * (ay - by)) / d
    uy = ((ax_**2 + ay**2) * (cx - bx) + (bx**2 + by**2) * (ax_ - cx) + (cx**2 + cy**2) * (bx - ax_)) / d
    r = math.hypot(ax_ - ux, ay - uy)
    t0, tm, t1 = (math.atan2(p[1] - uy, p[0] - ux) for p in (a, m, b))
    span = (t1 - t0) % (2 * math.pi)
    if (tm - t0) % (2 * math.pi) > span:  # mid not on the ccw path: go clockwise
        span -= 2 * math.pi
    return [(ux + r * math.cos(t0 + span * i / n), uy + r * math.sin(t0 + span * i / n)) for i in range(n + 1)]


def main() -> None:
    text = PCB.read_text(encoding="utf-8")
    fig, ax = plt.subplots(figsize=(11, 8))

    def box(x, z, color, label, fill=True, ls="-", alpha=0.25):
        ax.add_patch(Rectangle((x[0], z[0]), x[1] - x[0], z[1] - z[0], fill=fill, alpha=alpha if fill else 1,
                               facecolor=color, edgecolor=color, ls=ls, lw=1.2, label=label))

    box(nx.HEATSINK_X, nx.HEATSINK_Z, "0.6", "Heatsink rear face")
    box(nx.MOTOR_X, nx.MOTOR_Z, "0.35", "Extruder motor")
    box(nx.STOCK_LOVEBOARD_X, nx.STOCK_LOVEBOARD_Z, "tab:green", "Stock Loveboard 61 x 44", fill=False, ls="--")
    box((-45, 45), (40, nx.CARRIAGE_ZONE_MAX_Z), "tab:orange", "Carriage zone (behind motor, printer mount)",
        alpha=0.12)
    for i, (x, z) in enumerate(nx.STANDOFF_HOLES):
        ax.add_patch(Circle((x, z), 2.75, color="tab:red", label="Nextruder standoffs" if i == 0 else None))

    # Edge.Cuts lines and arcs
    for kind, body in re.findall(r"\t\((gr_line|gr_arc)\n(.*?)\n\t\)", text, re.S):
        if '"Edge.Cuts"' not in body:
            continue
        pts = [_n(float(a), float(b)) for a, b in re.findall(rf"\((?:start|mid|end) {NUM} {NUM}\)", body)]
        if kind == "gr_arc":
            pts = _arc_points(*pts)
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color="tab:blue", lw=2.2)
    ax.plot([], [], color="tab:blue", lw=2.2, label="New PCB outline (Edge.Cuts)")

    # Connector zones on User.Comments, with their labels
    first = True
    for body in re.findall(r"\t\(gr_rect\n(.*?)\n\t\)", text, re.S):
        x0, y0, x1, y1 = map(float, re.search(rf"\(start {NUM} {NUM}\)\s*\(end {NUM} {NUM}\)", body).groups())
        (ax0, az0), (ax1, az1) = _n(x0, y0), _n(x1, y1)
        cmts = '"Cmts.User"' in body
        color = "tab:purple" if cmts else "black"
        ax.add_patch(Rectangle((min(ax0, ax1), min(az0, az1)), abs(ax1 - ax0), abs(az1 - az0), fill=cmts,
                               alpha=0.25 if cmts else 1, facecolor=color, edgecolor=color, ls="-" if cmts else ":",
                               lw=1.2, label=("Connector zones (new board)" if cmts and first else
                                              None if cmts else f"Motor shadow: THT tails <= {nx.THT_TAIL_MAX:g} mm")))
        first = first and not cmts
    for body in re.findall(r'\t\(gr_text "([^"]+)"\n(.*?)\n\t\)', text, re.S):
        s, rest = body
        if '"Cmts.User"' in rest and len(s) < 12:
            m = re.search(rf"\(at {NUM} {NUM}", rest)
            if m:
                X, Z = _n(float(m.group(1)), float(m.group(2)))
                ax.text(X, Z, s, color="tab:purple", fontsize=8, va="center")

    # Mounting holes
    for body in re.findall(r'\t\(footprint "MountingHole:.*?\n\t\)', text, re.S):
        x, y = map(float, re.search(rf"\n\t\t\(at {NUM} {NUM}", body).groups())
        ref = re.search(r'"Reference" "(\w+)"', body).group(1)
        X, Z = _n(x, y)
        ax.add_patch(Circle((X, Z), 1.6, fill=False, color="tab:blue", lw=1.5))
        ax.add_patch(Circle((X, Z), 3.0, fill=False, color="tab:blue", lw=0.8, ls="--"))
        ax.text(X + 3.4, Z - 1.5, f"{ref} M3", color="tab:blue", fontsize=8)

    # Connectors of the new board (footprint origins)
    first = True
    for body in re.findall(r'\t\(footprint "[^"]*(?:CLIK-Mate|Micro-Fit|XT30|USB_C|JST_XH|PinHeader)[^"]*".*?\n\t\)', text, re.S):
        x, y = map(float, re.search(rf"\n\t\t\(at {NUM} {NUM}", body).groups())
        ref = re.search(r'"Reference" "(\w+)"', body).group(1)
        X, Z = _n(x, y)
        ax.plot(X, Z, "s", color="tab:purple", ms=6, label="Connectors (new board)" if first else None)
        ax.text(X + 1, Z - 2.5, ref, color="tab:purple", fontsize=8)
        first = False
    ax.axhline(nx.FILAMENT_INLET_TOP_Z, color="tab:red", ls="--", lw=1,
               label=f"Filament inlet top Z {nx.FILAMENT_INLET_TOP_Z:g} (limit with plugs mated)")

    for name, (x, z) in STOCK_CONNECTORS.items():
        ax.plot(x, z, "x", color="tab:green", ms=7, mew=2)
        ax.text(x + 1, z + 1, name, color="tab:green", fontsize=8)
    ax.plot([], [], "x", color="tab:green", mew=2, label="Stock connector positions")

    ax.set_aspect("equal")
    ax.set_xlim(-48, 48)
    ax.set_ylim(55, 135)
    ax.grid(alpha=0.3)
    ax.set_xlabel("X (mm, Nextruder frame, right seen from the front)")
    ax.set_ylabel("Z (mm above the nozzle tip)")
    ax.set_title("PCB outline review: seen from the front, through the motor (parts face the rear)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.32), ncol=3, fontsize=8)
    fig.tight_layout()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=130)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
