# Sovol Zero mount

Mounts the Prusa Core One Nextruder on the Sovol Zero's X carriage (MGN9H block). Two CNC parts are cut from a single 5 mm 6061 aluminum plate while reusing the stock belt clamps and X limit switch. Two printed spacers raise the bed 11 mm to match the new nozzle height. Generic frames, clearances, and the mounting interface are in [`../README.md`](../README.md).

![Sovol Zero integration](renders/Sovol_Zero_Mount_Integration.png)

## Parts & files

| Part | Files | Made by | Notes |
|---|---|---|---|
| Front plate (solid) | [`Sovol_Zero_Mount_Front_Plate.step`](Sovol_Zero_Mount_Front_Plate.step) / [`.stl`](Sovol_Zero_Mount_Front_Plate.stl) | CNC, 5 mm 6061 | `54.5 × 60.2 mm`, `27.7 g`. Holds the Nextruder on 3× 10 mm standoffs; tapped side edges for the stock belt clamps; lower-left ear for the X limit switch with a `4.5 × 2.2 mm` zip-tie slot at the top for endstop cable strain relief. |
| Front plate (hex) | [`Sovol_Zero_Mount_Front_Plate_Hex.step`](Sovol_Zero_Mount_Front_Plate_Hex.step) / [`.stl`](Sovol_Zero_Mount_Front_Plate_Hex.stl) | CNC, 5 mm 6061 | `54.5 × 60.2 mm`, `23.2 g` (`-4.6 g` / `-16%`). Drop-in variant of the front plate with 7× rounded through-cut hexagons (`7.5 mm` AF, `2.4 mm` ribs, `R1.2` corners for `T3` Ø2.0) centred around the middle standoff boss. |
| Top bridge | [`Sovol_Zero_Mount_Top_Bridge.step`](Sovol_Zero_Mount_Top_Bridge.step) / [`.stl`](Sovol_Zero_Mount_Top_Bridge.stl) | CNC, 5 mm 6061 | `35.0 × 24.9 mm`, `10.6 g`. Bolts to the MGN9H block; front edge carries the front plate; top face carries the PCB holder foot (`1× M3`). |
| Both, nested | [`Sovol_Zero_Mount_CNC_Nested.step`](Sovol_Zero_Mount_CNC_Nested.step) | — | Both CNC plates (solid front plate + top bridge) flat on `Z = 0`, Op 1 face up, 6 mm apart (`54.5 × 91.1 mm`). Swap in `Sovol_Zero_Mount_Front_Plate_Hex.step` to cut the hex variant. |
| Fit test | [`Sovol_Zero_Mount_Fit_Test.step`](Sovol_Zero_Mount_Fit_Test.step) / [`.stl`](Sovol_Zero_Mount_Fit_Test.stl) | 3D print | Both CNC parts fused into one solid. Print to verify fit before cutting aluminum (not for printing: the load cell requires a stiff metal carriage). |
| Bed spacer (2×) | [`Sovol_Zero_Bed_Spacer.step`](Sovol_Zero_Bed_Spacer.step) / [`.stl`](Sovol_Zero_Bed_Spacer.stl) | 3D print | Raises the bed 11 mm; replace the 8× stock M3x10 support-plate screws with M3x22. |
| Assemblies | [`Sovol_Zero_Mount_Assembly.step`](Sovol_Zero_Mount_Assembly.step), [`Sovol_Zero_Mount_Integration.step`](Sovol_Zero_Mount_Integration.step), [`Sovol_Zero_Bed_Raise.step`](Sovol_Zero_Bed_Raise.step) | — | Verification / inspection only. |

| Front plate (solid) | Front plate (hex) | Top bridge |
| :---: | :---: | :---: |
| ![Front plate](renders/Sovol_Zero_Mount_Front_Plate.png) | ![Front plate hex](renders/Sovol_Zero_Mount_Front_Plate_Hex.png) | ![Top bridge](renders/Sovol_Zero_Mount_Top_Bridge.png) |

| Mount assembly | Raised bed (left Z connector) |
| :---: | :---: |
| ![Mount assembly](renders/Sovol_Zero_Mount_Assembly.png) | ![Bed raise](renders/Sovol_Zero_Bed_Raise.png) |

![CNC nesting](renders/Sovol_Zero_Mount_CNC_Nested.png)

## Hardware

- **Nextruder standoffs:** `3×` M3 male-female hex standoffs (`10 mm` body, `6 mm` stud, `5.5 mm` AF).
- **Front plate to top bridge:** `4×` M3x8 low-head (DIN 7984).
- **Top bridge to MGN9H block:** `4×` M3x8 countersunk (ISO 10642).
- **Nextruder to standoffs:** `2×` M3x25 ISO 4762 (upper-right becomes M3x30 when part cooling is fitted) and `1×` M3x12 low-head (centre hole, under the heatsink fan).
- **X limit switch:** `2×` M3x10 (stock switch) or `2×` M2x12 + M2 nuts (compact microswitch), plus `1×` small zip tie (`2.5 mm` wide) through the top ear slot for cable strain relief.
- **Belt clamps:** reuse the stock M3x12 screws.
- **PCB holder foot into top bridge:** `1×` M3x6 countersunk (ISO 10642).
- **Bed spacers:** `8×` M3x22 ISO 4762 (replacing the stock M3x10 support-plate screws).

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
| Front plate | Op 1 (front) | rounded through-slot | 1 | `4.5 × 2.2`, `R1.1` ends | through | X-endstop cable zip-tie slot (top of ear) |
| Front plate *(hex variant)* | Op 1 (front) | rounded hex pockets | 7 | `7.5` AF, `R1.2` corners, `2.4` ribs | through | weight reduction (`-4.6 g`) |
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
| `T2` | Drill Ø2.4 | 2× M2 clearance holes in front plate |
| `T3` | Single-flute metal flat end Ø2.0 × 8 | 8× Ø3.4 through holes (helical pocket), all 8 counterbores, endstop ear zip-tie slot, and *(hex variant)* 7× hex lightening pockets |
| `T4` | Chamfering bit 90°, 1/8" shank | bridge countersinks, `0.3 mm` thread lead-ins on M3 holes, optional edge break |
| `T5` | Thread mill 3.175 × M3 × 9 mm (Ø2.42, 0.5 pitch, 9 mm reach) | all 14 M3 threads |
| `T6` | Single-flute metal flat end Ø3.175 × 12 | outer contours (inner corners are `R2.0 > 1.588` tool radius) |

### Stock & setup

- **Stock:** `150 × 100 × 5 mm` 6061 plate. The nest is `54.5 × 91.1 mm`; align the stock's `150 mm` side along the nest's Y axis (`91.1 mm`) for ~22 mm side margins and ~29 mm end margins (or shift to one end to save a `55 × 100 mm` piece for a spare bridge).
- **Workholding:** drills and contours go through, so use a flat sacrificial spoilboard. Either painter's tape + CA glue (no tabs needed; release with mild heat or acetone) or perimeter clamps with tabs on the contours.
- **Zero:** XY at stock corner or centre, Z on the stock top face.
- **CAM import:** open [`Sovol_Zero_Mount_CNC_Nested.step`](Sovol_Zero_Mount_CNC_Nested.step) in Makera Studio. Op 1 is `+Z` for both parts (front plate front face, top bridge top face). If your CAM version needs 2D profiles, export the top faces to DXF/SVG and enter depths from the table above.

### Op 1: both parts flat (front plate front face up, top bridge top face up)

1. **`T1` (Ø2.5 drill):** peck-drill the 6 M3 holes through (plate: 3× standoff + 2× switch; bridge: 1× holder). Drill to **`6.1 mm`** at the tip (`5.0 + 0.3` breakthrough `+ 0.75` 118° tip) so full diameter clears the bottom.
2. **`T2` (Ø2.4 drill):** peck-drill the plate's 2× M2 holes, same `6.1 mm` tip depth.
3. **`T3` (Ø2.0 flat end):**
   - Helical-pocket all 8× Ø3.4 through holes to `5.3 mm` (4× plate, 4× bridge).
   - Pocket the plate's 4× counterbores (`Ø6.0 × 2.2` deep).
   - Pocket the bridge's 4× counterbores (`Ø6.6 × 0.3` deep).
   - Pocket the plate's endstop ear zip-tie slot (`4.5 × 2.2 mm`, `R1.1` ends) through to `5.2 mm` (ramped entry).
   - *(Hex variant only)* Pocket the 7× rounded hexagons (`7.5 mm` AF, `R1.2` corners) through to `5.2 mm` (ramped entry, light finishing pass).
4. **`T4` (90° chamfer bit):**
   - Cut the bridge's 4× countersinks from `Ø6.0` to `Ø3.4` (`1.3 mm` wide, `Z -0.3` down to `-1.6 mm`; 3D chamfer on the cone face or 2D chamfer on the Ø3.4 edge starting `0.3 mm` down).
   - Chamfer the 6× M3 holes `0.3 mm` as thread lead-ins.
   - *(Optional)* `0.3 mm` outer edge break while held.
5. **`T5` (M3 thread mill):** thread all 6× Ø2.5 holes (`M3×0.5`, right-hand, internal, full `5.0 mm`; the mill dips `~0.5 mm` into the spoilboard to finish the bottom turn).
6. **`T6` (Ø3.175 flat end):** outside contour both parts to `5.2 mm` deep (climb milling, ramped entry, light spring pass). If clamped rather than taped, leave 3 tabs per part (`~3 × 0.6 mm`).
7. **Release & deburr:** lift parts, trim any tabs, deburr bottom edges (and hex/slot rims), and test every thread with an M3 screw.

### Ops 2–4: blind edge holes (part standing in a vise)

- **Clamping & zero:** clamp the part vertically on parallels with the target edge up and level. Probe both 5 mm faces to set X zero on the exact thickness centre (`2.5 mm` from each face — a `0.3 mm` error leaves `0.95 mm` wall on one side).
- **Per-op tool sequence** (draw a `5 mm` wide edge rectangle with Ø2.5 circles at the positions below):
  1. `T1`: peck-drill `6.5 mm` full diameter (`7.25 mm` to drill tip).
  2. `T4`: `0.3 mm` thread lead-in chamfer.
  3. `T5`: thread mill `M3×0.5`, `6.0 mm` deep.
- **Z height check:** verify vise + standing part (up to `60.2 mm`) + tool stickout fit under the spindle (`Z1` Z travel is `100 mm`).

| Op | Part & edge up | Hole centres along edge | Watch out |
|---|---|---|---|
| **2** | Front plate, **left** edge (switch-ear side) | `8.0` and `30.0 mm` below the plate's top edge | The switch ear rises `10.5 mm` above this edge, `5.3 mm` from the lower hole: set tool stickout `>= 19 mm` so the collet nut clears it (`12 mm` drill flute and `9 mm` thread-mill reach both clear the `6.5 mm` depth). |
| **3** | Front plate, **right** edge | `8.0` and `30.0 mm` below the plate's top edge | — |
| **4** | Top bridge, **front** edge (square corners; rear corners are rounded) | `2.5`, `11.0`, `18.0`, and `26.5 mm` from the **printer-right end** (the end nearer the single Ø2.5 holder hole, `12.6 mm` away) | The `2.5 mm` hole sits `1.25 mm` from the end: stand the bridge on its rear edge with vise jaws spanning its full length. |

- **Without a thread mill:** drill as above and hand-tap `M3×0.5` with cutting oil (use a spiral-flute or bottoming tap on the blind edge holes: half turn in, quarter turn back).
- **Dry fit:** bolt the front plate to the top bridge (`4×` M3x8 low-head), bolt the bridge to the MGN9H block (`4×` M3x8 countersunk), and cross-check against the printed fit-test part.
