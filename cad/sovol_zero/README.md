# Sovol Zero mount

Mounts the Nextruder on the Sovol Zero's X carriage (MGN9H block). Two CNC parts are cut from one 5 mm 6061 plate. The stock belt clamps and X limit switch are reused. Two printed spacers raise the bed to the new nozzle height. Frames, clearances and the generic interface are described in [`../README.md`](../README.md).

| Part | Files | Made by | Notes |
|---|---|---|---|
| Front plate | [`Sovol_Zero_Mount_Front_Plate.step`](Sovol_Zero_Mount_Front_Plate.step) / [`.stl`](Sovol_Zero_Mount_Front_Plate.stl) | CNC, 5 mm 6061 | `54.5 x 60.2 mm`, 26.0 g. The Nextruder hangs on its front face (3 standoffs); a 2.0 mm deep, 10.0 mm wide curved channel routes the heater & thermistor leads from the bottom edge to the left edge; belt clamps on its side edges; X switch on the lower left ear. |
| Top bridge | [`Sovol_Zero_Mount_Top_Bridge.step`](Sovol_Zero_Mount_Top_Bridge.step) / [`.stl`](Sovol_Zero_Mount_Top_Bridge.stl) | CNC, 5 mm 6061 | `35.0 x 24.9 mm`, 10.6 g. Sits on the MGN9H block; the front plate bolts to its front edge; the PCB holder's foot screws into its top. |
| Both, nested | [`Sovol_Zero_Mount_CNC_Nested.step`](Sovol_Zero_Mount_CNC_Nested.step) | | Both parts flat on `Z = 0`, Op 1 face up, 6 mm apart (`54.5 x 91.1 mm`). Start the CAM from this file. |
| Fit test | [`Sovol_Zero_Mount_Fit_Test.step`](Sovol_Zero_Mount_Fit_Test.step) / [`.stl`](Sovol_Zero_Mount_Fit_Test.stl) | 3D print | Both CNC parts fused into one piece. Print it and check the fit on the printer before you cut metal. Not a replacement: the load cell needs a stiff carriage. |
| Bed spacer (2x) | [`Sovol_Zero_Bed_Spacer.step`](Sovol_Zero_Bed_Spacer.step) / [`.stl`](Sovol_Zero_Bed_Spacer.stl) | 3D print | Raises the bed 11 mm; M3x22 replace the stock M3x10. |
| Assembly, integration | [`Sovol_Zero_Mount_Assembly.step`](Sovol_Zero_Mount_Assembly.step), [`Sovol_Zero_Mount_Integration.step`](Sovol_Zero_Mount_Integration.step), [`Sovol_Zero_Bed_Raise.step`](Sovol_Zero_Bed_Raise.step) | | For checking only. |

![CNC nesting](renders/Sovol_Zero_Mount_CNC_Nested.png)

![Mount assembly](renders/Sovol_Zero_Mount_Assembly.png)

**Hardware:**
- 3x M3 male-female hex standoffs, 10 mm body, 6 mm stud.
- Front plate to bridge: 4x M3x8 low head (DIN 7984).
- Bridge to MGN9H block: 4x M3x8 countersunk (ISO 10642).
- Nextruder: 2x M3x25 and 1x M3x12 low head.
- X switch: 2x M3x10 (stock switch) or 2x M2x12 + nuts (compact microswitch).
- Belt clamps: the stock M3x12.
- PCB holder foot into the bridge: 1x M3x5 button head.

## Machining on a Makera (Carvera, Carvera Air, Z1)

Feeds and speeds: use what Makera Studio suggests for each tool in 6061, or your own values.

### Holes and threads

All threads are M3x0.5, right-hand, internal. Every M3 hole is drilled Ø2.5: the pre-hole Makera's M3 thread mill asks for, and the tap drill for a cut tap. Do not use a forming tap (Ø2.8 pre-hole): the edge holes have only 1.25 mm of wall to the faces.

| Part | Face | Feature | Count | Size | Depth | Purpose |
|---|---|---|---|---|---|---|
| Front plate | front (Op 1) | M3 thread | 3 | Ø2.5 | through, thread full | standoff studs (from the front) |
| Front plate | front (Op 1) | M3 thread | 2 | Ø2.5 | through, thread full | stock X switch (lower left ear) |
| Front plate | front (Op 1) | M2 clearance | 2 | Ø2.4 | through | compact microswitch, nuts behind |
| Front plate | front (Op 1) | clearance + counterbore | 4 | Ø3.4 through, Ø6.0 x 2.2 counterbore | | joint screws into the bridge |
| Front plate | front (Op 1) | curved open pocket | 1 | 10.0 wide, R16.5 / R26.5 arc, R2.0 exit blends | 2.0 | heater & thermistor cable channel |
| Front plate | left edge (Op 2) | M3 thread | 2 | Ø2.5 | 6.5 at full Ø (drill point to 7.25), thread 6.0 | left belt clamp |
| Front plate | right edge (Op 3) | M3 thread | 2 | Ø2.5 | 6.5 at full Ø, thread 6.0 | right belt clamp |
| Top bridge | top (Op 1) | clearance + counterbore + 90° countersink | 4 | Ø3.4 through; Ø6.6 x 0.3 counterbore; below it a countersink from Ø6.0 to Ø3.4 (1.3 mm wide) | | MGN9H block screws |
| Top bridge | top (Op 1) | M3 thread | 1 | Ø2.5 | through, thread full | PCB holder foot |
| Top bridge | front edge (Op 4) | M3 thread | 4 | Ø2.5 | 6.5 at full Ø, thread 6.0 | joint screws from the front plate |

- **Bridge countersinks:** the counterbore lets a 1/8" chamfer bit cut them. Its cone is only 3.175 mm across, too small for a plain countersink to Ø6.6 at the face (1.6 mm wide). The ISO 10642 head (Ø6.0) sits on the countersink with its top 0.3 mm below the face, where the PCB holder's foot rests: check with a screw that no head stands proud.
- **Rear countersinks:** the two rear ones break through the bridge's rear edge. This is intended (the block's holes are that close to its rear face).
- **Hole spacing:** the parts model every hole as cut, including the drill points of the blind edge holes. Their build fails if any two holes leave less than 0.8 mm of metal; the thinnest wall is 0.94 mm.

### Tools

Six tools, all with a 1/8" (3.175 mm) shank: on the Carvera, one per tool-changer slot.

| # | Tool | Used for |
|---|---|---|
| T1 | Drill Ø2.5 (12 mm flute) | all 14 M3 pre-holes, through and blind |
| T2 | Drill Ø2.4 | the 2 M2 holes |
| T3 | Single-flute metal flat end Ø2.0 x 8 | the 8 Ø3.4 holes (helical: larger than the 3.175 drill), all counterbores |
| T4 | Chamfering bit 90°, 1/8" shank | bridge countersinks, 0.3 mm lead-in on the M3 holes, optional edge break |
| T5 | Thread mill 3.175 x M3 x 9 mm (Ø2.42, 0.5 pitch, 9 mm reach) | all M3 threads |
| T6 | Single-flute metal flat end Ø3.175 x 12 | front-plate cable channel pocket (2.0 mm deep) and outer contours (inside corners are R2, larger than the tool radius) |

On the Carvera Air and Z1 you change tools by hand; the order below uses each tool once per setup.

### Stock and setup

- **Stock:** 150 x 100 x 5 mm 6061. The nest is 54.5 x 91.1 mm. Lay the stock with its 150 mm side along the nest's 91.1 mm side (the Y axis in the nested STEP). That leaves about 22 mm on each long side and 29 mm at each end for clamps. Or push the nest to one end to keep a 55 x 100 mm piece for a second bridge.
- **Workholding:** the drills and contours go through, so put the stock on a flat sacrificial board. Choose one:
  - Painter's tape on stock and board, glued together with CA glue: no tabs needed, and the parts come off with a little heat or acetone.
  - Clamps in the margins, with tabs on the contours.
- **Zero:** set XY at a stock corner (or the centre) and Z on the stock's top face.
- **CAM:** import [`Sovol_Zero_Mount_CNC_Nested.step`](Sovol_Zero_Mount_CNC_Nested.step) into Makera Studio. Op 1 is its +Z face for both parts: the front plate's front face and the bridge's top face. If your version will not take the STEP, export the top face as DXF / SVG from any CAD program, and enter depths by hand from the table above.
- **Operation names:** this guide uses MakeraCAM's names (drilling, pocket, chamfer, thread milling, contour). Makera Studio may name them differently.

### Op 1: both parts flat (front plate front face up, bridge top face up)

1. **T1, Ø2.5 drill.** Peck-drill the 6 M3 holes through:
   - plate: 3 standoff holes and 2 switch holes;
   - bridge: 1 holder hole.

   The full diameter must clear the bottom, so drill to 6.1 mm at the point (5 mm + 0.3 + the 0.75 mm point) if the depth is measured to the tip.
2. **T2, Ø2.4 drill.** The plate's 2 M2 holes, same depth.
3. **T3, Ø2.0 flat end.**
   - Pocket (helically) the 8 Ø3.4 holes through to 5.3 mm: 4 in the plate, 4 in the bridge.
   - Pocket the plate's 4 counterbores, Ø6.0 x 2.2 deep.
   - Pocket the bridge's 4 counterbores, Ø6.6 x 0.3 deep.
4. **T4, chamfer bit.**
   - **Bridge countersinks:** a countersink from Ø6.0 to Ø3.4 at the floor of each Ø6.6 counterbore, 1.3 mm wide, from 0.3 to 1.6 mm deep. Use a 3D chamfer on the cone face of the STEP, or a 2D chamfer on the Ø3.4 hole edge, starting 0.3 mm down.
   - Chamfer the 6 M3 holes 0.3 mm, as a lead-in for the thread.
   - Optionally, a 0.3 mm chamfer along both outlines. It is cut now, while the parts are still held.
5. **T5, thread mill.** Thread the 6 Ø2.5 holes: M3x0.5, right-hand, internal, the full 5 mm. The mill may dip about 0.5 mm into the board to thread the last turn.
6. **T6, Ø3.175 flat end.**
   - Pocket the front plate's curved cable channel, 2.0 mm deep (open pocket exiting the bottom and left edges; 3.0 mm floor remains).
   - Outside contour, 5.2 mm deep, climb, ramped entry, with a light spring pass. If clamped, add 3 tabs per part (about 3 mm wide, 0.6 mm tall).
7. **Release.** Lift the parts and trim the tabs. Deburr the bottom edges with a file or deburring tool, then test every thread with an M3 screw.

### Ops 2–4: edge holes, part standing in a vise

- **Clamping:** clamp the part on its edge between the vise jaws, on parallels, with the edge to be drilled up and level. Find both faces and set X zero on the thickness centre: the holes sit 2.5 mm from each face, so a 0.3 mm error leaves 0.95 mm of wall on one side.
- **CAM:** draw the edge as a 5 mm wide rectangle with Ø2.5 circles at the positions below. Run:
  - T1: peck drill, 6.5 mm at full diameter (7.25 at the point);
  - T4: 0.3 mm chamfer;
  - T5: M3 thread, 6.0 mm deep.
- **Height:** check that the vise, the part on edge (up to 60 mm) and the tool fit under the spindle. The Z1's Z travel is 100 mm.

| Op | Part, edge up | Hole positions along the edge | Watch out |
|---|---|---|---|
| 2 | Front plate, **left** edge (the side with the switch ear) | 8.0 and 30.0 mm below the plate's top edge | The ear rises 10.5 mm above this edge, 5.3 mm from the lower hole: set tool stickout to at least 19 mm so the collet nut clears it (the 12 mm drill flute and the thread mill's 9 mm reach both cover the 6.5 mm) |
| 3 | Front plate, **right** edge | 8.0 and 30.0 mm below the plate's top edge | |
| 4 | Top bridge, **front** edge (square corners; the rear corners are rounded) | 2.5, 11.0, 18.0 and 26.5 mm from the printer-right end (the end nearer the single Ø2.5 hole) | The hole at 2.5 mm is 1.25 mm from the end: stand the bridge on its rear edge, with the jaws over its full length |

- **Without a thread mill:** drill as above and hand-tap M3x0.5 with cutting oil. On the blind edge holes use a spiral-flute or bottoming tap: half a turn in, a quarter turn back.
- **Test fit:** bolt the plate to the bridge (4x M3x8 low head), and the bridge to the block. Compare with the printed fit test.
