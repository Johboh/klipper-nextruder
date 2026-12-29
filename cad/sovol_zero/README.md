# Sovol Zero mount

Mounts the Prusa Core One Nextruder on the Sovol Zero's X carriage (MGN9H block). Two CNC parts are cut from a single 5 mm 6061 aluminum plate while reusing the stock belt clamps and X limit switch. Two printed spacers raise the bed 9.6 mm to match the real nozzle height. Generic frames, clearances, and the mounting interface are in [`../README.md`](../README.md).

![Sovol Zero integration](renders/Sovol_Zero_Mount_Integration.png)

## Parts & files

| Part | Files | Made by | Notes |
|---|---|---|---|
| Front plate (solid) | [`Sovol_Zero_Mount_Front_Plate.step`](Sovol_Zero_Mount_Front_Plate.step) / [`.stl`](Sovol_Zero_Mount_Front_Plate.stl) | CNC, 5 mm 6061 | `54.5 × 60.2 mm`, `27.6 g`. Holds the Nextruder on 3× 10 mm standoffs; tapped side edges for the stock belt clamps; lower-left ear for the X limit switch and a horizontal pair of `Ø3.4 mm` zip-tie holes midway up the left side for endstop cable strain relief. |
| Front plate (hex) | [`Sovol_Zero_Mount_Front_Plate_Hex.step`](Sovol_Zero_Mount_Front_Plate_Hex.step) / [`.stl`](Sovol_Zero_Mount_Front_Plate_Hex.stl) | CNC, 5 mm 6061 | `54.5 × 60.2 mm`, `25.0 g` (`-2.6 g` / `-9%`). Drop-in variant of the front plate with 4× rounded through-cut hexagons (`7.5 mm` AF, `2.4 mm` ribs, `R1.2` corners for `T3` Ø2.0) in the open plate body. |
| Top bridge | [`Sovol_Zero_Mount_Top_Bridge.step`](Sovol_Zero_Mount_Top_Bridge.step) / [`.stl`](Sovol_Zero_Mount_Top_Bridge.stl) | CNC, 5 mm 6061 | `35.0 × 24.9 mm`, `10.6 g`. Bolts to the MGN9H block; front edge carries the front plate; top face carries the PCB holder foot (`1× M3`). |
| Both, nested | [`Sovol_Zero_Mount_CNC_Nested.step`](Sovol_Zero_Mount_CNC_Nested.step) | — | Both CNC plates (solid front plate + top bridge) flat on `Z = 0`, Op 1 face up, 6 mm apart (`54.5 × 91.1 mm`). Swap in `Sovol_Zero_Mount_Front_Plate_Hex.step` to cut the hex variant. |
| Fit test | [`Sovol_Zero_Mount_Fit_Test.step`](Sovol_Zero_Mount_Fit_Test.step) / [`.stl`](Sovol_Zero_Mount_Fit_Test.stl) | 3D print | Both CNC parts fused into one solid. Print to verify fit before cutting aluminum (not for printing: the load cell requires a stiff metal carriage). |
| Bed spacer (2×) | [`Sovol_Zero_Bed_Spacer.step`](Sovol_Zero_Bed_Spacer.step) / [`.stl`](Sovol_Zero_Bed_Spacer.stl) | 3D print | Raises the bed 9.6 mm (`48 × 0.2 mm` layers); replace the 8× stock M3x10 support-plate screws with M3x20. |
| Assemblies | [`Sovol_Zero_Mount_Assembly.step`](Sovol_Zero_Mount_Assembly.step), [`Sovol_Zero_Mount_Integration.step`](Sovol_Zero_Mount_Integration.step), [`Sovol_Zero_Bed_Raise.step`](Sovol_Zero_Bed_Raise.step) | — | Verification / inspection only. |

| Front plate (solid) | Front plate (hex) | Top bridge |
| :---: | :---: | :---: |
| ![Front plate](renders/Sovol_Zero_Mount_Front_Plate.png) | ![Front plate hex](renders/Sovol_Zero_Mount_Front_Plate_Hex.png) | ![Top bridge](renders/Sovol_Zero_Mount_Top_Bridge.png) |

| Mount assembly | Raised bed (left Z connector) |
| :---: | :---: |
| ![Mount assembly](renders/Sovol_Zero_Mount_Assembly.png) | ![Bed raise](renders/Sovol_Zero_Bed_Raise.png) |

![CNC nesting](renders/Sovol_Zero_Mount_CNC_Nested.png)

## Build photos

First 6061 aluminum mount machined on a **Makera Z1** and test-fitted on the Sovol Zero (click any thumbnail for full size):

| Op 1 nested plates | Op 2 vise edge holes | Finished & deburred | Assembled mount (top) | Assembled mount (front) |
| :---: | :---: | :---: | :---: | :---: |
| [<img src="../../photos/cnc_01_op1_nested.jpg" alt="Op 1 nested 6061 CNC plates in Makera Z1" width="150">](../../photos/cnc_01_op1_nested.jpg) | [<img src="../../photos/cnc_02_vise_side_holes.jpg" alt="Front plate clamped in Makera low-profile vise" width="150">](../../photos/cnc_02_vise_side_holes.jpg) | [<img src="../../photos/cnc_03_finished_plates.jpg" alt="Finished 6061 aluminum front plate and top bridge" width="150">](../../photos/cnc_03_finished_plates.jpg) | [<img src="../../photos/cnc_04_mount_assembled.jpg" alt="Assembled 2-piece 6061 aluminum mount top view" width="150">](../../photos/cnc_04_mount_assembled.jpg) | [<img src="../../photos/cnc_05_mount_assembled_front.jpg" alt="Assembled 2-piece 6061 aluminum mount front view" width="150">](../../photos/cnc_05_mount_assembled_front.jpg) |

| Top view on MGN9H rail | X endstop & hotend close-up | Nextruder on bare mount | `5015` shroud test fit | Complete toolhead (front) | Wired & powered (rear) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| [<img src="../../photos/sovol_zero_01_top_mount.jpg" alt="Top view of aluminum mount on Sovol Zero MGN9H rail" width="130">](../../photos/sovol_zero_01_top_mount.jpg) | [<img src="../../photos/sovol_zero_02_endstop_closeup.jpg" alt="Stock X endstop switch on front plate ear" width="130">](../../photos/sovol_zero_02_endstop_closeup.jpg) | [<img src="../../photos/sovol_zero_03_nextruder_installed.jpg" alt="Prusa Core One Nextruder mounted on Sovol Zero" width="130">](../../photos/sovol_zero_03_nextruder_installed.jpg) | [<img src="../../photos/sovol_zero_04_part_cooling_installed.jpg" alt="Prusa Core One Nextruder with printed 5015 part-cooling shroud on Sovol Zero" width="130">](../../photos/sovol_zero_04_part_cooling_installed.jpg) | [<img src="../../photos/sovol_zero_05_complete_front.jpg" alt="Complete Prusa Core One Nextruder toolhead installed on Sovol Zero" width="130">](../../photos/sovol_zero_05_complete_front.jpg) | [<img src="../../photos/pcb_03_installed_rear_powered.jpg" alt="Powered Klipper Nextruder v1 PCB wired on Sovol Zero rear" width="130">](../../photos/pcb_03_installed_rear_powered.jpg) |

### Measured performance on this mount

Even with the heavier Prusa Nextruder carriage, the rigid 5 mm 6061 aluminum mount holds tight probing repeatability and clean CoreXY resonance:

- **Load-cell Z probing (`PROBE_ACCURACY`):** 10 samples at bed center (`speed: 2.0`, `trigger_force: 75 g`) measured **`0.0028 mm` total range** (`0.00084 mm` std dev), confirming the 2-piece aluminum carriage is stiff enough for direct nozzle-tap probing.
- **Input shaper (`SHAPER_CALIBRATE`, `ADXL345` over SPI):**
  - **Y axis:** single sharp peak at `~62–63 Hz` (`< 2%` cross-axis coupling) → **`MZV @ 63.8 Hz`** (`~11,500–12,000 mm/s²` recommended max accel; cleaner than the stock Sovol Zero's `2hump_ei @ 60.6 Hz`).
  - **X axis:** broad `48–105 Hz` gantry band matching the stock single-MGN9H X-beam signature (`3hump_ei` at `86.4 Hz` vs stock `86.2 Hz`) → **`2hump_ei @ 76.0 Hz`** (`~6,600 mm/s²` low-smoothing accel, `< 5%` residual across `48–105 Hz`) or **`3hump_ei @ 86.4 Hz`** (`~5,800 mm/s²`).
  - **Practical printing baseline:** `max_accel: 10000` ceiling in `[printer]` for fast travels/infill, paired with `4,500–5,500 mm/s²` on outer walls and `6,000–6,500 mm/s²` on inner walls in the slicer.

## Hardware

- **Nextruder standoffs:** `3×` M3 male-female hex standoffs (`10 mm` body, `6 mm` stud, `5.5 mm` AF).
- **Front plate to top bridge:** `4×` M3x8 low-head (DIN 7984).
- **Top bridge to MGN9H block:** `4×` M3x8 countersunk (ISO 10642).
- **Nextruder to standoffs:** `2×` M3x25 ISO 4762 (upper-right becomes M3x30 when part cooling is fitted) and `1×` M3x12 low-head (centre hole, under the heatsink fan).
- **X limit switch:** `2×` M3x10 (stock switch) or `2×` M2x12 + M2 nuts (compact microswitch), plus `1×` small zip tie (`2.5 mm` wide) through the left-side `2× Ø3.4 mm` holes for cable strain relief.
- **Belt clamps:** reuse the stock M3x12 screws.
- **PCB holder foot into top bridge:** `1×` M3x6 countersunk (ISO 10642).
- **Bed spacers:** `8×` M3x20 ISO 4762 (replacing the stock M3x10 support-plate screws).

## Machining on a Makera (Carvera, Carvera Air, Z1)

Feeds and speeds: use Makera Studio's 6061 presets for each tool, or your own tested values.

### Features & holes

All 14 threads are **M3×0.5**, right-hand, internal. Every M3 hole is pre-drilled **Ø2.5** (the pre-hole for Makera's M3 thread mill and for a cut tap). Do **not** use a forming tap (Ø2.8 pre-hole): the edge holes leave only `1.25 mm` wall to the plate faces.

| Part | Setup / face | Feature | Count | Size | Depth | Purpose |
|---|---|---|---|---|---|---|
| Front plate | Op 1 (front) | M3 thread | 3 | Ø2.5 | through, thread full | standoff studs |
| Front plate | Op 1 (front) | M3 thread | 2 | Ø2.5 | through, thread full | stock X switch (lower-left ear) |
| Front plate | Op 1 (front) | M2 clearance | 2 | Ø2.4 | through | compact microswitch (nuts behind) |
| Front plate | Op 1 (front) | clearance + counterbore | 4 | Ø3.4 through, Ø6.0 × 2.2 counterbore | through / 2.2 | joint screws into bridge |
| Front plate | Op 1 (front) | zip-tie holes | 2 | Ø3.4 through (`6.0 mm` pitch) | through | X-endstop cable strain relief (midway up left side) |
| Front plate *(hex variant)* | Op 1 (front) | rounded hex pockets | 4 | `7.5` AF, `R1.2` corners, `2.4` ribs | through | weight reduction (`-2.6 g`) |
| Front plate | Op 2 (left edge) | M3 thread | 2 | Ø2.5 | `6.5` full Ø (`7.25` tip), thread `6.0` | left belt clamp |
| Front plate | Op 3 (right edge) | M3 thread | 2 | Ø2.5 | `6.5` full Ø (`7.25` tip), thread `6.0` | right belt clamp |
| Top bridge | Op 1 (top) | clearance + counterbore + 90° countersink | 4 | Ø3.4 through; Ø6.6 × 0.3 counterbore; 90° countersink Ø6.0 -> Ø3.4 (`1.3` wide) | through / 0.3 / 0.3–1.6 | MGN9H block screws |
| Top bridge | Op 1 (top) | M3 thread | 1 | Ø2.5 | through, thread full | PCB holder foot |
| Top bridge | Op 4 (front edge) | M3 thread | 4 | Ø2.5 | `6.5` full Ø (`7.25` tip), thread `6.0` | joint screws from front plate |

- **Bridge countersinks:** the `Ø6.6 × 0.3` counterbore keeps the 90° chamfer radial width to `1.3 mm` so a 1/8" (`Ø3.175`) chamfer bit cuts it in one pass. The ISO 10642 head (`Ø6.0`) sits `0.3 mm` below the top face where the PCB holder foot rests — check with a screw that no head stands proud.
- **Rear countersinks:** the two rear countersinks intentionally break through the bridge's rear edge (the MGN9H block's rear holes sit close to that edge).
- **Minimum walls:** every hole is modelled as machined, including 118° drill points on the blind edge holes. The build checks `>= 0.8 mm` metal between all features; the thinnest wall is **`0.91 mm`** (front plate joint 4 to upper-right clamp hole; `1.09 mm` in the top bridge).

### Tools

Six tools, all 1/8" (`3.175 mm`) shank (fills one Carvera ATC rack; on Carvera Air / Z1, the order below uses each tool once per setup):

| # | Tool | Used for |
|---|---|---|
| `T1` | Drill Ø2.5 (`12 mm` flute) | all 14 M3 pre-holes (6 through in Op 1, 8 blind in Ops 2–4) |
| `T2` | Drill Ø2.4 *(optional)* | 2× M2 clearance holes in front plate (skip if using the stock M3 X limit switch) |
| `T3` | Single-flute metal flat end Ø2.0 × 8 | 10× Ø3.4 through holes (helical pocket: 4× plate joint, 2× plate zip-tie, 4× bridge), all 8 counterbores, and *(hex variant)* 4× hex lightening pockets |
| `T4` | Chamfering bit 90°, 1/8" shank | spot-drilling (especially Ops 2–4), bridge countersinks, `0.3 mm` thread lead-ins on M3 holes, optional edge break |
| `T5` | Thread mill 3.175 × M3 × 9 mm (Ø2.42, 0.5 pitch, 9 mm reach) | all 14 M3 threads |
| `T6` | Single-flute metal flat end Ø3.175 × 12 | outer contours (inner corners are `R2.0 > 1.588` tool radius) |

### Stock & setup

- **Stock & orientation (Makera Z1):** `150 × 100 × 5 mm` 6061 plate. Mount the plate **landscape (`150 mm` along X × `100 mm` along Y)** against the front-left L-bracket to stay clear of the Z1's back-right tool setter and keep clamps inside the bed along the back (`+Y`) edge. The raw nest in [`Sovol_Zero_Mount_CNC_Nested.step`](Sovol_Zero_Mount_CNC_Nested.step) is `54.5` (X) × `91.1 mm` (Y), so **rotate the nest `90°` in Makera Studio** (`91.1 mm` along X × `54.5 mm` along Y) for `~22.7 mm` front/back clamping margins and `~29 mm` end margins (or shift left to save a `~45 × 100 mm` offcut on the right for a spare bridge).
- **Workholding & spoilboard:** Drills and contours go up to `1.1 mm` past the bottom of the 5 mm plate. The Z1's black MDF bed is a sacrificial spoilboard, **but verify that no through-hole or outer contour lands over one of the steel M6 threaded inserts** (shift XY in CAM or place a thin sacrificial MDF/HDPE sheet underneath).
  - **Recommended:** blue painter's tape + CA glue under the whole plate (prevents center-of-plate chatter and flying parts on breakthrough; no tabs needed; release with mild heat or acetone) plus 2–3 perimeter clamps outside the toolpath as backup.
  - **If using clamps:** place 2 clamps along the back edge (`+Y`, pointing forward) and 1 at the front-right (pointing back) so nothing overhangs the bed; always put a **5 mm heel spacer** under the tail end of every `TOP CLAMP` so it presses flat, leave 3 tabs per part (`~3 × 0.6 mm`) on the contours if not taped, and slowly jog `Y` full-forward/full-back to verify enclosure clearance.
- **Zero:** XY at stock corner or centre, Z on the stock top face.
- **CAM import:** open [`Sovol_Zero_Mount_CNC_Nested.step`](Sovol_Zero_Mount_CNC_Nested.step) in Makera Studio (rotate `90°` for landscape stock). Op 1 is `+Z` for both parts (front plate front face, top bridge top face). If your CAM version needs 2D profiles, export the top faces to DXF/SVG and enter depths from the table above.

### Op 1: both parts flat (front plate front face up, top bridge top face up)

*(Drilling tip for **TiN-coated solid carbide drills** in 6061 aluminum: add a drop of WD-40, cutting oil, or IPA on each hole, use full-retract pecks of `0.5–0.8 mm`, and keep RPM moderate around `6,000–8,000 RPM` so aluminum chips don't gall onto the TiN flutes.)*

1. **`T4` (90° chamfer bit) — spot-and-chamfer *(optional in Op 1 if `T1`/`T2` are rigid stub solid carbide drills)*:** plunge `Z = -1.45 mm` (sharp point; subtract half the tip flat if blunt) on the 6× M3 hole centres (`Ø2.9 mm` cone = centering dimple + `0.2 mm` thread lead-in chamfer in one pass, keeping the `Ø3.175` shank clear of the surface) and `0.4 mm` deep on the 2× M2 holes if used. If you do this step, skip re-chamfering the M3 holes in step 5.
2. **`T1` (Ø2.5 drill):** peck-drill the 6 M3 holes through (plate: 3× standoff + 2× switch; bridge: 1× holder). Drill to **`6.1 mm`** at the tip (`5.0 + 0.3` breakthrough `+ 0.75` 118° tip) so full diameter clears the bottom.
3. **`T2` (Ø2.4 drill) *(optional)*:** peck-drill the plate's 2× M2 holes, same `6.1 mm` tip depth (skip if using the stock M3 switch).
4. **`T3` (Ø2.0 flat end):**
   - Helical-pocket all 10× Ø3.4 through holes to `5.3 mm` (4× plate joint, 2× plate left-side zip-tie, 4× bridge).
   - Pocket the plate's 4× counterbores (`Ø6.0 × 2.2` deep).
   - Pocket the bridge's 4× counterbores (`Ø6.6 × 0.3` deep).
   - *(Hex variant only)* Pocket the 4× rounded hexagons (`7.5 mm` AF, `R1.2` corners) through to `5.2 mm` (ramped entry, light finishing pass).
5. **`T4` (90° chamfer bit):**
   - Cut the bridge's 4× countersinks from `Ø6.0` to `Ø3.4` (`1.3 mm` radial width, `Z -0.3` down to `-1.6 mm`) using **circular/2D chamfer interpolation in 2–3 Z passes** (not a straight drill plunge — these are `Ø6.0 mm`, wider than the bit, so they must follow `T3`). Check your bit's tip-flat diameter in Makera Studio (`1.3 mm` chamfer on a `1.588 mm` radius bit leaves only `~0.1–0.2 mm` margin to the cylindrical shoulder), and test-fit an ISO 10642 M3 screw before releasing the part.
   - Chamfer the 6× M3 holes `0.2–0.3 mm` as thread lead-ins *(if not already spotted-and-chamfered in step 1)*.
6. **`T5` (M3 thread mill):** thread all 6× Ø2.5 holes (`M3×0.5`, right-hand, internal, **climb milling bottom-up** in **2–3 radial passes**, e.g. `0.15 / 0.08 / 0.00 mm`, full `5.0 mm`; the mill dips `~0.5 mm` into the spoilboard to finish the bottom turn).
7. **`T6` (Ø3.175 flat end):** outside contour both parts to `5.2 mm` deep (climb milling, ramped entry, light spring pass). If clamped rather than taped, leave 3 tabs per part (`~3 × 0.6 mm`).
8. **`T4` *(optional edge break)*:** if taped down (no tabs), run a `0.3 mm` outer edge break *after* `T6` for a clean burr-free bevel without cutting a groove in solid stock.
9. **Release & deburr:** lift parts, trim any tabs, deburr bottom edges (and hex rims), and test every thread with an M3 screw.

### Ops 2–4: blind edge holes (part standing in a vise)

- **Clamping & zero:** clamp the part vertically on parallels with the target edge up and level. Probe both 5 mm faces to set X zero on the exact thickness centre (`2.5 mm` from each face — a `0.3 mm` error leaves `0.95 mm` wall on one side).
- **Per-op tool sequence** (3 tool loads total — `T4` does spot-drill and thread lead-in chamfer in one pass; draw a `5 mm` wide edge rectangle with Ø2.5 circles at the positions below):
  1. `T4`: **spot-and-chamfer** — slow plunge with a drop of oil/WD-40 to **`Z = -1.45 mm`** (sharp point; subtract half the tip flat if blunt) on every hole centre. Cuts a `Ø2.9 mm` cone that both centers `T1` on the narrow `5 mm` edge (protecting the `1.25 mm` side walls) and leaves a finished `0.2 mm` M3 thread lead-in chamfer.
  2. `T1`: peck-drill `6.5 mm` full diameter (`7.25 mm` to drill tip) with lubrication and full-retract pecks (`0.5–0.8 mm`). **Do not drill deeper than `6.5 mm` full Ø** — the thinnest wall to the adjacent front-plate counterbore is `0.91 mm`.
  3. `T5`: thread mill `M3×0.5` (**climb milling bottom-up, 2–3 radial passes**) to `6.0 mm` deep (stop at **`5.5–5.8 mm`** if your thread mill has a blunt unthreaded nose so it cannot bottom out at `6.5 mm`).
- **Z height check:** verify `vise height + standing part (up to 60.2 mm) + tool stickout` fits under the spindle before homing/running (`Z1` Z travel is `100 mm`).

| Op | Part & edge up | Hole centres along edge | Watch out |
|---|---|---|---|
| **2** | Front plate, **left** edge (switch-ear side) | `8.0` and `30.0 mm` below the plate's top edge | The switch ear rises `10.5 mm` above this edge, `5.3 mm` from the lower hole (inside an ER11 collet nut's `9.5 mm` radius): set tool stickout **`>= 20 mm`** below the collet nut for `T1`/`T4`/`T5` (`12 mm` drill flute and `9 mm` thread-mill reach both clear the `6.5 mm` depth), and check total Z height against Z1's `100 mm` Z travel. |
| **3** | Front plate, **right** edge | `8.0` and `30.0 mm` below the plate's top edge | — |
| **4** | Top bridge, **front** edge (square corners; rear corners are rounded) | `2.5`, `11.0`, `18.0`, and `26.5 mm` from the **printer-right end** (the end nearer the single Ø2.5 holder hole, `12.6 mm` away) | The `2.5 mm` hole sits `1.25 mm` from the end: stand the bridge on its rear edge with vise jaws spanning its full length. |

- **Without a thread mill:** drill as above and hand-tap `M3×0.5` with cutting oil (use a spiral-flute or bottoming tap on the blind edge holes: half turn in, quarter turn back).
- **Dry fit:** bolt the front plate to the top bridge (`4×` M3x8 low-head), bolt the bridge to the MGN9H block (`4×` M3x8 countersunk), and cross-check against the printed fit-test part.
