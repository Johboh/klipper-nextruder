# Klipper Nextruder

Run a Prusa (Core One/L, XL) Nextruder on a Klipper or Kalico printer.

This repository has a toolhead board, printed parts, and the config to go with them. The stock Nextruder cables plug straight into the board, and the board connects to the printer over CAN or USB. With this, you get a toolhead with a load cell, filament sensor and heatbreak temperature sensor. This gives you Z probe using the nozzle (in my case, probe accurancy gave a range of 0.0028 mm, with standard deviation 0.0008 mm), auto Pressure Advance and adaptive hotend fan cooling. Using the nextruder also gives you are very good starting point for filmament profiles as you can use the one provided by PrusaSlicer for Core One.

It isn't tied to one printer, but you need a mount that fits yours. A complete mount for the **Sovol Zero** is included as an example, and that is the printer I run it on.

<p align="center">
  <a href="photos/sovol_zero_06_first_print.jpg">
    <img src="photos/sovol_zero_06_first_print.jpg" alt="Core One Nextruder printing PETG on a Sovol Zero" width="460">
  </a>
</p>

## Status

| Part | State |
|---|---|
| Board v1 | Running on my printer, with the accelerometer removed because my boards came with the wrong part. That is fixed in the files, so it is fine to order. See [which version to order](hardware/README.md#which-version). |
| Board v2 | v1 with its problems fixed. Ready to order, but **not built or tested yet**. |
| PCB holder, 5015 part cooling, Sovol Zero mount and bed spacers | Installed and in use. |
| Toolhead config and load cell probing | In use with autopa. |
| Filament macros | The one provided here are simplified. On the printer itself I'm running with "Prusa" routines, as in, same loading/unloading process as if it would be a Prusa Core One. |

If you build one, please open an issue and tell me how it went.

## Building one

1. Get a Core One/L/XL Nextruder.
2. Order the board: [hardware/](hardware/README.md).
3. Print the [PCB holder](cad/pcb_holder/README.md) and a [part-cooling shroud](cad/part_cooling/README.md) (5015 or 5020 blower).
4. Make the mount. For a Sovol Zero, use [the one here](cad/sovol_zero/README.md). For another printer, see [what a mount has to provide](cad/README.md#making-a-mount-for-your-printer).
5. Bring 24 V and CAN to the toolhead with an XT30(2+2) cable. The printer host needs a CAN interface, unless you use USB for data.
6. Flash the board and set up the config: [config/](config/README.md).
7. Optional: add the [filament macros](config/filament_macros.md), and take what you need from the [Sovol Zero print macros](config/sovol_zero.md).

## Photos

| First print (video) | Finished toolhead | Rear, wired up | Board in its holder | Milling the mount | Desoldered accelerometer. very smol |
| :---: | :---: | :---: | :---: | :---: | :---: |
| [<img src="photos/sovol_zero_first_print_thumb.jpg" alt="Video of the first print" width="135">](photos/sovol_zero_first_print.mp4) | [<img src="photos/sovol_zero_05_complete_front.jpg" alt="Finished toolhead from the front" width="135">](photos/sovol_zero_05_complete_front.jpg) | [<img src="photos/pcb_03_installed_rear_powered.jpg" alt="Board wired and powered, seen from the rear" width="135">](photos/pcb_03_installed_rear_powered.jpg) | [<img src="photos/pcb_02_holder_mounted.jpg" alt="v1 board in the printed holder" width="135">](photos/pcb_02_holder_mounted.jpg) | [<img src="photos/cnc_01_op1_nested.jpg" alt="Aluminum plates on a Makera Z1" width="135">](photos/cnc_01_op1_nested.jpg) | [<img src="photos/pcb_04_desoldered_accelerometer.jpg" alt="Desoldered accelerometer. very smol" width="135">](photos/pcb_04_desoldered_accelerometer.jpg) |

There are more in [photos/](photos/).

## To do

- Build and test a v2 board.
- Design a cover for the back of the board.

## AI disclaimer
AI has been used for some parts of this project, including but not limited to the [part cooling airflow analysis](cad/part_cooling/renders/Part_Cooling_5015_Airflow.png) as well as creating the travel and other analysis scripts, some documentation, creating the [Machining steps](cad/sovol_zero/MACHINING.md) steps based on actual Makera Studio project files (not attached, can provide if needed), re-implementing Prusas filament loading/unloading proceedure for klipper, and BOM files analysis before ordering assembled PCB (but still used a wrong part number, see [hardware](hardware/)...)

## Credits and license

The board started as [can-loveboard](https://github.com/Johboh/can-loveboard). The filament macros follow [Prusa-Firmware-Buddy](https://github.com/prusa3d/Prusa-Firmware-Buddy).

The Nextruder models come from [Prusa](https://www.prusa3d.com/page/open-source-at-prusa-research_236812/) and the Sovol Zero models from [Sovol](https://github.com/Sovol3d/SOVOL-ZERO). They have their own terms, see [cad/references/](cad/references/README.md).

| | License |
|---|---|
| Board, [hardware/](hardware/) | [CERN-OHL-W v2](hardware/LICENSE) |
| Printed and machined parts, [cad/](cad/) | [CERN-OHL-W v2](cad/LICENSE), except the Prusa and Sovol models |
| Config, [config/](config/) | [MIT](config/LICENSE) |
| Photos and video, [photos/](photos/) | [CC BY 4.0](photos/LICENSE) |

This is a hobby project, not affiliated with Prusa Research or Sovol.
