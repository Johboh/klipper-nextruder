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

The PCB stands vertical right behind the extruder motor with **F.Cu (every part and every connector) facing the rear**, away from the motor. It lies flat on the printed [PCB holder](#pcb-holder), which sits 1 mm behind the motor back: motor | 1 mm air | 4 mm holder | board. The buttons, LEDs and plugs are reached from behind. This replaced the 80 x 43 board (F.Cu toward the motor) on 2026-12-06: the board sits closer to the Nextruder, is narrower and uses the height up to the filament inlet.

| Item | Value |
|---|---|
| Board outline | `X -17..41`, `Z 64..127` (58 x 63 mm), stepped: the printer-right part (`X > 10`, XT30 + USB-C) tops at `Z 117`. The stock Loveboard is 61 x 44 at `X -30..31`, `Z 68.2..112.2` |
| B.Cu / F.Cu plane | `Y = 30.5` / `32.1`: 5 mm behind the motor back (`Y 25.5`): 1 mm air, then the 4 mm holder plate (`Y 26.5..30.5`) |
| THT pins in the motor shadow (`X -9..33`, `Z 66.2..109.2`) | XT30 (part), JST-XH `J10`/`J11`, SWD `J9`: soldered by JLCPCB, tails not cut, **<= 1.8 mm** on B.Cu (JST-XH; they sit in 2 mm pockets in the holder) |
| Height limit | Nothing above the filament inlet (`Z 131.4`) with the plugs mated: XT30 plug ~14 mm above `Z 117`, CLIK-Mate `J4` ~4.4 mm above `Z 127`. A USB-C plug sticks out ~20 mm. Exception: the holder's cable fin (to `Z 145.5`) |
| Bottom | `Z 64`, 1.8 mm above the Sovol top bridge (`Z 62.2`) |
| Rearmost generic point (parts, vertical JST-XH plugs, holder, cover) | `Y = 48.5` (our budget, not a measured printer stop; moved back 2.5 mm with the board) |
| Printer-specific carriage zone | `Y 25.5..58.5`, below `Z = 64`: reserved for the printer mount (rail block, bridge, belts), except the PCB holder's foot, which the mount carries on a seat at `Z 62.2` with one M3 tapped hole |
| Board mounting | `1x` M3 (3.2 mm), `H1` at `(0.5, 96.5)`, near the board centre and inside the motor shadow: M3x6 button head (ISO 7380) from the rear into a DIN 562 square nut in the holder |

KiCad's top view looks at F.Cu, i.e. at the board **from the rear**, so X is mirrored: `x = 141 - X`, `y = 227 - Z` (envelope `x 100..158`, `y 100..163`). Helpers: `interface.kicad_to_nextruder()` / `nextruder_to_kicad()`; [`references/pcb.py`](references/pcb.py) loads the board STEP with the same transform.

[`hardware/v1/klipper-nextruder.kicad_pcb`](../hardware/v1/klipper-nextruder.kicad_pcb) holds the outline (`Edge.Cuts`), the hole and the motor shadow on `User.Drawings`. [`pcb_envelope.py`](pcb_envelope.py) reads that file and plots it in the Nextruder frame, seen from the front:

![PCB outline review](renders/PCB_Envelope.png)

### Connector edges

Sides as seen from the front of the printer. Every CLIK-Mate is a right-angle `502585` header with its mouth on the board edge.

- **Printer-left edge, one line, mouths left:** heater Micro-Fit `P1` at the top, then `J1` (hotend thermistor), `J12` (heatbreak thermistor), `J5` (print fan), `J6` (heatsink fan).
- **Printer-right edge, mouths right:** `J14` (load cell) above `J2` (filament sensor).
- **Top edge, mouths up:** `J4` (extruder motor, above the motor's cable outlet), USB-C `J8` and CAN + 24 V `XT30PW(2+2)` `J7` (both on the lower printer-right step).
- **Vertical JST-XH, plugged from the rear:** `J10` (X endstop) and `J11` (24 V aux fan), left of centre at the bottom.
- `BOOT` / `RESET` (`SW1` / `SW2`) at the bottom edge, status LED `D6` next to them; heater LED `D9` near `P1`. CAN termination `JP1` is a bridged solder jumper (on by default).

| Connector | Stock `(X, Z)` | New board (footprint origin) |
|---|---|---|
| P1 heater (Micro-Fit) | `(-11.4, 104.8)` | `(-11.9, 118.8)`, printer-left edge, top |
| J1, J12, J5, J6 | `X -25.6 / -17.3`, `Z 95.8 / 92.9 / 86.4 / 75.1` | printer-left edge `X -11.7`, `Z 105.6 / 95.2 / 84.1 / 72.2` |
| J4 extruder motor | `(2.1, 104.2)` | `(3.0, 121.7)`, top edge |
| J14 load cell, J2 filament sensor | `X 25.5`, `Z 91.0 / 79.1` | printer-right edge `X 35.7`, `Z 86.5 / 74.0` |
| J8 USB-C, J7 XT30 | | `(18.0, 113.3)`, `(32.5, 110.7)`, top of the lower step |


## PCB holder

Generic, printed in two parts that each print flat without supports ([`pcb_holder/`](pcb_holder/); shared dimensions and hardware in [`holder.py`](pcb_holder/holder.py)).

| Plate ([`plate.py`](pcb_holder/plate.py)) | Bracket ([`bracket.py`](pcb_holder/bracket.py)) |
|---|---|
| ![PCB holder plate](pcb_holder/renders/PCB_Holder_Plate.png) | ![PCB holder bracket](pcb_holder/renders/PCB_Holder_Bracket.png) |

- **Plate** `Y 26.5..30.5`, the board outline + 0.3 mm, 1 mm behind the motor back; the board lies flat on it. 2 mm pockets on the board side take the THT pin tails (`J10`, `J11`, `J9`, `J7`, the USB-C shell); windows through it keep the thermal vias under `U4` (stepper driver) and `U8` in free air. Printed flat, board side up.
- **Board screw:** `1x` M3x6 button head (ISO 7380) from the rear through `H1` into a DIN 562 M3 square nut. The nut drops into a pocket on the plate's motor side before the holder goes on; the 1 mm air gap keeps it in. The screw tip ends 0.6 mm in front of the motor.
- **Corner lips** (1.5 mm wide, 0.2 mm off the edge, up to 0.2 mm below F.Cu) hold the rounded corners and edges where no plug sits on the edge: both bottom corners (above `Z 64`), the printer-right edge from `J14` up round the corner beside the XT30, the printer-right side of the tall part (beside the USB-C plug) and the top edge left of `J4`. The printer-left edge and the rest of the top edge are plug mouths.
- **Bracket:** a ring on the heatsink's 10 x 10 mm inlet post and an arm 3 mm above the motor top to a tab against the plate. Unscrew the QMS inlet, fit the ring (1.1 mm floor, skirts round the post against rotation), screw the inlet back through it: the inlet sits 1.1 mm higher, as with Prusa's Loveboard mount. The inlet's hex stays free for a wrench. Printed on its rear face.
- **Joint:** `2x` M3x8 countersunk (ISO 10642) from the board side through the plate (`Z 122.5`) into square nuts dropped into the tab's slots from the top; the board covers the heads.
- **Motor cable:** it leaves the motor top at its rear left and rises through an 8 x 9.5 mm slot in the bracket's arm and tab (`X -6..2`, `Y 17..26.5`, open toward the plate, which closes it), over the plate's top edge and into `J4`. Lay it in before fitting the plate.
- **Bottom anchor:** a 2 mm foot along the plate's bottom edge sits on the printer mount (`Z 62.2`), runs under the board's bottom edge (0.2 mm below it) and ends in a pad behind the board (`X 8..23.8`), clear of the endstop header `J10` and below the BOOT / RESET buttons. `1x` M3x5 button head goes down through the pad into an M3 tapped hole in the mount (`interface.HOLDER_ANCHOR_HOLES`, `(11.5, 39.0)`, under the buttons, its head 2 mm below their centre), reached from above behind the board with a hex key that passes behind the SWD header and the USB-C. Every printer mount has to provide that seat and that hole; on the Sovol Zero it is an M3 through hole in the top bridge.
- **Cable fin (CAN / 24 V, USB):** the plate rises from the board's printer-right step behind the XT30 plug (`X 25.3..41.3`, in the plate's plane) to `Z 145.5`. That is the one generic part above the filament inlet top (`Z 131.4`): the cables rise there anyway, then run up with the filament tube. Two pairs of zip-tie slots (2 x 4 mm, ties up to 3.6 mm wide):
  - lower pair (`Z 135`, 7 mm apart): the XT30 cable alone, 4 mm above its plug;
  - upper pair (`Z 141.5`, 9.6 mm apart): the XT30 cable plus a USB-C cable beside it, when you run USB instead of CAN.

  A 1.4 mm saddle on the board side between the slots keeps the cable in line with its plug, so the tie does not lever the plug. The fin stays at least 1 mm off the mated plugs (`interface.MATED_PLUGS`: XT30 plug ~14 mm, USB-C overmold 10.8 x 6.5 x ~20 mm; checked when the plate is built).
- **Assembly:** nuts into the plate pocket and the tab slots; screw plate and bracket together; inlet out, ring on the post, inlet back in; M3x5 through the foot into the mount; board onto the plate inside the lips; M3x6 through `H1` from the rear; plug the XT30 (and USB-C) and tie the cable(s) to the fin.
- **Hardware:** `1x` M3x6 ISO 7380, `1x` M3x5 ISO 7380, `2x` M3x8 ISO 10642, `3x` DIN 562 M3 square nuts, `2x` zip ties (2.5-3.6 mm). PETG or ASA (the plate sits 1 mm from the motor).
- Not yet: the cover.

## Part cooling

Generic, one printed part per blower ([`part_cooling/`](part_cooling/); shared builder [`cooling.py`](part_cooling/cooling.py), blowers in [`references/blowers.py`](references/blowers.py)). Only one option is fitted.

| `5020` (Core One blower) | `5015` (XL+ size) |
|---|---|
| ![Part cooling 5020](part_cooling/renders/Part_Cooling_5020_Assembly.png) | ![Part cooling 5015](part_cooling/renders/Part_Cooling_5015_Assembly.png) |
| ![Part cooling 5020 part](part_cooling/renders/Part_Cooling_5020.png) | ![Part cooling 5015 part](part_cooling/renders/Part_Cooling_5015.png) |
| ![Part cooling 5020 airflow](part_cooling/renders/Part_Cooling_5020_Airflow.png) | ![Part cooling 5015 airflow](part_cooling/renders/Part_Cooling_5015_Airflow.png) |

- **Blower:** back face 7.0 mm (`interface.BLOWER_GAP`) in front of the 40 mm heatsink fan, intake forward, outlet straight down and centred on the nozzle (`X 0`), impeller axis at `Z 46.5` (`X 17.5` for `5015`, `X 13.5` for `5020`). The heatsink fan draws through the open 4-sided gap (`1,120 mm²` perimeter, `1.47×` the fan's blade annulus) with the left edge and Nextruder thumbscrews left uncovered.
- **Hotend:** the heater block points 60° rear-right (`interface.HOTEND_ANGLE`), into the crescent's open side, keeping the heater/thermistor wires well clear of the X limit switch (rear-left) and mount plate (`3.73 mm` sock-to-plate, `6.47 mm` sock-to-stock-switch). The shroud stays 3.75 mm from the heater block (2.25 mm from a 1.5 mm sock) and 7.16 mm from the nozzle.
- **Airway, zero 90° turns:** the raised blower mouth (`Z 21.1` / `22.0`) drops into a collar (5 mm skirts, 1.2 mm on the scroll side) and sweeps through a smooth multi-station lofted chute (`<= 43°` overhang) over a ramped offset teardrop flow splitter (`X -1.5`, shifted toward the blower's high-velocity outer wall to balance left/right mass flow) into a tapered volute crescent wrapping left, front and right of the nozzle (`169°..354°`, `98 -> 38 mm²` channel taper).
- **Converging downward crescent slot:** a continuous inner-rim slot (`r 11.2`, `42°` floor ramp, `48°` upper nozzle wall -> `45°` mean downward aiming) narrows at the front entry and widens toward the tips (`2.20..3.00 mm` for `5015` = `80 mm²` net / `2.77×` contraction; `2.55..3.40 mm` for `5020` = `~92 mm²` net) so exit velocity stays even around the nozzle. The jet core lands on the print plane (`Z 0`) at `r 4.6..7.4 mm` and converges directly under the nozzle tip without grazing the nozzle hex or cone (even allowing `+8°` turbulent jet spread). Five thin (`0.85 mm`) radial guide vanes keep inner-lip bridge spans `<= 5.1 mm`.
- **Frame:** a 2.5 mm truss behind the blower carries three counterbored posts to the heatsink fan's corners and the blower's two ears. All fasteners are standard ISO 4762 M3 socket-head cap screws: the fan's two left M3x18 become M3x20 and the Nextruder's upper-right M3x25 becomes an M3x30 sunk in its deeper counterbore (`seat Y -19.3`, clearing the blower back by `0.2 mm` and the standoff bore bottom by `0.3 mm`). Both blower ears take standard ISO 4762 M3 screws from the intake side into captive DIN 562 thin M3 square nuts seated in 3.0 mm bosses (clearing the motor cover and the lower-right Nextruder screw head).
- **Bed and door:** the crescent floor sits 2.8 mm above the nozzle tip (`+1.8 mm` above the bed's highest feature at `Z 0`, `0.70 mm` over the sheet at full lift). With standard ISO 4762 ear screws, the `5015` reaches `Y -40.5`, keeping **2.65 mm** to the closed Sovol Zero door seal (`0 mm` lost X or Y travel); the `5020` reaches `Y -45.5`, moving the front Y limit 4.4 mm back for 2.0 mm door margin (`verify_assembly.py --travel`).
- **Print:** 1-piece, floor-down (`Z 2.8` flat on the bed, `605 mm²` bed contact), no supports: `99%+` of surfaces are `<= 45°` overhang (`45°` V-roofs, `42°` upper nozzle overhang, `<= 43°` chute loft, `45°` wedges/trusses, `<= 5.1 mm` vane bridges). ASA, ABS, PC or PCCF. `8.7 g` (`5015`) / `9.4 g` (`5020`).
- **Assembly:** drop 2x DIN 562 M3 square nuts into the ear pockets; turn the heater block to 60° rear-right; remove the heatsink fan's two left screws and the upper-right Nextruder screw; fit the part with 2x M3x20 + 1x M3x30; screw the blower on with its two ear screws; plug the blower into `J5`.
- **Hardware per option:** `2x` M3x20 ISO 4762, `1x` M3x30 ISO 4762, `2x` DIN 562 thin M3 square nuts, `2x` ISO 4762 socket head: M3x22 (`5020`) or M3x18 (`5015`).

## Sovol Zero

The mount's parts, hardware and a step-by-step Makera machining guide are in [`sovol_zero/README.md`](sovol_zero/README.md).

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
.venv\Scripts\python -X utf8 -m cad.build
.venv\Scripts\python -X utf8 cad/verify_assembly.py
```

- [`build.py`](build.py) rebuilds every generated output that is older than its script, the `cad` modules that script imports, or the STEPs and board files it reads, upstream first: a change to the front plate or the top bridge also rebuilds the fit test, the assembly with the CNC nesting, and the integration. `--check` only lists what is stale; `--all` rebuilds everything (after a git checkout, when file times say nothing). `verify_assembly.py` refuses to run while anything is stale. A new script that writes an output gets a line in `build.TARGETS`.

- [`pcb_holder/plate.py`](pcb_holder/plate.py) and [`pcb_holder/bracket.py`](pcb_holder/bracket.py) (`-m cad.pcb_holder.plate`, `-m cad.pcb_holder.bracket`) write the PCB holder parts' STEP / STL and their renders in [`pcb_holder/renders/`](pcb_holder/renders/).
- [`part_cooling/part_cooling_5020.py`](part_cooling/part_cooling_5020.py) and [`part_cooling_5015.py`](part_cooling/part_cooling_5015.py) write the part-cooling parts' STEP / STL and renders; [`part_cooling/assembly.py`](part_cooling/assembly.py) writes the close-ups with the Nextruder and blower plus the cross-section/airflow targeting diagrams (`Part_Cooling_*_Airflow.png`).
- [`pcb_envelope.py`](pcb_envelope.py) writes the PCB outline review plot ([`renders/PCB_Envelope.png`](renders/PCB_Envelope.png)).
- [`preview.py`](preview.py) is a fast flat-shaded renderer for fit/clearance scenes with large reference assemblies. [`render.py`](render.py) (exact hidden-line outlines) is for individual parts; it is too slow for full assemblies.
- [`verify_geometry.py`](verify_geometry.py) `<generated.step> <reference.step>` compares volume, bounding box and both boolean differences.
- [`references/`](references/) holds reference models for fit checks only: the Nextruder, the two blowers (Core One `5020`, XL+ size `5015`, in one blower frame: [`references/blowers.py`](references/blowers.py)), the empty Sovol Zero frame, and the stock Sovol tool mount with belt clamps.
