# v1 Component Review (JLCPCB Basic/Preferred pass)

Baseline: can-loveboard schematic at `4164743`, imported unchanged (ERC 0 violations, netlist identical: 168 components, 123 nets).

**Status: applied 2026-12-05** (everything below except removing `TH1`, which is kept). A second review pass the same day changed `D1` to a bidirectional TVS and reverted `U2` to the baseline `AP2112K-3.3` (see the rows below). After the changes: ERC 0 errors / 0 warnings. A netlist diff against the baseline shows only the listed value/footprint/part changes, `JP2` replaced by `SW1`, and the new `SW2`. During placement (same day), `J8` became a USB-C receptacle with `R54`/`R55` CC pull-downs, and `JP1` became a bridged solder jumper. To make every connector reachable from the front or from above, `J4`/`J14` became vertical `502584-0470` (`C293595`), `J2` became vertical `502584-0360` (same line as `J5`/`J6`), and `J7` became the right-angle `XT30PW(2+2)-M.G.B` (`C19268030`). ERC is still 0. BOM: [`bom/klipper-nextruder_v1_bom.csv`](bom/klipper-nextruder_v1_bom.csv). Schematic: [`bom/klipper-nextruder_v1_schematic.pdf`](bom/klipper-nextruder_v1_schematic.pdf).

JLCPCB Economic PCBA charges a feeder setup fee (~$3) for every unique **Extended** line, **per order**. Basic and Preferred lines carry no fee. The baseline has **23 Extended lines** (one, `D1`, without an LCSC number).

Part status source: [CDFER jlcpcb-parts-database](https://github.com/CDFER/jlcpcb-parts-database) Basic/Preferred export (fetched 2026-11-20) and [jlcsearch](https://jlcsearch.tscircuit.com). Re-check Basic/Preferred status and stock on jlcpcb.com before ordering.

## Proposed changes

| Ref(s) | Now | Proposed | Type now → new | Electrical rationale |
|---|---|---|---|---|
| `FB1`–`FB13` | `BLM15AG121SN1D` 0402 (`C85812`) | `BLM18PG121SN1D` 0603 (`C14709`) | Ext → **Basic** | Same Murata 120 Ω @ 100 MHz family, 2 A / 50 mΩ (better than 0402). Larger board takes 0603. |
| `C32` | 10 nF C0G 0603 (`C2894187`) | 2.2 nF C0G 0805 (`C28260`) | Ext → **Basic** | CS1237 anti-aliasing filter with 1 kΩ series `R13`/`R14`. Keeps C0G (no X7R microphonics on a vibrating toolhead). Differential corner ≈ 35 kHz instead of 7.6 kHz: still far below the sigma-delta modulator rate and far above the 1280 SPS output rate. |
| `C33`, `C34` | 1 nF C0G 0402 (`C113780`) | 100 pF C0G 0603 (`C14858`) | Ext → **Basic** | Common-mode caps. Keeps the differential/common-mode ratio ≥ 10 (2.2 nF / 100 pF = 22), so common-mode cap mismatch does not convert to a differential error. |
| `C48` | 2.2 µF 25 V 0402 (`C159814`) | 2.2 µF 16 V X5R 0603 (`C23630`) | Ext → **Basic** | TMC2209 `5VOUT` cap. Same value. 16 V 0603 meets the DC-bias rule (≥ 16 V) on a 5 V node. |
| `D1` | `SMF26A` SOD-123F (no LCSC) | `SMBJ26CA` SMB (`C19077581`) | Ext → **Preferred** | **26 V** standoff: 24 V PSUs are often trimmed up to ~25 V, so a 24 V standoff would leak, while 28 V raises the clamp from 42.1 V to 45.4 V for no benefit. **Bidirectional** because `D1` sits on the input side of the reverse-polarity FET `Q1`: a unidirectional TVS there conducts on a reversed 24 V supply and blows the soldered `F1` (this bug was also in the baseline). The bidirectional part stays off at −24 V, so `Q1` blocks as intended. SMB gives 600 W with ample stock (`SMAJ26CA` `C19077544` is also Preferred but low stock). |
| `Q7` | `AO3401A` 30 V P-FET (Basic) | `HL2309` 60 V 1.25 A P-FET (`C28646263`) | Basic → **Preferred** | 24 V aux fan high-side switch. A 30 V FET is below the TVS clamp (42 V), so it is the weakest part on the 24 V rail. HL2309 has 60 V Vds. The gate drive (10 V Zener `D15`) is within ±20 V Vgs. The fan current (< 0.3 A) is well within 1.25 A. No fee. |
| `C21` | 4.7 µF 10 V 0402 (`C23733`) | 4.7 µF 16 V 0603 (`C19666`) | Basic → Basic | +3V3 bulk. Less DC-bias loss now that size is not constrained. |
| `JP2` (THT jumper) | 2.54 mm 1×2 header, hand-soldered | `BOOT` tactile switch `TS-1187A-B-A-B` (`C318884`) | THT → **Basic** SMD | Same nets (`SWCLK/BOOT0` via `R53` 1 kΩ to +3V3). JLCPCB places it, so there is nothing to hand-solder. |
| *(new)* `SW2` | – | `RESET` tactile switch, same part (`C318884`) | – → **Basic** (same line) | `NRST` to GND (alongside `C28`). DFU entry becomes hold BOOT + tap RESET, with no power cycle needed. No extra fee (same line as the BOOT switch). |
| `U9` | `SRV05-4` (`C7420376`) | `SRV05-4-P-T7` (`C85364`) | ? → **Preferred** | `C7420376` is missing from the current Preferred export. `C85364` is the ProTek SRV05-4: datasheet pinout 1 IO1, 2 GND, 3 IO2, 4 IO3, 5 REF, 6 IO4, which matches the existing wiring (D− on 1/6, D+ on 3/4, VBUS on 5). |
| `R15` / `R16`, `R17` | 4.7 kΩ thermistor pull-ups (`C25900`) | `R15` 1 kΩ (`C11702`); `R16`, `R17` 10 kΩ (`C25744`) | Basic → Basic (one line fewer) | Added 2026-12-07. Each pull-up now roughly matches its thermistor's resistance over its working range. Hotend `J1` (100 k NTC at 200–300 °C, ~0.5 k–75 Ω): slope at 300 °C ~3.3 mV/°C with 1 kΩ against ~0.8 mV/°C with 4.7 kΩ (~0.25 instead of ~1 °C per raw 12-bit count), so ripple and ground bounce move the reading 4× less. At room temperature it reads ~0.5 °C per count, which does not matter for an idle nozzle. Thermistor self-heating peaks at ~2.7 mW, where the thermistor equals 1 kΩ. The pull-ups feed from `+3V3_TH` through `FB2` (50 mΩ): ≤ 3.1 mA there drops ≤ 0.2 mV, and `VREF+` has its own bead from the same `+3V3`, so the reading stays ratiometric. Heatbreak `J12` and board `TH1` (100 k NTC at 25–100 °C, ~100 k–6 k): 10 kΩ sits closer to the middle of that range than 4.7 kΩ. Klipper/Kalico: `pullup_resistor: 1000` under `[extruder]`, `pullup_resistor: 10000` for the heatbreak and board sensors. |

## Kept as Extended (justified)

| Ref(s) | Part | Why it stays |
|---|---|---|
| `U4` | `STM32G0B1CCU7` | MCU (FDCAN + USB). No Basic equivalent. |
| `U8` | `TMC2209-LA-T` | Stepper driver. No Basic equivalent. |
| `U6` | `CS1237` | 24-bit load-cell ADC (Klipper `cs1237`). |
| `U5` | `LIS2DW12TR-MS` | Accelerometer on dedicated SPI. The only Preferred accelerometer (`MPU-6050`) is I²C-only and would mean an MCU-side redesign. |
| `U3` | `TJA1051TK/3/1J` | Needs a 3.3 V `VIO` and **±58 V** bus-pin tolerance (24 V shares the umbilical). The Preferred alternatives fail: `SN65HVD230` bus pins are only rated −4 V to +16 V, and `TJA1050` has no `VIO` (5 V logic). |
| `U1` | `LMR51430XFDDCR` | Synchronous 3 A buck. The Basic `TPS5430` would work but is non-synchronous: it needs an extra Schottky diode, a larger inductor (still Extended) and has more loss in a hot chamber. It saves one line (~$3/order); not recommended. |
| `L1` | `SWPA4030S6R8MT` | No Basic/Preferred power inductors exist. During layout, re-check saturation current against the buck load, and consider a larger 5040/6045 size now that space allows. |
| `Q1` | `ZD015PG-C` | Reverse-polarity P-FET. Needs ≥ 40 V and several amps; the only Preferred ≥ 40 V P-FET (`HL2309`) is 1.25 A. |
| `Q2` | `WSD4070DN33` | Heater low-side FET. Needs ≥ 40 V and low Rds(on). The Basic `AO3400A` is only 30 V (below the 42 V TVS clamp), and the Preferred `HL2310A` (60 V SOT-23) would run too hot at 2–3 A. |
| `U10` | `SN74AHCT1G125DCKR` | 3.3 V → 5 V gate driver for `Q2`. No single-gate Basic/Preferred logic buffer exists. |
| `U2` | `AP2112K-3.3TRG1` (`C51118`) | 3.3 V LDO, kept from the baseline by decision. A Basic `XC6206P332MR-G` was considered (load < 60 mA), but the AP2112K gives more current and thermal margin for a warm toolhead and start-up into ~37 µF on +3V3. |
| `TH1` | `NCP15WF104F03RC` 100 k NTC | Board temperature sensor (kept by decision). No Basic/Preferred NTC exists. |
| `F1` | `0467005.NRHF` 5 A | No Basic/Preferred fuses. Re-check the rating against the heater wattage during layout. |
| `P1`, `J1`/`J12`, `J5`/`J6`/`J2`, `J4`/`J14` | Molex Micro-Fit `43650-0212`; right-angle CLIK-Mate `502585-0270` / `-0370` / `-0470` (`C563948` / `C277602` / `C724099`) | Must mate with stock Nextruder cables (4 lines). Changed 2026-12-06 from vertical `502584` when the board turned to face the rear: every CLIK-Mate is right-angle with its mouth on a board edge. |
| `J8` | `TYPE-C-31-M-12` (`C165948`) USB-C, right angle | Added during layout (replaces the hand-soldered 4-pin JST-XH flashing header). It sits on the top edge above the motor, so flashing uses a standard USB-C cable. CC1/CC2 have 5.1 kΩ pull-downs (`R54`, `R55`, Basic `C25905`). One extra line (~$3/order), chosen deliberately. |

## Remaining THT (hand-soldered by JLCPCB)

`J7` XT30PW(2+2) right angle, `J9` SWD, `J10` endstop, `J11` aux fan. All are on the top side (F.Cu). Since 2026-12-07 JLCPCB solders them in the same Economic PCBA order (about €3 more on the quote), so they are in the JLCPCB BOM/CPL; their tails are not cut (longest 1.8 mm, the JST-XH, in the holder's 2 mm pockets). `J9`-`J11` sit left of the motor and plug in from the front. `J7` sits on the top edge with its cable leaving upward. No connectors are Basic/Preferred, so SMD variants would each add an Extended line. `XT30` has no SMD version.

`J7` footprint (`AMASS_XT30PW-2plus2-M_Horizontal`) follows the Amass drawing (power holes d1.90 at 5.00 mm, signal pins 3.85 mm from the `-` pin, 1.23 / 3.23 mm from the power row). The drawing does not number the pins. The numbers are chosen so the same `XT30(2+2)-F` cable plug mates the same contacts as on the vertical `XT30PB(2+2)`: 1 = `+24V` (outer), 2 = `GND`, 3 = `CAN_H` (lower contact, hole nearer the mouth), 4 = `CAN_L` (upper contact). Before making the XT30 cable, check the moulded +/− on the real part against the back silk (`+24V` = the pin far from the CAN pins): the Amass drawing has no polarity marks. The EasyEDA footprint numbers the two signal pins the other way round, so do not swap it in (the CPL uses only its placement frame, `export_fab.py` `JLC_FRAME`).

`JP1` (CAN termination) is a bridged solder jumper (`SolderJumper_2_Bridged`, no part): termination is on by default, since the toolhead is normally the end of the bus. Cut the bridge to disable it. `C20` (4.7 nF, `DNP`, kept from can-loveboard) is a footprint for split termination: fit it only if CAN errors (`bytes_invalid`, retransmits) trace to common-mode noise, and then change `R5` and `R6` to 60–62 Ω each (`R6` is `0 Ω` now, so `C20` on its own would load `CAN_L` alone). With split termination, cutting `JP1` still leaves `R6` + `C20` on `CAN_L`; that is acceptable only because the toolhead is always the end of the bus.

## Result

| | Baseline | Proposed |
|---|---|---|
| Extended lines | 23 | **18** (13 ICs/passives + 4 Molex + USB-C) |
| Preferred lines (no fee) | 6 | 8 |
| Basic lines | 27 | 32 |
| Setup fees per order (≈ $3/line) | ≈ $69 | ≈ $54 |
| Hand-soldered THT parts | 7 | 4 |

## Verification notes

- `HL2309` (Hongjiacheng datasheet): SOT-23 pins 1 G, 2 S, 3 D (same as `AO3401A`). −60 V, ±20 V Vgs, 275 mΩ typ @ −10 V.
- `TS-1187A-B-A-B` (XKB drawing): 5.1 × 5.1 × 1.6 mm, 4 pads 1.0 × 0.75 mm at (±3.0, ±1.875). A–B and C–D are internally connected. Custom footprint: `klipper-nextruder.pretty/SW_TS-1187A_5.1x5.1mm`. Switch placement (reachable through the cover) is a layout task.
- `D1` uses KiCad `Device:D_TVS` (bidirectional, no polarity) with footprint `Diode_SMD:D_SMB`, between the fused input (`F1`/`Q1` drain) and GND.
- `TS-1187A-B-A-B` pad pairing: in the XKB drawing A–B (top row) and C–D (bottom row) are the internally joined pairs; the footprint gives both top pads number 1 and both bottom pads number 2, so pins 1–2 close only when pressed.
- Root-sheet notes updated (part list, buttons, J4 pinout `1=A2, 2=A1, 3=B1, 4=B2`; the coil groups are swapped by design, see the TMC2209 sheet note).
