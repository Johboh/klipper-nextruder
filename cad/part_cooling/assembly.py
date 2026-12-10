"""Part cooling close-ups and airflow/cross-section diagrams.

Per blower variant (5020, 5015), writes into ``renders/``:
* ``Part_Cooling_<blower>_Assembly.png``: Nextruder (hotend at ``interface.HOTEND_ANGLE``), blower,
  printed part (imported STEP) and screws, in the Nextruder frame.
* ``Part_Cooling_<blower>_Airflow.png``: 4-panel internal cross-section and airflow targeting diagram
  (YZ chute-to-nozzle cutaway with jet core and +8° turbulent shear fringe, XZ opposing converging
  horns, XY slot/vanes/splitter slice, and XY tapered volute slice).

Run: ``.venv\\Scripts\\python -X utf8 -m cad.part_cooling.assembly``.
"""

from __future__ import annotations

import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from build123d import Compound, Plane, import_step, section

from cad import interface as nx
from cad.part_cooling import cooling
from cad.preview import PreviewPart, render_preview
from cad.references.blowers import BLOWERS, Blower
from cad.references.nextruder import load_nextruder

PART_COLOR = (0.95, 0.52, 0.12)
BLOWER_COLOR = (0.25, 0.27, 0.30)
SCREW_COLOR = (0.15, 0.15, 0.17)
NEXTRUDER_COLOR = (0.70, 0.72, 0.76)


def items(name: str) -> list[tuple[str, Compound, tuple[float, float, float]]]:
    """(label, shape, colour) of one variant, Nextruder frame; the Nextruder only below its motor."""

    b = BLOWERS[name]
    nextruder = load_nextruder(hotend_angle=nx.HOTEND_ANGLE, fan_screws=False)
    low = Compound(children=[s for s in nextruder.solids() if s.bounding_box().min.Z < nx.MOTOR_Z[0]])
    part = import_step(cooling.HERE / f"Part_Cooling_{name}.step")
    return [("Nextruder", low, NEXTRUDER_COLOR), (f"Blower {name}", cooling.blower(b), BLOWER_COLOR),
            (f"Part cooling {name}", part, PART_COLOR),
            (f"Cooling screws {name}", Compound(children=cooling.hardware(b)), SCREW_COLOR)]


def _plot_section(ax, shape, plane: Plane, i0: int, i1: int, color: str, lw: float = 1.3, label: str | None = None):
    sec = section(shape, plane)
    first = True
    for e in sec.edges():
        pts = np.array([[p.X, p.Y, p.Z] for p in e.positions(np.linspace(0, 1, 25))])
        ax.plot(pts[:, i0], pts[:, i1], color=color, lw=lw, label=label if first else None)
        first = False


def render_airflow(b: Blower, out: Path) -> None:
    """Render 4-panel internal cross-section & airflow targeting diagram."""

    part = import_step(cooling.HERE / f"Part_Cooling_{b.name}.step")
    hotend = [s for s in load_nextruder(hotend_angle=nx.HOTEND_ANGLE, fan_screws=False).solids()
              if s.bounding_box().max.Z < 20.0]

    tf = math.tan(math.radians(cooling.JET_FLOOR_ANGLE))
    tm = math.tan(math.radians(cooling.JET_ANGLE))
    tt = math.tan(math.radians(cooling.JET_TOP_ANGLE))
    t_spread = math.tan(math.radians(cooling.JET_TOP_ANGLE - 8.0))
    cm = math.cos(math.radians(cooling.JET_ANGLE))

    g_front, g_side, _ = cooling.SLOT_GAPS[b.name]
    zb = cooling.FLOOR_Z + 0.6
    zt_f = zb + g_front / cm
    zt_s = zb + g_side / cm

    fig, axes = plt.subplots(2, 2, figsize=(13, 10), dpi=140)
    fig.suptitle(f"Part cooling ({b.name} blower) — Internal Duct Sections & Airflow Targeting", fontsize=12)

    # Panel 1: YZ cutaway at X = 0 (chute -> crescent -> nozzle + airflow rays)
    ax = axes[0, 0]
    _plot_section(ax, part, Plane.YZ.offset(0.0), 1, 2, "#e8781a", 1.5, f"Shroud ({b.name})")
    for h in hotend:
        _plot_section(ax, h, Plane.YZ.offset(0.0), 1, 2, "#4a4e54", 1.2)
    ys = np.array([-cooling.R_LIP_IN, 0.0])
    for z0, t_ang, ls, lbl in (
        (zb, tf, "--", f"Jet core ({cooling.JET_FLOOR_ANGLE:g}°/{cooling.JET_TOP_ANGLE:g}°)"),
        (0.5 * (zb + zt_f), tm, "--", None),
        (zt_f, tt, "--", None),
        (zt_f, t_spread, ":", "+8° shear fringe"),
    ):
        ax.plot(ys, z0 - (ys + cooling.R_LIP_IN) * t_ang, color="#009bb4", ls=ls, lw=1.3, label=lbl)
    ax.axhline(nx.NOZZLE_TIP_Z, color="k", ls=":", lw=0.8, label=f"Print plane (Z = {nx.NOZZLE_TIP_Z:.2f})")
    ax.axhline(nx.NOZZLE_TIP_Z + 2.29, color="#c83232", ls=":", lw=0.8,
               label=f"Bed full lift (Z = {nx.NOZZLE_TIP_Z + 2.29:+.2f})")
    ax.set_title("YZ cutaway at X = 0 (chute -> crescent -> nozzle)")
    ax.set_xlabel("Y (+rear, -front) [mm]")
    ax.set_ylabel("Z (+up) [mm]")
    ax.set_xlim(-46, 16)
    ax.set_ylim(-6, 30)
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8, loc="upper right")

    # Panel 2: XZ cutaway at Y = 0 (opposing left/right converging horns)
    ax = axes[0, 1]
    _plot_section(ax, part, Plane.XZ.offset(0.0), 0, 2, "#e8781a", 1.5, f"Shroud ({b.name})")
    for h in hotend:
        _plot_section(ax, h, Plane.XZ.offset(0.0), 0, 2, "#4a4e54", 1.2)
    for sign in (-1, 1):
        xs = np.array([sign * cooling.R_LIP_IN, 0.0])
        for z0, t_ang, ls in ((zb, tf, "--"), (0.5 * (zb + zt_s), tm, "--"), (zt_s, tt, "--"), (zt_s, t_spread, ":")):
            ax.plot(xs, z0 - cooling.R_LIP_IN * t_ang * np.array([0.0, 1.0]), color="#009bb4", ls=ls, lw=1.3)
    ax.axhline(nx.NOZZLE_TIP_Z, color="k", ls=":", lw=0.8)
    ax.set_title("XZ cutaway at Y = 0 (opposing converging horns)")
    ax.set_xlabel("X [mm]")
    ax.set_ylabel("Z [mm]")
    ax.set_xlim(-25, 25)
    ax.set_ylim(-6, 24)
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.3)

    # Panel 3: XY slice through converging slot, guide vanes & offset splitter
    z_slot = cooling.FLOOR_Z + 2.0
    z_hot = z_slot + 1.2
    ax = axes[1, 0]
    _plot_section(ax, part, Plane.XY.offset(z_slot), 0, 1, "#e8781a", 1.4, f"Shroud ({b.name})")
    for h in hotend:
        _plot_section(ax, h, Plane.XY.offset(z_hot), 0, 1, "#4a4e54", 1.2, f"Hotend ({nx.HOTEND_ANGLE:g}°)")
    ax.plot(0, 0, "r+", ms=8, mew=1.5, label="Nozzle axis")
    ax.set_title(f"XY slice at Z = {z_slot:.1f} mm (converging slot, vanes & splitter)")
    ax.set_xlabel("X [mm]")
    ax.set_ylabel("Y [mm]")
    ax.set_xlim(-26, 28)
    ax.set_ylim(-32, 18)
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8)

    # Panel 4: XY slice through tapered volute arms & offset splitter
    z_vol = cooling.FLOOR_Z + 6.2
    ax = axes[1, 1]
    _plot_section(ax, part, Plane.XY.offset(z_vol), 0, 1, "#e8781a", 1.4)
    for h in hotend:
        _plot_section(ax, h, Plane.XY.offset(z_vol), 0, 1, "#4a4e54", 1.2)
    ax.plot(0, 0, "r+", ms=8, mew=1.5)
    ax.set_title(f"XY slice at Z = {z_vol:.1f} mm (tapered volute arms & offset splitter)")
    ax.set_xlabel("X [mm]")
    ax.set_ylabel("Y [mm]")
    ax.set_xlim(-26, 28)
    ax.set_ylim(-34, 18)
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    fig.savefig(out)
    plt.close(fig)


def main() -> None:
    for name, b in BLOWERS.items():
        parts = [PreviewPart(shape, color, label) for label, shape, color in items(name)]
        out = cooling.HERE / "renders" / f"Part_Cooling_{name}_Assembly.png"
        render_preview(parts, out,
                       views=[("Front-left", (-0.8, -1.0, 0.5)), ("Front-right", (0.9, -1.0, 0.45)),
                              ("Left", (-1.0, 0.0, 0.0)), ("From below, front-right", (0.6, -0.8, -1.0))],
                       title=f"Part cooling, {name} blower ({nx.BLOWER_GAP:g} mm in front of the heatsink fan)",
                       tolerance=0.2)
        print(f"wrote {out.name}")
        airflow_out = cooling.HERE / "renders" / f"Part_Cooling_{name}_Airflow.png"
        render_airflow(b, airflow_out)
        print(f"wrote {airflow_out.name}")


if __name__ == "__main__":
    main()
