# Component review, v2

Why each part is on the board, for anyone who wants to change it or check it. You don't need this to order one, see the [hardware page](../README.md).

The starting point was the schematic of [can-loveboard](https://github.com/Johboh/can-loveboard) at commit `4164743`. JLCPCB charges a setup fee of about $3 for every different *Extended* part, but nothing for *Basic* and *Preferred* parts, so those are used where they are good enough. The v2 parts list has 32 Basic, 8 Preferred and 18 Extended lines, plus 4 for the through-hole connectors. Check the status and stock at JLCPCB before ordering.

## Changes from `v1` to `v2`

| Part | v1 | v2 | Why |
|---|---|---|---|
| `U5` | `LIS2DW12TR-MS` (`C50385411`, MSKSEMI) | STMicroelectronics **`LIS2DW12TR`** (`C189624`, Extended) | The MSKSEMI part has a different pinout and shorts `+3V3` to `GND`. Same footprint and wiring. Fixed in the v1 files too. |
| `TH1` | `NCP15WF104F03RC` 0402 (`C77130`) | Murata **`NCP18WF104J03RB`** 0603 (`C22682`, Extended) | Same curve, so the same Klipper config. The larger package is less likely to shift during soldering, as it did on v1. |
| `GND@F.Cu` pour | Solid connection to pads | Thermal relief (`0.20 mm` gap / `0.20 mm` spoke), with full connection kept on QFN exposed pads (`U4`, `U8`), high-current power pads, and THT GND pads | Both pads of small parts heat evenly, so they don't lift or shift. |
| `J13` | `1×6 1.27 mm` pin header (`C22438103`) | JST-XH **`B6B-XH-A`** 6-pin vertical (`2.50 mm` pitch, `C144397`, THT) | Same connector family as `J10` and `J11`, and easier to wire. `J9` and `J11` moved slightly; everything on the edges is where it was. |

## Changes from can-loveboard (v1 and v2)

| Part | can-loveboard | Here | JLCPCB type | Why |
|---|---|---|---|---|
| `FB1`–`FB13` | `BLM15AG121SN1D` 0402 (`C85812`) | `BLM18PG121SN1D` 0603 (`C14709`) | Extended → Basic | Same Murata 120 Ω @ 100 MHz family, upgraded to 2 A / 50 mΩ. |
| `C32` | 10 nF C0G 0603 (`C2894187`) | 2.2 nF C0G 0805 (`C28260`) | Extended → Basic | CS1237 differential anti-aliasing filter with 1 kΩ `R13`/`R14`. Keeps C0G (zero microphonics); corner ≈ 35 kHz, well above 1280 SPS and well below the modulator rate. |
| `C33`, `C34` | 1 nF C0G 0402 (`C113780`) | 100 pF C0G 0603 (`C14858`) | Extended → Basic | CS1237 common-mode caps; keeps diff/CM ratio = 22 (≥ 10) so mismatch does not convert to differential noise. |
| `C48` | 2.2 µF 25 V 0402 (`C159814`) | 2.2 µF 16 V X5R 0603 (`C23630`) | Extended → Basic | TMC2209 `5VOUT` cap; 16 V 0603 meets DC-bias margin on a 5 V node. |
| `D1` | `SMF26A` SOD-123F (no LCSC) | `SMBJ26CA` SMB (`C19077581`) | Extended → Preferred | **26 V bidirectional** 600 W TVS on the input side of reverse-polarity FET `Q1` (a unidirectional TVS conducts under −24 V reverse polarity and blows `F1`). |
| `Q7` | `AO3401A` 30 V P-FET (Basic) | `HL2309` 60 V 1.25 A P-FET (`C28646263`) | Basic → Preferred | 24 V aux fan high-side switch; 60 V Vds sits safely above the 42 V TVS clamp (pinout 1 G, 2 S, 3 D matches `AO3401A`). |
| `C21` | 4.7 µF 10 V 0402 (`C23733`) | 4.7 µF 16 V 0603 (`C19666`) | Basic | `+3V3` bulk cap with lower DC-bias loss. |
| `SW1`, `SW2` | `JP2` 2.54 mm THT jumper | 2× `TS-1187A-B-A-B` (`C318884`) tactile SMD | THT → Basic | `BOOT` (`SW1`, `SWCLK/BOOT0` via `R53` 1 kΩ to `+3V3`) + `RESET` (`SW2`, `NRST` to GND) for button-only DFU entry. |
| `U9` | `SRV05-4` (`C7420376`) | `SRV05-4-P-T7` (`C85364`) | Extended → Preferred | Same ProTek SRV05-4 pinout (D− on 1/6, D+ on 3/4, VBUS on 5, GND on 2). |
| `R15` / `R16`, `R17` | 4.7 kΩ (`C25900`) | `R15` 1 kΩ (`C11702`); `R16`, `R17` 10 kΩ (`C25744`) | Basic | Matches NTC working ranges: 1 kΩ gives ~4× finer ADC resolution on the hotend at 200–300 °C (~0.25 °C/LSB); 10 kΩ matches the 25–100 °C heatbreak and PCB NTCs. |
| `F1` | `0467005.NRHF` 5 A 0603 | Littelfuse `0458008.DR` 8 A 63 V 1206 (`C187562`) | Extended | Headroom for a 60 W hotend, the motor and the fans in a hot chamber. |
| `R11`, `R31` | 1 kΩ / 10 kΩ | `R11` 2 kΩ (`C4109`) on white `D6`; `R31` 100 kΩ (`C25741`) on red `D9` | Basic | Dimmer LEDs (~0.2 mA); both LEDs moved to the top edge. |
| `H2` *(new)* | 1× M3 (`H1`) | 2× M3 (`H1` centre, `H2` bottom-right beside `U5`) | Mech | Holds the board more firmly near the accelerometer. |

## Extended parts that stay

| Part | | Why |
|---|---|---|
| `U4` | `STM32G0B1CCU7` | MCU (FDCAN + USB, 105 °C grade). No Basic equivalent. |
| `U8` | `TMC2209-LA-T` | Extruder stepper driver. No Basic equivalent. |
| `U6` | `CS1237` | 24-bit load-cell ADC (Klipper `cs1237`). |
| `U5` | `LIS2DW12TR` (`C189624`) | SPI accelerometer. The only Preferred one, the MPU-6050, is I²C only. |
| `U3` | `TJA1051TK/3/1J` | Requires 3.3 V `VIO` and ±58 V bus-pin fault tolerance (24 V shares the umbilical). |
| `U1` | `LMR51430XFDDCR` | Synchronous 3 A buck for lower dissipation in an enclosed chamber. |
| `L1` | `SWPA4030S6R8MT` | Buck power inductor (no Basic/Preferred power inductors). |
| `Q1` | `ZD015PG-C` | Reverse-polarity P-FET (≥ 40 V, high current). |
| `Q2` | `WSD4070DN33` | Heater low-side N-FET (≥ 40 V, low Rds(on) for 60 W+ hotend). |
| `U10` | `SN74AHCT1G125DCKR` | 3.3 V → 5 V gate driver for `Q2`. |
| `U2` | `AP2112K-3.3TRG1` (`C51118`) | 3.3 V LDO with thermal/current margin into ~37 µF on `+3V3`. |
| `TH1` | `NCP18WF104J03RB` (`C22682`) | Board temperature. |
| `F1` | `0458008.DR` (`C187562`) | 8 A 63 V DC 1206 fuse. |
| `P1`, `J1`/`J12`, `J5`/`J6`/`J2`, `J4`/`J14` | Molex Micro-Fit `43650-0212`; right-angle CLIK-Mate `502585-0270` / `-0370` / `-0470` (`C563948` / `C277602` / `C724099`) | They have to fit the stock Nextruder cables. |
| `J8` | `TYPE-C-31-M-12` (`C165948`) | Right-angle top-edge USB-C for DFU/bench flashing (`R54`/`R55` 5.1 kΩ CC pull-downs, Basic `C25905`). |

## Through-hole connectors

`J7`, `J9`, `J10`, `J11` and `J13` are soldered by JLCPCB in the same order. Their pins stick out up to 1.8 mm on the bare side and fit into 2 mm pockets in the printed holder. Pinouts are on the [hardware page](../README.md#connectors).

EasyEDA's footprint for `J7` (`C19268030`) has pins 3 and 4 reversed. The board uses its own footprint, and `export_fab.py` only takes the placement offset from theirs.

## Notes

- **Split CAN termination (`C20`):** not fitted. To use it, fit 4.7 nF and change `R5` and `R6` to 60–62 Ω.
- **Extruder motor (`J4`):** pinout `1:A2, 2:A1, 3:B1, 4:B2` (coils swapped compared with stock, `toolhead.cfg` sets the direction).
- **Load cell (`U6`):** ratiometric `REFIN = VDD = EXC+ = +3V3_ANA`, `REFO` unconnected (`reference_output: False` in `toolhead.cfg`).
- **Filament sensor (`U7`):** the comparator threshold is 1.10 V (`R21` 20 kΩ, `R22` 10 kΩ). Its output is low without filament and high with filament, measured on v1, so `switch_pin: nextruder:PB12` needs no `!`.
