# Klipper Nextruder

A custom toolhead PCB, CNC mount, printed carrier/cooling parts, and Klipper/Kalico configuration to run a stock **Prusa Core One Nextruder** (with its stock Molex CLIK-Mate and Micro-Fit cables unchanged) over CAN bus or USB on a Klipper/Kalico printer.

Derived from [`can-loveboard`](https://github.com/Johboh/can-loveboard), redesigned around a dedicated board outline and custom mechanical interface rather than the stock LoveBoard footprint.

> **Status:** CAD (CNC mount, PCB holder, part cooling, bed spacers) is complete and passes full solid interference, clearance, and travel checks. PCB v1 schematic and placement are updated and pass ERC (`0` violations) and pre-routing DRC (`0` violations); final Freerouting pass and JLCPCB fab export are next after a physical stock-cable length check. Not yet fabricated or tested on a printer.

![Sovol Zero full toolhead integration](cad/sovol_zero/renders/Sovol_Zero_Mount_Integration.png)

## What's in this repository

| Directory | Contents |
|---|---|
| [`hardware/v1/`](hardware/v1/) | KiCad 10 project (`STM32G0B1`, `TMC2209`, `CS1237` load-cell ADC, `LIS2DW12` IMU, `TJA1051` CAN), custom footprints/3D models, schematic PDF, BOM, board STEP/renders (`bom/`), [`component_review.md`](hardware/v1/component_review.md), and JLCPCB export script (`export_fab.py` -> `fab/`). |
| [`cad/`](cad/) | Generic Nextruder mounting interface ([`interface.py`](cad/interface.py), [`cad/README.md`](cad/README.md)), support-free printed [PCB holder](cad/pcb_holder/), and 1-piece [part-cooling shrouds](cad/part_cooling/) for `5020` and `5015` blowers. |
| [`cad/sovol_zero/`](cad/sovol_zero/) | Complete **Sovol Zero** mount: 2× 5 mm 6061 CNC plates, nested CAM STEP, printed fit-test piece, 11 mm bed-raise spacers, and a step-by-step Makera machining guide ([`cad/sovol_zero/README.md`](cad/sovol_zero/README.md)). |
| [`config/`](config/) | Katapult and Klipper/Kalico build/flash instructions ([`config/README.md`](config/README.md)) and verified toolhead config ([`config/toolhead.cfg`](config/toolhead.cfg)). |

## Visual overview

### PCB (`hardware/v1`)

| Top (`F.Cu`, all parts, faces the rear) | Bottom (`B.Cu`, bare, faces the extruder motor) |
| :---: | :---: |
| ![Klipper Nextruder v1 Top](hardware/v1/bom/klipper-nextruder_v1_pcb_top.png) | ![Klipper Nextruder v1 Bottom](hardware/v1/bom/klipper-nextruder_v1_pcb_bottom.png) |

*Note: 3D renders above show the previous routed v1 pass and will be refreshed after the pending Freerouting run (which adds second M3 hole `H2`, spare GPIO header `J13`, 8 A fuse `F1`, and top-edge status/heater LEDs).*

### Mechanical (`cad/`)

| Sovol Zero 2-piece 5 mm CNC mount | Part cooling (`5020` Core One blower option) |
| :---: | :---: |
| ![Sovol Zero mount assembly](cad/sovol_zero/renders/Sovol_Zero_Mount_Assembly.png) | ![Part cooling 5020 assembly](cad/part_cooling/renders/Part_Cooling_5020_Assembly.png) |

## Architecture & key design choices

- **Printer-agnostic core, Sovol Zero mount included:** Every generic part (PCB, PCB holder, part cooling) lives in the Nextruder frame (origin at the nozzle tip; [`cad/interface.py`](cad/interface.py)) and has zero printer dependencies. Supporting another printer (e.g., Voron 2.4 / Trident) requires only a printer-specific mount folder.
- **Stock Nextruder wiring unchanged:** All Nextruder connectors match the stock Prusa LoveBoard pinout ([`FDM-MK4-LoveBoard-38.pdf`](https://www.prusa3d.com/downloads/Electronics_drawings/FDM-MK4-LoveBoard-38.pdf)). Every CLIK-Mate is a right-angle `502585` edge header: heater (`P1`), hotend/heatbreak NTCs (`J1`, `J12`), and 5 V fans (`J5`, `J6`) along the printer-left edge; load cell (`J14`) and filament Hall sensor (`J2`) along the printer-right edge; extruder motor (`J4`), USB-C (`J8`), and XT30 CAN+24 V (`J7`) on the top edge. Vertical rear-access headers cover the X endstop (`J10`), 24 V aux fan (`J11`), SWD (`J9`), and spare GPIO/I²C (`J13`: `+5V`, `+3V3`, `GND`, `PB10`, `PB11`, `PB8`).
- **Single-sided JLCPCB Economic PCBA:** 4-layer 1.6 mm board (`58 × 63 mm`, stepped) mounted vertically behind the extruder motor with `F.Cu` facing the rear. All SMD parts are reflowed on `F.Cu` (favoring JLCPCB Basic/Preferred parts; see [`hardware/v1/component_review.md`](hardware/v1/component_review.md)), and all five THT headers (`J7`, `J9`, `J10`, `J11`, `J13`) are hand-soldered by JLCPCB with uncut tails (`≤ 1.8 mm`) recessed into 2 mm pockets in the printed holder plate. Two M3 screws (`H1`, `H2`) secure the board into captured square nuts.
- **Thermistor pull-ups:** `1 kΩ` for the hotend (`R15`, 4× finer resolution at 200–300 °C) and `10 kΩ` for the heatbreak and board NTCs (`R16`, `R17`). Already set in [`config/toolhead.cfg`](config/toolhead.cfg).
- **Desktop-CNC friendly:** All metal parts are cut from a single **5 mm** 6061 aluminum plate using standard 1/8"-shank tools (2.5D ops + simple vise edge ops). On the Sovol Zero, the motor overhangs the top X rail so the nozzle sits 11 mm higher than stock; two printed bed spacers raise the bed 11 mm while keeping the stock belt clamps unchanged.
- **Support-free part cooling:** 1-piece printed shroud for either the Prusa XL+ `5015` (0 mm lost X/Y travel, 2.65 mm door clearance) or Core One `5020` blower (4.4 mm shorter front Y travel for door clearance), using standard ISO 4762 M3 hardware. See [`cad/README.md#part-cooling`](cad/README.md#part-cooling).

## Remaining to-do

1. **PCB final routing & fab:** verify stock Nextruder cable lengths against the stepped connector layout, run Freerouting + DRC + `hardware/v1/export_fab.py`, refresh `bom/` 3D renders, and order prototype boards.
2. **Printed rear PCB cover:** protective cover over `F.Cu` keeping the side-edge CLIK-Mates, top-edge plugs (`J4`/`J7`/`J8`), rear headers (`J10`/`J11`/`J13`), and bottom `BOOT`/`RESET` buttons accessible.

## Engineering rules

- CAD workflow and verification rules: [`.agents/rules/cad.md`](.agents/rules/cad.md)
- PCB design, Freerouting, and fab gates: [`.agents/rules/pcb_design.md`](.agents/rules/pcb_design.md)
