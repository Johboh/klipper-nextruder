# Toolhead board

A 4-layer, 58 × 63 mm board that sits behind the extruder motor of a Core One Nextruder. All parts are on one side, facing the rear of the printer, so JLCPCB can assemble it as Economic PCBA. The design files are for KiCad 10.

| Front of the board (faces the rear of the printer) | Back (faces the extruder motor) |
| :---: | :---: |
| ![v2 board, component side](v2/bom/klipper-nextruder_v2_pcb_top.png) | ![v2 board, bare side](v2/bom/klipper-nextruder_v2_pcb_bottom.png) |

## Which version

**Order v2.** It has the fixes for everything that was wrong with v1. I haven't built one yet, so before you power it up, measure that `+3V3` and `GND` (`J9` pins 1 and 5) aren't shorted.

**v1** is what runs on my printer. It is kept for reference, don't order it.

Both have the same outline, connectors on the edges, firmware and pins, so everything else in this repository fits either one.

| | [v2](v2/) | [v1](v1/) |
|---|---|---|
| Schematic | [PDF](v2/bom/klipper-nextruder_v2_schematic.pdf) | [PDF](v1/bom/klipper-nextruder_v1_schematic.pdf) |
| Parts list | [CSV](v2/bom/klipper-nextruder_v2_bom.csv) | [CSV](v1/bom/klipper-nextruder_v1_bom.csv) |
| 3D model | [STEP](v2/bom/klipper-nextruder_v2.step) | [STEP](v1/bom/klipper-nextruder_v1.step) |

## Ordering v2

Upload these three files from [v2/fab/](v2/fab/) to JLCPCB:

- [Gerbers](v2/fab/klipper-nextruder_v2_gerbers.zip)
- [BOM](v2/fab/klipper-nextruder_v2_jlcpcb_bom.csv)
- [Placement (CPL)](v2/fab/klipper-nextruder_v2_jlcpcb_cpl.csv)

The settings to choose, and what to check in the placement preview before you pay, are in [README_JLCPCB_ORDER.txt](v2/fab/README_JLCPCB_ORDER.txt). JLCPCB also solders the through-hole connectors.

If you change the board, [export_fab.py](v2/export_fab.py) writes these files again. Why each part was chosen is in the [component review](v2/component_review.md).

## Connectors

Left and right are as seen from the front of the printer. The Nextruder connectors have the pinout of Prusa's LoveBoard ([drawing](https://www.prusa3d.com/downloads/Electronics_drawings/FDM-MK4-LoveBoard-38.pdf)), except that the motor coils are swapped. `toolhead.cfg` sets the direction to match.

| | Where | For |
|---|---|---|
| `P1` | Left | Heater |
| `J1` | Left | Hotend thermistor |
| `J12` | Left | Heatbreak thermistor |
| `J5` | Left | Part-cooling fan, 5 V |
| `J6` | Left | Heatsink fan, 5 V |
| `J14` | Right | Load cell |
| `J2` | Right | Filament sensor |
| `J4` | Top | Extruder motor |
| `J8` | Top | USB-C. Powers the MCU by itself, so you can flash without 24 V |
| `J7` | Top | XT30(2+2): 1 `+24V`, 2 `GND`, 3 `CAN_H`, 4 `CAN_L` |
| `J10` | Rear | X endstop, JST-XH: 1 `+3V3`, 2 `GND`, 3 signal (`PB2`). A plain 2-wire switch goes on pins 2 and 3 |
| `J11` | Rear | Extra fan, 24 V, JST-XH: 1 `GND`, 2 `+24V` (switched), 3 tachometer |
| `J13` | Rear | Spare pins: 1 `+5V`, 2 `+3V3`, 3 `GND`, 4 `PB10`, 5 `PB11`, 6 `PB8`. JST-XH on v2, 1.27 mm header on v1 |
| `J9` | Rear | SWD, 1.27 mm: 1 `3V3`, 2 `DIO`, 3 `CLK`, 4 `RST`, 5 `GND` |

`JP1` connects the 120 Ω CAN termination and is closed from the factory. Cut it if the toolhead isn't at the end of the bus. `BOOT` and `RESET` are at the bottom edge. The white LED is for status, the red one shows that the heater is on.

> Check the polarity marking on your XT30 plug against the text on the back of the board before you crimp the cable.

## Main parts

| | |
|---|---|
| MCU | STM32G0B1CCU7, 12 MHz crystal |
| Extruder driver | TMC2209 (UART) |
| CAN | TJA1051 |
| Power | 24 V in through an 8 A fuse and reverse-polarity protection, LMR51430 for 5 V, AP2112K for 3.3 V |
| Load cell | CS1237 |
| Accelerometer | LIS2DW12 (SPI) |

## Known problems with v1

1. **The accelerometer (`U5`) shorts `+3V3` to `GND`.** The part in the v1 parts list, `C50385411` from MSKSEMI, is sold as an LIS2DW12TR but has a different pinout. Remove it with hot air and the board works. A real LIS2DW12TR from ST (`C189624`) fits on the same pads. Without an accelerometer, comment out `[lis2dw]` in [toolhead.cfg](../config/toolhead.cfg).
2. **The board thermistor (`TH1`) can come loose from one pad during soldering.** It happened on one of my two boards. It sits next to `J9`, and `nextruder_pcb` reads as an open circuit if it is off its pads.

v2 has the ST accelerometer, a larger `TH1`, thermal reliefs on the ground plane so that small parts solder evenly, and a JST-XH connector for `J13`.

<details>
<summary>v1 renders</summary>

| Front | Back |
| :---: | :---: |
| ![v1 board, component side](v1/bom/klipper-nextruder_v1_pcb_top.png) | ![v1 board, bare side](v1/bom/klipper-nextruder_v1_pcb_bottom.png) |

</details>
