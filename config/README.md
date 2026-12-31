# Firmware and config

How to flash the board and add it to your Klipper or Kalico config. It is the same for v1 and v2 of the board.

| File | |
|---|---|
| [toolhead.cfg](toolhead.cfg) | Pins, sensors, heater, fans and load cell. Everyone needs this one. |
| [nextruder_filament.cfg](nextruder_filament.cfg) | Optional: load, unload and change filament like on a Prusa, on any printer. See [Filament macros](filament_macros.md). |
| [sovol_zero.cfg](sovol_zero.cfg) | Example: print start and end for a Sovol Zero that uses the nozzle as the probe. See [Sovol Zero print macros](sovol_zero.md). |

## 1. Flash Katapult

Katapult is the bootloader. With it on the board, you can update Klipper over CAN later. On the printer host:

```bash
cd ~
git clone https://github.com/Arksine/katapult
cd ~/katapult
make menuconfig
```

| Setting | Value |
|---|---|
| Micro-controller Architecture | STMicroelectronics STM32 |
| Processor model | STM32G0B1 |
| Build Katapult deployment application | Do not build |
| Clock Reference | 12 MHz crystal |
| Communication interface | CAN bus (on PB0/PB1) |
| Application start offset | 8KiB offset |
| CAN bus speed | 1000000, or whatever your `can0` uses |
| Support bootloader entry on rapid double click of reset button | on |
| Enable bootloader entry on button (or gpio) state | off |
| Enable Status LED | on, pin `PC13` |

```bash
make clean
make -j4
```

Then flash it over USB:

1. Connect the board to the host with a USB-C cable. It doesn't need 24 V.
2. Hold `BOOT`, tap `RESET`, release `BOOT`. A new board does this by itself, because its flash is empty.
3. Run `lsusb` and look for `0483:df11 STMicroelectronics STM Device in DFU Mode`.
4. Flash:
   ```bash
   sudo dfu-util -a 0 -D ~/katapult/out/katapult.bin --dfuse-address 0x08000000:force:mass-erase -d 0483:df11
   ```
5. Unplug USB and connect 24 V and CAN. The status LED blinks while Katapult waits for Klipper.
6. Read the CAN UUID and write it down:
   ```bash
   python3 ~/katapult/scripts/flashtool.py -i can0 -q
   ```

From now on, double-tap `RESET` to get back into Katapult. The `BOOT` button stops working after the first flash, because the STM32G0 ignores it by default. You normally don't need it, but you can turn it back on while the board is in DFU mode: `STM32_Programmer_CLI -c port=usb1 -ob nBOOT_SEL=0`.

## 2. Flash Klipper or Kalico

```bash
cd ~/klipper
make menuconfig
```

| Setting | Value |
|---|---|
| Enable extra low-level configuration options | on |
| Micro-controller Architecture | STMicroelectronics STM32 |
| Processor model | STM32G0B1 |
| Bootloader offset | 8KiB bootloader |
| Clock Reference | 12 MHz crystal |
| Communication interface | CAN bus (on PB0/PB1), or USB (on PA11/PA12) |
| CAN bus speed | Same as for Katapult |

```bash
make clean
make -j4
python3 ~/katapult/scripts/flashtool.py -i can0 -u <CANBUS_UUID> -f ~/klipper/out/klipper.bin
```

Use the same command for later updates.

## 3. Add the toolhead to your config

1. Copy [toolhead.cfg](toolhead.cfg) to `printer_data/config/` and add `[include toolhead.cfg]` to `printer.cfg`.
2. Replace `REPLACE_WITH_CANBUS_UUID` with your UUID.
3. Remove what it replaces from your own config: the old extruder, fans, probe and filament sensor.
4. If you moved the X endstop to the toolhead, set `endstop_pin` in `[stepper_x]`. The wiring is explained at the end of `toolhead.cfg`.
5. On a v1 board without an accelerometer, comment out `[lis2dw]`.

Check these before you heat or home anything:

- `extruder`, `heatbreak` and `nextruder_pcb` show room temperature.
- `DUMP_TMC STEPPER=extruder` gives an answer.
- Both fans spin and report their speed.
- `QUERY_FILAMENT_SENSOR SENSOR=nextruder_filament` changes when you insert filament.
- `QUERY_ENDSTOPS` changes when you press the X switch.

Then calibrate:

- `PID_CALIBRATE HEATER=extruder TARGET=<print temperature>`
- `rotation_distance` of the extruder
- the load cell, see below

## Load cell

Do this before you home Z with the nozzle.

The heatsink of the Nextruder is much stiffer than a normal load cell, so it needs more weight to calibrate. In `LOAD_CELL_CALIBRATE`, push up on the nozzle with about 1200–1500 g. An easy way is to put a kitchen scale on the bed and press the cold nozzle onto it. With less, you get the error that the readings are "less than 1% different". The warning that the capacity is more than 25 kg is normal here.

This is what I get on a Sovol Zero with the aluminum mount, to compare with:

| | |
|---|---|
| `counts_per_gram` | about 80 |
| `LOAD_CELL_DIAGNOSTIC` | 627 samples per second, noise about 9 g peak to peak |
| `PROBE_ACCURACY`, 10 samples | range 0.0028 mm, standard deviation 0.0008 mm |

The nozzle has to be clean when it probes, since anything stuck to it ends up in your Z offset. When you probe hot, stay around 150 °C so that it doesn't ooze. [sovol_zero.cfg](sovol_zero.cfg) shows one way to do both.

The load cell can also measure pressure advance, with [autopa](https://github.com/Johboh/autopa) (my fork of [G0BL1N/autopa](https://github.com/G0BL1N/autopa) with a fix for negative ADC values). It isn't part of this config, so you have to set that up yourself.

## Quieter hotend fan

By default the heatsink fan runs at full speed whenever the nozzle is warm. Prusa controls it by the temperature of the heatbreak instead, which is much quieter with PLA and still gives full speed in a hot chamber.

To do the same, comment out `[temperature_sensor heatbreak]` and `[heater_fan hotend_fan]` in `toolhead.cfg`, and uncomment `[temperature_fan hotend_fan]`. Either way, the printer shuts down if the heatbreak goes above 80 °C.
