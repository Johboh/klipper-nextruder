# Machining the Sovol Zero mount

How to cut the [front plate and top bridge](README.md) from 5 mm 6061 aluminum on a Makera Carvera, Carvera Air or Z1. I made mine on a Z1. The depths and the order work for other small CNCs too.

Both plates are cut flat in one go (Op 1). After that, three edges get threaded holes with the part standing in a vise (Op 2–4). For feeds and speeds, start with the 6061 presets in Makera Studio.

| Op 1 | Edge holes in the vise | Finished plates |
| :---: | :---: | :---: |
| [<img src="../../photos/cnc_01_op1_nested.jpg" alt="Both plates being cut from one sheet" width="250">](../../photos/cnc_01_op1_nested.jpg) | [<img src="../../photos/cnc_02_vise_side_holes.jpg" alt="Front plate standing in a vise" width="250">](../../photos/cnc_02_vise_side_holes.jpg) | [<img src="../../photos/cnc_03_finished_plates.jpg" alt="Finished front plate and top bridge" width="250">](../../photos/cnc_03_finished_plates.jpg) |

## Tools

All with a 1/8" (3.175 mm) shank.

| | Tool | For |
|---|---|---|
| T1 | Drill Ø2.5, 12 mm flute | All 14 M3 threads |
| T2 | Drill Ø2.4 | The two M2 holes. Skip it if you use the stock X switch. |
| T3 | Flat end mill Ø2.0 × 8, single flute | Ø3.4 holes, counterbores, hexagons |
| T4 | Chamfer bit, 90° | Spot drilling, countersinks, thread lead-ins |
| T5 | Thread mill M3, 0.5 pitch, 9 mm reach | All 14 M3 threads |
| T6 | Flat end mill Ø3.175 × 12, single flute | Outer contours |

No thread mill? Tap by hand with cutting oil, and use a spiral-flute or bottoming tap for the edge holes. Don't use a forming tap. It needs a bigger hole, and the wall next to the edge holes is only 1.25 mm.

## Holes

M3 threads are M3x0.5, drilled Ø2.5. All sizes in mm.

| Part | Op | Feature | Count | Size | Depth |
|---|---|---|---|---|---|
| Front plate | 1 | M3 thread, standoffs | 3 | Ø2.5 | through |
| | 1 | M3 thread, stock X switch | 2 | Ø2.5 | through |
| | 1 | Hole, M2 microswitch | 2 | Ø2.4 | through |
| | 1 | Hole with counterbore, to the bridge | 4 | Ø3.4, counterbore Ø6.0 | through, counterbore 2.2 |
| | 1 | Hole, zip tie | 2 | Ø3.4, 6.0 apart | through |
| | 1 | Hexagon, hex version only | 4 | 7.5 across flats, R1.2 corners | through |
| | 2 | M3 thread, left belt clamp | 2 | Ø2.5 | 6.5 (7.25 at the tip), thread 6.0 |
| | 3 | M3 thread, right belt clamp | 2 | Ø2.5 | 6.5 (7.25 at the tip), thread 6.0 |
| Top bridge | 1 | Countersunk hole, rail block | 4 | Ø3.4, counterbore Ø6.6, countersink 90° Ø6.0 to Ø3.4 | through, counterbore 0.3, countersink from 0.3 to 1.6 |
| | 1 | M3 thread, PCB holder | 1 | Ø2.5 | through |
| | 4 | M3 thread, to the front plate | 4 | Ø2.5 | 6.5 (7.25 at the tip), thread 6.0 |

- The shallow Ø6.6 counterbore lets a 1/8" chamfer bit cut the countersink in one go around. It also puts the screw heads 0.3 mm below the surface.
- The two rear countersinks break through the rear edge of the bridge. That is intended.
- The thinnest wall is 0.91 mm, in the front plate between a counterbore and the upper right belt clamp hole. Don't drill the edge holes deeper than in the table.

## Stock and clamping

The stock is a 150 × 100 × 5 mm plate, with the long side along X. Open [Sovol_Zero_Mount_CNC_Nested.step](Sovol_Zero_Mount_CNC_Nested.step) in Makera Studio and rotate it 90°, so that it takes 91.1 mm along X and 54.5 mm along Y. That leaves about 22 mm at the front and back for clamps. For the hex version, swap in [that front plate](Sovol_Zero_Mount_Front_Plate_Hex.step).

![Both plates side by side](renders/Sovol_Zero_Mount_CNC_Nested.png)

- **Hold it down** with painter's tape and CA glue under the whole plate, plus 2–3 clamps outside the toolpath. The tape stops the middle from chattering and keeps the parts from coming loose at the end. Heat or acetone releases it.
- **With clamps only,** leave 3 tabs per part, about 3 × 0.6 mm. Put two clamps at the back edge and one at the front right, with a 5 mm spacer under the tail of each so that they press flat. Jog Y slowly to both ends to check that they clear the enclosure.
- **Steel inserts:** the tools go up to 1.1 mm below the plate. On the Z1, check that no hole or contour is above one of the M6 inserts in the bed, or put a thin sheet of MDF under the plate.
- **Zero** is at the corner or center of the stock in XY, and on top of the stock in Z.

## Op 1: both plates, flat

The front of the front plate and the top of the bridge face up. When drilling, use a drop of cutting oil, WD-40 or IPA per hole, retract fully every 0.5–0.8 mm, and stay around 6,000–8,000 RPM so that the aluminum doesn't stick to the drill.

1. **T4, spot drill.** 1.45 mm deep on the six M3 holes, which also makes the thread lead-in. 0.4 mm on the M2 holes. You can skip this if your drills are short solid carbide ones.
2. **T1, drill** the six M3 holes, 6.1 mm deep at the tip.
3. **T2, drill** the two M2 holes, 6.1 mm deep at the tip.
4. **T3, mill:**
   - ten Ø3.4 holes, 5.3 mm deep
   - four counterbores in the front plate, Ø6.0 × 2.2
   - four counterbores in the bridge, Ø6.6 × 0.3
   - the four hexagons, 5.2 mm deep, with ramped entry (hex version)
5. **T4, countersink** the four holes in the bridge, Ø6.0 to Ø3.4, from Z -0.3 to -1.6. Run it as a circular chamfer in 2–3 passes, not as a plunge, since the countersink is wider than the bit. Only 0.1–0.2 mm of the bit is left at the shoulder, so enter the tip diameter of your bit correctly. Chamfer the M3 holes 0.2–0.3 mm if you skipped step 1.
6. **Check a countersunk M3 screw** in the bridge before you release anything. The head must be below the surface.
7. **T5, thread** the six M3 holes the full 5 mm. Climb mill from the bottom up, in 2–3 passes. The tool goes about 0.5 mm into the bed.
8. **T6, cut the contours,** 5.2 mm deep, with ramped entry and a light last pass.
9. **T4, break the outer edges** 0.3 mm, if you want to and the parts are taped down without tabs.
10. Release the parts, deburr the bottom, and try an M3 screw in every thread.

## Op 2–4: edge holes

Clamp the plate standing on parallels in a vise, with the edge up and level. Find the center of the 5 mm thickness by probing both faces. If you are 0.3 mm off, the wall on one side is only 0.95 mm.

| Op | Edge up | Hole centers |
|---|---|---|
| 2 | Front plate, left (the side with the switch ear) | 8.0 and 30.0 mm from the top edge |
| 3 | Front plate, right | 8.0 and 30.0 mm from the top edge |
| 4 | Top bridge, front (the edge with square corners) | 2.5, 11.0, 18.0 and 26.5 mm from the right end, which is the end closest to the single PCB holder hole |

For each edge:

1. **T4, spot drill** 1.45 mm deep. This centers the drill and makes the thread lead-in.
2. **T1, drill** 6.5 mm deep, 7.25 mm at the tip, with oil and full retracts.
3. **T5, thread** 6.0 mm deep, or 5.5–5.8 mm if your thread mill has a blunt nose, so that it doesn't hit the bottom.

Before you start:

- **Height:** check that the vise, the part (up to 60.2 mm) and the tool fit under the spindle. The Z1 has 100 mm of Z travel.
- **Op 2:** the switch ear stands 10.5 mm above the edge, only 5.3 mm from the lower hole. Let the tools stick out at least 20 mm, or the collet nut hits it.
- **Op 4:** the first hole is 2.5 mm from the end. Let the jaws support the full length of the bridge.

The spot drilling depths are for a sharp tip. With a flat tip, subtract half its diameter.

## Check

Bolt the two plates together and to the rail block before you mount anything else.

| From above | From the front |
| :---: | :---: |
| [<img src="../../photos/cnc_04_mount_assembled.jpg" alt="Mount assembled, from above" width="250">](../../photos/cnc_04_mount_assembled.jpg) | [<img src="../../photos/cnc_05_mount_assembled_front.jpg" alt="Mount assembled, from the front" width="250">](../../photos/cnc_05_mount_assembled_front.jpg) |
