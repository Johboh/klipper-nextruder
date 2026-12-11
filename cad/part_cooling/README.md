# Part cooling

One-piece, support-free printed part-cooling shrouds for the **Prusa Core One Nextruder** (generic, Nextruder frame; [`../interface.py`](../interface.py)). Both blower variants share the same builder ([`cooling.py`](cooling.py)), mounting holes, and duct geometry — pick either the compact **5015** (Prusa XL+ size, zero lost X/Y travel on Sovol Zero) or the higher-flow **5020** (Prusa Core One stock blower).

## Parts & files

| Variant | Files | Blower | Printed mass (ASA) | Extent (`X / Y / Z`, mm) | Front ear screw head (`Y`) | Notes |
|---|---|---|---|---|---|---|
| **`5015`** *(recommended for Sovol Zero)* | [`Part_Cooling_5015.step`](Part_Cooling_5015.step) / [`.stl`](Part_Cooling_5015.stl) | `50 × 50 × 15 mm` radial blower ([`xl_plus_5015_blower_fan.step`](../references/xl_plus_5015_blower_fan.step)) | `7.7 g` (`7,205 mm³`) | `-16.4..41.3 / -38.9..9.1 / 2.9..71.9` | `-40.5` | `2.65 mm` clear of closed Sovol Zero door seal, **0 mm lost X/Y travel**. |
| **`5020`** | [`Part_Cooling_5020.step`](Part_Cooling_5020.step) / [`.stl`](Part_Cooling_5020.stl) | Prusa Core One `50 × 50 × 20 mm` blower ([`core_one_5020_blower_fan.step`](../references/core_one_5020_blower_fan.step)) | `8.3 g` (`7,780 mm³`) | `-16.4..37.3 / -43.9..9.1 / 2.9..72.4` | `-45.5` | Higher CFM; `4.4 mm` shorter front Y limit on Sovol Zero for `2.0 mm` door margin. |
| Builder & assemblies | [`cooling.py`](cooling.py), [`part_cooling_5015.py`](part_cooling_5015.py), [`part_cooling_5020.py`](part_cooling_5020.py), [`assembly.py`](assembly.py) | — | — | — | — | Parametric Build123d scripts generating both variants, airflow section plots, and assembly renders. |

## Visual overview

### Installed (`5015` test fit)

| Printed `5015` shroud installed on Sovol Zero (click for full size) |
| :---: |
| [<img src="../../photos/sovol_zero_04_part_cooling_installed.jpg" alt="Printed 5015 part-cooling shroud installed on Prusa Core One Nextruder" width="280">](../../photos/sovol_zero_04_part_cooling_installed.jpg) |

### Assembly & printed part renders

| `5015` (XL+ size) | `5020` (Core One blower) |
| :---: | :---: |
| ![Part cooling 5015 assembly](renders/Part_Cooling_5015_Assembly.png) | ![Part cooling 5020 assembly](renders/Part_Cooling_5020_Assembly.png) |
| ![Part cooling 5015 part](renders/Part_Cooling_5015.png) | ![Part cooling 5020 part](renders/Part_Cooling_5020.png) |

### Internal duct sections & airflow targeting

| `5015` internal duct & airflow | `5020` internal duct & airflow |
| :---: | :---: |
| ![Part cooling 5015 airflow](renders/Part_Cooling_5015_Airflow.png) | ![Part cooling 5020 airflow](renders/Part_Cooling_5020_Airflow.png) |

## Design details

- **Blower placement & heatsink intake:** the blower back face sits `7.0 mm` (`interface.BLOWER_GAP`) in front of the 40 mm heatsink fan, leaving an open 4-sided intake gap (`1,120 mm²` perimeter = `1.47×` fan annulus) and keeping the Nextruder thumbscrews uncovered. The outlet is centred on the nozzle (`X = 0`) with the impeller axis at `Z = 48.09`.
- **Frame & blower retention:** a `2.5 mm` open-airflow truss behind the blower bolts to three heatsink-fan corners (both left fan screws plus the upper-right Nextruder mount screw, heads recessed behind the blower back face). The lower-right arm sweeps smoothly upward at `<= 48°` from the chute wall into the lower-right ear boss, preserving `>= 0.92 mm` walls around the captive `DIN 562` square nut pocket. Both blower collars include an open-top `3.3 mm` left-wall U-notch starting `1.0 mm` above the mouth to clear the molded clamshell snap-clip latch while keeping a sealed lower lip.
- **Hotend rotation & clearances:** the heater block rotates `70°` rear-right (`interface.HOTEND_ANGLE`) into the crescent's open side, routing heater/thermistor leads cleanly behind the heatsink through the 10 mm standoff gap. Clearances: `3.02 mm` to the heater block (`1.52 mm` with a `1.5 mm` silicone sock), `1.09 mm` to the Sovol Zero stock X limit switch (`0.56 mm` to its `M3x10` screw).
- **Lofted chute & converging crescent:** a smooth multi-station lofted chute (`<= 43°` overhang, zero `90°` bends) feeds an offset teardrop flow splitter (`X = -1.5`, balancing the blower's faster straight-wall flow) into a tapered `222°` volute crescent (`142°..364°`, `R_out 20.6 -> 14.8 mm`). The continuous inner-rim slot (`R_lip 10.4 mm`, `40°/46°` -> `43°` mean aiming) widens progressively toward the tips (`~80 mm²` exit area for `5015`, `~93 mm²` for `5020`), with six `0.80 mm` radial guide vanes keeping internal bridge spans `<= 4.9 mm`.
- **Bed clearance:** crescent floor sits at `Z = 2.89 mm` above the real nozzle tip (`+1.89 mm` above the Sovol Zero bed wiper at `Z = 0`, `0.60 mm` above the build sheet at full Z lift with `9.6 mm` bed spacers).

## Hardware (per variant)

All fasteners are standard **ISO 4762** socket-head cap screws:

- **`2×` M3x20:** left upper and lower heatsink-fan corner posts (replacing the stock `M3x18` fan screws).
- **`1×` M3x30:** upper-right Nextruder mount post (replacing the upper-right `M3x25` standoff screw; stops `0.3 mm` clear of the standoff bore bottom).
- **`2×` DIN 562 thin M3 square nuts:** dropped from the top into the two blower-ear pockets (`5.5 × 5.5 × 1.8 mm`).
- **`2×` blower ear screws:** **`M3x18`** for `5015` or **`M3x22`** for `5020` (from the blower intake face into the captive square nuts).

## Printing

- **Orientation:** flat on the crescent/chute floor (`Z = 2.89` down on the build plate, `~600 mm²` bed contact).
- **Supports:** **none** (`45°` V-roof, `46°` inner nozzle hood, `<= 43°` chute loft, `<= 48°` lower-right truss sweep, `<= 4.9 mm` internal vane bridges).
- **Material:** **ASA, ABS, PC, or PCCF** (sits `1.52 mm` from the heater block silicone sock; do not use PLA or PETG).
- **Recommended settings:** `0.16–0.20 mm` layer height, `3` perimeters (`0.4 mm` nozzle) so the `1.05 mm` duct walls print cleanly with solid perimeters.

## Rebuilding

```powershell
.venv\Scripts\python -X utf8 -m cad.part_cooling.part_cooling_5015
.venv\Scripts\python -X utf8 -m cad.part_cooling.part_cooling_5020
.venv\Scripts\python -X utf8 -m cad.part_cooling.assembly
```
