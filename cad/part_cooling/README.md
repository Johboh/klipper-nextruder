# Part cooling

A one-piece shroud that holds a blower in front of the Nextruder and blows from all around the nozzle. It works on any printer.

| | 5015 | 5020 |
|---|---|---|
| Blower | 50 × 50 × 15 mm, as on the Prusa XL+ | 50 × 50 × 20 mm, the stock Core One blower |
| Files | [STL](Part_Cooling_5015.stl), [STEP](Part_Cooling_5015.step) | [STL](Part_Cooling_5020.stl), [STEP](Part_Cooling_5020.step) |
| On a Sovol Zero | Keeps the full travel | Loses 4.4 mm at the front, to clear the door |
| Weight in ASA | 8 g | 8 g |

I use the 5015. The part-cooling connector on the board (`J5`) gives 5 V, so get a 5 V blower. For a 24 V one, use `J11` and change `[fan]` in [toolhead.cfg](../../config/toolhead.cfg).

| 5015 | 5020 | Installed (5015) |
| :---: | :---: | :---: |
| ![5015 shroud on the Nextruder](renders/Part_Cooling_5015_Assembly.png) | ![5020 shroud on the Nextruder](renders/Part_Cooling_5020_Assembly.png) | [<img src="../../photos/sovol_zero_04_part_cooling_installed.jpg" alt="Printed 5015 shroud on the Nextruder" width="280">](../../photos/sovol_zero_04_part_cooling_installed.jpg) |

## Printing

- ASA, ABS, PC or PCCF. PLA and PETG will soften this close to the heater block.
- Flat on its bottom, no supports.
- 0.16–0.20 mm layers and 3 perimeters with a 0.4 mm nozzle, so that the thin duct walls come out solid.

## Screws

| | |
|---|---|
| 2× M3x20 | The two left corners of the heatsink fan, instead of the stock screws |
| 1× M3x30 | Upper right, instead of the M3x25 that holds the Nextruder to its mount |
| 2× M3x18 (5015) or M3x22 (5020) | Blower to shroud |
| 2× M3 square nuts, DIN 562 | Drop into the pockets at the blower ears |

## Design notes

- The heater block is turned 70° toward the rear right, so that the heater and thermistor wires run behind the heatsink. The shroud is open on that side.
- The blower sits 7 mm in front of the heatsink fan to leave room for its air.
- The gap to the heater block is 3.0 mm, or 1.5 mm with a silicone sock.
- The bottom of the shroud is 2.9 mm above the nozzle tip.

| 5015 | 5020 |
| :---: | :---: |
| ![5015 shroud](renders/Part_Cooling_5015.png) | ![5020 shroud](renders/Part_Cooling_5020.png) |
| ![Section through the 5015 ducts](renders/Part_Cooling_5015_Airflow.png) | ![Section through the 5020 ducts](renders/Part_Cooling_5020_Airflow.png) |
