"""PCB holder, part 1 of 2: the plate the board lies on (printed).

The 4 mm plate (Y 26.5..30.5) sits 1 mm behind the motor back; its outline is
the board's (+0.3 mm), clipped at Z 64 (below that belongs to the printer mount).

* Pockets 2 mm deep on the board side take the THT pin tails (JST-XH
  ``J10``/``J11``, SWD ``J9``, XT30 ``J7``, USB-C shell ``J8``), soldered by JLCPCB
  and not cut (<= ``interface.THT_TAIL_MAX``).  Windows through the plate keep ``U4``'s (stepper driver) and
  ``U8``'s thermal vias in free air.
* ``H1``: M3x6 button head from the rear through the board into a DIN 562 square
  nut in a pocket on the motor side (dropped in before the holder goes on; the
  1 mm air gap keeps it in).  The screw tip ends 0.6 mm in front of the motor.
* Lips (1.5 mm wide, 0.2 mm off the board edge, 0.2 mm below F.Cu) round the
  corners and along the edges wherever no plug sits on the edge: both bottom
  corners, the printer-right edge from ``J14`` up round the corner beside the
  XT30, the printer-right side of the tall part (beside the USB-C plug) and the
  top edge left of ``J4``.  The printer-left edge and the rest of the top edge
  are plug mouths.
* Two countersunk M3 holes hold the bracket (``bracket.py``) on the plate's
  motor side.
* Bottom anchor: a 2 mm foot along the plate's bottom edge sits on the printer
  mount's seat (``interface.HOLDER_ANCHOR_SEAT_Z``, Z 62.2), runs under the
  board's bottom edge (0.2 mm below it) and ends in a pad behind the board
  (X 8..23.8, clear of the endstop header ``J10`` and its plug) with one M3x5
  button head down into the mount (``interface.HOLDER_ANCHOR_HOLES``, under the
  BOOT / RESET buttons), reached from above behind the board.  The pad stays
  below the buttons (Z 64.9).
* Cable fin: the plate rises from the board's printer-right step (X 25.3..41.3)
  in front of the XT30 plug to Z 145.5, beside the filament tube.  Two zip-tie
  slot pairs: the lower one holds the CAN / 24 V cable 4 mm above its plug, the
  upper one that cable plus a USB-C cable beside it.  A 1.4 mm saddle on the
  board side keeps the cable in line with the plug.  It stays 1 mm or more off
  the mated XT30 and USB-C plugs (``interface.MATED_PLUGS``, checked here).

Print flat, board side up (the motor side on the bed): the foot is a 2 mm wall
growing up along the bottom edge.  No supports.

Run: ``.venv\\Scripts\\python -X utf8 -m cad.pcb_holder.plate``.
"""

from __future__ import annotations

from pathlib import Path

from build123d import (Box, BuildPart, BuildSketch, Cone, Cylinder, Locations, Mode, Plane, Pos, Rectangle, Rot,
                       extrude, fillet)

from cad import interface as nx
from cad.common import export_part
from cad.pcb_holder import holder as h
from cad.render import PART_COLORS

NAME = "PCB_Holder_Plate"
HERE = Path(__file__).resolve().parent

PLATE_GROW: float = 0.3                            # outline beyond the board edge
LIP_CLEAR: float = 0.2
LIP_WIDTH: float = 1.5
LIP_TOP_Y: float = nx.PCB_FCU_Y - 0.2              # plug bodies above the board stay clear
# Where lips are kept, (X0, X1, Z0, Z1) windows over the band round the outline.
LIP_WINDOWS: tuple[tuple[float, float, float, float], ...] = (
    (-20.0, -14.0, 64.0, 66.3),     # bottom-left corner, up to J6 (Z 66.7)
    (38.0, 44.0, 64.0, 68.2),       # bottom-right corner, up to J2 (Z 68.5)
    (40.0, 44.0, 93.2, 116.4),      # right edge from J14 (Z 92.8) round the corner, short of the XT30 plug
    (10.0, 11.6, 118.3, 126.4),     # right side of the tall part, left of the USB-C plug (X 12.6)
    (-16.4, -4.0, 126.0, 130.0),    # top edge from the corner to J4 (X -3.3)
)
# THT pin-tail pockets on the board side, (X0, X1, Z0, Z1): pad extents
# (hardware/v1/klipper-nextruder.kicad_pcb) + 1 mm.
TAIL_POCKET_DEPTH: float = 2.0
TAIL_POCKETS: dict[str, tuple[float, float, float, float]] = {
    "J10": (-2.35, 6.35, 66.45, 70.35),
    "J11": (-2.35, 6.35, 74.85, 78.75),
    "J9": (7.92, 16.0, 74.0, 77.0),
    "J13": (4.3, 7.3, 91.15, 100.5),
    "J7": (25.75, 38.9, 102.71, 110.23),
    "J8": (12.18, 23.82, 108.12, 116.15),
}
# Windows through the plate under the thermal-via fields (+1.5 mm).
# Bottom anchor (Z from HOLDER_ANCHOR_SEAT_Z): under the plate and the board, then two pads behind it.
FOOT_X: tuple[float, float] = (-10.5, 23.8)        # on the Sovol top bridge (X -10.9..24.1)
FOOT_BOARD_CLEAR: float = 0.2                      # under the board's bottom edge
FOOT_PAD_Y: tuple[float, float] = (32.3, 44.4)
# One pad round the anchor screw, wide for stability: from just right of the endstop header J10
# (X <= 7.5, its plug plugs in from the rear) to the bridge's end; it tops at Z 64.2, under the buttons (64.9).
FOOT_PADS_X: tuple[tuple[float, float], ...] = ((8.0, 23.8),)
THERMAL_WINDOWS: dict[str, tuple[float, float, float, float]] = {
    "U4": (7.45, 15.55, 81.95, 90.05),
    "U8": (-0.5, 5.5, 105.5, 111.5),
}
# Cable fin: the plate rises from the board's printer-right step (Z 117.3) behind the XT30 (J7), in
# front of its plug (the plate's plane, Y 26.5..30.5), to interface.CABLE_FIN_TOP_Z.  Its left edge
# stays clear of a mated USB-C plug (J8); see FIN_PLUG_CLEAR.  Zip ties go through slot pairs either
# side of the cable and round it on the board side.
FIN_X: tuple[float, float] = (25.3, 41.3)          # right edge: the plate outline
FIN_R: float = 2.0                                 # top corners
FIN_PLUG_CLEAR: float = 0.8                        # least gap to the mated plugs (interface.MATED_PLUGS)
CABLE_X: float = 32.5                              # J7's axis: the CAN / 24 V cable leaves its plug here
TIE_SLOT: tuple[float, float] = (2.0, 4.0)         # X x Z: ties up to 3.6 mm wide, 1.3 mm thick
# (slot Z centre, (left slot X centre, right slot X centre))
TIE_ROWS: tuple[tuple[float, tuple[float, float]], ...] = (
    (135.0, (CABLE_X - 4.5, CABLE_X + 4.5)),      # the XT30 cable alone (7 mm between the slots), 4 mm over its plug
    (141.5, (27.5, 39.1)),                         # XT30 cable + a USB-C cable beside it (9.6 mm)
)
# Saddle between the lower slots on the board side: the cable lies on it in line with the plug
# (plug axis Y 34.7; a 5 mm cable on it centres at Y 34.4).
SADDLE_X: tuple[float, float] = (CABLE_X - 3.5, CABLE_X + 3.5)
SADDLE_Z: tuple[float, float] = (132.0, nx.CABLE_FIN_TOP_Z - 1.5)
SADDLE_TOP_Y: float = LIP_TOP_Y


def _at_y(face, y: float):
    """Place a Plane.XY sketch drawn in (X, Z) at depth Y = y; its +normal points to -Y (front)."""

    return Plane.XZ.offset(-y).location * face


def _above_mount(face):
    """Clip a (X, Z) face to Z >= PCB_Z[0]: below the board belongs to the printer mount."""

    with BuildSketch() as keep:
        with Locations((0.0, nx.CARRIAGE_ZONE_MAX_Z + 100.0)):
            Rectangle(300.0, 200.0)
    return face & keep.sketch


def lips_face():
    band = h.board_outline(LIP_CLEAR + LIP_WIDTH) - h.board_outline(LIP_CLEAR)
    with BuildSketch() as win:
        for x0, x1, z0, z1 in LIP_WINDOWS:
            with Locations(((x0 + x1) / 2, (z0 + z1) / 2)):
                Rectangle(x1 - x0, z1 - z0)
    return _above_mount(band & win.sketch)


def fin_face():
    """The cable fin in (X, Z), its top corners rounded; it overlaps the plate below the step."""

    x0, x1 = FIN_X
    z0, z1 = nx.PCB_STEP_TOP_Z - 1.0, nx.CABLE_FIN_TOP_Z
    with BuildSketch() as sk:
        with Locations(((x0 + x1) / 2, (z0 + z1) / 2)):
            Rectangle(x1 - x0, z1 - z0)
        fillet([v for v in sk.vertices() if abs(v.Y - z1) < 1e-6], FIN_R)
    return sk.sketch


def check_plug_clearance(part) -> float:
    """Raise unless the part above the board's step keeps FIN_PLUG_CLEAR from every mated plug
    (interface.MATED_PLUGS); return the least gap.  The 0.3 mm band of plate along the step's top edge
    lies under the plug mouths by design."""

    z = nx.PCB_STEP_TOP_Z + PLATE_GROW + 0.1
    above = part & (Pos(0, 0, z + 100.0) * Box(300.0, 300.0, 200.0))
    least = min(above.distance_to(Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0))
                for x0, x1, y0, y1, z0, z1 in nx.MATED_PLUGS.values())
    if least < FIN_PLUG_CLEAR:
        raise AssertionError(f"holder plate {least:.2f} mm from a mated plug (< {FIN_PLUG_CLEAR})")
    return least


def _box(x0, x1, y0, y1, z0, z1, mode=Mode.SUBTRACT):
    with Locations(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)):
        Box(x1 - x0, y1 - y0, z1 - z0, mode=mode)


def _hole_y(x, z, d, y0, y1):
    with Locations(Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0)):
        Cylinder(d / 2, y1 - y0, mode=Mode.SUBTRACT)


def build():
    front, rear = h.PLATE_FRONT_Y, h.PLATE_REAR_Y
    with BuildPart() as part:
        extrude(_at_y(_above_mount(h.board_outline(PLATE_GROW)), rear), amount=rear - front)
        extrude(_at_y(lips_face(), LIP_TOP_Y), amount=LIP_TOP_Y - front)
        # cable fin: saddle on the board side, zip-tie slots through
        extrude(_at_y(fin_face(), rear), amount=rear - front)
        _box(*SADDLE_X, rear - 0.1, SADDLE_TOP_Y, *SADDLE_Z, Mode.ADD)
        w, t = TIE_SLOT
        for z, xs in TIE_ROWS:
            for x in xs:
                _box(x - w / 2, x + w / 2, front - 0.1, SADDLE_TOP_Y + 0.1, z - t / 2, z + t / 2)
        # bottom anchor foot
        seat, bottom = nx.HOLDER_ANCHOR_SEAT_Z, nx.PCB_Z[0]
        _box(*FOOT_X, front, rear, seat, bottom + 0.1, Mode.ADD)
        _box(*FOOT_X, rear - 0.1, FOOT_PAD_Y[0] + 0.1, seat, bottom - FOOT_BOARD_CLEAR, Mode.ADD)
        for x0, x1 in FOOT_PADS_X:
            _box(x0, x1, FOOT_PAD_Y[0], FOOT_PAD_Y[1], seat, seat + h.FOOT_THICKNESS, Mode.ADD)
        for x, y in nx.HOLDER_ANCHOR_HOLES:
            with Locations((x, y, seat + h.FOOT_THICKNESS / 2)):
                Cylinder(h.M3_CLEAR / 2, h.FOOT_THICKNESS + 0.2, mode=Mode.SUBTRACT)
        for x0, x1, z0, z1 in TAIL_POCKETS.values():
            _box(x0, x1, rear - TAIL_POCKET_DEPTH, rear + 0.1, z0, z1)
        for x0, x1, z0, z1 in THERMAL_WINDOWS.values():
            _box(x0, x1, front - 0.1, rear + 0.1, z0, z1)
        # H1 / H2: screw holes, square nut pockets on the motor side
        w = h.NUT_SLOT[0]
        for hx, hz in nx.PCB_HOLES:
            _hole_y(hx, hz, h.M3_CLEAR, front - 0.1, rear + 0.1)
            _box(hx - w / 2, hx + w / 2, front - 0.1, front + h.H1_NUT_POCKET_DEPTH, hz - w / 2, hz + w / 2)
        # bracket joint: countersunk from the board side
        depth = (h.JOINT_CSINK_D - h.M3_CLEAR) / 2
        for x, z in h.JOINT_XZ:
            _hole_y(x, z, h.M3_CLEAR, front - 0.1, rear + 0.1)
            with Locations(Pos(x, rear - depth / 2, z) * Rot(90, 0, 0)):     # local +Z -> -Y
                Cone(h.JOINT_CSINK_D / 2, h.M3_CLEAR / 2, depth, mode=Mode.SUBTRACT)
    check_plug_clearance(part.part)
    return part.part


def main() -> None:
    plate = build()
    export_part(plate, NAME, HERE, color=PART_COLORS["teal"], label="PCB holder plate (printed)")
    bb = plate.bounding_box()
    print(f"{NAME}: {plate.volume:.0f} mm3 ({plate.volume * 1.27e-3:.1f} g PETG), "
          f"X {bb.min.X:.1f}..{bb.max.X:.1f} Y {bb.min.Y:.1f}..{bb.max.Y:.1f} Z {bb.min.Z:.1f}..{bb.max.Z:.1f}; "
          f"{check_plug_clearance(plate):.2f} mm to the mated plugs")


if __name__ == "__main__":
    main()
