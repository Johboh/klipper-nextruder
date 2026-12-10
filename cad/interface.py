"""Generic Nextruder mounting interface and PCB envelope (Nextruder frame).

Nextruder frame (used by every generic part):

* origin: nozzle tip, on the filament axis;
* +X: to the right, seen from the front of the printer;
* +Y: toward the rear (from the nozzle toward the carriage);
* +Z: up.

Measured on ``cad/references/core_one_nextruder_with_nozzle.step``; see
``cad/README.md`` for how each value was found.  Printer-specific mounts place
this frame in printer coordinates with their own transform and must keep out of
the generic volumes below.
"""

from __future__ import annotations

# --- Nextruder (measured) ----------------------------------------------------
HEATSINK_REAR_Y: float = 5.004748  # measured rear face of the heatsink (standoff seat; 5.0 rounded sank standoffs 4.7 µm in)
HEATSINK_X: tuple[float, float] = (-9.0, 33.0)
HEATSINK_Z: tuple[float, float] = (23.24, 118.19)
# Measured in real life (and baked into core_one_nextruder_with_nozzle.step): nozzle tip
# sits 24.83 mm below the aluminum heatsink bottom (Z 23.24 -> real tip at Z -1.59).
# Keeping the Nextruder frame anchored to the heatsink datum leaves CNC mounts & PCB unchanged.
NOZZLE_DROP: float = 1.59
NOZZLE_TIP_Z: float = -NOZZLE_DROP
MOTOR_REAR_Y: float = 25.5  # back of the extruder motor, the rearmost Nextruder point
MOTOR_X: tuple[float, float] = (-9.0, 33.0)
MOTOR_Z: tuple[float, float] = (66.24, 109.24)

# The three M3 holes in the heatsink rear face that mount the Nextruder (two near
# the right edge plus the centre hole; seen from the rear they are on the left).
# (X, Z).  They pass through the heatsink (Y -1.5..5): the two right ones line up
# with the heatsink fan's corner holes, so M3x25 go from the fan front (Y -15)
# through fan and heatsink; the centre one is covered by the fan body and takes an
# M3x12 low-head from the heatsink front (Y -1.5), fitted before the fan.  The
# other tapped holes near the filament axis clamp the heatbreak; do not use them.
STANDOFF_HOLES: tuple[tuple[float, float], ...] = ((28.0, 29.24), (12.0, 45.24), (28.0, 61.24))
STANDOFF_THREAD: str = "M3"
# Standoffs from the heatsink rear face to the mount plate: M3 male-female hex
# standoffs, 10 mm body; the 6 mm male stud screws into the mount plate, the
# Nextruder's screws go into the female end.
STANDOFF_LENGTH: float = 10.0
STANDOFF_STUD: float = 6.0
MOUNT_PLATE_FRONT_Y: float = HEATSINK_REAR_Y + STANDOFF_LENGTH
MOUNT_PLATE_THICKNESS: float = 5.0  # CNC parts are cut from 5 mm plate only
MOUNT_PLATE_REAR_Y: float = MOUNT_PLATE_FRONT_Y + MOUNT_PLATE_THICKNESS
# The plate passes under the motor: its top edge stays this far below the motor.
MOUNT_PLATE_MAX_Z_UNDER_MOTOR: float = 64.7  # motor bottom Z 66.24, 1.54 mm gap

# Top of the heatsink: a 10 x 10 mm post around the filament axis (top Z 118.19)
# takes the QMS push-fit inlet (M5, 2.8 mm thread; the reference seats its Ø8
# collar at Z 118.0).  Two heatbreak clamp grub screws run along Y in the post
# at (X, Z) below (keep clear; nothing reaches them from the rear).  The motor
# top is at Z 109.24; its cable leaves upward at its rear left.
INLET_POST_HALF: float = 5.0
INLET_POST_TOP_Z: float = 118.19
INLET_FITTING_SEAT_Z: float = 118.0
HEATBREAK_SCREWS: tuple[tuple[float, float], ...] = ((-3.5, 116.69), (3.5, 116.69))
MOTOR_TOP_Z: float = 109.24

# Hotend below the heatsink (measured with the block pointing +X, as in the reference
# STEP): nozzle Ø8 up to Z 13; heater block X -5.97..15.08 (its long end), Y +-6.5,
# Z 5.5..17.5; a silicone sock adds ~1.5 mm.  The block turns freely about the filament
# axis: it points HOTEND_ANGLE from +X toward +Y (rear-right), away from the X limit
# switch (rear-left) and the mount plate's switch ear behind the nozzle, into the open
# side of the part-cooling shroud (``cad/part_cooling``).
HOTEND_ANGLE: float = 70.0
HEATER_BLOCK_REACH: float = 15.08     # long end from the filament axis (the short end: 5.97)
HEATER_BLOCK_HALF_WIDTH: float = 6.5
HEATER_SOCK: float = 1.5

# Heatsink fan (40 mm, Z 25.24..65.24) on the heatsink front, its front face at Y -15.5
# round all four corner holes (X, Z): the left two hold the fan (M3x18 into the heatsink),
# the right two are the Nextruder's M3x25 mount screws (the reference draws their heads
# 0.5 mm proud of the fan, at Y -15.0).  The motor's front cover stands out to Y -19.15
# above Z 66.26.
HEATSINK_FAN_HOLES: tuple[tuple[float, float], ...] = ((-4.0, 29.24), (-4.0, 61.24), (28.0, 29.24), (28.0, 61.24))
HEATSINK_FAN_FRONT_Y: float = -15.5
MOTOR_COVER_FRONT_Y: float = -19.15
MOTOR_COVER_BOTTOM_Z: float = 66.26
# Part-cooling blower in front of the heatsink fan: the fan draws its air through this
# gap, open on all four sides.
BLOWER_GAP: float = 7.0

# Approximate centre of mass of the bare Nextruder (estimated densities).
NEXTRUDER_COM: tuple[float, float, float] = (10.7, 7.0, 79.2)
NEXTRUDER_MASS_G: float = 270.0

# --- PCB ---------------------------------------------------------------------
# The PCB stands vertical right behind the motor with F.Cu (every part and every
# connector) facing the REAR, away from the motor: the bare B.Cu side faces the
# motor back across a small gap, and the buttons and plugs are reached from
# behind.  Agreed 2026-12-06 (replaces the 80 x 43 board with F.Cu toward the motor).
PCB_THICKNESS: float = 1.6
# Stack from the motor back to the rear (agreed 2026-12-06): motor | air gap |
# printed PCB holder plate (``cad/pcb_holder``) | board | cover (later).  The board
# lies flat on the holder; the holder is HOLDER_THICKNESS thick under the board
# (a square nut for H1 fits in it) with pockets for the THT pin tails (XT30,
# JST-XH, SWD).  JLCPCB solders them and does not cut them: THT_TAIL_MAX is the
# longest tail behind B.Cu (JST-XH, 3.4 mm pin below the housing - 1.6 mm board;
# LCSC's 3D models: XT30 0.4, SWD 0.7 mm), under the 2 mm pocket depth.
HOLDER_AIR_GAP: float = 1.0      # motor back -> holder front face
HOLDER_THICKNESS: float = 4.0
HOLDER_FRONT_Y: float = MOTOR_REAR_Y + HOLDER_AIR_GAP           # 26.5
PCB_MOTOR_GAP: float = HOLDER_AIR_GAP + HOLDER_THICKNESS       # 5.0
THT_TAIL_MAX: float = 1.8
PCB_BCU_Y: float = MOTOR_REAR_Y + PCB_MOTOR_GAP   # 30.5
PCB_FCU_Y: float = PCB_BCU_Y + PCB_THICKNESS      # 32.1
# Board envelope (X, Z): 58 x 63, double-stepped.  The bottom clears the Sovol top
# bridge (Z 62.2) by 1.8 mm.  The printer-left part (X < PCB_STEP_X) reaches
# PCB_Z[1]; the printer-right part (XT30 + USB-C, mouths up) stops at
# PCB_STEP_TOP_Z so a mated XT30 plug (~14 mm) stays under the filament inlet.
# At the bottom-right (Z < PCB_J2_STEP_Z), the edge steps 6 mm inward to
# PCB_J2_STEP_X (35.0) so J2 (filament sensor) sits flush on the stepped edge
# and the short gray sensor cable takes a direct diagonal from the motor side.
PCB_X: tuple[float, float] = (-17.0, 41.0)
PCB_Z: tuple[float, float] = (64.0, 127.0)
PCB_STEP_X: float = 10.0
PCB_STEP_TOP_Z: float = 117.0
PCB_J2_STEP_X: float = 35.0
PCB_J2_STEP_Z: float = 82.0
# Nothing generic (board, mated plugs except a USB-C cable, or holder fin) rises
# above the lifted filament inlet (Z 132.68 with the bracket ring).  The PCB
# holder's cable fin tops at CABLE_FIN_TOP_Z (below the lifted inlet).
FILAMENT_INLET_TOP_Z: float = 131.4
CABLE_FIN_TOP_Z: float = 132.5
# Mated cable plugs on the top edge, keep-out boxes (X0, X1, Y0, Y1, Z0, Z1) from the
# mouth (Z 117) to the cable exit; nothing generic may enter them.  XT30(2+2)-F: the
# receptacle housing (X 24.75..40.25, Y 32.15..37.31) + 0.5 mm, ~14 mm long.  USB-C:
# a 10.8 x 6.5 mm overmold on the receptacle's axis (X 18.0, Y 33.76), ~20 mm long.
MATED_PLUGS: dict[str, tuple[float, float, float, float, float, float]] = {
    "J7 XT30": (24.25, 40.75, 31.65, 37.81, 117.0, 131.0),
    "J8 USB-C": (12.6, 23.4, 30.51, 37.01, 117.0, 137.0),
}
# Rearmost point of anything generic (parts on F.Cu, vertical JST-XH plugs,
# holder, cover): a budget, not a measured printer stop.  46 with the board on a
# 2.5 mm gap; moved back with the board when the holder went in between.
GENERIC_MAX_Y: float = 48.5

# Stock Loveboard (61 x 44) for reference: X -30..31, Z 68.2..112.2 in this plane.
STOCK_LOVEBOARD_X: tuple[float, float] = (-30.0, 31.0)
STOCK_LOVEBOARD_Z: tuple[float, float] = (68.2, 112.2)

# PCB mounting holes H1 & H2: two M3 (3.2 mm) inside the motor shadow (H1 near the
# board centre, H2 bottom-right beside the LIS2DW12 IMU).  M3x6 button heads from
# the rear go through the board into DIN 562 square nuts captured in the holder.
PCB_HOLES: tuple[tuple[float, float], ...] = ((0.5, 96.5), (27.8, 67.8))
PCB_HOLE_KEEPOUT_R: float = 3.5

# --- Printer-specific zone -----------------------------------------------------
# Reserved for the printer mount: behind the motor and below the PCB.
CARRIAGE_ZONE_Y: tuple[float, float] = (MOTOR_REAR_Y, GENERIC_MAX_Y + 10.0)
CARRIAGE_ZONE_MAX_Z: float = PCB_Z[0]
# The PCB holder's bottom anchor (the one generic thing inside the carriage zone):
# a foot runs from the holder plate under the board's bottom edge to behind the
# board and sits on a flat face of the printer mount at HOLDER_ANCHOR_SEAT_Z.
# Every printer mount provides that seat under the foot (X -10.5..23.8,
# Y 26.5..44.4) and a vertical M3 tapped hole, >= 4 mm of thread, at (X, Y) below;
# an M3x6 countersunk screw (ISO 10642) sits flush inside the 2.4 mm pad from
# above, behind the board, well below the BOOT / RESET buttons (head top at
# Z 64.4 vs switch bodies at Z 65.4 and button caps at Z 67.0); a hex key from
# above passes 1.6 mm behind the SWD header and the USB-C body.
# The Sovol top bridge's measured top face (it sits on the MGN9H block's measured pads); not
# rounded: 62.2 sank the foot 3.5 µm into the bridge.
HOLDER_ANCHOR_SEAT_Z: float = 62.2035
HOLDER_ANCHOR_HOLES: tuple[tuple[float, float], ...] = ((11.5, 39.0),)

# --- KiCad board coordinates ---------------------------------------------------
# KiCad's top view looks at F.Cu, i.e. at the board from the REAR, so X is
# mirrored: kicad x = 141 - X, kicad y = 227 - Z (KiCad y points down).  The
# envelope is x 100..158, y 100..163 (step: x < 131 starts at y 110).
KICAD_ORIGIN: tuple[float, float] = (141.0, 227.0)


def kicad_to_nextruder(x: float, y: float) -> tuple[float, float]:
    """KiCad (x, y) on the board -> Nextruder (X, Z)."""
    return KICAD_ORIGIN[0] - x, KICAD_ORIGIN[1] - y


def nextruder_to_kicad(x: float, z: float) -> tuple[float, float]:
    """Nextruder (X, Z) -> KiCad (x, y)."""
    return KICAD_ORIGIN[0] - x, KICAD_ORIGIN[1] - z
