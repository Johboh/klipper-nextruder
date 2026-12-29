# PCB holder

Two-piece, support-free printed carrier that holds the custom toolhead PCB vertically behind the **Prusa Core One Nextruder** extruder motor with `F.Cu` (all parts and connectors) facing the rear (generic, Nextruder frame; [`../interface.py`](../interface.py)).

## Parts & files

| Part | Files | Printed mass (PETG) | Extent (`X / Y / Z`, mm) | Role |
|---|---|---|---|---|
| **Plate** | [`PCB_Holder_Plate.step`](PCB_Holder_Plate.step) / [`.stl`](PCB_Holder_Plate.stl) | `17.5 g` (`13,760 mm³`) | `-18.6..42.7 / 26.5..44.4 / 63.8..134.1` | `4 mm` vertical carrier behind the motor (`1 mm` air gap); THT pin-tail pockets (`v2` & `v1`), thermal via windows, retention lips, bottom anchor foot, and top XT30 cable-tie fin. |
| **Bracket** | [`PCB_Holder_Bracket.step`](PCB_Holder_Bracket.step) / [`.stl`](PCB_Holder_Bracket.stl) | `4.0 g` (`3,177 mm³`) | `-15.2..7.5 / -7.5..26.5 / 113.8..127.6` | Clamps under the Nextruder's QMS filament inlet post (`+1.29 mm` lift) and spans over the printer-left side of the motor to tie the top of the plate. |
| Builder modules | [`holder.py`](holder.py), [`plate.py`](plate.py), [`bracket.py`](bracket.py) | — | — | Shared stack/hardware dimensions (`holder.py`) and Build123d builders. |

## Visual overview

| Plate ([`plate.py`](plate.py)) | Bracket ([`bracket.py`](bracket.py)) |
| :---: | :---: |
| ![PCB holder plate](renders/PCB_Holder_Plate.png) | ![PCB holder bracket](renders/PCB_Holder_Bracket.png) |

### Installed photos (`v1` PCB)

| Seated in plate (rear) | Top edge, square nuts & bracket |
| :---: | :---: |
| [<img src="../../photos/pcb_02_holder_mounted.jpg" alt="Klipper Nextruder v1 PCB seated in printed holder plate" width="260">](../../photos/pcb_02_holder_mounted.jpg) | [<img src="../../photos/pcb_01_holder_top_view.jpg" alt="Top edge view of v1 PCB in printed holder and inlet bracket" width="260">](../../photos/pcb_01_holder_top_view.jpg) |

## Design details

- **Stack (`motor | 1 mm air | 4 mm plate | 1.6 mm PCB`):** `PLATE_FRONT_Y = 26.5` (`1.0 mm` behind the motor back at `Y = 25.5`), `B.Cu` seat at `Y = 30.5`, `F.Cu` at `Y = 32.1`.
- **THT pin pockets & thermal cutouts:** `2.0 mm` board-side pockets accommodate uncut JLCPCB-soldered THT tails (`<= 1.8 mm`) for `J7` (XT30), `J8` (USB-C shell), `J9` (SWD), `J10`/`J11` (3-pin JST-XH), and `J13` (6-pin JST-XH AUX on `v2`; `1×6 1.27 mm` on `v1`). Pockets are unioned so the same printed plate fits both `v2` and `v1` PCBs. Through-windows behind `U4` (MCU) and `U8` (TMC2209) keep their thermal via arrays open to free air.
- **Retention & PCB mounting:** `1.5 mm` corner/edge lips (`0.2 mm` clear of the board outline, stopping `0.2 mm` below `F.Cu`) locate the board wherever no edge plug sits. Two `M3x6` button-head screws through `H1` (`0.5, 98.09`) and `H2` (`27.8, 69.39`) thread into captive `DIN 562` square nuts dropped into motor-side pockets (`0.6 mm` clear of the motor).
- **Bottom anchor foot:** rests on the printer mount seat (`Z = 63.79`, `1.8 mm` below the board bottom) and extends rearward into a `2.4 mm` pad secured by a single flush `M3x6` countersunk screw at `(X = 11.5, Y = 39.0)`, leaving unobstructed finger access to `BOOT`/`RESET` (`SW1`/`SW2`) and straight hex-key access behind the board.
- **Top cable fin:** rises from the printer-right step (`X = 25.3..41.3`) up to `Z = 134.09` (strictly below the lifted filament inlet top at `Z = 134.27`), with two zip-tie slot pairs (`Z = 123.09` and `129.59`) to strain-relieve the `XT30` plug body and cable boot while staying `>= 1.0 mm` clear of mated `XT30` and `USB-C` plugs.
- **Inlet collar & open motor-cable clearance:** the bracket clamps onto the `10 × 10 mm` heatsink inlet post (`1.1 mm` clamping floor, `2.3 mm` side skirts, `Ø10.2 mm` counterbore around the QMS fitting's `8 mm` hex leaving `3.8 mm` proud for a wrench — lifting the inlet `1.29 mm` like Prusa's `loveboard-mount-r2`). Its reinforced arm stays strictly at `X <= 1.8` (`3.0 mm` above the motor top), leaving everything directly beneath `J4` (`X = +3.0`) completely open for the extruder motor cable. Two `M3x8` countersunk screws from the board side (hidden behind the PCB) join the plate to captive square nuts in the bracket tab.
- **Planned next:** a snap-on/bolted protective rear PCB cover over `F.Cu`.

## Hardware

- **`2×` M3x6 ISO 7380** (button head): PCB `H1`/`H2` into plate.
- **`1×` M3x6 ISO 10642** (countersunk): bottom anchor foot into printer mount (top bridge on Sovol Zero).
- **`2×` M3x8 ISO 10642** (countersunk): plate to bracket tab (installed from board side before mounting the PCB).
- **`4×` DIN 562 thin M3 square nuts** (`5.5 × 5.5 × 1.8 mm`): `2×` in plate motor-side pockets (`H1`/`H2`), `2×` dropped into bracket tab top slots.
- **`2×` zip ties** (`2.5–3.6 mm` wide): XT30 plug/cable strain relief on the top fin.

## Printing & assembly

- **Material:** **PETG, ASA, or ABS** (sits `1 mm` behind the extruder motor; avoid PLA).
- **Supports:** **none** for either part.
  - **Plate:** print flat, **motor side on the bed** (`board side up`); the bottom anchor foot grows cleanly as a vertical wall along the bottom edge.
  - **Bracket:** print flat on its **rear tab face** (`Y = 26.5` on the bed); the collar, `45°` transition gussets, and arm build straight up with short sideways bridges.
- **Assembly order:**
  1. Drop the `2×` `DIN 562` square nuts into the plate's motor-side pockets (`H1`/`H2`) and `2×` into the bracket's top tab slots.
  2. Bolt the plate to the bracket from the board side using `2×` `M3x8` countersunk screws.
  3. Unscrew the Nextruder's QMS filament inlet fitting, slip the bracket collar onto the `10 × 10 mm` post, and re-tighten the fitting through the collar.
  4. Fasten the bottom anchor foot to the printer mount (`1×` `M3x6` countersunk).
  5. Seat the PCB onto the plate and fasten `H1`/`H2` with `2×` `M3x6` button-head screws.

## Rebuilding

```powershell
.venv\Scripts\python -X utf8 -m cad.pcb_holder.plate
.venv\Scripts\python -X utf8 -m cad.pcb_holder.bracket
```
