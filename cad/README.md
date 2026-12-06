# Mechanical CAD

Generic parts (PCB carrier/cover, part cooling) are designed in the **Nextruder frame** and must not depend on any printer. Printer-specific mounts live in one folder per printer ([`sovol_zero/`](sovol_zero/)) and place the Nextruder frame in printer coordinates.

## Nextruder frame

All generic dimensions are in [`interface.py`](interface.py) and use this frame:

- **Origin:** nozzle tip, on the filament axis.
- **+X:** right, seen from the front of the printer.
- **+Y:** toward the rear (from the nozzle toward the carriage).
- **+Z:** up.

[`references/nextruder.py`](references/nextruder.py) `load_nextruder()` returns [`references/core_one_nextruder_with_nozzle.step`](references/core_one_nextruder_with_nozzle.step) in this frame. The STEP keeps Prusa's placement; a pure translation of `(+2.94, +58.40, -305.76)` moves its nozzle tip to the origin. The reference has no covers, Loveboard mount or head holder: this project designs those.

## Mounting interface

| Item | Value (Nextruder frame, mm) |
|---|---|
| Heatsink rear face (standoff seat) | `Y = 5.0`, `X -9..33`, `Z 23.2..118.2` |
| Extruder motor | `X -9..33`, `Z 66.2..109.2`; back face `Y = 25.5` (rearmost Nextruder point) |
| Mounting holes (`3x` M3 through the heatsink, `Y -1.5..5`) | `(X, Z)` = `(28, 29.24)`, `(12, 45.24)`, `(28, 61.24)` |
| Standoffs | **10 mm** M3 male-female hex standoffs (5.5 mm AF). The 6 mm male stud screws into the mount plate; the Nextruder's screws go into the female end. The mount plate front face is at `Y = 15.0` |
| Nextruder screws | `2x` M3x25 from the heatsink fan's front (`Y -15`) through its corner holes and the heatsink (the two holes at `X 28`); `1x` M3x12 low-head through the centre hole from the heatsink front (`Y -1.5`), fitted before the fan, which covers it |
| Nextruder mass / centre of mass (estimate) | ~270 g at `(10.7, 7.0, 79.2)` |

- Seen from the rear, the three standoff holes are on the left (two near the edge plus the centre hole). The other tapped holes near the filament axis clamp the heatbreak: do not use them.
- **Standoff length is a mount parameter, not a drop-in swap.** It sets how far the Nextruder sits in front of the mount plate. A printer mount is designed for one length; the Sovol Zero mount uses 10 mm.

## PCB envelope

The PCB stands vertical behind the motor in the stock Loveboard plane, with **F.Cu** (all SMT and the Nextruder connectors) facing the motor. The outline was agreed and **locked** on 2026-12-05, then shifted 2 mm right the same day so the vertical right-edge connectors sit fully outside the motor. The mounting holes are not locked yet.

| Item | Value |
|---|---|
| Board outline | `X -38..42`, `Z 75..118` (80 x 43 mm; the stock Loveboard is 61 x 44 at `X -30..31`, `Z 68.2..112.2`) |
| F.Cu / B.Cu plane | `Y = 32.5` / `34.1` (1.6 mm board) |
| Motor shadow (`X -9..33`, `Z 75..109`) | F.Cu parts at most **6.0 mm** tall (motor back at `Y = 25.5`, 1 mm margin) |
| Rearmost generic point (THT pin tails, carrier, cover) | `Y = 46` |
| Printer-specific carriage zone | `Y 25.5..56`, below `Z = 75`: reserved for the printer mount (rail block, bridge to the plate, belts) |
| Board mounting | `2x` M3 (3.2 mm, board-only footprints): H1 `(-11.5, 79)` and H2 `(25.5, 79)`, both low on the board (M3 heads fit in the motor shadow). Placeholders: they move to suit the printed carrier and lock with it |

KiCad board coordinates (top view looks at F.Cu from the motor side): `x = X + 138`, `y = 218 - Z`, so the envelope is `x 100..180`, `y 100..143`. Helpers: `interface.kicad_to_nextruder()` / `nextruder_to_kicad()`.

[`hardware/v1/klipper-nextruder.kicad_pcb`](../hardware/v1/klipper-nextruder.kicad_pcb) holds the outline (`Edge.Cuts`, 2 mm corner radius), the two holes, the motor shadow on `User.Drawings` and the connector zones on `User.Comments`. [`pcb_envelope.py`](pcb_envelope.py) reads that file and plots it in the Nextruder frame:

![PCB outline review](renders/PCB_Envelope.png)

### Nextruder connector edges

These are the stock Loveboard positions (Nextruder frame), kept similar so the stock cables reach. Everything else (CAN + 24 V, USB, SWD, endstop, aux fan, jumper, buttons) can go anywhere.

All connectors are on the top side (F.Cu, facing the motor); nothing is on the rear. A vertical connector behind the motor cannot be plugged in, so every connector sits where a plug or a finger can reach:

- **Left edge:** vertical CLIK-Mates `J6`, `J5`, `J1` (bottom to top), and the heater Micro-Fit `P1` above them with its mouth at the edge (the plug hangs about 15 mm off the board: leave room in the carrier and the printer mount).
- **Left of the motor** (`X -27..-12`, nothing on the Nextruder in front of it): the heatbreak thermistor `J12` (vertical CLIK-Mate) next to `J1`, the 24 V aux fan `J11`, the endstop `J10` and SWD `J9`, all plugged from the front.
- **Top strip above the motor** (`Z 109.5..118`, nothing in front of it): the extruder motor `J4` (vertical CLIK-Mate, plugged from the front, about 16 mm from the motor's cable outlet), USB-C `J8` (right angle, cable upward), `BOOT`/`RESET` (`SW1`/`SW2`, pressed from the front) and CAN + 24 V `XT30PW(2+2)` `J7` (right angle, 5.2 mm tall, mouth at the top edge, cable upward).
- **Right edge, outside the motor** (`X 34.8..41.3`): vertical CLIK-Mates `J2` (filament sensor) and `J14` (load cell). This is why the board sits 2 mm right of centre.
- **Status LEDs** `D9` (heater) and `D6` (MCU status) are at the top left, where nothing on the Nextruder blocks the view.
- CAN termination `JP1` is a bridged solder jumper (on by default).

Moving the board further back does not help: a plug needs about 20 mm in front of a vertical header, which would put the board's rear behind the Sovol gantry profile (`Y` about 50) and stretch the agreed Nextruder cables.

| Connector | Stock `(X, Z)` | New board (body centre) |
|---|---|---|
| J1 hotend thermistor, J5 print fan, J6 heatsink fan | `X -25.6`, `Z 95.8 / 86.4 / 75.1` | Left edge `X -33`, `Z 95.9 / 87.4 / 78.9` |
| J12 heatbreak thermistor | `(-17.3, 92.9)` | `(-23.9, 97.5)`, next to J1 |
| P1 heater (Micro-Fit) | `(-11.4, 104.8)` | `(-33.0, 110.4)`, left edge above J1, mouth at the edge |
| J4 extruder motor | `(2.1, 104.2)` | `(-4.4, 114.1)`, vertical, above the motor |
| J14 load cell, J2 filament sensor | `X 25.5`, `Z 91.0 / 79.1` | Right edge `X 38.1`, `Z 91.2 / 80.3`, vertical |

## Sovol Zero

Sovol world (as in Sovol's full STEP and the two reference STEPs here): X right, **Y up**, Z toward the front door. Constants are in [`sovol_zero/sovol_zero.py`](sovol_zero/sovol_zero.py).

- **Nozzle height is fixed by the bed.** The stock nozzle tip is at `(46.31, 130.00, 387.64)`. The bed (sheet top `Y 129.65`) can rise only ~2.45 mm more before its MGN9 Z blocks reach the rail ends, so the Nextruder tip must stay within about +1.5 mm of stock height. It is placed exactly at stock height.
- **Placement:** `Xs = X + 46.31`, `Ys = Z + 130.0`, `Zs = 387.64 - Y` (`sovol_zero.nextruder_location()`).
- **Clearances at 15 mm standoffs:** the motor back is 4.4 mm in front of the MGN9H block. The 5 mm mount plate (`Y 20..25`) is on the stock belt-clamp line (clamps at `Y 18.8..25.7`).
- **Belt clamps** stay in their exact stock positions (`Xs 17.5..23.5` and `67.5..73.5`). The top-right standoff collides with the right clamp at the stock X, so the mount will shift the Nextruder **~4 mm right** relative to the carriage and notch the plate. That offset belongs to the mount, not to the interface.
- **Centre of mass:** the stock toolhead (~467 g) has its CoM about 23 mm in front of the rail centre. Ours is estimated at 27-30 mm, a similar tipping moment; it is as close to the rail as the motor-to-block clearance allows.

![Sovol Zero envelope fit](sovol_zero/renders/Sovol_Zero_Envelope_Fit.png)

*Nextruder at stock nozzle height on the cropped X gantry. Cyan: 80 x 43 PCB envelope; green: stock Loveboard; orange: carriage zone; red: 15 mm standoffs; blue: stock belt clamps; yellow: bed sheet at the top of its travel.*

## Voron 2.4 / Trident (fit check only)

We do not design a mount for a front-rail printer; this only shows the envelope does not block one. Voron frame: Z up, -Y front. Stealthburner nozzle tip about `(127, 130.9, 26.9)`; the MGN12H block front face is at `Y = 160`, `Z 64.4..91.4`; belts at `Z 70..86`.

- With the motor back clear of the block, the Nextruder sits about 13 mm further forward than a Stealthburner nozzle (shorter Y travel or offset in config).
- The PCB (`Z 75..118` above the nozzle) sits above the block and belts. An adapter behind the motor has to stay below about 73 mm above the nozzle, which is inside the carriage zone.

## Scripts and outputs

Run from the repository root with the project venv:

```
.venv\Scripts\python -X utf8 -m cad.pcb_envelope
.venv\Scripts\python -X utf8 -m cad.sovol_zero.fit_envelope
```

- [`pcb_envelope.py`](pcb_envelope.py) writes the PCB outline review plot ([`renders/PCB_Envelope.png`](renders/PCB_Envelope.png)).
- [`sovol_zero/fit_envelope.py`](sovol_zero/fit_envelope.py) writes the Sovol Zero envelope fit render.
- [`preview.py`](preview.py) is a fast flat-shaded renderer for fit/clearance scenes with large reference assemblies. [`render.py`](render.py) (exact hidden-line outlines) is for individual parts; it is too slow for full assemblies.
- [`verify_geometry.py`](verify_geometry.py) `<generated.step> <reference.step>` compares volume, bounding box and both boolean differences.
- [`references/`](references/) holds reference models for fit checks only: the Nextruder, the Core One `5015` blower, the empty Sovol Zero frame, and the stock Sovol tool mount with belt clamps.
