# Sovol Zero mount

Puts the Nextruder on the X carriage of a Sovol Zero. The mount is two plates, both cut from one piece of 5 mm aluminum. The belt clamps and the X limit switch are the stock ones. The nozzle ends up higher than stock, so two printed spacers raise the bed 9.6 mm.

![Nextruder, board and mount on the Sovol Zero](renders/Sovol_Zero_Mount_Integration.png)

## Parts

| Part | Files | |
|---|---|---|
| Front plate | [STEP](Sovol_Zero_Mount_Front_Plate.step), [STL](Sovol_Zero_Mount_Front_Plate.stl) | Aluminum, 54.5 × 60.2 mm, 28 g. Holds the Nextruder, belt clamps and X switch. |
| Front plate, hex | [STEP](Sovol_Zero_Mount_Front_Plate_Hex.step), [STL](Sovol_Zero_Mount_Front_Plate_Hex.stl) | The same plate with four hexagonal holes, 25 g. Pick one of the two. |
| Top bridge | [STEP](Sovol_Zero_Mount_Top_Bridge.step), [STL](Sovol_Zero_Mount_Top_Bridge.stl) | Aluminum, 35.0 × 24.9 mm, 11 g. Sits on the rail block and holds the front plate and the PCB holder. |
| Bed spacer, 2 pcs | [STEP](Sovol_Zero_Bed_Spacer.step), [STL](Sovol_Zero_Bed_Spacer.stl) | Printed. |
| Fit test | [STEP](Sovol_Zero_Mount_Fit_Test.step), [STL](Sovol_Zero_Mount_Fit_Test.stl) | Both plates as one printed part, to check the fit before you cut metal. Too soft to print with, since the load cell needs a stiff mount. |

[MACHINING.md](MACHINING.md) describes how to cut the plates on a small CNC. There is also a [STEP with both plates side by side](Sovol_Zero_Mount_CNC_Nested.step) for that.

To look at how it all fits together, open the [mount assembly](Sovol_Zero_Mount_Assembly.step), the [raised bed](Sovol_Zero_Bed_Raise.step) (30 MB) or the [complete toolhead](Sovol_Zero_Mount_Integration.step) (88 MB).

| Front plate | Front plate, hex | Top bridge |
| :---: | :---: | :---: |
| ![Front plate](renders/Sovol_Zero_Mount_Front_Plate.png) | ![Front plate with hexagonal holes](renders/Sovol_Zero_Mount_Front_Plate_Hex.png) | ![Top bridge](renders/Sovol_Zero_Mount_Top_Bridge.png) |

## Screws

| | |
|---|---|
| 3× M3 standoffs, 10 mm body, 6 mm stud, 5.5 mm hex | Front plate to Nextruder |
| 4× M3x8 low head, DIN 7984 | Front plate to top bridge |
| 4× M3x8 countersunk, ISO 10642 | Top bridge to rail block |
| 2× M3x25 and 1× M3x12 low head | Nextruder to standoffs. The upper right M3x25 becomes M3x30 with the [part cooling shroud](../part_cooling/README.md). |
| 2× M3x10 | Stock X switch. For a small microswitch: 2× M2x12 and nuts. |
| 1× M3x6 countersunk, ISO 10642 | PCB holder to top bridge |
| 8× M3x20 | Bed spacers, instead of the stock M3x10 |
| 1× zip tie, 2.5 mm wide | X switch cable, through the two holes at the left side of the front plate |

The belt clamps use their stock M3x12 screws.

## Assembly

1. Screw the X switch and the three standoffs to the front of the front plate. The stock switch goes on turned around, with its stock mounting face against the plate and the plunger still to the left.
2. Screw the front plate to the top bridge.
3. Screw the top bridge to the rail block. No screw head may stick up above the plate, because the PCB holder sits on it.
4. Screw the belt clamps to the sides of the front plate.
5. Take the heatsink fan off the Nextruder. Fasten the Nextruder with the M3x12 in the middle hole, put the fan back, and add the two long screws through the fan.
6. Mount the [PCB holder](../pcb_holder/README.md) and the board.
7. Raise the bed, see below.

| Mount on the rail | X switch | Nextruder on the mount | Board at the back |
| :---: | :---: | :---: | :---: |
| [<img src="../../photos/sovol_zero_01_top_mount.jpg" alt="Mount on the X rail, from above" width="190">](../../photos/sovol_zero_01_top_mount.jpg) | [<img src="../../photos/sovol_zero_02_endstop_closeup.jpg" alt="Stock X switch on the front plate" width="190">](../../photos/sovol_zero_02_endstop_closeup.jpg) | [<img src="../../photos/sovol_zero_03_nextruder_installed.jpg" alt="Nextruder on the mount" width="190">](../../photos/sovol_zero_03_nextruder_installed.jpg) | [<img src="../../photos/pcb_03_installed_rear_powered.jpg" alt="v1 board wired and powered, from the back" width="190">](../../photos/pcb_03_installed_rear_powered.jpg) |

### Raising the bed

Print two spacers in ASA, PC or PETG-CF, solid or with 6 perimeters. Print them upside down, with the recess up and without supports.

Unscrew the bed support plate from the Z sliders on both sides, 4 screws per side, and lift it. Slide one spacer in on each side with the recess outward, so that the lead screw goes through the slot. Screw the plate back with the M3x20.

![Spacer under the bed support plate, left side](renders/Sovol_Zero_Bed_Raise.png)

## Compared to stock

The nozzle is 10.4 mm further left, 9.4 mm higher and 4.8 mm further back, so check your endstop positions and travel limits. The config for this printer is in [sovol_zero.md](../../config/sovol_zero.md).

Input shaper on my printer, measured with an ADXL345:

| | Shaper | Suggested max acceleration |
|---|---|---|
| X | `mzv`, 63.8 Hz | about 11,900 mm/s² |
| Y | `2hump_ei`, 76.0 Hz | about 6,600 mm/s² |

Measure your own. In the slicer I stay at 4,500–5,500 mm/s² for outer walls and 6,000–6,500 mm/s² for inner walls. Probe results are in the [config guide](../../config/README.md#load-cell).
