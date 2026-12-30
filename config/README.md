# Firmware and Klipper / Kalico configuration (`klipper-nextruder v1 / v2`)

Build settings for **Katapult** and **Klipper / Kalico**, how to flash them, and the config files below. Firmware and MCU pin assignments are 100% identical between `v1` and `v2`.

| File | Use it for |
|---|---|
| [toolhead.cfg](toolhead.cfg) | All pins, sensors, heater, fans and the load cell. Needed on every printer. |
| [nextruder_filament.cfg](nextruder_filament.cfg) | Optional: guided filament load, unload and change, as on a Prusa. Any printer. See [section 6](#6-filament-macros). |
| [sovol_zero.cfg](sovol_zero.cfg) | Optional: print start/end, nozzle cleaning and automatic pressure advance for the Sovol Zero. A starting point for other printers. See [section 7](#7-sovol-zero-print-macros). |

## Firmware-relevant hardware

| | Pin(s) | Notes |
|---|---|---|
| MCU | `STM32G0B1CCU7` | 256 KiB flash, 144 KiB RAM |
| Crystal | `PF0` / `PF1` | **12 MHz** |
| CAN (`FDCAN2`) | `PB0` RX, `PB1` TX | 120 Ω termination bridged by default (`JP1` solder jumper: cut it if the toolhead is not at the end of the bus) |
| USB (DFU / bench) | `PA11` D−, `PA12` D+ | USB-C on the top edge. USB alone powers the MCU, so 24 V is not needed to flash |
| `BOOT` button | `PA14-BOOT0` (shared with `SWCLK`) | Pulls `BOOT0` high while held |
| `RESET` button | `NRST` | |
| Status LED (`D6`) | `PC13` | Active high (dim white, top edge; `D9` red LED shows heater active) |
| SWD (`J9`) | `PA13`, `PA14`, `NRST` | 1.27 mm 1×5 header (`1:3V3 2:DIO 3:CLK 4:RST 5:GND`) |
| X endstop (`J10`) | `PB2` | JST-XH 3-pin (`1:+3V3 2:GND 3:SIGNAL`); on-board `10 kΩ` pull-up (`R12`) + `100 nF` debounce (`C31`). 2-pin switch: use **Pin 2 + Pin 3** (leave Pin 1 empty) |
| Spare GPIO (`J13`) | `PB10`, `PB11`, `PB8` | 6-pin JST-XH `2.50 mm` header on `v2` (`1.27 mm` 1×6 on `v1`; pinout identical: `1:+5V 2:+3V3 3:GND 4:PB10 5:PB11 6:PB8`; I2C2 on `PB10`/`PB11`) |

## 1. Katapult

On the printer host:

```bash
cd ~
git clone https://github.com/Arksine/katapult
cd ~/katapult
make menuconfig
```

- **Micro-controller Architecture:** `STMicroelectronics STM32`
- **Processor model:** `STM32G0B1`
- **Build Katapult deployment application:** `Do not build`
- **Clock Reference:** `12 MHz crystal`
- **Communication interface:** `CAN bus (on PB0/PB1)`
- **Application start offset:** `8KiB offset`
- **CAN bus speed:** `1000000` *(must match the host `can0` bitrate)*
- **Support bootloader entry on rapid double click of reset button:** `[*]` *(double-tap `RESET` to enter Katapult)*
- **Enable bootloader entry on button (or gpio) state:** `[ ]`
- **Enable Status LED:** `[*]`, **Status LED GPIO Pin:** `PC13`

```bash
make clean
make -j4
```

### Flash Katapult over USB DFU

1. Connect the board to the host with a USB-C cable (no 24 V needed).
2. Enter the STM32 ROM bootloader: hold `BOOT`, tap `RESET`, release `BOOT`. A blank chip from the factory starts in the ROM bootloader on its own.
3. Check that it shows up:
   ```bash
   lsusb
   # 0483:df11 STMicroelectronics STM Device in DFU Mode
   ```
4. Flash:
   ```bash
   sudo dfu-util -a 0 -D ~/katapult/out/katapult.bin --dfuse-address 0x08000000:force:mass-erase -d 0483:df11
   ```
5. Unplug USB, connect 24 V + CAN. The status LED blinks while Katapult waits for firmware.
6. Read the CAN UUID:
   ```bash
   python3 ~/katapult/scripts/flashtool.py -i can0 -q
   ```

**`BOOT` after the first flash:** the STM32G0 ignores the `BOOT0` pin unless the option bit `nBOOT_SEL` is `0` (factory default `1`); the blank-chip check only applies while the flash is empty. Katapult (double-tap `RESET`, or CAN) and SWD cover normal use. For `BOOT` + `RESET` to keep working, clear `nBOOT_SEL` once while the board is in DFU mode, for example with STM32CubeProgrammer: `STM32_Programmer_CLI -c port=usb1 -ob nBOOT_SEL=0`.

## 2. Klipper / Kalico

```bash
cd ~/klipper
make menuconfig
```

- **Enable extra low-level configuration options:** `[*]`
- **Micro-controller Architecture:** `STMicroelectronics STM32`
- **Processor model:** `STM32G0B1`
- **Bootloader offset:** `8KiB bootloader`
- **Clock Reference:** `12 MHz crystal`
- **Communication interface:** `CAN bus (on PB0/PB1)`
- **CAN bus speed:** `1000000`
- **GPIO pins to set at micro-controller startup:** leave empty (the heater and fan outputs have hardware pull-downs)

For USB instead of CAN, choose `USB (on PA11/PA12)` as the communication interface.

```bash
make clean
make -j4
python3 ~/katapult/scripts/flashtool.py -i can0 -u <CANBUS_UUID> -f ~/klipper/out/klipper.bin
```

Later updates use the same `flashtool.py` command: it asks the running Klipper to jump to Katapult over CAN.

## 3. Printer configuration

1. Copy [toolhead.cfg](toolhead.cfg) to `printer_data/config/`.
2. Replace `REPLACE_WITH_CANBUS_UUID` with the UUID from step 1.
3. Add `[include toolhead.cfg]` to `printer.cfg`. The optional macro files ([section 6](#6-filament-macros) and [7](#7-sovol-zero-print-macros)) are included below it.
4. Before heating or homing:
   - `extruder`, `heatbreak` and `nextruder_pcb` read room temperature. The pull-ups are 1 kΩ (hotend) and 10 kΩ (heatbreak, board), not Klipper's 4.7 kΩ default, and `toolhead.cfg` sets them.
   - `DUMP_TMC STEPPER=extruder` answers (UART on `PA15`).
   - Both fans spin and report RPM.
   - `QUERY_FILAMENT_SENSOR SENSOR=nextruder_filament` changes with filament in and out.
   - `QUERY_ENDSTOPS` reads `open` when the X switch is idle and `TRIGGERED` when pressed (add or remove `!` on `endstop_pin: nextruder:PB2` if inverted; no `^` pull-up needed).
   - `PID_CALIBRATE HEATER=extruder TARGET=<print temp>`, then calibrate `rotation_distance`.
   - Load cell: `LOAD_CELL_CALIBRATE` before using it as a probe.

## 4. Adaptive hotend fan (heatbreak thermistor)

By default, [toolhead.cfg](toolhead.cfg) runs the heatsink fan as a standard `[heater_fan hotend_fan]` (100% whenever the nozzle is warm) and exposes the heatbreak NTC separately as `[temperature_sensor heatbreak]` with `max_temp: 80` as a heat-creep / stalled-fan cutoff.

For quieter operation — matching how Prusa controls the Nextruder heatsink fan on the MK4 and Core One — comment out `[temperature_sensor heatbreak]` and `[heater_fan hotend_fan]` and uncomment the `[temperature_fan hotend_fan]` block instead. Driven directly by the heatbreak thermistor (`nextruder:PA1`, targeting `~36–40 °C`), the fan stays quiet during cool PLA prints, automatically ramps up to 100% inside a hot ABS/ASA chamber, and still shuts down the printer via `max_temp: 80` if airflow is lost.

## 5. Load cell (`CS1237`) calibration & expected baseline

The Prusa Nextruder's machined aluminum heatsink is significantly stiffer than a typical bending-beam load cell, which affects calibration and sets expectations for probing performance:

- **Calibration load:** at `gain: 128` (`CS1237` maximum), typical sensitivity is **`~80–81 counts/gram`** (effective full-scale capacity `~100 kg`). Klipper/Kalico's `LOAD_CELL_CALIBRATE` requires at least a `1%` full-scale span between `TARE` and `CALIBRATE GRAMS=...`, so apply roughly **`1,200–1,500 g`** (e.g., press the cold nozzle gently onto a digital kitchen scale sitting on the bed). The `WARNING: Load cell capacity is more than 25Kg!` message is expected for this heatsink and can be ignored.
- **Expected signal quality (`LOAD_CELL_DIAGNOSTIC` at `640 Hz`, `gain: 128`, `reference_output: False`):**
  - Measured rate `~627 SPS`, `0` saturated samples.
  - Peak-to-peak noise around **`0.009%`** of full scale (`~9 g` p-p / `~1.5 g` RMS).
- **Achievable Z-probe repeatability (`PROBE_ACCURACY`):** on the rigid 5 mm 6061 aluminum Sovol Zero mount (`speed: 2.0`, `lift_speed: 5.0`, `trigger_force: 75 g`, `10` samples), measured repeatability was **`0.0028 mm` total range** (`0.00084 mm` standard deviation, `0.00064 mm` average delta). This makes direct nozzle-tap homing and meshing viable without a separate probe, provided the mount is rigid and the nozzle is clean (`~150–160 °C` when probing hot).

## 6. Filament macros

[nextruder_filament.cfg](nextruder_filament.cfg) recreates the filament handling of Prusa's own firmware with on-screen dialogs in KlipperScreen, Mainsail and Fluidd. Distances, speeds and the tip-shaping (ramming) moves are taken from [Prusa-Firmware-Buddy](https://github.com/prusa3d/Prusa-Firmware-Buddy) for the Nextruder. It works on any printer, with Klipper or Kalico.

> **Status:** tested in simulation together with the stock `mainsail.cfg` macros, and loads in both Klipper and Kalico. Not yet verified on a printer, so stay close the first few times.

| Command | What happens |
|---|---|
| Insert filament | When not printing, the extruder pulls the filament in, then asks for the material, heats, loads, purges and asks "Is color correct?" (**Yes** / **Purge more** / **Eject**). |
| `LOAD_FILAMENT` | Asks for the material, preheats and asks you to push the filament in. Continues by itself when the sensor sees it. |
| `UNLOAD_FILAMENT` | Heats, shapes the tip, ejects, and asks you to remove the filament. |
| `CHANGE_FILAMENT` | Unloads, asks for the new material, then loads it. |
| `M600` | During a print: pauses, unloads, loads, then offers **Yes, resume**. |
| Filament runs out | Pauses and asks for new filament, which pushes the leftover piece out through the nozzle. |

Good to know:

- When you change material, the nozzle first heats to the hotter of the two (PETG to PLA loads at 255 °C, then drops to 220 °C), so that the old material melts.
- A paused print keeps its own nozzle temperature and doesn't ask for a material.
- If a dialog is left unanswered for 5 minutes, the nozzle turns off. During a paused print, `[idle_timeout]` takes care of that.
- If X/Y aren't homed they are homed first. Z is never homed, because a finished print may be on the bed.

### Setup

1. Copy `nextruder_filament.cfg` to `printer_data/config/`.
2. Add this to `printer.cfg`, with a park position where purged filament can fall freely:

   ```ini
   [include toolhead.cfg]
   [include nextruder_filament.cfg]

   [gcode_macro _FILAMENT]
   variable_park_x: 5.0        # The default, X-14 Y16.8, is off the bed on a Sovol Zero
   variable_park_y: 5.0

   [save_variables]            # Remembers the loaded material. Skip if you already have this section
   filename: ~/printer_data/config/saved_variables.cfg
   ```

3. Make sure you have `[virtual_sdcard]` and the `PAUSE`, `RESUME` and `CANCEL_PRINT` macros. Including `mainsail.cfg` or `fluidd.cfg` covers this.
4. Remove or rename any `LOAD_FILAMENT`, `UNLOAD_FILAMENT` and `M600` macros of your own. The one included last wins.
5. In your own print start macro, add `_FILAMENT_DERETRACT` after the `M109` that heats the nozzle to print temperature. After a load the filament is pulled back 8 mm so that it doesn't ooze, and this pushes it forward again. `START_PRINT` in [sovol_zero.cfg](sovol_zero.cfg) already does this.
6. `RESTART`, then test with a clear bed: unload, insert filament and press **Cancel**, and then a full load.

The first time, `UNLOAD_FILAMENT` asks for the material because nothing is remembered yet.

### Settings

Every `variable_` in the *Settings* part of the file can be overridden in `printer.cfg`, in the same `[gcode_macro _FILAMENT]` section as the park position. Then you can update the file without losing your changes. The most useful ones:

| Setting | Default | |
|---|---|---|
| `variable_materials` | `{'PLA': 220, 'PETG': 255, 'ASA': 260, 'FLEX': 230}` | The buttons, and their nozzle temperatures. Upper-case names. |
| `variable_slow_materials` | `['FLEX']` | Loaded at half speed, and unloaded without ramming. |
| `variable_purge_distance` | `40` | Millimeters per purge. Use `80` for a high-flow nozzle, like Prusa. |
| `variable_retract_distance` | `1` | Retract after purging. Match what your `RESUME` primes. |
| `variable_pull_back_distance` | `8` | Pull-back after you answer **Yes** to "Is color correct?", except for flexible filament. `0` turns it off. |
| `variable_timeout` | `300` | Seconds before an unanswered dialog turns the nozzle off. |

### Recommended with `mainsail.cfg` or `fluidd.cfg`

Klipper's default `[idle_timeout]` also turns the motors off, after 10 minutes, and a paused print can't continue after that. This gives you time to change filament, and stops `RESUME` when there is none:

```ini
[gcode_macro _CLIENT_VARIABLE]
variable_idle_timeout: 7200
variable_runout_sensor: "filament_switch_sensor nextruder_filament"
gcode:
```

If you already have this section, add the two variables to it.

### KlipperScreen button

**Load** and **Unload** on KlipperScreen's Extrude panel use these macros automatically. To also get a **Change filament** button in the main menu, and in the print menu while paused, add this at the top of `KlipperScreen.conf` and restart KlipperScreen:

```ini
[menu __main change_filament]
name: Change filament
icon: filament
method: printer.gcode.script
params: {"script": "CHANGE_FILAMENT"}

[menu __print change_filament]
name: Change filament
icon: filament
method: printer.gcode.script
params: {"script": "CHANGE_FILAMENT"}
enable: {{ printer.pause_resume.is_paused }}
```

### Second sensor at the tube inlet (optional)

The Nextruder's own sensor only reacts when the last piece of filament is already inside the extruder. A second sensor where the filament enters the tube notices an empty spool earlier, and lets you choose between changing filament and using up what is left in the tube:

```ini
[filament_switch_sensor filament_inlet]
switch_pin: REPLACE_WITH_PIN
pause_on_runout: False
runout_gcode:
    _FILAMENT_SPOOL_EMPTY

[gcode_macro _FILAMENT]
variable_inlet_sensor: 'filament_switch_sensor filament_inlet'
```

With `variable_inlet_sensor` set, autoload only starts when both sensors see filament.

## 7. Sovol Zero print macros

[sovol_zero.cfg](sovol_zero.cfg) has the print macros for a Sovol Zero with the mount and bed spacers from this repository. For other printers, use it as an example of a print start for load-cell probing: the nozzle is the probe, so any plastic on it ends up in the Z offset.

| Macro | |
|---|---|
| `START_PRINT` | Checks that filament is loaded, heats the bed, scrubs the nozzle and cools it to 150 °C, homes Z and measures an adaptive bed mesh. Then heats up beside the bed, sets pressure advance and wipes once more. |
| `END_PRINT` | Heaters off, short retract, wipe, lift, and park at the back. |
| `CLEAN_NOZZLE` | Scrubs the nozzle on the wiper to the left of the bed. `QUICK=1` does a single swipe at the current temperature. |
| `AUTOPA_CALIBRATE` | Measures pressure advance with the load cell and stores it per material and temperature. |

Before the first print:

1. **Check the wiper position.** The values in `CLEAN_NOZZLE` were measured on one printer, and `wipe_z` is *below* the bed surface. Move there by hand first, then put your own values in `printer.cfg`:

   ```ini
   [include sovol_zero.cfg]

   [gcode_macro CLEAN_NOZZLE]
   variable_x_min: -9.2
   variable_x_max: -5.2
   variable_y_min: 1.8
   variable_y_max: 31.8
   variable_wipe_z: -0.9
   ```

2. **Check the X travel.** Parking uses X-14, so `[stepper_x]` needs a `position_min` below that. With the stock X switch on this mount, `position_endstop` and `position_min` are about `-17.2`.
3. **Add `[bed_mesh]` and `[exclude_object]`** if you don't have them. The adaptive mesh needs both.
4. **Set the start G-code** in OrcaSlicer (end G-code: `END_PRINT`):

   ```gcode
   START_PRINT EXTRUDER_TEMP=[nozzle_temperature_initial_layer] BED_TEMP=[bed_temperature_initial_layer_single] MATERIAL="[filament_type]" BRAND="[filament_vendor]"
   ```

**Pressure advance:** with [autopa](https://github.com/Johboh/autopa) (a fork of [G0BL1N/autopa](https://github.com/G0BL1N/autopa)) installed and `[autopa]` in `printer.cfg`, `START_PRINT` uses the stored value for the material and temperature, or measures it the first time. To set it from the slicer instead, add `PA=<value>`. Without autopa and without `PA=`, your configured `pressure_advance` is used.
