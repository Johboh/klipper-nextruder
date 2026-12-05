# PCB Design, Routing & Validation Rules (KiCad 10.0.8 + Freerouting 2.x)

> **Purpose:** Prevent recurring electrical, layout, and manufacturing defects while minimizing agent token churn. Follow these rules on every schematic, BOM, or PCB change.

---

## 1. Mechanical Constraints
- **Board Outline (`Edge.Cuts`):** Defined by this project, derived from the mounting interface and PCB envelope (see `README.md` and `cad/README.md`). **Agreed and locked on 2026-12-05** (80 x 43 mm, KiCad `x 100..180`, `y 100..143`, 2 mm corner radius; Nextruder frame `X -38..42`, `Z 75..118` after the agreed 2 mm shift right the same day): never resize, reshape, or shift it without explicit instruction.
- **Mounting Holes (2x M3):** Not locked yet. Layout may move them where it needs (inside the outline, clear of the connector zones), because the printed PCB carrier they mount to is designed later. They lock together with the carrier design.
- **Connector Sides:** ClickMate/Micro-Fit connectors need not match stock LoveBoard positions exactly, but each must sit on the agreed board edge/side so the stock Nextruder cable reaches it. Never move a connector to another edge or side without explicit instruction.
- **Locked Mechanical Footprints (once placed and agreed):** Never move, rotate, or change the side of **external harness/edge connectors**, **carrier/cover-mating THT headers**, or (once locked with the carrier) **mounting holes** unless explicitly instructed.
- **Snapshot Before Editing (once outline is agreed):** Before modifying any `.kicad_pcb`, record the exact `(x, y, rotation, layer)` of all connectors and mounting holes plus the `Edge.Cuts` bounding box. Assert zero delta after routing.
- **Single-Sided SMT:** All SMD components go on `F.Cu` only (JLCPCB Economic PCBA). Only hand-soldered THT headers/connectors may be placed on `B.Cu`.

---

## 2. Stackup & JLCPCB 4-Layer Manufacturing Rules
- **Stackup:** 4-layer, `1.6 mm` FR4 — `F.Cu` (`1 oz / 35 µm`), `In1.Cu` (`0.5 oz / 17.5 µm`), `In2.Cu` (`0.5 oz / 17.5 µm`), `B.Cu` (`1 oz / 35 µm`).
  - `In1.Cu`: Solid, uninterrupted `GND` plane.
  - `In2.Cu`: Partitioned power pours (`+24V`, `+5V`, `+3V3`) + secondary routing. Never leave `In2.Cu` unpoured.
- **Design Rule Floors (configure in `.kicad_pro` before routing):**
  - Copper-to-copper clearance (trace/pad/via): **`≥ 0.127 mm` (5 mil)** (hard floor `0.10 mm`).
  - Minimum track width (signal): **`≥ 0.15 mm` (6 mil)** (`0.127 mm` only for tight QFN fanout).
  - Minimum via: **`0.40 mm` pad / `0.20 mm` drill** (prefer `0.50 / 0.30 mm` for power stitching).
  - Hole-to-copper (different net) & via-to-via drill spacing: **`≥ 0.25 mm`**.
  - Copper-to-`Edge.Cuts` clearance: **`≥ 0.30 mm`** (standard routed edge).
- **Mounting Holes:** Keep all unmasked copper, traces, and vias outside the screw-head diameter (`Ø ≥ 6.0 mm` for M3) and component bodies `≥ 3.5 mm` from hole center.
- **Assembly / BOM Hygiene:**
  - Prefer JLCPCB **Basic** parts where specs allow.
  - Mark unpopulated parts `DNP` identically in schematic, PCB, and BOM.
  - Never use `6.3 V` `0402` MLCCs on `5 V` rails (severe DC-bias derating); use `≥ 10 V 0603` or `≥ 16 V` rated caps.
  - Verify TVS standoff/clamping voltages against the lowest downstream IC `Abs Max` rating (e.g., stepper drivers).

---

## 3. Schematic & Electrical Discipline
- **MCU Pin Verification:** Never assume pin compatibility across MCU families (e.g., STM32G0 `BOOT0` is multiplexed on `PA14/SWCLK`, not `PB8`). Always verify `BOOT0`, `SWD`, `USB`, `CAN`, and `HSE` pins against the exact datasheet.
- **Power & High-Current Widths:**
  - Main `24 V` / heater paths: **`≥ 1.20 mm`** on `1 oz` outer copper.
  - Branch `24 V` (buck `VIN`, stepper `VS`, bulk caps, 24V fans): **`≥ 0.50 mm`** (`1 oz`) or multi-via stitched (`≥ 2–3` vias) directly into `In2.Cu` `+24V` pour.
  - `+5V` main trunk & 5V fans: **`≥ 0.70 mm`** (`1 oz`) or via-stitched to `In2.Cu` `+5V` pour.
  - Stepper motor phases: **`≥ 0.50 mm`** (`1 oz` outer) or **`≥ 0.75 mm`** (`0.5 oz` inner), `≥ 2` vias per layer change.
  - Buck switching node (`SW`): Short, wide polygon (`≥ 0.60 mm`) on `F.Cu` only—no vias.
- **Analog Ground (`GNDA`):** Never route `GNDA` as a thin daisy-chained trace over a digital `GND` plane. Either use a **single unified solid `GND` plane** on `In1.Cu` with spatial partitioning (preferred on dense boards), or carve a true `GNDA` polygon with a single star-tie and zero digital traces crossing the split.
- **Noise Isolation:** Keep crystal (`HSE_IN`/`HSE_OUT`) and ADC/load-cell traces away from buck switch nodes, buck output caps, heater drains, and stepper current-sense resistors.

---

## 4. KiCad 10.0.8 + Freerouting 2.x Workflow
To avoid wasting tokens fixing autorouter messes, **never let Freerouting route everything blindly**:
1. **Define Netclasses First:** In KiCad `.kicad_pro`, assign explicit netclasses (`Power_24V`, `Power_5V`, `Motor_Phase`, `Diff_USB`, `Diff_CAN`, `Default`) with required widths and clearances *before* exporting `.dsn`.
2. **Pre-Route & Lock Critical Nets in KiCad:**
   - Manually route and **lock**: buck `SW` node, crystal + load caps, differential pairs (`USB`, `CAN`), and short decoupling/sense loops.
   - Add `In1.Cu` (`GND`) and `In2.Cu` (`+24V`, `+5V`, `+3V3`) zones and place power/GND stitching vias.
3. **Run Freerouting 2.x (Headless CLI):**
   - Binary: `tools/freerouting/cli/freerouting-cli.exe` (`tools/` is gitignored). If missing, download `freerouting-cli-<version>-windows-x64.zip` from the [Freerouting GitHub releases](https://github.com/freerouting/freerouting/releases), verify it against the release checksums file, and extract it there. The CLI build bundles its runtime (no Java needed).
   - Export Specctra `.dsn` from KiCad 10.0.8.
   - Run Freerouting with strict pass limits and board clearances so it does not cram vias against pads.
   - Import `.ses` back into KiCad 10.0.8.
4. **Post-Freerouting Mandatory Cleanup:**
   - Refill all copper zones (`B` in KiCad / `kicad-cli` zone refill).
   - Inspect and fix any **via-to-pad clearances `< 0.127 mm`** (Freerouting frequently places vias too close to SMD/THT pads).
   - Verify no high-current net was necked down to signal width (`0.15 mm`).
   - Verify silkscreen (`F.SilkS` / `B.SilkS`) is unclipped and all pinout labels match actual pad nets.

---

## 5. Mandatory Verification Gate (Run Before Finishing)
Never report a PCB task "done" until **all 4 gates pass with 0 errors**. Run these via CLI/scripts in one batch to save tokens.

### Gate 1 — Schematic ERC & Netlist Parity
```bash
kicad-cli sch erc --severity-all --exit-code-violations <project>.kicad_sch
```
- **Pass:** `0` errors; netlist synced to PCB with `0` pad-to-net mismatches.

### Gate 2 — KiCad 10.0.8 DRC
```bash
kicad-cli pcb drc --schematic-parity --severity-all --exit-code-violations <project>.kicad_pcb
```
- **Pass:** `0` unconnected items/airwires, `0` clearance/short/drill/annular-ring/edge-clearance errors, `0` schematic parity errors.
- *Courtyard Trade-off:* On tight enclosures, courtyard overlaps inside connector L-recesses are acceptable **only if** physical `F.Fab`/`B.Fab` bodies have `≥ 0.25 mm` clearance and pads have `≥ 0.20 mm` solder-mask web.

### Gate 3 — Automated Python Regression Check
Run a quick Python check against the `.kicad_pcb` asserting:
1. **Mechanical Lock (once outline is agreed):** `Edge.Cuts` bounding box unchanged; `(dx, dy, drot) == (0, 0, 0)` for all locked connectors and mounting holes.
2. **Physical Bodies:** `0` overlapping `F.Fab` / `B.Fab` component bodies on the same layer.
3. **Clearance Double-Check:** `0` different-net via-to-pad, via-to-via, or trace-to-pad clearances `< 0.12 mm`.
4. **Power/Motor Widths:** No `24V`, `5V`, or stepper phase segment below its Section 3 minimum (excluding low-current pull-up/LED branches).
5. **Zones Filled:** `In1.Cu` (`GND`) and `In2.Cu` power zones contain valid `filled_polygon` geometry.

### Gate 4 — Fab & Visual Sanity
- Export updated BOM, CPL, and Gerbers (or Top/Bottom 3D renders via `kicad-cli pcb render`) and verify `DNP` parts, silkscreen legibility, and connector access.