# Klipper Nextruder

A custom toolhead PCB, CNC mount, printed carrier/cooling parts, and Klipper/Kalico configuration to run a stock **Prusa Core One Nextruder** (with its stock Molex CLIK-Mate and Micro-Fit cables unchanged) over CAN bus or USB on a Klipper/Kalico printer.

Derived from [`can-loveboard`](https://github.com/Johboh/can-loveboard), redesigned around a dedicated board outline and custom mechanical interface rather than the stock LoveBoard footprint.

> **Status:** CAD (CNC mount, PCB holder, part cooling, bed spacers) is complete and passes full solid interference, clearance, and travel checks. The 6061 aluminum Sovol Zero CNC mount has been machined on a Makera Z1 and physically test-fitted on the printer with the Prusa Core One Nextruder, printed PCB holder, and `5015` part-cooling shroud (see [Build progress](#build-progress)). PCB v1 is fully routed with Freerouting 2.6.0, passes ERC (`0` violations) and KiCad 10 DRC (`0` errors, `0` warnings, `0` unconnected, `0` parity issues), and has been ordered from JLCPCB (awaiting delivery & bring-up).

![Sovol Zero full toolhead integration](cad/sovol_zero/renders/Sovol_Zero_Mount_Integration.png)

## Build progress

*Click any thumbnail for full resolution (all 9 photos live in [`photos/`](photos/)).*

| Op 1 CNC (Makera Z1) | Assembled 6061 mount | Mounted on MGN9H rail | Nextruder + `5015` cooling |
| :---: | :---: | :---: | :---: |
| [<img src="photos/cnc_01_op1_nested.jpg" alt="Op 1 nested 6061 CNC plates in Makera Z1" width="190">](photos/cnc_01_op1_nested.jpg) | [<img src="photos/cnc_04_mount_assembled.jpg" alt="Assembled 2-piece 6061 aluminum mount" width="190">](photos/cnc_04_mount_assembled.jpg) | [<img src="photos/sovol_zero_01_top_mount.jpg" alt="Top view of aluminum mount on Sovol Zero MGN9H rail" width="190">](photos/sovol_zero_01_top_mount.jpg) | [<img src="photos/sovol_zero_04_part_cooling_installed.jpg" alt="Prusa Core One Nextruder with printed 5015 part-cooling shroud and PCB holder on Sovol Zero" width="190">](photos/sovol_zero_04_part_cooling_installed.jpg) |

<details>
<summary>More build photos (vise side-holes, finished plates, mount front view, endstop close-up, bare mount)</summary>

| Vise side-hole setup (Op 2) | Finished CNC plates | Assembled mount (front) | X endstop & hotend close-up | Nextruder on bare mount |
| :---: | :---: | :---: | :---: | :---: |
| [<img src="photos/cnc_02_vise_side_holes.jpg" alt="Front plate clamped in Makera low-profile vise for edge holes" width="155">](photos/cnc_02_vise_side_holes.jpg) | [<img src="photos/cnc_03_finished_plates.jpg" alt="Finished and deburred 6061 aluminum front plate and top bridge" width="155">](photos/cnc_03_finished_plates.jpg) | [<img src="photos/cnc_05_mount_assembled_front.jpg" alt="Front view of assembled 2-piece 6061 aluminum mount" width="155">](photos/cnc_05_mount_assembled_front.jpg) | [<img src="photos/sovol_zero_02_endstop_closeup.jpg" alt="Close-up of stock X endstop switch on front plate ear" width="155">](photos/sovol_zero_02_endstop_closeup.jpg) | [<img src="photos/sovol_zero_03_nextruder_installed.jpg" alt="Prusa Core One Nextruder mounted on Sovol Zero without cooling shroud" width="155">](photos/sovol_zero_03_nextruder_installed.jpg) |

</details>

## What's in this repository

| Directory | Contents |
|---|---|
| [`hardware/`](hardware/README.md) | KiCad 10 project ([`v1/`](hardware/v1/): `STM32G0B1`, `TMC2209`, `CS1237` load-cell ADC, `LIS2DW12` IMU, `TJA1051` CAN), custom footprints/3D models, schematic PDF, BOM, renders, [`component_review.md`](hardware/v1/component_review.md), JLCPCB export (`export_fab.py` -> `fab/`), and [`For v2`](hardware/README.md#for-v2) notes. |
| [`cad/`](cad/) | Generic Nextruder mounting interface ([`interface.py`](cad/interface.py), [`cad/README.md`](cad/README.md)), support-free printed [PCB holder](cad/pcb_holder/README.md), and 1-piece [part-cooling shrouds](cad/part_cooling/README.md) for `5015` and `5020` blowers. |
| [`cad/sovol_zero/`](cad/sovol_zero/) | Complete **Sovol Zero** mount: 2× 5 mm 6061 CNC plates, nested CAM STEP, printed fit-test piece, 9.6 mm bed-raise spacers, and a step-by-step Makera machining guide ([`cad/sovol_zero/README.md`](cad/sovol_zero/README.md)). |
| [`config/`](config/) | Katapult and Klipper/Kalico build/flash instructions ([`config/README.md`](config/README.md)) and verified toolhead config ([`config/toolhead.cfg`](config/toolhead.cfg)). |
| [`photos/`](photos/) | Build progress photos (CNC machining on Makera Z1, assembled aluminum mount, Sovol Zero fitment). |

## Visual overview

### PCB (`hardware/v1`)

| Top (`F.Cu`, all parts, faces the rear) | Bottom (`B.Cu`, bare, faces the extruder motor) |
| :---: | :---: |
| ![Klipper Nextruder v1 Top](hardware/v1/bom/klipper-nextruder_v1_pcb_top.png) | ![Klipper Nextruder v1 Bottom](hardware/v1/bom/klipper-nextruder_v1_pcb_bottom.png) |

### Mechanical (`cad/`)

| Sovol Zero 2-piece 5 mm CNC mount | Part cooling (`5020` Core One blower option) |
| :---: | :---: |
| ![Sovol Zero mount assembly](cad/sovol_zero/renders/Sovol_Zero_Mount_Assembly.png) | ![Part cooling 5020 assembly](cad/part_cooling/renders/Part_Cooling_5020_Assembly.png) |

## Architecture & key design choices

- **Printer-agnostic core, Sovol Zero mount included:** Every generic part (PCB, PCB holder, part cooling) lives in the Nextruder frame (origin at the nozzle tip; [`cad/interface.py`](cad/interface.py)) and has zero printer dependencies. Supporting another printer (e.g., Voron 2.4 / Trident) requires only a printer-specific mount folder.
- **Stock Nextruder wiring unchanged:** All Nextruder connectors match the stock Prusa LoveBoard pinout ([`FDM-MK4-LoveBoard-38.pdf`](https://www.prusa3d.com/downloads/Electronics_drawings/FDM-MK4-LoveBoard-38.pdf)). Every CLIK-Mate is a right-angle `502585` edge header: heater (`P1`), hotend/heatbreak NTCs (`J1`, `J12`), and 5 V fans (`J5`, `J6`) along the printer-left edge; load cell (`J14`) and filament Hall sensor (`J2`) along the printer-right edge; extruder motor (`J4`), USB-C (`J8`), and XT30 CAN+24 V (`J7`) on the top edge. Vertical rear-access headers cover the X endstop (`J10`), 24 V aux fan (`J11`), SWD (`J9`), and spare GPIO/I²C (`J13`: `+5V`, `+3V3`, `GND`, `PB10`, `PB11`, `PB8`).
- **Single-sided JLCPCB Economic PCBA:** 4-layer 1.6 mm board (`58 × 63 mm`, stepped) mounted vertically behind the extruder motor with `F.Cu` facing the rear. All SMD parts are reflowed on `F.Cu` (favoring JLCPCB Basic/Preferred parts; see [`hardware/v1/component_review.md`](hardware/v1/component_review.md)), and all five THT headers (`J7`, `J9`, `J10`, `J11`, `J13`) are hand-soldered by JLCPCB with uncut tails (`≤ 1.8 mm`) recessed into 2 mm pockets in the printed holder plate. Two M3 screws (`H1`, `H2`) secure the board into captured square nuts.
- **Thermistor pull-ups:** `1 kΩ` for the hotend (`R15`, 4× finer resolution at 200–300 °C) and `10 kΩ` for the heatbreak and board NTCs (`R16`, `R17`). Already set in [`config/toolhead.cfg`](config/toolhead.cfg).
- **Desktop-CNC friendly:** All metal parts are cut from a single **5 mm** 6061 aluminum plate using standard 1/8"-shank tools (2.5D ops + simple vise edge ops). On the Sovol Zero, the motor overhangs the top X rail so the nozzle sits 9.41 mm higher than stock; two printed 9.6 mm bed spacers raise the bed to match while keeping the stock belt clamps unchanged.
- **Support-free part cooling:** 1-piece printed shroud for either the Prusa XL+ `5015` (0 mm lost X/Y travel, 2.65 mm door clearance) or Core One `5020` blower (4.4 mm shorter front Y travel for door clearance), using standard ISO 4762 M3 hardware. See [`cad/part_cooling/README.md`](cad/part_cooling/README.md).

## Remaining to-do

1. **PCB v1 bring-up:** once the ordered JLCPCB prototype boards arrive, flash Katapult/Klipper and bench-test all sensors, TMC2209, heater, fans, and load cell, then complete full printer assembly with the printed PCB holder, part-cooling shroud, and bed spacers.
2. **Printed rear PCB cover:** protective cover over `F.Cu` keeping the side-edge CLIK-Mates, top-edge plugs (`J4`/`J7`/`J8`), rear headers (`J10`/`J11`/`J13`), and bottom `BOOT`/`RESET` buttons accessible.

## Engineering rules

- CAD workflow and verification rules: [`.agents/rules/cad.md`](.agents/rules/cad.md)
- PCB design, Freerouting, and fab gates: [`.agents/rules/pcb_design.md`](.agents/rules/pcb_design.md)
