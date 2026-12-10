"""PCB holder: shared dimensions, board outline and hardware for its two printed parts.

The holder is generic (Nextruder frame, ``cad/interface.py``) and printed in two
pieces, each flat on the bed without supports:

* ``plate.py``: the 4 mm plate between the motor and the board (Y 26.5..30.5);
  the board lies on it, held by ``H1`` and lips round its corners.
* ``bracket.py``: the inlet ring on the heatsink's inlet post and the arm that
  runs over the motor to a tab against the plate.

Two M3x8 countersunk screws (ISO 10642) go from the board side through the plate
into DIN 562 square nuts in the bracket's tab; the board covers their heads.
At the bottom a foot on the plate runs under the board's edge to a 2.4 mm pad
behind it and is held by one flush M3x6 countersunk screw (ISO 10642) in the
printer mount (``interface.HOLDER_ANCHOR_HOLES``).  ``H1``/``H2``: two M3x6
button heads (ISO 7380) from the rear through the board into square nuts in
the plate.
"""

from __future__ import annotations

from build123d import BuildSketch, Box, Cone, Cylinder, Kind, Pos, Polygon, Rot, fillet, offset

from cad import interface as nx

# --- stack --------------------------------------------------------------------
PLATE_FRONT_Y: float = nx.HOLDER_FRONT_Y           # 26.5, 1 mm behind the motor back
PLATE_REAR_Y: float = nx.PCB_BCU_Y                 # 30.5, the board seat
BOARD_CORNER_R: float = 2.0                        # Edge.Cuts: convex corners
BOARD_STEP_R: float = 1.0                          # Edge.Cuts: the concave corner of the step

# --- hardware -----------------------------------------------------------------
M3_CLEAR: float = 3.4
NUT: tuple[float, float] = (5.5, 1.8)              # DIN 562 M3 square nut: width, thickness
NUT_SLOT: tuple[float, float] = (5.7, 2.0)         # its pocket / slot: width, thickness
H1_SCREW: tuple[float, float, float] = (5.7, 1.65, 6.0)   # ISO 7380 M3x6: head Ø, head height, length
H1_NUT_POCKET_DEPTH: float = 2.0                   # into the plate from its motor side

# Plate-to-bracket joint: ISO 10642 M3x8 (head Ø6.0, 90°, overall length 8) from the board side.
JOINT_SCREW_LENGTH: float = 8.0
JOINT_HEAD_D: float = 6.0
JOINT_CSINK_D: float = 6.4                         # countersink at the board-side face: head 0.2 below it
# Inside the plate's tall printer-left part (X <= 1.8, Z <= 127.3), side-by-side on the
# left side of the bracket tab above the arm (Z 122.5 > RING_TOP_Z 119.29) so the arm stays
# uncut, both M3x8 tips clear into open air, and X > 1.8 directly beneath J4 (X = +3.0) stays
# completely open for the extruder motor cable.
JOINT_XZ: tuple[tuple[float, float], ...] = ((-10.8, 124.09), (-2.6, 124.09))
JOINT_NUT_Y: float = 24.5                          # nut centre in the bracket's tab (screw tip at Y 22.3)

# --- ring and arm ---------------------------------------------------------------
RING_FLOOR: float = 1.1                            # under the inlet collar (as Prusa's Loveboard mount)
RING_TOP_Z: float = nx.INLET_POST_TOP_Z + RING_FLOOR
INLET_LIFT: float = RING_TOP_Z - nx.INLET_FITTING_SEAT_Z   # how far the reference inlet moves up
ARM_BOTTOM_Z: float = nx.MOTOR_TOP_Z + 3.0         # 3 mm over the motor top, as Prusa's mount

# --- bottom anchor --------------------------------------------------------------
FOOT_THICKNESS: float = 2.4                        # Z 62.2..64.6 behind the board (0.9 mm land below 1.5 mm csink)
ANCHOR_SCREW_LENGTH: float = 6.0                   # ISO 10642 M3x6 countersunk (overall): 3.8 mm into the mount
ANCHOR_HEAD_D: float = 6.0
ANCHOR_CSINK_D: float = 6.4                        # head face 0.2 below pad top (Z 64.4), 1.0 below SW1/SW2 bodies


def board_outline(grow: float = 0.0):
    """The board outline (Edge.Cuts) in the Nextruder (X, Z) plane as a Plane.XY face, grown by ``grow``."""

    (x0, x1), (z0, z1) = nx.PCB_X, nx.PCB_Z
    sx, sz = nx.PCB_STEP_X, nx.PCB_STEP_TOP_Z
    jx, jz = nx.PCB_J2_STEP_X, nx.PCB_J2_STEP_Z
    concave = ((sx, sz), (jx, jz))
    convex = ((x0, z0), (jx, z0), (x1, jz), (x1, sz), (sx, z1), (x0, z1))
    with BuildSketch() as sk:
        Polygon((x0, z0), (jx, z0), (jx, jz), (x1, jz), (x1, sz), (sx, sz), (sx, z1), (x0, z1), align=None)
        fillet([v for v in sk.vertices() if any(abs(v.X - x) < 1e-6 and abs(v.Y - z) < 1e-6 for x, z in concave)],
               BOARD_STEP_R)
        fillet([v for v in sk.vertices() if any(abs(v.X - x) < 1e-6 and abs(v.Y - z) < 1e-6 for x, z in convex)],
               BOARD_CORNER_R)
        if grow:
            offset(amount=grow, kind=Kind.ARC)
    return sk.sketch


def hardware() -> tuple[list, list]:
    """(screws, nuts) at the assembly position: H1 M3x6 button head + its nut, the two joint M3x8 + nuts."""

    def along_y(x, y_mid, z, shape):
        return Pos(x, y_mid, z) * Rot(90, 0, 0) * shape

    head_d, head_h, length = H1_SCREW
    fcu = nx.PCB_FCU_Y
    nut_y = PLATE_FRONT_Y + H1_NUT_POCKET_DEPTH - NUT[1] / 2
    screws, nuts = [], []
    for hx, hz in nx.PCB_HOLES:
        screws += [along_y(hx, fcu + head_h / 2, hz, Cylinder(head_d / 2, head_h)),
                   along_y(hx, fcu - length / 2, hz, Cylinder(1.5, length))]
        nuts.append(Pos(hx, nut_y, hz) * Box(NUT[0], NUT[1], NUT[0])
                    - along_y(hx, nut_y, hz, Cylinder(1.5, NUT[1] + 0.2)))

    head_top = PLATE_REAR_Y - (JOINT_CSINK_D - JOINT_HEAD_D) / 2      # head face 0.2 below the seat
    head_h = (JOINT_HEAD_D - 3.0) / 2                                  # 90°: the cone ends at Ø3
    for x, z in JOINT_XZ:
        # Rot(90, 0, 0) turns local +Z to -Y: the cone's bottom (Ø6) is at the rear (board side)
        screws.append(Pos(x, head_top - head_h / 2, z) * Rot(90, 0, 0) * Cone(JOINT_HEAD_D / 2, 3.0 / 2, head_h))
        shank = JOINT_SCREW_LENGTH - head_h
        screws.append(along_y(x, head_top - head_h - shank / 2, z, Cylinder(1.5, shank)))
        nuts.append(Pos(x, JOINT_NUT_Y, z) * Box(NUT[0], NUT[1], NUT[0])
                    - along_y(x, JOINT_NUT_Y, z, Cylinder(1.5, NUT[1] + 0.2)))
    anchor_top = nx.HOLDER_ANCHOR_SEAT_Z + FOOT_THICKNESS - (ANCHOR_CSINK_D - ANCHOR_HEAD_D) / 2
    anchor_h = (ANCHOR_HEAD_D - 3.0) / 2
    anchor_shank = ANCHOR_SCREW_LENGTH - anchor_h
    for x, y in nx.HOLDER_ANCHOR_HOLES:
        # Cone(bottom_r, top_r, height): Ø3.0 at bottom, Ø6.0 at top (anchor_top)
        screws.append(Pos(x, y, anchor_top - anchor_h / 2) * Cone(3.0 / 2, ANCHOR_HEAD_D / 2, anchor_h))
        screws.append(Pos(x, y, anchor_top - anchor_h - anchor_shank / 2) * Cylinder(1.5, anchor_shank))
    return screws, nuts
