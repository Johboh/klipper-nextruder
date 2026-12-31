# Machining the Sovol Zero mount

How to cut the [front plate and top bridge](README.md) from 5 mm 6061 aluminum on a Makera Carvera, Carvera Air or Z1. I made mine on a Z1, and the steps, depths and speeds below are the ones I used unless it says otherwise. They should work on other small CNCs too.

Both plates are cut flat in one go (Op 1). After that, three edges get threaded holes with the part standing in a vise (Op 2–4). Makera Studio estimates about 40 minutes for Op 1 and about 10 minutes for each edge, without tool changes.

| Op 1 | Edge holes in the vise | Finished plates |
| :---: | :---: | :---: |
| [<img src="../../photos/cnc_01_op1_nested.jpg" alt="Both plates being cut from one sheet" width="250">](../../photos/cnc_01_op1_nested.jpg) | [<img src="../../photos/cnc_02_vise_side_holes.jpg" alt="Front plate standing in a vise" width="250">](../../photos/cnc_02_vise_side_holes.jpg) | [<img src="../../photos/cnc_03_finished_plates.jpg" alt="Finished front plate and top bridge" width="250">](../../photos/cnc_03_finished_plates.jpg) |

## Tools

All with a 1/8" (3.175 mm) shank. The speeds are for 6061 on a Z1. Feed and plunge are in mm/min, and step is the depth per turn or peck in mm.

| | Tool | For | RPM | Feed | Plunge | Step |
|---|---|---|---|---|---|---|
| T1 | Drill Ø2.5, 12 mm flute | All 14 M3 threads | 10,000 | | 100 | 0.2 |
| T2 | Drill Ø2.1 | The two M2 holes. Skip it if you use the stock X switch. | 10,000 | | 100 | 0.2 |
| T3 | Flat end mill Ø2.0 × 8, single flute | Ø3.4 holes, counterbores, hexagons | 12,000 | 500 | 200 | 0.15 |
| T4 | Chamfer bit 90°, 0.1 mm tip | Spot drilling, countersinks, thread lead-ins | 12,000 | 600 | 200 | 0.1–0.2 |
| T5 | Thread mill M3, 0.5 pitch, 9 mm reach | All 14 M3 threads | 13,000 (max on the Z1) | 60 | 60 | |
| T6 | Flat end mill Ø3.175 × 12, single flute | Outer contours | 12,000 | 500 | 200 | 0.2 |

The M2 holes are Ø2.4 in the model. A Ø2.4 drill gives the screws a bit more room, but Ø2.1 is enough.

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

The stock is a 150 × 100 × 5 mm plate, with the long side along X. Open [Sovol_Zero_Mount_CNC_Nested.step](Sovol_Zero_Mount_CNC_Nested.step) in Makera Studio and leave it as it is, with the bridge behind the front plate. Place it at X 16 and Y 4.5 from the front left corner of the stock. For the hex version, swap in [that front plate](Sovol_Zero_Mount_Front_Plate_Hex.step). I haven't cut that one.

![Both plates side by side](renders/Sovol_Zero_Mount_CNC_Nested.png)

- **Fit:** the parts take 91.1 of the 100 mm along Y, so only 1.3 mm of the stock is left outside the cut at the front and back. Check that your plate really is 100 mm, and that it sits square against the L-bracket.
- **Clamps:** the L-bracket at the front left, two clamps at the back edge and one at the front right. The tools need X 13 to 74 free, so put the back clamps in the left corner and to the right of the parts. Put a 5 mm spacer under the tail of each clamp so that it presses flat. Jog Y slowly to both ends to check that the clamps clear the enclosure.
- **Tabs:** the parts have to stay attached to the stock. I used 5 tabs on the front plate and 4 on the bridge, set to 5 mm long and 1 mm high. That leaves about 0.4 mm of metal in the middle of each, which is easy to cut.
- **Steel inserts:** the tools go up to 1.1 mm below the plate. On the Z1, check that no hole or contour is above one of the M6 inserts in the bed, or put a thin sheet of MDF under the plate.
- **Zero** is at the front left corner of the stock, on top.

## Op 1: both plates, flat

The front of the front plate and the top of the bridge face up. When drilling, use a drop of cutting oil, WD-40 or IPA per hole, and retract fully after each peck.

1. **T4, spot drill** the six M3 holes 1.4 mm deep, which also makes the thread lead-in, and the two M2 holes 1.0 mm deep.
2. **T1, drill** the six M3 holes, 6.1 mm deep at the tip.
3. **T2, drill** the two M2 holes, 6.0 mm deep at the tip.
4. **T3, mill:**
   - ten Ø3.4 holes, 5.2 mm deep
   - four counterbores in the front plate, Ø6.0 × 2.2
   - four counterbores in the bridge, Ø6.6 × 0.3
   - the four hexagons, 5.2 mm deep (hex version)
5. **T4, countersink** the four holes in the bridge, Ø6.0 to Ø3.4, down to 1.6 mm. Run it as a contour that spirals down around the hole, not as a plunge, since the countersink is wider than the bit. The bit cuts with almost its full width here, so enter its tip diameter correctly.
6. **T5, thread** the six M3 holes through the full 5 mm. Climb mill from the bottom up, in 3 passes, and repeat the last one.
7. **T6, cut the contours,** 5.2 mm deep, spiraling down, with the tabs.
8. **Check a countersunk M3 screw** in the bridge before you take the plate off the machine. The head must be below the surface.
9. Cut the tabs, deburr the edges and the bottom, and try an M3 screw in every thread.

## Op 2–4: edge holes

Clamp the plate standing in a vise, with the edge up and level. Place it so that the holes are along Y, and the 5 mm thickness is along X.

| Op | Edge up | Toward you | Hole centers along Y, from the end toward you |
|---|---|---|---|
| 2 | Front plate, left (the side with the switch ear) | Top edge of the plate | 8.0 and 30.0 mm |
| 3 | Front plate, right | Top edge of the plate | 8.0 and 30.0 mm |
| 4 | Top bridge, front (the edge with square corners) | Left end, the one farthest from the single PCB holder hole | 8.5, 17.0, 24.0 and 32.5 mm |

Op 2 and 3 can use the same program, since the holes are in the same place. Just turn the plate over.

**Zero:** X and Y at the corner toward you, and Z on the edge with the holes. The holes are in the middle of the thickness, 2.5 mm in. Probe both faces to check that. If you are 0.3 mm off, the wall on one side is only 0.95 mm.

For each edge:

1. **T4, spot drill** 1.4 mm deep. This centers the drill and makes the thread lead-in.
2. **T1, drill** 6.5 mm deep, 7.25 mm at the tip, with oil and full retracts.
3. **T5, thread** 6.0 mm deep, in 3 passes like in Op 1. Don't stop earlier, because the belt clamp screws go 6 mm into the plate. I only threaded mine to 5.5 mm, which is too short on paper. Don't go deeper either, since the hole is only 6.5 mm.

Before you start:

- **Height:** check that the vise, the part (up to 60.2 mm) and the tool fit under the spindle. The Z1 has 100 mm of Z travel.
- **Op 2:** the switch ear stands 10.5 mm above the edge, only 5.3 mm from the lower hole. Zero Z on the edge, not on top of the ear, and set the moves to and from the holes at least 15 mm above it. Let the tools stick out at least 20 mm, or the collet nut hits the ear.
- **Op 4:** the last hole is 2.5 mm from the end. Let the jaws support the full length of the bridge.

The spot drilling depths are for a chamfer bit with a 0.1 mm tip. If yours is wider, go less deep by half the difference.

## Check

Bolt the two plates together and to the rail block before you mount anything else. Also check that the belt clamp screws tighten all the way. If they stop before the clamp is tight, the thread is too short.

| From above | From the front |
| :---: | :---: |
| [<img src="../../photos/cnc_04_mount_assembled.jpg" alt="Mount assembled, from above" width="250">](../../photos/cnc_04_mount_assembled.jpg) | [<img src="../../photos/cnc_05_mount_assembled_front.jpg" alt="Mount assembled, from the front" width="250">](../../photos/cnc_05_mount_assembled_front.jpg) |
