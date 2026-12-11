# Mechanical CAD

Generic parts (PCB carrier, part cooling) are designed in the **Nextruder frame** and never depend on a specific printer. Printer-specific mounts live in their own folders ([`sovol_zero/`](sovol_zero/)) and place the Nextruder frame in printer coordinates.

## Nextruder frame

All generic dimensions live in [`interface.py`](interface.py) using this coordinate frame:

- **Origin:** nozzle tip, on the filament axis.
- **+X:** right, seen from the front of the printer.
- **+Y:** toward the rear (from the nozzle toward the carriage).
- **+Z:** up.

[`references/nextruder.py`](references/nextruder.py) `load_nextruder()` returns [`references/core_one_nextruder_with_nozzle.step`](references/core_one_nextruder_with_nozzle.step) shifted by `(+2.94, +58.40, -305.76)` so its nozzle tip sits at `(0, 0, 0)`.

## Mounting interface

| Item | Value (Nextruder frame, mm) |
|---|---|
| Heatsink rear face (standoff seat) | `Y = 5.005`, `X -9..33`, `Z 23.2..118.2` |
| Extruder motor | `X -9..33`, `Z 66.2..109.2`; back face `Y = 25.5` (rearmost Nextruder point) |
| Mounting holes (`3x` M3 through the heatsink, `Y -1.5..5`) | `(X, Z)` = `(28, 29.24)`, `(12, 45.24)`, `(28, 61.24)` |
| Standoffs | **10 mm** M3 male-female hex standoffs (5.5 mm AF), 6 mm male stud into the mount plate; mount plate front face sits at `Y = 15.0` |
| Nextruder screws | `2x` M3x25 from the heatsink fan front (`Y -15.5`) through the two right holes (`X 28`); `1x` M3x12 low-head through the centre hole from the heatsink front (`Y -1.5`), fitted before the fan |
| Nextruder mass / centre of mass (estimate) | ~270 g at `(10.7, 7.0, 79.2)` |

- Seen from the rear, the three standoff holes are on the left (two near the edge plus the centre hole). The other tapped holes near the filament axis clamp the heatbreak: do not use them.
- **Standoff length is a mount parameter, not a drop-in swap.** It sets how far the Nextruder sits in front of the mount plate; the Sovol Zero mount uses 10 mm.

## PCB envelope

The PCB stands vertical right behind the extruder motor with **`F.Cu` (every part and connector) facing the rear**, away from the motor. It rests flat on the printed [PCB holder](#pcb-holder) (`motor | 1 mm air | 4 mm holder | board`), so buttons, LEDs, and plugs are all reached from behind.

| Item | Value |
|---|---|
| Board outline | `X -17..41`, `Z 64..127` (`58 × 63 mm`), double-stepped: top-right (`X > 10`, XT30 + USB-C) tops at `Z 117`; bottom-right (`Z < 82`, filament sensor `J2`) steps 6 mm inward to `X 35` (stock LoveBoard: `61 × 44 mm` at `X -30..31`, `Z 68.2..112.2`) |
| `B.Cu` / `F.Cu` plane | `Y = 30.5` / `32.1` (5 mm behind the motor back at `Y 25.5`: 1 mm air + 4 mm holder plate) |
| THT pins in the motor shadow (`X -9..33`, `Z 66.2..109.2`) | `J7` XT30, `J9` SWD, `J10`/`J11` JST-XH, `J13` AUX GPIO: JLCPCB-soldered, tails uncut (`<= 1.8 mm` on `B.Cu`), recessed in 2 mm holder pockets |
| Height limit | Nothing above the lifted filament inlet (`Z 132.68` with the bracket ring; stock `Z 131.4`): mated XT30 ~14 mm above `Z 117`, CLIK-Mate `J4` ~4.4 mm above `Z 127`, holder cable fin tops at `Z 132.5` (USB-C flashing plug sticks out ~20 mm when plugged in) |
| Bottom | `Z 64.0`, 1.8 mm above the printer-mount seat (`Z 62.2`) |
| Rearmost generic budget | `Y = 48.5` (parts, vertical JST-XH plugs, holder, future cover) |
| Printer-specific carriage zone | `Y 25.5..58.5`, below `Z = 64.0`: reserved for the printer mount, which provides a flat seat at `Z 62.2` and one M3 tapped hole at `(11.5, 39.0)` for the holder foot |
| Board mounting (`2x` M3) | `H1` at `(0.5, 96.5)` (board centre) and `H2` at `(27.8, 67.8)` (bottom-right beside `U5`): M3x6 ISO 7380 button heads from the rear into DIN 562 square nuts in the holder |

KiCad's top view looks at `F.Cu` **from the rear**, so X is mirrored: `x = 141 - X`, `y = 227 - Z` (envelope `x 100..158`, `y 100..163`). Helpers: `interface.kicad_to_nextruder()` / `nextruder_to_kicad()`; [`references/pcb.py`](references/pcb.py) loads the board STEP with the same transform.

[`pcb_envelope.py`](pcb_envelope.py) reads [`hardware/v1/klipper-nextruder.kicad_pcb`](../hardware/v1/klipper-nextruder.kicad_pcb) and plots the board and connectors in the Nextruder frame (front view):

![PCB outline review](renders/PCB_Envelope.png)

### Connector edges

Sides are as seen from the front of the printer. Every CLIK-Mate is a right-angle `502585` header.

- **Printer-left edge (mouths left):** heater Micro-Fit `P1` at the top, then `J1` (hotend NTC), `J12` (heatbreak NTC), `J5` (print fan), `J6` (heatsink fan). The whole column is packed low toward the bottom edge for comfortable heater-cable slack.
- **Printer-right side (mouths right):** `J14` (load cell) on the outer edge (`X 41`) above `J2` (filament sensor), which sits flush on the `6 mm` inset bottom-right step (`X 35`, `Z 64..82`) so the short filament-sensor cable takes a direct diagonal from the motor side without bending around a board overhang.
- **Top edge (mouths up):** `J4` (extruder motor), USB-C `J8`, and CAN + 24 V `XT30PW(2+2)` `J7` (on the lower printer-right step). Dim status LED `D6` and heater LED `D9` sit along the top edge above `P1`.
- **Rear-access vertical headers:** `J10` (X endstop) and `J11` (24 V aux fan) JST-XH at bottom-left, `J9` (SWD 1×5) and `J13` (AUX GPIO/I²C 1×6) 1.27 mm headers, plus `BOOT`/`RESET` (`SW1`/`SW2`) at the bottom edge. `JP1` is a bridged CAN-termination solder jumper.

| Connector | Stock LoveBoard `(X, Z)` | New board (footprint origin) |
|---|---|---|
| `P1` heater (Micro-Fit) | `(-11.4, 104.8)` | `(-11.9, 113.7)`, printer-left edge, top |
| `J1`, `J12`, `J5`, `J6` | `X -25.6 / -17.3`, `Z 95.8 / 92.9 / 86.4 / 75.1` | printer-left edge `X -11.7`, `Z 101.2 / 91.5 / 81.0 / 69.7` |
| `J4` extruder motor | `(2.1, 104.2)` | `(3.0, 121.7)`, top edge |
| `J14` load cell, `J2` filament sensor | `X 25.5`, `Z 91.0 / 79.1` | `J14` `(35.7, 88.8)` at `X 41` edge; `J2` `(29.7, 76.9)` flush on `X 35` step |
| `J8` USB-C, `J7` XT30 | — | `(18.0, 113.3)`, `(32.5, 110.7)`, top of lower step |

## PCB holder

Generic, printed in two support-free parts ([`pcb_holder/`](pcb_holder/); shared dimensions in [`holder.py`](pcb_holder/holder.py)).

| Plate ([`plate.py`](pcb_holder/plate.py)) | Bracket ([`bracket.py`](pcb_holder/bracket.py)) |
| :---: | :---: |
| ![PCB holder plate](pcb_holder/renders/PCB_Holder_Plate.png) | ![PCB holder bracket](pcb_holder/renders/PCB_Holder_Bracket.png) |

- **Plate (`Y 26.5..30.5`):** board outline `+0.3 mm`, 1 mm behind the motor back. Includes 2 mm board-side pockets for all THT pin tails (`J7`, `J8` shell, `J9`, `J10`, `J11`, `J13`), through-windows under the `U4` (MCU) and `U8` (TMC2209) thermal vias, corner retention lips (`1.5 mm` wide, `0.2 mm` off the board), a bottom anchor foot (`Z 62.2`, `2.4 mm` rear pad with a flush M3x6 countersunk screw into the mount at `(11.5, 39.0)` leaving full finger room below `BOOT`/`RESET`), and a low-profile top cable fin (`Z 132.5`, strictly below the lifted filament inlet at `Z 132.68`) with two zip-tie slot pairs behind the XT30 plug and boot. Prints flat, board side up.
- **Board mounting:** `2x` M3x6 button heads (ISO 7380) from the rear through `H1` and `H2` into DIN 562 M3 square nuts dropped into motor-side pockets before assembly. Screw tips stop `0.6 mm` in front of the motor.
- **Bracket:** beefy `15 × 15 mm` collar (`2.3 mm` side walls around the heatsink's `10 × 10 mm` inlet post, `1.1 mm` clamping floor under the QMS push-fit inlet, rising `+2.5 mm` above the floor around a `Ø10.2 mm` counterbore in the style of Prusa's `loveboard-mount-r2` while leaving `3.8 mm` of the 8 mm hex exposed for a wrench), tapering via `45°` gussets into a `9.56 mm`-tall printer-left arm (`X <= 1.8`, 3 mm above the motor top) to a rear tab. Two M3x8 countersunk screws (ISO 10642) from the board side join the plate to square nuts dropped into the tab's top, leaving everything at `X > 1.8` directly beneath `J4` (`X = +3.0`) completely open for the extruder motor cable. Prints flat on its rear face without supports (`4.0 g` PETG).
- **Hardware:** `2x` M3x6 ISO 7380 (button head), `1x` M3x6 ISO 10642 (countersunk, bottom anchor), `2x` M3x8 ISO 10642 (countersunk, bracket joint), `4x` DIN 562 M3 square nuts, `2x` zip ties (2.5–3.6 mm). Print in PETG, ASA, or ABS (1 mm from the motor).
- **Next:** protective rear PCB cover (not yet designed).

## Part cooling

Generic, one support-free printed part per blower ([`part_cooling/`](part_cooling/); shared builder [`cooling.py`](part_cooling/cooling.py), blowers in [`references/blowers.py`](references/blowers.py)). Fit either option.

| `5020` (Core One blower) | `5015` (XL+ size) |
| :---: | :---: |
| ![Part cooling 5020 assembly](part_cooling/renders/Part_Cooling_5020_Assembly.png) | ![Part cooling 5015 assembly](part_cooling/renders/Part_Cooling_5015_Assembly.png) |
| ![Part cooling 5020 part](part_cooling/renders/Part_Cooling_5020.png) | ![Part cooling 5015 part](part_cooling/renders/Part_Cooling_5015.png) |
| ![Part cooling 5020 airflow](part_cooling/renders/Part_Cooling_5020_Airflow.png) | ![Part cooling 5015 airflow](part_cooling/renders/Part_Cooling_5015_Airflow.png) |

- **Blower placement:** back face `7.0 mm` (`interface.BLOWER_GAP`) in front of the 40 mm heatsink fan (open 4-sided intake, `1,120 mm²` perimeter = `1.47×` fan annulus, Nextruder thumbscrews uncovered), outlet centred on the nozzle (`X 0`), impeller axis at `Z 46.5`.
- **Hotend rotation:** heater block turns `70°` rear-right (`interface.HOTEND_ANGLE`) into the crescent's open side, keeping heater/thermistor leads routed cleanly through the 10 mm standoff gap behind the heatsink and well clear of the X limit switch and mount plate (`1.88 mm` sock-to-plate-ear, `5.66 mm` sock-to-stock-switch). Shroud keeps `3.02 mm` to the heater block (`1.52 mm` to a 1.5 mm sock) and `1.09 mm` to the stock X switch (`0.56 mm` to its `M3x10` screw, `4.34 mm` to the microswitch).
- **Airway & converging slot:** smooth multi-station lofted chute (`<= 43°` overhang, zero 90° bends) over an offset teardrop flow splitter (`X -1.5`) into a compact XL+-style tapered volute crescent wrapping `222°` around the nozzle (`142°..364°`, `~33 mm` side-to-side horn width, `R_out 20.6 -> 14.8 mm`) with a continuous inner-rim slot (`R_lip 10.4 mm`, `40°/46°` -> `43°` mean aiming; six `0.80 mm` guide vanes keeping bridge spans `<= 4.9 mm`). The shorter throw converges directly below the nozzle tip without grazing the nozzle hex or cone.
- **Bed & door clearance:** crescent floor sits at `Z 2.8 mm` (`+1.8 mm` above the bed's highest feature at `Z 0`, `0.70 mm` over the sheet at full lift). With standard ISO 4762 screws, `5015` reaches `Y -40.5` (**2.65 mm** to the closed Sovol Zero door seal, **0 mm** lost X/Y travel); `5020` reaches `Y -45.5` (`4.4 mm` shorter front Y limit for 2.0 mm door margin).
- **Print & hardware:** prints 1-piece floor-down (`Z 2.89` flat on the bed, `600 mm²` contact) with no supports (`99.1%` surfaces `<= 48°`), in ASA/ABS/PC/PCCF (`7.7 g` `5015` / `8.3 g` `5020`). Hardware per option: `2x` M3x20 ISO 4762, `1x` M3x30 ISO 4762, `2x` DIN 562 thin M3 square nuts, and `2x` ISO 4762 ear screws (`M3x22` for `5020`, `M3x18` for `5015`).

| Printed `5015` shroud installed (click for full size) |
| :---: |
| [<img src="../photos/sovol_zero_04_part_cooling_installed.jpg" alt="Printed 5015 part-cooling shroud installed on Prusa Core One Nextruder" width="260">](../photos/sovol_zero_04_part_cooling_installed.jpg) |

## Sovol Zero mount

Full part list, hardware, bed-raise spacers, and step-by-step Makera CNC machining instructions are in [`sovol_zero/README.md`](sovol_zero/README.md).

- **Sovol world frame** (matching Sovol's reference STEP): `+X` right, **`+Y` up**, `+Z` toward the front door ([`sovol_zero/sovol_zero.py`](sovol_zero/sovol_zero.py)).
- **Placement:** two 5 mm 6061 CNC plates (front plate + top bridge on the MGN9H block) hold the Nextruder on 10 mm standoffs with the motor overhanging the top X rail and stock belt clamps completely unchanged. Nozzle shift vs stock: `X -10.41 mm`, `up +11.00 mm`, `front -4.82 mm`. Two printed 11 mm spacers raise the bed to match.

![Sovol Zero integration](sovol_zero/renders/Sovol_Zero_Mount_Integration.png)

## Voron 2.4 / Trident (fit check only)

No mount is provided for front-rail printers; this confirms the generic envelope does not block one. Against a Stealthburner on an MGN12H front rail (`Y = 160`, `Z 64.4..91.4`, belts `Z 70..86`):
- With the motor clear of the rail block, the nozzle sits ~13 mm further forward than a Stealthburner nozzle.
- The PCB (`Z 64..127` above the nozzle) sits behind the motor and clear of a carriage adapter staying below `Z 64`.

## Building & verifying CAD outputs

Run from the repository root with the project venv:

```powershell
.venv\Scripts\python -X utf8 -m cad.build          # rebuild only stale targets (--all to force all, --check to inspect)
.venv\Scripts\python -X utf8 cad/verify_assembly.py # static interference, clearance & raised-bed checks (add --travel for full X/Y travel)
```

- [`build.py`](build.py) tracks every script's transitive `cad` imports and input STEPs, rebuilding upstream-first. `verify_assembly.py` refuses to run while any tracked output is stale.
- [`render.py`](render.py) renders individual parts and compact assemblies with exact per-pixel Z-buffered fills (`_zbuf.py`) and hidden-line-removed black outlines; [`preview.py`](preview.py) renders large multi-part reference scenes via the same exact Z-buffer with camera-relative key+fill lighting.
- [`verify_geometry.py`](verify_geometry.py) compares two STEPs by volume, bounding box, and symmetric boolean difference.
- [`references/`](references/) stores external reference STEPs and loaders (Core One Nextruder, `5020`/`5015` blowers, compact microswitch, Sovol Zero frame/bed/stock tool mount).
