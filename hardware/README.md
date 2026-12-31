# Toolhead board

A 4-layer, 58 × 63 mm board that sits behind the extruder motor of a Core One Nextruder. All parts are on one side, facing the rear of the printer, so JLCPCB can assemble it as Economic PCBA. The design files are for KiCad 10.

| Front of the board (faces the rear of the printer) | Back (faces the extruder motor) |
| :---: | :---: |
| ![v2 board, component side](v2/bom/klipper-nextruder_v2_pcb_top.png) | ![v2 board, bare side](v2/bom/klipper-nextruder_v2_pcb_bottom.png) |

> [!WARNING]
> **Check everything yourself before you order.** This is a hobby project, shared as it is and without any guarantee. I'm not responsible if you order a board that doesn't work, or if it damages something. Everything I have tested on my own v1 board works, but there can still be problems I haven't found, for example after long use.

## Which version

Both can be ordered. v1 is what I use, assembled by JLCPCB with their PCBA service. It has a few flaws. v2 fixes them but hasn't been built yet.

| | v1 | v2 |
|---|---|---|
| Tested | Yes, on my printer, except the accelerometer | No |
| Accelerometer | Right part in the files now, not tested yet | Right part, not tested yet |
| Spare pins (`J13`) | Small 1.27 mm header | JST-XH |
| Board thermistor (`TH1`) | Small, can come loose when the board is soldered | Larger |

**About the accelerometer:** my v1 boards came with the wrong part, so I removed it. The files now have the right one, but nobody has tested it on this board yet. I have ordered it and will solder it by hand onto my v1, and then update this page.

Both have the same outline, connectors on the edges, firmware and pins, so everything else in this repository fits either one.

| | [v2](v2/) | [v1](v1/) |
|---|---|---|
| Schematic | [PDF](v2/bom/klipper-nextruder_v2_schematic.pdf) | [PDF](v1/bom/klipper-nextruder_v1_schematic.pdf) |
| Parts list | [CSV](v2/bom/klipper-nextruder_v2_bom.csv) | [CSV](v1/bom/klipper-nextruder_v1_bom.csv) |
| 3D model | [STEP](v2/bom/klipper-nextruder_v2.step) | [STEP](v1/bom/klipper-nextruder_v1.step) |

## Ordering

It works the same way for both versions:

1. Run the export script for your version, [v1](v1/export_fab.py) or [v2](v2/export_fab.py), with the Python that comes with KiCad 10. The path to KiCad at the top of the script is for Windows. The script writes the Gerbers, BOM and CPL (placement) to a `fab/` folder next to it.
2. Upload the Gerber zip, the BOM and the CPL to JLCPCB, and choose PCBA. The settings to choose are in `README_JLCPCB_ORDER.txt` in the same folder. JLCPCB also solders the through-hole connectors.
3. Check the placement preview before you pay. The order guide lists what to look at. Also check the rotation of the accelerometer (`U5`).
4. When you get the board, measure that `+3V3` and `GND` (`J9` pins 1 and 5) aren't shorted before you power it up.
5. On v1, also check that `TH1`, next to `J9`, is soldered at both ends. It had come loose from one pad on one of my two boards. If it has, `nextruder_pcb` reads as an open circuit.

Why each part was chosen is in the [component review](v2/component_review.md).

**v1 boards ordered before December 31, 2026** have the wrong accelerometer, `C50385411` from MSKSEMI. It has a different pinout and shorts `+3V3` to `GND`. Remove it with hot air and the board works. The right part, `C189624` from ST, fits the same pads. Without an accelerometer, comment out `[lis2dw]` in [toolhead.cfg](../config/toolhead.cfg).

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

<details>
<summary>v1 renders</summary>

| Front | Back |
| :---: | :---: |
| ![v1 board, component side](v1/bom/klipper-nextruder_v1_pcb_top.png) | ![v1 board, bare side](v1/bom/klipper-nextruder_v1_pcb_bottom.png) |

</details>
