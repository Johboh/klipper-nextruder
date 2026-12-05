"""Sovol Zero world coordinates and the Nextruder placement on it.

Sovol world (as in Sovol's ``SOVOL_ZERO_3D_full.step`` and the two reference
STEPs in ``cad/references/``): X right, Y up, Z toward the front door.  All
values below were measured on those STEPs.
"""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

from build123d import Compound, Location, import_step
from OCP.gp import gp_Trsf

REFERENCES = Path(__file__).resolve().parents[1] / "references"
FRAME_STEP = REFERENCES / "sovol_zero_empty_frame.step"
STOCK_TOOL_MOUNT_STEP = REFERENCES / "sovol_zero_stock_tool_mount_with_belt_clamps.step"

# Stock hotend nozzle tip.  The bed (print sheet top 129.65) can rise only about
# 2.45 mm more before its MGN9 Z blocks reach the rail ends (block top 129.75,
# rail top 132.20), so the Nextruder tip must stay within ~+1.5 mm of this height.
STOCK_NOZZLE_TIP: tuple[float, float, float] = (46.31, 130.00, 387.64)
BED_SHEET_TOP_Y: float = 129.65
BED_MAX_EXTRA_LIFT: float = 2.45
BED_SHEET_X: tuple[float, float] = (-41.02, 120.98)
BED_SHEET_Z: tuple[float, float] = (272.43, 444.93)

# X gantry (fixed relative to the carriage)
X_BEAM_Y: tuple[float, float] = (173.70, 188.70)
X_BEAM_Z: tuple[float, float] = (340.42, 355.42)
X_RAIL_TOP_Y: float = 194.70
X_BLOCK_X: tuple[float, float] = (24.98, 65.98)
X_BLOCK_Y: tuple[float, float] = (190.40, 198.20)
X_BLOCK_Z: tuple[float, float] = (337.92, 357.92)
# Stock belt clamps (JXHSV05P-06025-d), kept exactly in place by our mount.
BELT_CLAMPS_X: tuple[tuple[float, float], ...] = ((17.48, 23.48), (67.48, 73.48))
BELT_CLAMP_Y: tuple[float, float] = (172.74, 200.67)
BELT_CLAMP_Z: tuple[float, float] = (361.86, 368.79)

# Nextruder placement: nozzle tip on the stock tip.  The mount design may shift
# X (for example ~4 mm right so the top-right standoff clears the stock right
# belt clamp); that offset belongs to the mount and is applied there.
NEXTRUDER_TIP: tuple[float, float, float] = STOCK_NOZZLE_TIP


def nextruder_location(tip: tuple[float, float, float] = NEXTRUDER_TIP) -> Location:
    """Location mapping the Nextruder frame (X right, Y back, Z up) to Sovol world."""

    trsf = gp_Trsf()
    # X -> X, Y(back) -> -Z, Z(up) -> Y
    trsf.SetValues(1, 0, 0, tip[0],
                   0, 0, 1, tip[1],
                   0, -1, 0, tip[2])
    return Location(trsf)


def leaf_solids(path: Path) -> list[tuple[str, Compound]]:
    """Return (label, solids) for every leaf part of a STEP assembly, in world coordinates."""

    root = import_step(path)
    leaves: list[tuple[str, int]] = []

    def walk(node) -> None:
        children = list(getattr(node, "children", []) or [])
        if not children:
            if node.solids():
                leaves.append((node.label or "", len(node.solids())))
            return
        for child in children:
            walk(child)

    walk(root)
    solids = root.solids()  # global placement, same depth-first order as the leaves
    out = []
    i = 0
    for label, count in leaves:
        out.append((label, Compound(children=solids[i:i + count])))
        i += count
    return out


def select(parts: Iterable[tuple[str, Compound]], *keys: str) -> list[Compound]:
    return [shape for label, shape in parts if any(k in label for k in keys)]
