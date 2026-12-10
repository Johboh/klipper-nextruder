"""Sovol Zero world coordinates and the Nextruder placement on it.

Sovol world (as in Sovol's ``SOVOL_ZERO_3D_full.step`` and the two reference
STEPs in ``cad/references/``): X right, Y up, Z toward the front door.  All
values below were measured on those STEPs.
"""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

from build123d import Compound, Location, Pos, Rot, import_step
from OCP.gp import gp_Trsf

from cad import interface as nx

REFERENCES = Path(__file__).resolve().parents[1] / "references"
FRAME_STEP = REFERENCES / "sovol_zero_empty_frame.step"
STOCK_TOOL_MOUNT_STEP = REFERENCES / "sovol_zero_stock_tool_mount_with_belt_clamps.step"
BED_STEP = REFERENCES / "sovol_zero_bed.step"  # extract_bed_reference.py

# Stock hotend nozzle tip and bed.  At this pose the print sheet (top 129.65) is
# 0.35 mm below the stock tip; the bed can rise only 2.45 mm more before its MGN9
# Z blocks reach the rail ends (block top 129.75, rail top 132.20).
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
X_BLOCK_Y: tuple[float, float] = (190.40, 198.2035)  # top: measured face of the two raised pads (198.20 rounded sank the bridge 3 µm into them)
X_BLOCK_Z: tuple[float, float] = (337.92, 357.92)
# M3 tapped holes in the MGN9H block top (16 mm along X, 15 mm along Z).
X_BLOCK_HOLES: tuple[tuple[float, float], ...] = ((37.48, 340.42), (37.48, 355.42), (53.48, 340.42), (53.48, 355.42))
# Rear edge of the stock slide plate on the block (our top bridge ends here too).
SLIDE_PLATE_REAR_Z: float = 336.92

# Stock belt clamps (JXHSV05P-06025-d), kept exactly in place.  Each has two
# Ø3.1 through holes along X; a stock M3x12 (head outside) goes through the
# clamp into a tapped hole in the part between the clamps.
BELT_CLAMPS_X: tuple[tuple[float, float], ...] = ((17.48, 23.48), (67.48, 73.48))
BELT_CLAMP_INNER_X: tuple[float, float] = (23.48, 67.48)
BELT_CLAMP_Y: tuple[float, float] = (172.74, 200.67)
BELT_CLAMP_Z: tuple[float, float] = (361.86, 368.79)
BELT_CLAMP_SCREW_Y: tuple[float, float] = (175.70, 197.70)
BELT_CLAMP_SCREW_Z: float = 365.32
BELT_CLAMP_SCREW_IN_PART: float = 6.0  # M3x12 through the 6 mm clamp

# Stock X limit switch (JXHMP4602-12019): body 15.7 x 20.0 x 6.4 mm, 2x Ø2.5 holes
# along Z (modelled; the screws are not in Sovol's STEP).  Its plunger (the leftmost
# point, X 13.35, a half cylinder r1.0 along Z) is at Y 151.62, Z 356.87..360.57;
# the stock front face (Z 361.9248) seats on the stock install panel.
# Hole centres = the cylinder axes in Sovol's switch model (the earlier 154.15 / 144.65
# were hole edges, 1.25 mm = one radius off, and put the plate's tapped holes beside them).
X_SWITCH_HOLES: tuple[tuple[float, float], ...] = ((22.5456, 152.9015), (22.5792, 143.4016))
X_SWITCH_Y: tuple[float, float] = (138.13, 158.16)
X_SWITCH_PLUNGER_Y: float = 151.62
X_SWITCH_FRONT_Z: float = 361.9248
X_SWITCH_THICKNESS: float = 6.4
# What it triggers on: the left X-idler seat (JXHMP4602-05049).  Its right face is
# at X -80.52 above Z 357.9 (below that a flat stop face at X -78.52), but it is
# not solid: ribs, rings and diagonal webs with pockets ~3.5 mm deep, and two
# flush M3 screw heads (Ø5.5 at Y 151.2 / 166.2, Z 365.0..370.5).  Solid at
# Y 151.2: the lower screw head up to Z 370.5 and a 1.5 mm band at Z 371.25..372.75
# (Y 147..154).  One rib (Y 152.5..153.5) stands 1.93 mm proud (X -78.59) for
# Z <= 364.  Sectioned point by point; see cad/README.md.
LEFT_SEAT_FACE_X: float = -80.52
LEFT_SEAT_TARGET_Y: float = 151.2
LEFT_SEAT_RIB_PROUD: float = 1.93

# Travel, measured on the frame STEP and Sovol's printer.cfg (firmware 1.4.1):
# stepper_x endstop -10 / max 155 (switch on the carriage, left);
# stepper_y endstop 152.5 at the rear (the X beam's rear face Z 340.42 meets the
# Y limit switch at Z 231.36) / min -2.  Printable area 152.4 x 152.4 (Orca).
STOCK_X_ENDSTOP: float = -10.0
STOCK_X_MAX: float = 155.0
STOCK_Y_ENDSTOP: float = 152.5
STOCK_Y_MIN: float = -2.0
PRINT_SIZE: float = 152.4
Y_REAR_DZ: float = 231.36 - 340.42                                # -109.06
Y_FRONT_DZ: float = Y_REAR_DZ + (STOCK_Y_ENDSTOP - STOCK_Y_MIN)   # +45.44
DOOR_SEAL_Z: float = 471.41   # closed front door seal

# --- Our mount -------------------------------------------------------------------
# The 5 mm front plate sits between the belt clamps, centred on their screw line
# (its side edges carry the clamps' tapped holes), so it spans Z 362.82..367.82.
# The Nextruder hangs in front of it on 10 mm standoffs (interface.STANDOFF_LENGTH).
MOUNT_PLATE_REAR_Z: float = BELT_CLAMP_SCREW_Z - 2.5
MOUNT_PLATE_FRONT_Z: float = BELT_CLAMP_SCREW_Z + 2.5
# Nozzle tip of the mounted Nextruder:
#  * Z: plate front + standoff + heatsink rear face (Y 5)   -> 4.82 mm behind stock;
#  * X: the two right standoffs (Nextruder X 28, hex 5.5 AF) stay 0.4 mm inside the
#    right clamp's inner face                                -> 10.41 mm left of stock;
#  * Y: the motor (bottom at Nextruder Z 66.24) clears the top bridge on the block
#    and the upper right standoff hole (Z 61.24) stays 4.5 mm above the right clamp's
#    upper tapped hole                                       -> 11.0 mm above stock.
# The real-life nozzle sits NOZZLE_DROP (1.59 mm) below the STEP reference origin
# NEXTRUDER_TIP, so the nozzle is 9.41 mm above stock.  Raising the bed by BED_RAISE
# (9.6 mm = 48 x 0.2 mm layers) keeps 2.29 mm of lift above the real tip (vs 2.10 stock).
NEXTRUDER_TIP: tuple[float, float, float] = (35.90, 141.00,
                                             MOUNT_PLATE_FRONT_Z + nx.STANDOFF_LENGTH + nx.HEATSINK_REAR_Y)
REAL_NOZZLE_TIP: tuple[float, float, float] = (NEXTRUDER_TIP[0], NEXTRUDER_TIP[1] - nx.NOZZLE_DROP, NEXTRUDER_TIP[2])
BED_RAISE: float = 9.6
# X limit switch on the plate's front face (Z 367.82), two options:
# * the stock switch, turned 180° about X (its stock mounting face seats on the
#   plate, the plunger still points to -X) and 4 mm left of stock; plunger at
#   LEFT_SEAT_TARGET_Y, Z 369.17..372.87 (on the screw head and the band), body
#   Y 144.66..164.69 (3.66 mm above the tip), 2x M3x10 into tapped holes;
# * the compact 12.6 x 6.5 x 5.7 mm lever microswitch (cad/references/
#   x_microswitch_small.step), lever tip on the same spot, 2x M2x12 + nuts.
X_SWITCH_DX: float = -4.0
X_SWITCH_DY: float = LEFT_SEAT_TARGET_Y + X_SWITCH_PLUNGER_Y   # y -> DY - y after the turn
MICROSWITCH_ORIGIN: tuple[float, float, float] = (16.0, LEFT_SEAT_TARGET_Y + 3.97, MOUNT_PLATE_FRONT_Z)
MICROSWITCH_HOLES: tuple[tuple[float, float], ...] = ((MICROSWITCH_ORIGIN[0], MICROSWITCH_ORIGIN[1]),
                                                      (MICROSWITCH_ORIGIN[0], MICROSWITCH_ORIGIN[1] + 6.5))
MICROSWITCH_THICKNESS: float = 5.7


def x_switch_location() -> Location:
    """Stock pose -> front-mounted pose of the stock X limit switch (180° about X)."""

    return Pos(X_SWITCH_DX, X_SWITCH_DY, MOUNT_PLATE_FRONT_Z + X_SWITCH_FRONT_Z) * Rot(180, 0, 0)


def x_switch_holes() -> tuple[tuple[float, float], ...]:
    """(X, Y) of the stock switch's two holes at its front-mounted pose."""

    return tuple((x + X_SWITCH_DX, X_SWITCH_DY - y) for x, y in X_SWITCH_HOLES)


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
