# Toolhead PCB Hardware

Custom 4-layer (`1.6 mm`, `58 × 63 mm`, double-stepped) toolhead PCB for the **Prusa Core One Nextruder**, designed in KiCad 10 for single-sided JLCPCB Economic PCBA (`F.Cu` faces the rear; bare `B.Cu` sits against the printed [PCB holder](../cad/pcb_holder/README.md)).

## Revisions

### [`v2/`](v2/) *(recommended)*

Production-ready revision incorporating all fixes from `v1` hardware bring-up. Mechanically and electrically drop-in compatible with `v1` (identical board outline, mounting holes, edge connectors, and firmware/Klipper pinout).

- Schematic PDF: [`v2/bom/klipper-nextruder_v2_schematic.pdf`](v2/bom/klipper-nextruder_v2_schematic.pdf)
- BOM & STEP: [`v2/bom/klipper-nextruder_v2_bom.csv`](v2/bom/klipper-nextruder_v2_bom.csv), [`v2/bom/klipper-nextruder_v2.step`](v2/bom/klipper-nextruder_v2.step)
- Component & DFM review: [`v2/component_review.md`](v2/component_review.md)
- JLCPCB fab/PCBA export script: [`v2/export_fab.py`](v2/export_fab.py) (writes gerbers, BOM, CPL, and `README_JLCPCB_ORDER.txt` to `v2/fab/`)

| `v2` Top (`F.Cu`, all parts, faces the rear) | `v2` Bottom (`B.Cu`, bare, faces the extruder motor) |
| :---: | :---: |
| ![Klipper Nextruder v2 Top](v2/bom/klipper-nextruder_v2_pcb_top.png) | ![Klipper Nextruder v2 Bottom](v2/bom/klipper-nextruder_v2_pcb_bottom.png) |

#### Changes from `v1` to `v2`

- **`U5` accelerometer fixed:** replaced the incompatible MSKSEMI `LIS2DW12TR-MS` (`C50385411`) with genuine STMicroelectronics **`LIS2DW12TR`** (`C189624`), eliminating the `v1` `+3V3` ↔ `GND` short.
- **`TH1` & reflow thermal relief:** upgraded PCB NTC `TH1` from `0402` to `0603` Murata **`NCP18WF104J03RB`** (`C22682`, same `100 kΩ` / `B=4250 K` curve) and switched `GND@F.Cu` to `0.20 mm` thermal relief spokes (keeping full copper connection on QFN exposed pads, power paths, and THT GND pads) to prevent `0402` tombstoning/skew.
- **`J13` (`AUX` GPIO / I²C) upgraded to 6-pin JST-XH (`B6B-XH-A`, `2.50 mm` pitch, `C144397`):** matches the JST-XH connector family used on `J10`/`J11` for easy off-the-shelf wiring (`J9` SWD stays `1×5 1.27 mm`). [`PCB_Holder_Plate`](../cad/pcb_holder/README.md) THT pockets are unioned to fit both `v2` and `v1` boards.

---

### [`v1/`](v1/) *(initial prototype, built & verified)*

- Initial prototype revision ordered from JLCPCB (Economic 4-layer PCBA with `0.30 / 0.50 mm` vias and 3×3 clear-paste thermal via arrays on `U4` and `U8`).
- Schematic PDF: [`v1/bom/klipper-nextruder_v1_schematic.pdf`](v1/bom/klipper-nextruder_v1_schematic.pdf)
- BOM & STEP: [`v1/bom/klipper-nextruder_v1_bom.csv`](v1/bom/klipper-nextruder_v1_bom.csv), [`v1/bom/klipper-nextruder_v1.step`](v1/bom/klipper-nextruder_v1.step)
- Component & DFM review: [`v1/component_review.md`](v1/component_review.md)
- JLCPCB fab/PCBA export script: [`v1/export_fab.py`](v1/export_fab.py)

<details>
<summary><code>v1</code> 3D renders</summary>

| `v1` Top (`F.Cu`, all parts, faces the rear) | `v1` Bottom (`B.Cu`, bare, faces the extruder motor) |
| :---: | :---: |
| ![Klipper Nextruder v1 Top](v1/bom/klipper-nextruder_v1_pcb_top.png) | ![Klipper Nextruder v1 Bottom](v1/bom/klipper-nextruder_v1_pcb_bottom.png) |

</details>

### Assembled `v1` photos

| Mounted in printed holder (rear) | Top edge & inlet bracket | Wired & powered on Sovol Zero |
| :---: | :---: | :---: |
| [<img src="../photos/pcb_02_holder_mounted.jpg" alt="Klipper Nextruder v1 PCB mounted in printed holder plate" width="220">](../photos/pcb_02_holder_mounted.jpg) | [<img src="../photos/pcb_01_holder_top_view.jpg" alt="Top edge view of v1 PCB in printed holder and inlet bracket" width="220">](../photos/pcb_01_holder_top_view.jpg) | [<img src="../photos/pcb_03_installed_rear_powered.jpg" alt="Powered Klipper Nextruder v1 PCB wired on Sovol Zero rear" width="220">](../photos/pcb_03_installed_rear_powered.jpg) |

*Bring-up notes (`v1`, after removing `U5` per errata below): CAN at `1 Mbps` (`64 MHz` MCU), all power rails, `TMC2209` UART, fans, thermistors, filament sensor, X endstop, and `CS1237` load-cell front-end (`~627 SPS`, `0.009%` full-scale p-p noise, `0.0028 mm` range / `0.00084 mm` std dev on 10-sample `PROBE_ACCURACY`) verified on hardware.*

## Key specs (`v2` / `v1`)

| Subsystem | Part(s) | Notes |
|---|---|---|
| MCU | `STM32G0B1CCU7` (`U4`) | 12 MHz crystal (`Y1`), `BOOT` (`SW1`) + `RESET` (`SW2`), `1×5` `1.27 mm` SWD (`J9`), USB-C (`J8`) |
| Stepper | `TMC2209-LA-T` (`U8`) | UART on `PA15`, `0.100 Ω` sense (`R27`/`R28`), right-angle CLIK-Mate `J4` |
| CAN + 24 V | `TJA1051TK/3/1J` (`U3`), `XT30PW(2+2)` (`J7`) | `8 A` fuse (`F1`), bidirectional TVS (`D1`), reverse-polarity P-FET (`Q1`), bridged `120 Ω` jumper (`JP1`) |
| Power rails | `LMR51430` (`U1`, 5 V) + `AP2112K-3.3` (`U2`, 3.3 V) | USB-C powers `3.3 V` + MCU for DFU flashing without 24 V |
| Load cell & IMU | `CS1237` (`U6`, 640/1280 Hz), `LIS2DW12TR` (`U5`, SPI1) | Ratiometric `+3V3_ANA` bridge (`J14`), C0G differential/CM filtering (`C32`–`C34`); genuine ST `C189624` in `v2` |
| Heater, fans & sensors | `WSD4070DN33` (`Q2`) + `SN74AHCT1G125` (`U10`), `LMV321` (`U7`) | `1 kΩ` hotend NTC pull-up (`R15`), `10 kΩ` heatbreak/PCB NTC pull-ups (`R16`/`R17`), `5 V` print/heatsink fans (`J5`/`J6`), `24 V` aux fan (`J11`), X endstop (`J10`), spare `1×6` GPIO/I²C (`J13`: 6-pin JST-XH on `v2`, `1.27 mm` on `v1`) |

---

## v1 known issues & errata

Faults found on the first `v1` JLCPCB PCBA prototype boards (**all resolved in [`v2/`](v2/)**):

1. **`U5` (`C50385411`, `MSKSEMI LIS2DW12TR-MS`) wrong pinout — shorts `+3V3` to `GND`:**
   - Despite its `LIS2DW12TR-MS` part number, MSKSEMI `C50385411` is neither pin- nor register-compatible with STMicroelectronics `LIS2DW12TR` (`WHO_AM_I = 0x11` instead of `0x44`; pins 8 and 9 are internally tied `GNDIO`/`GND`, which directly shorts `+3V3` on pad 9 to `GND` on pad 8 on the `v1` PCB, and SPI pins are scrambled).
   - **Fix on `v1` boards:** desolder `U5` with hot air to clear the `+3V3` ↔ `GND` short (verified: `+3V3` ↔ `GND` rises cleanly into the kΩ range). The `v1` footprint and wiring are already correct for a genuine **STMicroelectronics `LIS2DW12TR`** (LCSC **`C189624`**), which drops straight onto the `U5` pads; otherwise comment out `[lis2dw]` in [`config/toolhead.cfg`](../config/toolhead.cfg). **Fixed in `v2`.**
2. **`TH1` (`100 kΩ` 0402 PCB NTC) reflow skew on 1 of 2 assembled boards:**
   - Seen in JLCPCB's PCBA X-ray report (`1.jpg`): `TH1` (beside `J9` Pin 1) skewed ~45° off its bottom pad due to `0402` thermal imbalance (one pad tied next to a `GND` plane via vs. a thin signal trace on the other).
   - **Fix on `v1` boards:** visually check `TH1` beside `J9` and reflow back onto its pads if skewed (otherwise `[temperature_sensor nextruder_pcb]` reads open-circuit). **Fixed in `v2`** (`0603` `C22682` + `GND@F.Cu` thermal relief).
