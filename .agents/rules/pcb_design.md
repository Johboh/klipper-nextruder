# PCB Design, Routing & Validation Rules (KiCad 10.0.8 + Freerouting 2.x)

> **Purpose:** Prevent recurring electrical, layout, and manufacturing defects while minimizing token churn. Follow these rules on every schematic, BOM, or PCB change.

---

## 1. Mechanical Constraints
- **Board Outline (`Edge.Cuts`):** `58 × 63 mm`, double-stepped — KiCad `x 100..158`, `y 100..163` (`x < 131` printer-right top step starts at `y 110`; `y > 145` printer-right bottom `J2` step starts at `x 106`); `2 mm` outer and `1 mm` inner corner radii. Nextruder frame: `X -17..41`, `Z 64..127` (`X > 10` tops at `Z 117`; `Z < 82` ends at `X 35`). Never resize, reshape, or shift without explicit instruction.
- **Board facing:** `F.Cu` (all parts and connectors) faces the **rear**, away from the extruder motor; bare `B.Cu` sits flat on the printed holder plate (`motor | 1 mm air | 4 mm holder | board`; `B.Cu` at `Y 30.5`, `cad/interface.py`). KiCad top view therefore looks from the rear (`x = 141 - X`, `y = 227 - Z`). Always verify connector sides in the Nextruder-frame plot (`cad/pcb_envelope.py`), never by eye in KiCad.
- **Height limit:** With plugs mated (excluding USB-C flashing cable), nothing exceeds the Nextruder filament inlet (`Z 131.4`; XT30 plug `~14 mm`, CLIK-Mate `~4.4 mm`).
- **Mounting Holes (`2×` M3):** `H1` at Nextruder `(0.5, 96.5)` / KiCad `(140.5, 130.5)` and `H2` at Nextruder `(27.8, 67.8)` / KiCad `(113.2, 159.2)`, both inside the motor shadow. M3x6 ISO 7380 button heads enter from the rear into DIN 562 square nuts captured in `PCB_Holder_Plate`. Keep non-connector corners/edges free for the holder retention lips.
- **Connector Sides (seen from printer front):**
  - Printer-left edge (mouths left): `P1` (Micro-Fit heater), `J1` (hotend NTC), `J12` (heatbreak NTC), `J5` (print fan), `J6` (heatsink fan).
  - Printer-right edge (mouths right): `J14` (load cell), `J2` (filament sensor).
  - Top edge (mouths up): `J4` (extruder motor), `J8` (USB-C), `J7` (XT30 CAN + 24 V); dim status LED `D6` and heater LED `D9` sit between `P1` and `J4`.
  - Rear-access vertical THT headers: `J10` (X endstop, 3-pin JST-XH), `J11` (24 V aux fan, 3-pin JST-XH), `J13` (AUX GPIO/I²C, 6-pin JST-XH `B6B-XH-A` in `v2`), `J9` (SWD 1×5 1.27 mm).
  - All CLIK-Mates are right-angle `502585`. Never move, rotate, or swap sides of locked mechanical footprints without explicit instruction.
- **Snapshot Before Editing:** Record exact `(x, y, rotation, layer)` of all connectors and mounting holes plus the `Edge.Cuts` bounding box before editing `.kicad_pcb`; assert zero delta after routing.
- **Single-Sided Assembly:** All SMD and THT parts sit on `F.Cu` only (`B.Cu` is completely bare). JLCPCB hand-solders all 5 THT headers (`J7`, `J9`, `J10`, `J11`, `J13`) in the same Economic PCBA order; tails are uncut (`<= interface.THT_TAIL_MAX = 1.8 mm` behind `B.Cu`, verified against component drawings) and sit in 2 mm pockets in `cad/pcb_holder/plate.py`. Any new THT part requires a matching pocket in `plate.py`.

---

## 2. Stackup & JLCPCB 4-Layer Manufacturing Rules
- **Stackup:** 4-layer `1.6 mm` FR4 — `F.Cu` (`1 oz`), `In1.Cu` (`0.5 oz`), `In2.Cu` (`0.5 oz`), `B.Cu` (`1 oz`).
  - `In1.Cu`: Solid, uninterrupted `GND` plane.
  - `In2.Cu`: Partitioned power pours (`+24V`, `+5V`, `+3V3`) **only — zero signal routing**.
  - **Both inner layers MUST have layer type `power`** (`BOARD.SetLayerType(In2_Cu, LT_POWER)`); otherwise Freerouting routes signals on `In2.Cu` and slices the planes.
- **Design Rule Floors (`.kicad_pro`):**
  - Copper-to-copper clearance: `≥ 0.127 mm` (5 mil; hard floor `0.10 mm`).
  - Minimum signal track width: `≥ 0.15 mm` (6 mil; `0.127 mm` only for QFN fanout).
  - Minimum via: `0.50 mm` pad / `0.30 mm` drill (`0.10 mm` / 4 mil annular ring; `0.60/0.30` for 24 V & motor phases, `0.80/0.40` for main 24 V / buck SW) — keeps every drill `≥ 0.30 mm` (including `U4`/`U8` local `*_D0.3mm` QFN thermal-via footprints) so JLCPCB's free `0.3mm/(0.4/0.45mm)` tier applies with no via surcharge and no mandatory 4-Wire Kelvin Test.
  - Hole-to-copper (different net): `≥ 0.22 mm` (JLCPCB 4L spec `0.20 mm`; `(0.50 - 0.30)/2 + 0.13 = 0.23 mm ≥ 0.22 mm`); via-to-via drill spacing: `≥ 0.25 mm`.
  - Copper-to-`Edge.Cuts` clearance: `≥ 0.30 mm`.
- **Mounting Holes:** Keep copper/tracks/vias outside `Ø 6.1 mm` (encoded as `F.Cu`/`B.Cu` rule areas before DSN export) and component bodies `≥ 3.5 mm` from hole centers.
- **Assembly / BOM Hygiene:** Prefer JLCPCB Basic/Preferred parts; mark `DNP` identically in schematic, PCB, and BOM; use `≥ 16 V` (or `≥ 10 V 0603`) MLCCs on 5 V rails; verify TVS clamp voltage against downstream IC `Abs Max`.

---

## 3. Schematic & Electrical Discipline
- **MCU Pin Verification:** Verify `BOOT0` (`PA14/SWCLK` on STM32G0), `SWD`, `USB`, `CAN`, and `HSE` directly against the exact datasheet.
- **Power & High-Current Widths (`1 oz` outer copper):**
  - Main `24 V` / heater paths: `≥ 1.20 mm`.
  - Branch `24 V` (`VIN`, stepper `VS`, bulk caps, 24 V fan): `≥ 0.50 mm` or `≥ 2–3` vias directly into `In2.Cu` `+24V`.
  - `+5V` main trunk & 5 V fans: `≥ 0.70 mm` or via-stitched to `In2.Cu` `+5V`.
  - Stepper phases: `≥ 0.50 mm` on outer layers, `≥ 2` vias per layer change.
  - Buck `SW` node: short, wide polygon (`≥ 0.60 mm`) on `F.Cu` only — no vias.
- **Analog Ground & Noise Isolation:** Unified solid `In1.Cu` `GND` plane with spatial partitioning; keep `HSE` crystal and `CS1237` load-cell / NTC inputs away from buck `SW`, heater drains, and stepper sense resistors.

---

## 4. KiCad 10.0.8 + Freerouting 2.x Workflow
Never let Freerouting route blindly:
1. **Netclasses First:** Assign exact netclasses in `.kicad_pro` before DSN export (do not inflate defaults or QFN escape channels close):

   | Netclass | Track | Clearance | Via pad / drill | Notes |
   |---|---|---|---|---|
   | `Default` (signals) | `0.15` | `0.13` | `0.50 / 0.30` | JLCPCB free `0.3 mm` tier (`0.10 mm` annular ring) |
   | `Power_3V3`, `Ground` | `0.25` | `0.13` | `0.50 / 0.30` | Pad-to-plane vias |
   | `Diff_USB` / `Diff_CAN` | `0.25` | `0.13` | `0.50 / 0.30` | Pre-routed & locked |
   | `Power_5V` | `0.70` | `0.15` | `0.50 / 0.30` | Via-stitched to `In2.Cu` |
   | `Power_USB` (`VBUS`) | `0.40` | `0.13` | `0.50 / 0.30` | Escapes 0.5 mm USB-C pad field |
   | `Power_24V`, `Motor_Phase` | `0.50` | `0.15` | `0.60 / 0.30` | Section 3 minimums |
   | `Power_24V_Main`, `Buck_SW` | `1.20` / `0.80` | `0.20` | `0.80 / 0.40` | Pre-routed & locked |

   **Hole-clearance invariant:** Assert `(via_pad - via_drill) / 2 + clearance >= 0.22 mm` for every netclass (`>= 0.20 mm` JLCPCB 4L spec) so Freerouting never triggers DRC `hole_clearance` violations.
2. **Pre-Route & Lock Critical Nets:**
   - Pre-route and **lock**: buck `SW` node, crystal + load caps, differential pairs (`USB`, `CAN`, side-by-side vias if changing layers), differential load-cell `AINP`/`AINN` (`F.Cu` only, `0` vias, over solid `In1.Cu` GND), motor phases (straight from `U8` to `J4`), and short `VBUS`/OR-diode/power stubs into `In2.Cu` partitions.
   - Keep `~2 mm` clear below MCU pin rows and `≥ 1 mm` straight `F.Cu` escape on every unrouted fine-pitch IC pin. Join `GND` pins adjacent to an exposed pad with a short stub to the pad instead of a blocking via.
   - Keep ferrites/ESD `≤ 9 mm` from connector pins (`FB8`/`FB9` `≤ 15 mm` from `J1`) and ADC filter caps `≤ 5.5 mm` from ADC pins (`C33` `≤ 7 mm`).
   - Add `In1.Cu` (`GND`) and `In2.Cu` (`+24V`, `+5V`, `+3V3`) zones with `0.3 mm` edge keepout rule areas and `Ø 6.1 mm` `H1`/`H2` rule areas. Use `ZONE_CONNECTION_THERMAL` (`0.20 / 0.20 mm`) on outer `GND@F.Cu` pours to prevent `0402` reflow skew/tombstoning, with pad-level `ZONE_CONNECTION_FULL` overrides on QFN exposed pads (`U4`/`U8`), high-current power pads, and hemmed-in THT `GND` pads.
   - Confirm `0` pre-routing DRC violations (aside from expected airwires) before exporting `.dsn`.
3. **Run Freerouting 2.x (Headless CLI):**
   - Binary: `tools/freerouting/cli/freerouting-cli.exe` (gitignored).
   - Pre-flight `.dsn`: verify `F.Cu`/`B.Cu` are `signal`, `In1.Cu`/`In2.Cu` are `power`, strip outer `F.Cu`/`B.Cu` `GND` `(plane ...)` conduction areas so Freerouting drops dedicated `GND` pad vias into `In1.Cu`, verify netclasses match the table and edge keepouts exist, add `+10 µm` clearance margin in `.dsn` for rounded-pad approximation, and verify zero pre-routed vias touch SMD pads.
   - Command (never allow neckdown or via-in-pad):
     ```
     freerouting-cli.exe -de board.dsn -do board.ses --router.autorouter.max_passes=30 \
       --router.automatic_neckdown=false --router.autorouter.via_touching_pad=false \
       --router.autorouter.fallback_strategies=direct-first,fanout-retry,short-escape,open-escape,no-fanout
     ```
   - Check the log for `via_touching_pad = false`, zero `WARN Unknown settings property`, and zero `Necked retry` / `auto-neckdown`. Require `0` unrouted connections (at most `≤ 2` leftovers finished manually in KiCad).
   - Import `.ses` via `pcbnew.ImportSpecctraSES` (**note:** `.ses` import restores `.dsn` footprint positions, so never move footprints between DSN export and SES import), refill all zones, and verify no via sits `< 0.1 mm` from an SMD pad or on an `In2.Cu` island.
   - **KiCad 10 Python pitfalls:** Build new items before calling `board.Remove(...)` (or reload the board); resolve netclasses from `.kicad_pro` `netclass_patterns`; bind `fp.GraphicalItems()` before iterating; write KiCad files with `newline="\n"`.
4. **Silkscreen & Labels:**
   - Hide reference designators on `F.Fab`/`B.Fab`. Fix clashing footprint silk in `klipper-nextruder.pretty` (never trim board instances alone, keeping `lib_footprint_mismatch == 0`).
   - Label functions and pinouts from actual nets (`F.SilkS` for user-visible rear side, mirrored `B.SilkS` with `${REVISION}`, `${ISSUE_DATE}`, repo URL, and THT pin labels). Text height `≥ 0.8 mm`; check against real ink boxes (`GetEffectiveShape().BBox()`) and 3D renders of both sides.

---

## 5. Mandatory Verification Gates (Run Before Finishing)
Never report a finished routed PCB "done" until all 4 gates pass with `0` errors:

### Gate 1 — Schematic ERC & Netlist Parity
```bash
kicad-cli sch erc --severity-all --exit-code-violations hardware/v2/klipper-nextruder.kicad_sch
```
- **Pass:** `0` errors/warnings; netlist synced to PCB with `0` pad-to-net mismatches.

### Gate 2 — KiCad 10.0.8 DRC
```bash
kicad-cli pcb drc --schematic-parity --severity-error --severity-warning --exit-code-violations hardware/v2/klipper-nextruder.kicad_pcb
```
- **Pass:** `0` errors, `0` warnings (silkscreen included), `0` unconnected airwires, `0` schematic parity errors. Current waivers: **none (`0`)**.

### Gate 3 — Automated Python Regression Check
Assert on `.kicad_pcb`:
1. **Mechanical Lock:** `Edge.Cuts` unchanged; `(dx, dy, drot) == (0, 0, 0)` for all locked connectors and `H1`/`H2`.
2. **Physical Bodies:** `0` overlapping `F.Fab`/`B.Fab` bodies on the same layer.
3. **Clearance:** `0` different-net via-to-pad, via-to-via, or trace-to-pad clearances `< 0.12 mm`.
4. **Power/Motor Widths:** No `24 V`, `5 V`, or stepper phase track below Section 3 minimums.
5. **Zones Filled & Planes Intact:** `In1.Cu`/`In2.Cu` are `power` layers with valid fills and `0` tracks.
6. **No Via-in-Pad:** `0` board vias touching an SMD pad (exposed-pad thermal vias excepted).
7. **Filter Placement:** Connector-to-filter passives `≤ 9 mm` (`FB8`/`FB9` `≤ 15 mm`); ADC filter caps `≤ 5.5 mm` (`C33` `≤ 7 mm`); `AINP`/`AINN` on `F.Cu` only with `0` vias.

### Gate 4 — Fab & Visual Sanity
- **Missing 3D models & CPL in LCSC footprint frame (`easyeda2kicad.exe`):** Use `easyeda2kicad.exe` (`pip install easyeda2kicad`) to download missing `.step` 3D models and verify every non-stock connector/button/THT part's LCSC ID, pinout, and pad frame (`easyeda2kicad.exe --symbol --footprint --3d --lcsc_id=C... --output=...`). Store `.step` models in `hardware/v2/3dmodels/` referenced via `${KIPRJMOD}/3dmodels/<Model>.step` inside `hardware/v2/klipper-nextruder.pretty/`, check native STEP origin offsets/rotations visually on top+bottom+angled renders, and maintain `JLC_FRAME` in `hardware/v2/export_fab.py` (includes `P1`, `J7`, `J8`, `J13`, etc.).
- **Fab package:** `"C:/Program Files/KiCad/10.0/bin/python.exe" hardware/v2/export_fab.py` rebuilds `hardware/v2/fab/` (gitignored Gerbers/ZIP/JLCPCB BOM & CPL/`README_JLCPCB_ORDER.txt`) plus tracked `bom/klipper-nextruder_v2_bom.csv` and `bom/klipper-nextruder_v2_schematic.pdf`.
- **Board STEP & 3D renders:**
  - `kicad-cli pcb export step --subst-models --no-dnp -f -o hardware/v2/bom/klipper-nextruder_v2.step hardware/v2/klipper-nextruder.kicad_pcb`
  - `kicad-cli pcb render` for `bom/klipper-nextruder_v2_pcb_top.png` and `_bottom.png` after final routing; visually inspect both sides.
