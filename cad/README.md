# Mechanical CAD

Generic parts (PCB carrier, part cooling) are designed in the **Nextruder frame** and never depend on a specific printer. Printer-specific mounts live in their own folders ([`sovol_zero/`](sovol_zero/)) and place the Nextruder frame in printer coordinates.

## Sub-folders

| Folder | Contents |
|---|---|
| [`pcb_holder/`](pcb_holder/README.md) | 2-piece support-free printed PCB carrier (plate + inlet bracket), renders, hardware, and assembly guide. |
| [`part_cooling/`](part_cooling/README.md) | 1-piece support-free part-cooling shrouds (`5015` and `5020` blowers), renders, airflow section plots, hardware, and print settings. |
| [`sovol_zero/`](sovol_zero/README.md) | Complete **Sovol Zero** mount: 2× 5 mm 6061 CNC plates, nested CAM STEP, printed fit-test piece, `9.6 mm` bed-raise spacers, build photos, and Makera CNC machining guide. |
| [`references/`](references/) | External reference STEPs and loaders (Core One Nextruder, `5020`/`5015` blowers, compact microswitch, Sovol Zero frame/bed/stock tool mount). |

## Nextruder frame

All generic dimensions live in [`interface.py`](interface.py) using this coordinate frame:

- **Origin:** real nozzle tip, on the filament axis.
- **+X:** right, seen from the front of the printer.
- **+Y:** toward the rear (from the nozzle toward the carriage).
- **+Z:** up.

[`references/nextruder.py`](references/nextruder.py) `load_nextruder()` returns [`references/core_one_nextruder_with_nozzle.step`](references/core_one_nextruder_with_nozzle.step) shifted by `(+2.94, +58.40, -304.17)` so its nozzle tip sits at `(0, 0, 0)`.

## Mounting interface

| Item | Value (Nextruder frame, mm) |
|---|---|
| Heatsink rear face (standoff seat) | `Y = 5.005`, `X -9..33`, `Z 24.83..119.78` |
| Extruder motor | `X -9..33`, `Z 67.83..110.83`; back face `Y = 25.5` (rearmost Nextruder point) |
| Mounting holes (`3×` M3 through the heatsink, `Y -1.5..5`) | `(X, Z)` = `(28, 30.83)`, `(12, 46.83)`, `(28, 62.83)` |
| Standoffs | **10 mm** M3 male-female hex standoffs (`5.5 mm` AF), `6 mm` male stud into the mount plate; mount plate front face sits at `Y = 15.0` |
| Nextruder screws | `2×` M3x25 from the heatsink fan front (`Y -15.5`) through the two right holes (`X 28`); `1×` M3x12 low-head through the centre hole from the heatsink front (`Y -1.5`), fitted before the fan |
| Nextruder mass / centre of mass (estimate) | ~270 g at `(10.7, 7.0, 80.8)` |

- Seen from the rear, the three standoff holes are on the left (two near the edge plus the centre hole). The other tapped holes near the filament axis clamp the heatbreak: do not use them.
- **Standoff length is a mount parameter, not a drop-in swap.** It sets how far the Nextruder sits in front of the mount plate; the Sovol Zero mount uses `10 mm`.

## PCB envelope

The PCB stands vertical right behind the extruder motor with **`F.Cu` (every part and connector) facing the rear**, away from the motor. It rests flat on the printed [PCB holder](pcb_holder/README.md) (`motor | 1 mm air | 4 mm holder | board`), so buttons, LEDs, and plugs are all reached from behind.

| Item | Value |
|---|---|
| Board outline | `X -17..41`, `Z 65.59..128.59` (`58 × 63 mm`), double-stepped: top-right (`X > 10`, XT30 + USB-C) tops at `Z 118.59`; bottom-right (`Z < 83.59`, filament sensor `J2`) steps 6 mm inward to `X 35` (stock LoveBoard: `61 × 44 mm` at `X -30..31`, `Z 69.79..113.79`) |
| `B.Cu` / `F.Cu` plane | `Y = 30.5` / `32.1` (`5 mm` behind the motor back at `Y 25.5`: `1 mm` air + `4 mm` holder plate) |
| THT pins in the motor shadow (`X -9..33`, `Z 67.83..110.83`) | `J7` XT30, `J9` SWD, `J10`/`J11` JST-XH, `J13` AUX GPIO: JLCPCB-soldered, tails uncut (`<= 1.8 mm` on `B.Cu`), recessed in `2 mm` holder pockets |
| Height limit | Nothing above the lifted filament inlet (`Z 134.27` with the bracket ring; stock `Z 132.99`): mated XT30 ~14 mm above `Z 118.59`, CLIK-Mate `J4` ~4.4 mm above `Z 128.59`, holder cable fin tops at `Z 134.09` (USB-C flashing plug sticks out ~20 mm when plugged in) |
| Bottom | `Z 65.59`, `1.8 mm` above the printer-mount seat (`Z 63.79`) |
| Rearmost generic budget | `Y = 48.5` (parts, vertical JST-XH plugs, holder, future cover) |
| Printer-specific carriage zone | `Y 25.5..58.5`, below `Z = 65.59`: reserved for the printer mount, which provides a flat seat at `Z 63.79` and one M3 tapped hole at `(11.5, 39.0)` for the holder foot |
| Board mounting (`2×` M3) | `H1` at `(0.5, 98.09)` (board centre) and `H2` at `(27.8, 69.39)` (bottom-right beside `U5`): M3x6 ISO 7380 button heads from the rear into DIN 562 square nuts in the holder |

KiCad's top view looks at `F.Cu` **from the rear**, so X is mirrored: `x = 141 - X`, `y = 228.59 - Z` (envelope `x 100..158`, `y 100..163`). Helpers: `interface.kicad_to_nextruder()` / `nextruder_to_kicad()`; [`references/pcb.py`](references/pcb.py) loads the board STEP with the same transform.

[`pcb_envelope.py`](pcb_envelope.py) reads [`hardware/v2/klipper-nextruder.kicad_pcb`](../hardware/v2/klipper-nextruder.kicad_pcb) and plots the board and connectors in the Nextruder frame (front view):

![PCB outline review](renders/PCB_Envelope.png)

### Connector edges

Sides are as seen from the front of the printer. Every CLIK-Mate is a right-angle `502585` header.

- **Printer-left edge (mouths left):** heater Micro-Fit `P1` at the top, then `J1` (hotend NTC), `J12` (heatbreak NTC), `J5` (print fan), `J6` (heatsink fan). The whole column is packed low toward the bottom edge for comfortable heater-cable slack.
- **Printer-right side (mouths right):** `J14` (load cell) on the outer edge (`X 41`) above `J2` (filament sensor), which sits flush on the `6 mm` inset bottom-right step (`X 35`, `Z 65.59..83.59`) so the short filament-sensor cable takes a direct diagonal from the motor side without bending around a board overhang.
- **Top edge (mouths up):** `J4` (extruder motor), USB-C `J8`, and CAN + 24 V `XT30PW(2+2)` `J7` (on the lower printer-right step). Dim status LED `D6` and heater LED `D9` sit along the top edge above `P1`.
- **Rear-access vertical headers:** `J10` (X endstop, 3-pin JST-XH), `J11` (24 V aux fan, 3-pin JST-XH), `J13` (AUX GPIO/I²C, 6-pin JST-XH on `v2`; `1×6 1.27 mm` on `v1`), `J9` (SWD `1×5 1.27 mm`), plus `BOOT`/`RESET` (`SW1`/`SW2`) at the bottom edge. `JP1` is a bridged CAN-termination solder jumper.

| Connector | Stock LoveBoard `(X, Z)` | New board (footprint origin) |
|---|---|---|
| `P1` heater (Micro-Fit) | `(-11.4, 106.4)` | `(-11.9, 115.3)`, printer-left edge, top |
| `J1`, `J12`, `J5`, `J6` | `X -25.6 / -17.3`, `Z 97.4 / 94.5 / 88.0 / 76.7` | printer-left edge `X -11.7`, `Z 102.8 / 93.1 / 82.6 / 71.3` |
| `J4` extruder motor | `(2.1, 105.8)` | `(3.0, 123.3)`, top edge |
| `J14` load cell, `J2` filament sensor | `X 25.5`, `Z 92.6 / 80.7` | `J14` `(35.7, 90.4)` at `X 41` edge; `J2` `(29.7, 78.5)` flush on `X 35` step |
| `J8` USB-C, `J7` XT30 | — | `(18.0, 114.9)`, `(32.5, 112.3)`, top of lower step |

## Generic sub-assemblies

- **PCB holder — [`pcb_holder/README.md`](pcb_holder/README.md):** 2-piece support-free printed plate (`17.5 g` PETG) and QMS inlet bracket (`4.0 g` PETG) with THT pin pockets (fitting both `v2` and `v1` boards), thermal via windows, XT30 cable-tie fin, and bottom mount anchor.
- **Part cooling — [`part_cooling/README.md`](part_cooling/README.md):** 1-piece support-free ASA/ABS shrouds for `5015` (`7.7 g`, 0 mm lost Sovol Zero travel) and `5020` (`8.3 g`) blowers, including assembly renders, airflow section plots, and hardware specs.

## Printer mounts

- **Sovol Zero — [`sovol_zero/README.md`](sovol_zero/README.md):** two 5 mm 6061 CNC plates (front plate + top bridge on the MGN9H block, stock belt clamps unchanged) plus `9.6 mm` bed-raise spacers (`nozzle shift vs stock: X -10.41 mm, up +9.41 mm, front -4.82 mm`), renders, build photos, and Makera CNC guide.
- **Voron 2.4 / Trident (fit check only):** no mount is provided for front-rail printers; this confirms the generic envelope does not block one. Against a Stealthburner on an MGN12H front rail (`Y = 160`, `Z 66..93`, belts `Z 71.6..87.6`), the nozzle sits ~13 mm further forward when the motor clears the rail block, and the PCB (`Z 65.6..128.6`) sits behind the motor and clear of a carriage adapter below `Z 65.6`.

## Building & verifying CAD outputs

Run from the repository root with the project venv:

```powershell
.venv\Scripts\python -X utf8 -m cad.build            # rebuild only stale targets (--all to force all, --check to inspect)
.venv\Scripts\python -X utf8 cad/verify_assembly.py  # static interference, clearance & raised-bed checks (add --travel for full X/Y travel)
```

- [`build.py`](build.py) tracks every script's transitive `cad` imports and input STEPs, rebuilding upstream-first. `verify_assembly.py` refuses to run while any tracked output is stale.
- [`render.py`](render.py) renders individual parts and compact assemblies with exact per-pixel Z-buffered fills (`_zbuf.py`) and hidden-line-removed black outlines; [`preview.py`](preview.py) renders large multi-part reference scenes via the same exact Z-buffer with camera-relative key+fill lighting.
- [`verify_geometry.py`](verify_geometry.py) compares two STEPs by volume, bounding box, and symmetric boolean difference.
