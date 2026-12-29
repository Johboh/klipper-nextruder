# Firmware and Klipper / Kalico configuration (`klipper-nextruder v1 / v2`)

Build settings for **Katapult** and **Klipper / Kalico**, how to flash them, and the toolhead config [toolhead.cfg](toolhead.cfg). Firmware and MCU pin assignments are 100% identical between `v1` and `v2`.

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
3. Add `[include toolhead.cfg]` to `printer.cfg`.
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
