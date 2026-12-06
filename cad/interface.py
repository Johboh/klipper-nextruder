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
HEATSINK_REAR_Y: float = 5.0  # rear face of the heatsink (standoff seat)
HEATSINK_X: tuple[float, float] = (-9.0, 33.0)
HEATSINK_Z: tuple[float, float] = (23.24, 118.19)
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

# Approximate centre of mass of the bare Nextruder (estimated densities).
NEXTRUDER_COM: tuple[float, float, float] = (10.7, 7.0, 79.2)
NEXTRUDER_MASS_G: float = 270.0

# --- PCB ---------------------------------------------------------------------
# The PCB stands vertical behind the motor in the stock Loveboard plane, F.Cu
# (all SMT and the Nextruder connectors) facing the motor.
PCB_THICKNESS: float = 1.6
PCB_FCU_Y: float = 32.5
PCB_BCU_Y: float = PCB_FCU_Y + PCB_THICKNESS
# Board envelope (X, Z).  Bottom at Z = 75 leaves the space below/behind the
# motor to the printer-specific carriage (Sovol Zero rail block + bridge,
# Voron MGN12H + belts).  X is offset 2 mm right of centre so the vertical
# right-edge connectors (J14, J2) sit fully outside the motor (X > 33).
PCB_X: tuple[float, float] = (-38.0, 42.0)
PCB_Z: tuple[float, float] = (75.0, 118.0)
# Gap between motor back and F.Cu: parts inside the motor's shadow must be lower.
MOTOR_SHADOW_MAX_HEIGHT: float = PCB_FCU_Y - MOTOR_REAR_Y - 1.0  # 6.0 mm
# Rearmost point of anything generic (B.Cu THT headers, carrier, cover).
GENERIC_MAX_Y: float = 46.0

# Stock Loveboard (61 x 44) for reference: X -30..31, Z 68.2..112.2 in this plane.
STOCK_LOVEBOARD_X: tuple[float, float] = (-30.0, 31.0)
STOCK_LOVEBOARD_Z: tuple[float, float] = (68.2, 112.2)

# PCB mounting holes H1 / H2 (locked in the v1 layout): M3, 3.2 mm, with a
# 3.5 mm-radius keep-out on F.Cu.  The part that holds the board is not designed yet.
PCB_HOLES: tuple[tuple[float, float], ...] = ((-11.5, 79.0), (25.5, 79.0))
PCB_HOLE_KEEPOUT_R: float = 3.5

# --- Printer-specific zone -----------------------------------------------------
# Reserved for the printer mount: behind the motor and below the PCB.
CARRIAGE_ZONE_Y: tuple[float, float] = (MOTOR_REAR_Y, GENERIC_MAX_Y + 10.0)
CARRIAGE_ZONE_MAX_Z: float = PCB_Z[0]

# --- KiCad board coordinates ---------------------------------------------------
# KiCad top view looks at F.Cu from the motor side: kicad x = X + 138,
# kicad y = 218 - Z (KiCad y points down).  The envelope is x 100..180, y 100..143.
KICAD_ORIGIN: tuple[float, float] = (138.0, 218.0)


def kicad_to_nextruder(x: float, y: float) -> tuple[float, float]:
    """KiCad (x, y) on the board -> Nextruder (X, Z)."""
    return x - KICAD_ORIGIN[0], KICAD_ORIGIN[1] - y


def nextruder_to_kicad(x: float, z: float) -> tuple[float, float]:
    """Nextruder (X, Z) -> KiCad (x, y)."""
    return x + KICAD_ORIGIN[0], KICAD_ORIGIN[1] - z
