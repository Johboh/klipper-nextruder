# PCB holder

Two printed parts that hold the [board](../../hardware/README.md) behind the extruder motor. The plate carries the board. The bracket clamps under the filament inlet of the Nextruder and holds the top of the plate. It fits v1 and v2 of the board, on any printer with a [suitable mount](../README.md#making-a-mount-for-your-printer).

| | Plate | Bracket |
|---|---|---|
| Files | [STL](PCB_Holder_Plate.stl), [STEP](PCB_Holder_Plate.step) | [STL](PCB_Holder_Bracket.stl), [STEP](PCB_Holder_Bracket.step) |
| Weight in PETG | 18 g | 4 g |
| | ![Plate](renders/PCB_Holder_Plate.png) | ![Bracket](renders/PCB_Holder_Bracket.png) |

| Board in the holder | From above |
| :---: | :---: |
| [<img src="../../photos/pcb_02_holder_mounted.jpg" alt="v1 board in the printed holder" width="260">](../../photos/pcb_02_holder_mounted.jpg) | [<img src="../../photos/pcb_01_holder_top_view.jpg" alt="Holder and inlet bracket from above" width="260">](../../photos/pcb_01_holder_top_view.jpg) |

## Printing

PETG, ASA or ABS. Not PLA, since it sits 1 mm behind the extruder motor. No supports.

- **Plate:** flat, with the motor side down.
- **Bracket:** standing on the flat face that goes against the plate.

## Screws

| | |
|---|---|
| 2× M3x6 button head, ISO 7380 | Board to plate |
| 2× M3x8 countersunk, ISO 10642 | Plate to bracket |
| 1× M3x6 countersunk, ISO 10642 | Foot of the plate to the printer mount |
| 4× M3 square nuts, DIN 562 | 2 in the plate, 2 in the bracket |
| 2× zip ties, 2.5–3.6 mm wide | XT30 plug and cable |

## Assembly

1. Put two square nuts in the pockets on the motor side of the plate, and two in the slots on top of the bracket.
2. Screw the plate to the bracket from the board side. The board covers these screws later.
3. Unscrew the filament inlet fitting from the Nextruder, put the bracket on the square post, and screw the fitting back in through it. This lifts the inlet by 1.3 mm.
4. Screw the foot of the plate to the printer mount.
5. Screw on the board.
6. Plug in the cables, and tie the XT30 plug and its cable to the fin at the top.

The openings in the plate are behind the MCU and the motor driver, to let the heat out. Don't cover them.
